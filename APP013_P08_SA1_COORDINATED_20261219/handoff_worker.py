"""Detached SA1 proof worker. Imported only by the local review in isolated Python."""
from contextlib import ExitStack
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
from time import monotonic_ns
from unittest.mock import patch
import uuid


def deny(event, args):
    if event.startswith(('socket.', 'subprocess.', 'sqlite3.')) or event in (
            'os.system', 'os.exec', 'os.posix_spawn', 'os.fork'):
        raise RuntimeError('OFFLINE')
    if event == 'open' and isinstance(args[0], (str,bytes)):
        name = os.fsdecode(args[0])
        if any(x in name for x in ('/.config/', '/.aws/', 'credential', 'access_tokens.db', '.netrc')):
            raise RuntimeError('PRIVATE')


def run(root, packet, archive):
    # Parent prepared this private projection from committed files. No CLI.
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert root == Path.home() == Path.cwd() and root.name.startswith('signmons-static-')
    sys.addaudithook(deny)
    source = root/'evidence/APP-013/p08-sa1-release-local-20261129'
    sys.path.insert(0, str(source))
    import contract as c
    import transport as t
    import artifact
    import launch
    import build
    import test_qualification as q
    import test_release as r
    import build_timing as gate
    assert gate.c is c and gate.t is t and gate.launch is launch
    assert all(Path(m.__file__).parent == source for m in (c,t,artifact,launch,build,q,r))
    c.verify_local()
    assert json.loads((source/'release-binding.json').read_bytes()) == c.DISABLED
    assert c.APPLICATION_SOURCE == packet['candidateSource']
    assert c.digest(archive) == packet['archive']['archiveSha256'] == artifact.SHA256
    assert packet['archive']['fileCount'] == 417 and packet['archive']['archiveBytes'] == len(archive)
    assert packet['ownerPermissions'] == t.PERMISSIONS and packet['cleanupReserve'] == t.BUILD_RESERVE
    assert packet['roles'] == dict(t.GRANTS,conditionalProject=t.QUOTA_ROLE)
    assert packet['stages']['BUILD']['secondsFromStart']['start'] == 3420
    assert t.BUILD_SETTLE == 420 and t.BUILD_POLL_SPAN == 1336 and t.BUILD_POLLS == 164
    def blocked(*args, **kwargs):
        raise AssertionError('NATIVE')
    with ExitStack() as stack:
        for name in ('NativeTransport','owned_process','bounded_http'):
            stack.enter_context(patch.object(t,name,side_effect=blocked))
        stack.enter_context(patch.object(t,'PROJECT_PIN',c.digest('123456789012')))
        stack.enter_context(patch.object(t,'ACCOUNT_PIN',c.digest('123456789123')))
        results = [cycle(root, packet, archive, c,t,artifact,launch,build,q,r,gate,case)
                   for case in ('success','lastPoll','permissionDenied','interrupted','capsFirst','capsLast')]
    return results


def cycle(root, packet, archive, c,t,artifact,launch,build,q,r,gate,case):
    durations = {}
    def measure(name, fn):
        assert name not in durations
        start = monotonic_ns()
        value = fn()
        durations[name] = monotonic_ns()-start
        return value

    def fail(action, code):
        try:
            action()
        except c.Stop as exc:
            assert str(exc) == code
        else:
            raise AssertionError('EXPECTED_REFUSAL')

    def purge(p, folder, stamp):
        with patch.object(launch, 'canonical_root', return_value=folder):
            launch.purge(p, folder, clock=lambda:stamp)
        assert not os.path.lexists(folder)

    def plan(name, operation, resources):
        stage = packet['stages'][name]
        w = {k:r.iso(r.NOW-3420+v) for k,v in stage['secondsFromStart'].items()}
        p = r.plan('BUILD_QUALIFY')
        p.update(stage=name, operationId=operation, resources=resources, window=w,
                 inventory=t.vectors(dict(stage=name)), limits=stage['limits'],
                 allowanceUsd=1 if name == 'BUILD' else 0)
        p['retention']['privatePurge'] = w['purgeEnd']
        assert p['decision'] is p['qualification'] is None and p['execution'] == 'PROOF_ONLY'
        assert p['sourceManifestSha256'] == packet['proposedSourceManifest']
        assert c.digest(p['dependencyManifests']) == packet['buildDependencies']['proposedSha256']
        assert c.digest(p['inventory']) == stage['inventorySha256']
        launch.validate(p,name)
        return p

    # Use the latest possible qualification anchor, so the original 360s gap applies.
    S = r.NOW
    target = str(uuid.uuid4())
    pins = dict(projectNumberSha256=c.digest('123456789012'),
                billingAccountSha256=t.billing_digest('billingAccounts/ABCDEF-123456-ABCDEF'))
    qual = plan('BUILD_QUALIFY',str(uuid.uuid4()),dict(pins,targetOperationId=target,qualifiedUntil=r.iso(S+3480)))
    folder = root/'qualification'
    folder.mkdir(mode=0o700)
    qp = q.Ports(qual)
    result = measure('qualification', lambda: launch.execute(
        qual,'BUILD_QUALIFY',ports=qp,root=folder,clock=lambda:S-1424,monotonic=lambda:0,pause=lambda _:None))
    assert qp.closed and result['status']=='BUILD_PREREQUISITES_QUALIFIED' and not result['residuals']
    receipt = result['receipt']
    assert receipt['execution']=='PROOF_ONLY' and receipt['targetOperationId']==target
    measure('qualificationPurge',lambda:purge(qual,folder,S-1379))
    resolved = receipt['observations']['resolvedInputs']
    def bind():
        data, hashes = artifact.prepared_upload(target,resolved,archive)
        request = artifact.build_request(target,resolved)
        assert request['source']['storageSource']['generation']=='<OWNED_GENERATION>'
        assert hashes['templateSha256']==c.digest(request)
        assert all(request[k]==packet['request'][k] for k in ('options','queueTtl','timeout','serviceAccount'))
        p = plan('BUILD',target,dict(pins,upload=hashes,resolvedInputs=resolved,
                                    qualificationResourcesSha256=receipt['resourcesSha256']))
        return p,data
    p, data = measure('bindAndRender',bind)
    facts = gate.Review(S-1379,S-410,S+3540,S+3780,True,True,True,True)
    inputs = p,qual,receipt,facts
    def review():
        fail(lambda:gate.review(p,qual,receipt,replace(facts,cleanup_verified=False)),'REVIEW')
        fail(lambda:gate.review(p,qual,dict(receipt,targetOperationId=qual['operationId']),facts),'QUALIFICATION_BINDING')
        scope,_ = gate.review(*inputs)
        d = gate.Decision(scope,S-180,S-120,p['owner'],'SIMULATE_ONE_BUILD')
        slot = gate.interval(*inputs,d)
        assert (slot.first,slot.stop)==(S,S+60)
        gate.check_entry(*inputs,d,slot,S+59,179)
        fail(lambda:gate.check_entry(*inputs,d,slot,S+60,180),'ENTRY')
        return d
    decision = measure('reviewAndBoundaries',review)
    seals = root/case
    seals.mkdir(mode=0o700)
    offset = 59 if case=='capsLast' else 0
    def admit():
        gate.reserve(seals,inputs,decision,S-120)
        gate.admit(seals,inputs,decision,S+offset,120+offset)
        fail(lambda:gate.admit(seals,inputs,decision,S+offset,120+offset),'ENTRY_CONSUMED')
    measure('proofAdmission',admit)
    ports = r.Ports(p,data)
    clock = [S+offset]
    def wait(seconds):
        clock[0] += seconds
    stress = case in ('capsFirst','capsLast')
    if stress:
        # Deliberately charge the whole nominal cap, even when a native
        # deadline would stop a response sooner. Only fixture calls run.
        ordinary = ports.call
        def delayed(name, variables, end, cleanup):
            wait(t.call_seconds(name,p['inventory'][name],cleanup))
            value = ordinary(name,variables,end,cleanup)
            if name=='build_token':
                value['expiresAt'] = clock[0]+600
            return value
        ports.call = delayed
    if case == 'lastPoll' or stress:
        ports.overrides['poll'] = lambda: ports.build(
            'SUCCESS' if ports.calls.count(('poll',False)) >= t.BUILD_POLLS else 'WORKING')
    if case == 'permissionDenied':
        ports.overrides['owner_permissions'] = {'permissions':[]}
    def execute(stage):
        assert p['execution']=='PROOF_ONLY' and ports.proof is True
        return launch.execute(p,stage,ports=ports,root=folder,clock=lambda:clock[0],
                              monotonic=lambda:clock[0]-S,pause=wait)
    folder = root/'build'
    folder.mkdir(mode=0o700)
    success = case in ('success','lastPoll','capsFirst')
    submitted = success or case=='capsLast'
    def primary():
        if case == 'interrupted':
            def stop():
                raise KeyboardInterrupt()
            ports.overrides['build_token'] = stop
            with patch.object(build.Build,'cleanup',side_effect=KeyboardInterrupt):
                try:
                    execute('BUILD')
                except KeyboardInterrupt:
                    assert any(ports.members.values())
                    return
            raise AssertionError('INTERRUPTION')
        result = execute('BUILD')
        assert result['status']==('BUILD_AWAITING_INDEPENDENT' if success else 'BUILD_UNCONFIRMED')
        if case=='capsLast':
            assert result['failure']=='BUILD_OUTCOME_UNKNOWN' and result['grantsAbsent']
            assert clock[0]>=S+2700 and not result['registryDigestVerified']
    measure('primaryWithCleanup',primary)
    assert ports.closed
    before = len(ports.calls)
    if case=='permissionDenied':
        assert not any(n.endswith('_add') for n,_ in ports.calls)
    ports.overrides.clear()
    closed = measure('independentCloseout',lambda:execute('BUILD_CLOSEOUT'))
    assert closed['execution']=='PROOF_ONLY' and closed['independent'] is True
    assert closed['status']==('BUILT' if success else 'BUILD_UNCONFIRMED')
    assert not closed['residuals'] and not any(ports.members.values())
    assert ports.calls[before:before+3]==[('owner',True),('owner_token',True),('cache',True)]
    assert ports.calls.count(('owner_refresh',False))==1
    assert all(v<=p['limits'][k] for k,v in closed['counts'].items())
    assert ports.calls.count(('submit',False))==ports.calls.count(('upload',False))==int(submitted)
    polls = ports.calls.count(('poll',False))
    assert polls == (164 if case=='lastPoll' or stress else int(success))
    if success:
        assert closed['sourceVerified'] and closed['registryDigestVerified'] and closed['grantsAbsent']
        assert closed['archiveSha256']==artifact.SHA256
        assert closed['requestSha256']==c.digest(artifact.build_request(target,resolved,'123'))
    measure('buildPurge',lambda:purge(p,folder,S+3479))
    # Sum nominal call deadlines on the exercised route. Poll starts target
    # elapsed offsets. Waiting and request time can overlap, so simulate the
    # recurrence rather than adding the full poll span a second time.
    caps = {}
    if success:
        names = [name for name, cleanup in ports.calls[:before] if not cleanup]
        end = names.index('submit')+1
        def budget(seq):
            return sum(t.call_seconds(name,p['inventory'][name],cleanup) for name,cleanup in seq)
        poll_end = 0
        for i in range(polls):
            poll_end = max(poll_end,i*t.BUILD_POLL_SPAN/(t.BUILD_POLLS-1)) + t.call_seconds('poll',p['inventory']['poll'])
        assert names[end:] == ['poll']*polls+['source','registry']
        caps = dict(throughSubmission=t.BUILD_SETTLE+budget([(n,False) for n in names[:end]]),
                    observation=poll_end+budget([('source',False),('registry',False)]),
                    normalCleanup=budget([pair for pair in ports.calls[:before] if pair[1]]),
                    independentCleanup=budget(ports.calls[before:]))
    return dict(case=case, sourceBudgetSeconds=caps, localNs=durations, forwardPolls=polls, simulatedSubmissions=int(submitted),
                virtualElapsedSeconds=clock[0]-S-offset, proofStatus=closed['status'], residuals=0,
                proofRootsAbsent=True, lateAndReplayRejected=True)
