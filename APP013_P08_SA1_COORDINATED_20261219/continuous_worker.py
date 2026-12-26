"""One isolated, in-memory clock from qualification admission to final Build purge."""
from contextlib import ExitStack
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import uuid

from poll_worker import deny

# Published disabled_package.json, simulations.projectedBuild.intervalsSeconds.
INTERVALS = 'a911cac41acb6c801e258098fd58e3e700c570d0f25b7fb1871aa98d203acdd6'


def run(root, packet, archive, windows, progress=None):
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert root == Path.home() == Path.cwd() == root.resolve()
    assert root.name.startswith('signmons-continuous-') and not (root/'.git').exists()
    sys.addaudithook(deny)
    source = root/'evidence/APP-013/p08-sa1-release-local-20261129'
    assert source.resolve() == source
    sys.path.insert(0, str(source))
    import contract as c
    import transport as t
    import artifact
    import launch
    import qualification
    import build
    import test_qualification as q
    import test_release as r
    # The historical review adds an old backend path. Do not retain that path
    # for any late imports. Both reviews must use the projected modules.
    with patch.object(sys, 'path', sys.path.copy()):
        import continuous_gate as gate
        import build_timing as legacy
    for module in (gate, legacy):
        assert module.c is c and module.launch is launch
        assert Path(module.__file__).parent == Path(__file__).parent
    for module in (c, t, artifact, launch, qualification, build, q, r):
        assert Path(module.__file__).resolve().parent == source
    c.verify_local()
    assert json.loads((source/'release-binding.json').read_bytes()) == c.DISABLED
    assert c.digest(windows) == INTERVALS
    assert c.APPLICATION_SOURCE == packet['candidateSource']
    assert c.digest(archive) == packet['archive']['archiveSha256'] == artifact.SHA256
    assert packet['archive']['fileCount'] == 417 and packet['archive']['archiveBytes'] == len(archive)
    assert packet['ownerPermissions'] == t.PERMISSIONS and packet['cleanupReserve'] == t.BUILD_RESERVE
    assert packet['roles'] == dict(t.GRANTS, conditionalProject=t.QUOTA_ROLE)
    assert t.BUILD_SETTLE == 420 and t.BUILD_POLL_SPAN == 1336 and t.BUILD_POLLS == 164

    def blocked(*args, **kwargs):
        raise AssertionError('NATIVE')

    with ExitStack() as stack:
        for name in ('NativeTransport', 'owned_process', 'bounded_http'):
            stack.enter_context(patch.object(t, name, side_effect=blocked))
        stack.enter_context(patch.object(t, 'PROJECT_PIN', c.digest('123456789012')))
        stack.enter_context(patch.object(t, 'ACCOUNT_PIN', c.digest('123456789123')))
        result = cycle(root, packet, archive, windows, c, t, artifact, launch, q, r, gate, legacy, progress)
    assert json.loads((source/'release-binding.json').read_bytes()) == c.DISABLED
    return result


def cycle(root, packet, archive, windows, c, t, artifact, launch, q, r, gate, legacy, progress):
    base = r.NOW - 3420
    stages = packet['stages']
    start = stages['BUILD']['secondsFromStart']['start']
    anchor = max(windows['renewalPurge'][1] + 360, windows['qualificationRecord'][1] + 120)
    assert start == 3420 and anchor == 1778 and windows['qualificationPublish'][1] < anchor
    now = anchor
    ends, refused = {}, []

    def wait(seconds):
        nonlocal now
        assert seconds >= 0
        now += seconds

    def begin(field):
        assert now == windows[field][0] and field not in ends
        if progress is not None:
            progress(field, 'begin', int(now))

    def end(field):
        assert now == windows[field][1] and field not in ends
        ends[field] = int(now)
        if progress is not None:
            progress(field, 'end', int(now))

    def consume(field):
        begin(field)
        wait(windows[field][1] - now)
        end(field)

    def reject(label, action, code=None):
        try:
            action()
        except c.Stop as exc:
            assert code is None or str(exc) == code
            refused.append(label)
        else:
            raise AssertionError('EXPECTED_REFUSAL')

    def execute(plan, stage, ports, folder):
        assert plan['execution'] == 'PROOF_ONLY' and ports.proof is True
        assert plan['decision'] is plan['qualification'] is None
        return launch.execute(plan, stage, ports=ports, root=folder, clock=lambda: base+now,
                              monotonic=lambda: now, pause=wait)

    def purge(plan, folder, field):
        begin(field)
        wait(windows[field][1] - now)
        with patch.object(launch, 'canonical_root', return_value=folder):
            launch.purge(plan, folder, clock=lambda: base+now)
        assert not os.path.lexists(folder)
        end(field)

    def plan(stage, operation, resources, offset):
        spec = stages[stage]
        original = spec['secondsFromStart']
        window = {k:r.iso(base+offset+v-original['start']) for k,v in original.items()}
        p = r.plan('BUILD_QUALIFY')
        p.update(stage=stage, operationId=operation, resources=resources, window=window,
                 inventory=t.vectors(dict(stage=stage)), limits=spec['limits'],
                 allowanceUsd=1 if stage == 'BUILD' else 0)
        p['retention']['privatePurge'] = window['purgeEnd']
        assert p['sourceManifestSha256'] == packet['proposedSourceManifest']
        assert c.digest(p['dependencyManifests']) == packet['buildDependencies']['proposedSha256']
        assert c.digest(p['inventory']) == spec['inventorySha256']
        launch.validate(p, stage)
        return p

    target = str(uuid.uuid4())
    pins = dict(projectNumberSha256=t.PROJECT_PIN,
                billingAccountSha256=t.billing_digest('billingAccounts/ABCDEF-123456-ABCDEF'))
    qual = plan('BUILD_QUALIFY', str(uuid.uuid4()), dict(pins, targetOperationId=target,
                qualifiedUntil=r.iso(base+6900)), anchor)
    deadline = int(c.timestamp(qual['window']['purgeEnd'])) - base
    assert deadline == anchor+1080 and start-deadline == 562
    folder = root/'qualification'
    folder.mkdir(mode=0o700)
    qp = q.Ports(qual)
    collect = qp.call

    def qualification_call(name, variables, stop, cleanup):
        assert not cleanup
        value = collect(name, variables, stop, cleanup)
        # Exhaust the synthetic worker allowance before the collector checks
        # its final gate and stamps its own receipt. No provider latency claim.
        if name == 'registry_metadata' and variables['image'] == 'builder':
            wait(windows['qualificationWork'][1] - now)
        return value

    qp.call = qualification_call
    wait(59)
    begin('qualificationWork')
    result = execute(qual, 'BUILD_QUALIFY', qp, folder)
    assert qp.closed and result['status'] == 'BUILD_PREREQUISITES_QUALIFIED'
    assert not result['residuals'] and result == c.strict_json(c.local_bytes(folder/'result.json'))
    end('qualificationWork')
    receipt = result['receipt']
    pinned = c.digest(receipt)
    assert receipt['execution'] == 'PROOF_ONLY' and receipt['targetOperationId'] == target
    assert receipt['checkedAt'] == r.iso(base+now) and now == ends['qualificationWork'] == 2677
    consume('qualificationCleanup')
    purge(qual, folder, 'qualificationPurge')
    cleared = now
    assert cleared == deadline-1
    resolved = receipt['observations']['resolvedInputs']
    data, hashes = artifact.prepared_upload(target, resolved, archive)
    request = artifact.build_request(target, resolved)
    assert request['source']['storageSource']['generation'] == '<OWNED_GENERATION>'
    assert hashes['templateSha256'] == c.digest(request)
    assert all(request[k] == packet['request'][k] for k in ('options','queueTtl','timeout','serviceAccount'))
    p = plan('BUILD', target, dict(pins, upload=hashes, resolvedInputs=resolved,
             qualificationResourcesSha256=receipt['resourcesSha256']), start)
    assert p['toolCommit'] == qual['toolCommit'] == '0'*40
    assert p['sourceCommit'] == qual['sourceCommit'] == packet['candidateSource']
    consume('policyReview')
    facts = gate.Review(base+cleared, base+now, base+6960, base+7200, True, True, True, True)
    inputs = p, qual, receipt, facts
    try:
        legacy.review(*inputs)
    except c.Stop as exc:
        assert str(exc) == 'STAGE'
    else:
        raise AssertionError('LEGACY_GAP')
    reject('cleanup', lambda: gate.review(p, qual, receipt, replace(facts, cleanup_verified=False)))
    reject('policy', lambda: gate.review(p, qual, receipt, replace(facts, clear_policy=False)))
    reject('target', lambda: gate.review(p, qual, dict(receipt,targetOperationId=qual['operationId']), facts))
    reject('source', lambda: gate.review(p, qual, dict(receipt,sourceManifestSha256='0'*64), facts))
    scope, _ = gate.review(*inputs)
    consume('buildResponse')
    approved = base+now
    consume('buildRecord')
    decision = gate.Decision(scope, approved, base+now, p['owner'], 'SIMULATE_ONE_BUILD')
    slot = gate.interval(*inputs, decision)
    assert (slot.first, slot.stop) == (r.NOW, r.NOW+60)
    reject('late', lambda: gate.check_entry(*inputs, decision, slot, slot.stop, slot.stop-base-now), 'ENTRY')
    gate.probe(inputs, decision, root)
    with TemporaryDirectory(dir=root, prefix='proof-seal-') as tmp:
        seals = Path(tmp)
        begin('buildPublish')
        gate.reserve(seals, inputs, decision, base+now)
        wait(windows['buildPublish'][1] - now)
        end('buildPublish')
        wait(start+59-now)
        assert now == windows['buildSubmission'][0] and c.digest(receipt) == pinned
        entry = (seals, inputs, decision, base+now, base+now-decision.recorded_at)
        begin('buildSubmission')
        gate.admit(*entry)
        reject('replay', lambda: gate.admit(*entry), 'ENTRY_CONSUMED')
        ports = r.Ports(p, data)
        original = ports.call
        starts = []

        def delayed(name, variables, stop, cleanup):
            if name == 'poll' and not cleanup:
                starts.append(now)
            wait(t.call_seconds(name, p['inventory'][name], cleanup))
            value = original(name, variables, stop, cleanup)
            if name == 'submit':
                end('buildSubmission')
                begin('buildObservation')
            if name == 'registry' and not cleanup:
                end('buildObservation')
                begin('buildCleanup')
            if name == 'build_token':
                value['expiresAt'] = base+now+600
            return value

        ports.call = delayed
        ports.overrides['poll'] = lambda: ports.build(
            'SUCCESS' if starts[-1]-starts[0] >= t.BUILD_POLL_SPAN else 'WORKING')
        folder = root/'build'
        folder.mkdir(mode=0o700)
        primary = execute(p, 'BUILD', ports, folder)
        end('buildCleanup')
        assert ports.closed and primary['status'] == 'BUILD_AWAITING_INDEPENDENT'
        assert starts == [ends['buildSubmission']+10*i for i in range(135)]
        before = len(ports.calls)
        ports.overrides.clear()
        begin('independentCleanup')
        closed = execute(p, 'BUILD_CLOSEOUT', ports, folder)
        end('independentCleanup')
        assert closed['execution'] == 'PROOF_ONLY' and closed['independent'] is True
        assert closed['status'] == 'BUILT' and not closed['residuals'] and not any(ports.members.values())
        assert closed == c.strict_json(c.local_bytes(folder/'independent-result.json'))
        assert ports.calls[before:before+3] == [('owner',True),('owner_token',True),('cache',True)]
        assert ports.calls.count(('owner_refresh',False)) == 1
        assert ports.calls.count(('submit',False)) == ports.calls.count(('upload',False)) == 1
        assert all(v <= p['limits'][k] for k,v in closed['counts'].items())
        assert closed['sourceVerified'] and closed['registryDigestVerified'] and closed['grantsAbsent']
        assert closed['archiveSha256'] == artifact.SHA256
        assert closed['requestSha256'] == c.digest(artifact.build_request(target,resolved,'123'))
        purge(p, folder, 'buildPurge')
    assert not os.path.lexists(seals) and c.digest(receipt) == pinned
    return dict(mode='PROOF_ONLY', qualificationStart=anchor, checkedAt=ends['qualificationWork'],
                qualificationPurgeDeadline=deadline, gapSeconds=start-deadline, legacyGapRejected=True,
                sameTarget=True, entryOffset=59, forwardPolls=len(starts), simulatedSubmissions=1,
                proofStatus=closed['status'], grantsAbsent=True, sourceVerified=True,
                registryDigestVerified=True, proofRootsAbsent=True, refusals=refused, stageEnds=ends)
