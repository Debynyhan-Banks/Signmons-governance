"""Private synthetic handoff and cleanup-only continuation of one stopped Build."""
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

import bound_closeout as audit
import bound_operator as bound
import interruption_review as prior
import interruption_worker as worker
from review_controls import SA1, digest, need

OFFSETS = {'observationInterrupt':4489,'observationExpiry':5869,
           'cleanupInterrupt':6059,'cleanupExpiry':6149}
INVERSE = ('owner','owner_token','cache','poll','bucket_policy','bucket_remove','bucket_policy',
           'repository_policy','repository_remove','repository_policy','project_policy','quota_account',
           'quota_role','project_remove','project_policy','quota_account','quota_role')
READS = tuple(audit.READBACK[1:])


def timing(root,plan):
    # Abrupt exit leaves the original admission seal in the mirror. Verify
    # both halves before retaining it beside the consumed restart claim.
    paths = list(root.glob('proof-seal-*'))
    need(len(paths)==1,'TIMING_ROOT')
    folder = paths[0]
    bound.private(folder,folder)
    prefix = plan['operationId']+'.timing.'
    files = bound.ledger(folder)
    need(set(files)=={prefix+'json',prefix+'used'},'TIMING_FILES')
    slot = audit._read(folder/(prefix+'json'))
    used = audit._read(folder/(prefix+'used'))
    need(type(slot['first']) is type(slot['stop']) is type(used['entered']) is int
         and slot['first']==bound.BASE+3420 and slot['stop']==bound.BASE+3480
         and used==dict(seal=digest(slot),entered=bound.BASE+3479),'TIMING')
    return folder,digest(files)


def capture():
    """Pass the last verified fixture state only to the supervising process."""
    original = worker.checkpoint
    # Bind the response that actually returned. A reserved ledger row
    # alone cannot attest that the active owner was checked.
    owner = {}
    def track(operation,name,value):
        if operation.mode=='closeout' and name=='owner':
            need(value==[{'account':operation.p['ownerPrincipal'],'status':'ACTIVE'}],'OWNER_RESPONSE')
            owner['verified'] = digest(operation.p)
    def watched_run(root,packet,archive,windows,progress=None):
        import launch
        call = launch.Operation.call
        def observed(operation,name,*args,**kwargs):
            value = call(operation,name,*args,**kwargs)
            track(operation,name,value)
            return value
        with patch.object(launch.Operation,'call',observed):
            return run(root,packet,archive,windows,progress)
    run = bound.worker.run
    def observe(case,timeline,operation):
        key = timeline.pending
        if key==worker.CASES[case][0] and operation.monotonic()>timeline.windows[key][0]:
            # Reaching this call in Build.closeout requires the pinned launcher
            # to have accepted the preceding owner response.
            primary = key=='independentCleanup'
            ports = operation.ports
            need(operation.p['execution']=='PROOF_ONLY' and ports.proof is True and
                 operation.mode==('closeout' if primary else 'run'),'MODE')
            need(ports.calls[-1]==(('owner',True) if primary else ('poll',False)),'LAST_CALL')
            need(not primary or owner.get('verified')==digest(operation.p),'OWNER_NOT_VERIFIED')
            root = Path.cwd()
            saved = {k:getattr(ports,k) for k in ('members','bucket_revision','repository_revision','policy')}
            handoff = dict(plan=operation.p,fixture=saved,case=case,at=operation.monotonic(),
                           ownerVerified=primary,seal=digest(prior.snapshot(root.parent)),
                           timingSha256=timing(root,operation.p)[1])
            print(json.dumps(handoff,allow_nan=False),flush=True)
        original(case,timeline,operation)
    with patch.object(worker,'checkpoint',observe),patch.object(bound.worker,'run',watched_run):
        worker.child()


def limits(case,at):
    need(type(at) is int and case in OFFSETS and at==(6059 if case.startswith('cleanup') else 4489),'CLOCK')
    start = OFFSETS[case]
    duration = 90 if case.startswith('cleanup') else 228
    need(start+duration<6840 and start+duration+60<6900,'BUDGET')
    return start,duration


def restore(plan,fixture,primary,release):
    ports = release.Ports(plan,b'')
    need(set(fixture)=={'members','bucket_revision','repository_revision','policy'}
         and digest(fixture['members'])==digest(dict.fromkeys(audit.KINDS,not primary))
         and type(fixture['repository_revision']) is type(fixture['bucket_revision']) is int
         and fixture['repository_revision']==fixture['bucket_revision']==(2 if primary else 1),
         'FIXTURE')
    for name in ('members','bucket_revision','repository_revision','policy'):
        setattr(ports,name,fixture[name])
    return ports


def dispatch(root,handoff,seal,launch,build,t,release):
    folder = root/'build'
    plan = handoff['plan']
    primary = handoff['case'].startswith('cleanup')
    start,duration = limits(handoff['case'],handoff['at'])
    need(handoff['ownerVerified'] is primary and plan['stage']=='BUILD'
         and plan['execution']=='PROOF_ONLY' and plan['decision'] is plan['qualification'] is None
         and plan['sdkReview'] is None and plan['toolCommit']=='0'*40 and plan['sourceCommit']==audit.SOURCE
         and plan['sourceManifestSha256']==audit.MANIFEST and digest(plan['dependencyManifests'])==audit.DEPS
         and digest(plan['inventory'])==audit.INVENTORY,'PLAN')
    times,_ = launch.validate(plan,'BUILD_CLOSEOUT')
    need(times['start']==bound.BASE+3420 and times['cleanupEnd']==bound.BASE+6840
         and times['purgeEnd']==bound.BASE+6900,'WINDOW')
    owner = bound.private(folder,root/'build')
    before = bound.ledger(folder)
    attempt = dict(operationId=plan['operationId'],planSha256=digest(plan))
    need(audit._read(folder/'attempt.json')==attempt,'ATTEMPT')
    if primary:
        need(audit._read(folder/'independent-attempt.json')==attempt,'INDEPENDENT')
    ports = restore(plan,handoff['fixture'],primary,release)
    now = start
    sequence = READS if primary else INVERSE
    original = ports.call
    def only_cleanup(name,variables,deadline,cleanup):
        nonlocal now
        index = len(ports.calls)
        need(cleanup is True and index<len(sequence) and name==sequence[index],'CLEANUP_ONLY')
        now += t.call_seconds(name,plan['inventory'][name],True)
        need(now<=start+duration and bound.BASE+now<deadline,'DEADLINE')
        return original(name,variables,deadline,cleanup)
    ports.call = only_cleanup
    def no_wait(*args):
        raise AssertionError('UNPLANNED_WAIT')
    def clock():
        return bound.BASE+now
    op = build.Build(plan,ports,folder,clock,lambda:now,no_wait,'closeout')
    try:
        # The same lock protects both the evidence read and the cleanup.
        lock = op.lock_entry
        def acquire():
            lock()
            need(digest(prior.snapshot(root.parent))==seal and bound.private(folder,root/'build')==owner,'DRIFT')
        if primary:
            acquire()
            # The existing independent reservation and verified owner check
            # are preserved. Continue with just the eight outstanding reads.
            op.signals()
            op.gate(True)
            op.j = op.read(folder/'journal.json')
            need(attempt.items()<=op.j.items() and op.calls==195,'RESUME')
            need(op.call('owner_token',cleanup=True)=={'ready':True}
                 and op.call('cache',cleanup=True)=={'horizonVerified':True},'COVERAGE')
            closed = op.cleanup()
        else:
            with patch.object(op,'lock_entry',acquire):
                closed = op.closeout()
    finally:
        op.close()
    need(now==start+duration and ports.calls==[(name,True) for name in sequence]
         and not any(ports.members.values()),'CLEANUP')
    import recovery_evidence
    verified = bound.ledger(folder)
    proof = recovery_evidence.verify(folder,plan,before,closed)
    need(verified==bound.ledger(folder) and proof['samePlan'] and proof['sameOperation']
         and proof['grantsAbsent'] and proof['residuals']==0 and proof['newForwardCalls']==0
         and proof['sourceVerified'] is primary,'POSTCHECK')
    need(bound.private(folder,root/'build')==owner and digest(plan)==attempt['planSha256'],'OWNER')
    now += 60
    with patch.object(launch,'canonical_root',return_value=folder):
        launch.purge(plan,folder,clock=clock)
    need(not os.path.lexists(folder),'PURGE')
    return dict(evidence=proof,start=start,cleanupSeconds=duration,purgedAt=now)


def recover():
    import recovery_claim
    root = Path.cwd()
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and root==Path.home(),'ISOLATION')
    sys.addaudithook(bound.worker.deny)
    record,pins,identity,handoff,result,expected = json.load(sys.stdin.buffer)
    binding = bound.bound_sources.verify(root,record,pins)
    need(binding==audit.BINDING and digest([identity,binding,handoff,result])==expected,'HANDOFF')
    need(set(handoff)=={'plan','fixture','case','at','ownerVerified','seal','timingSha256'},'FIELDS')
    seal = handoff['seal']
    try:
        claim = recovery_claim.reserve(root,identity,seal)
    except ValueError as exc:
        need(str(exc)=='RECOVERY_CONSUMED','RESERVATION')
        print(json.dumps(dict(reason='RECOVERY_CONSUMED',state=recovery_claim.inspect(root,identity,seal))))
        return
    prior.interrupted(root,handoff['case'],result)
    folder,stamp = timing(root,handoff['plan'])
    need(stamp==handoff['timingSha256'],'TIMING_INPUT')
    sys.path.insert(0,str(root/SA1))
    import launch, build, transport as t, test_release as release
    for module in (launch,build,t,release):
        need(Path(module.__file__).resolve().parent==root/SA1,'MODULE')
    def block(*args,**kwargs):
        raise AssertionError('NATIVE')
    with patch.object(t,'NativeTransport',block),patch.object(t,'owned_process',block), \
         patch.object(t,'bounded_http',block),patch.object(t,'ACCOUNT_PIN',digest('123456789123')), \
         patch.object(t,'PROJECT_PIN',digest('123456789012')):
        summary = dispatch(root,handoff,seal,launch,build,t,release)
    need(bound.bound_sources.verify(root,record,pins)==binding,'SOURCE_DRIFT')
    need(timing(root,handoff['plan'])==(folder,stamp),'TIMING_DRIFT')
    retained = root.parent/'consumed-admission'
    need(not os.path.lexists(retained),'RETAINED')
    folder.rename(retained)
    state = claim.finish(dict(mode='PROOF_ONLY',attemptSha256=seal,independent=True,
                        grantsAbsent=True,residuals=[],purged=True,forwardRetryAllowed=False,
                        externalActionAuthorized=False))
    print(json.dumps(dict(summary,state=state)))
