"""Reconcile four interrupted synthetic attempts. No release or connected entry."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
from review_controls import digest, need, _reader
import interruption_review as prior
import recovery_claim
import restart_claim
from recovery_worker import OFFSETS

GOV = '6fe060eb605304be8345cb519a9d690b09ce76b3'
OUT = HERE/'recovery_results.json'
CAPTURE = """import sys
sys.path.insert(0,sys.argv[1])
import recovery_worker
recovery_worker.capture()"""
RECOVER = CAPTURE.replace('capture()', 'recover()')


def modules():
    names = ('recovery_review.py','recovery_worker.py','recovery_evidence.py','recovery_claim.py')
    need(all((HERE/name).resolve()==HERE/name for name in names),'MODULE_PATH')
    return {name:digest((HERE/name).read_bytes()) for name in names}


def invoke(root,program,data,code=0):
    proc = subprocess.run([sys.executable,'-IB','-c',program,str(HERE)],cwd=root,
                          env=dict(HOME=str(root),TMPDIR=str(root),PATH='/usr/bin:/bin'),
                          input=data,timeout=110,capture_output=True)
    need(proc.returncode==code and not proc.stderr and len(proc.stdout)<=512000,'WORKER')
    return [json.loads(line) for line in proc.stdout.splitlines()]


def scenario(case,inputs,package):
    import candidate_review as checked
    import continuous_review as proof
    import bound_sources
    from interruption_worker import CASES
    record,packet,args,windows,old,files,read,expected = inputs
    with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-continuous-candidate'
        state = parent/'restart-state'
        root.mkdir(mode=0o700)
        archive = proof.pkg.prior.poll.prior.prepare_archive(root,old)
        need(digest(archive)==record['archive']['archiveSha256'],'ARCHIVE')
        checked.stage(root,files,record['sourceLocations'],read)
        pins = checked.snapshot(root,read,files)
        binding = bound_sources.verify(root,record,pins)
        need(binding==expected['operator']['bindingSha256'],'SOURCE')
        identity = digest([package,case,os.urandom(32).hex()])
        header = [record,pins,packet,args,identity,windows]
        data = json.dumps([case,header],allow_nan=False).encode()+b'\n'+archive
        handoff,result = invoke(root,CAPTURE,data,CASES[case][1])
        prior.interrupted(root,case,result)
        original = prior.snapshot(parent)
        seal = digest(original)
        need(seal==handoff['seal'] and handoff['case']==case,'MIXED')
        claim = restart_claim.inspect_claim(state,identity)
        need(claim['status']=='CLAIMED' and claim['cleanupStillRequired'],'FORWARD')
        token = digest([identity,binding,handoff,result])
        payload = json.dumps([record,pins,identity,handoff,result,token],allow_nan=False).encode()
        outcome, = invoke(root,RECOVER,payload)
        final = recovery_claim.inspect(root,identity,seal)
        need(final==outcome['state'] and final['status']=='RECOVERED' and not final['cleanupStillRequired']
             and not final['forwardRetryAllowed'] and not final['externalActionAuthorized'],'RECOVERY')
        from bound_operator import ledger
        need(checked.snapshot(root,read,files)==pins,'MIRROR')
        # Recheck the original admission and a second cleanup in fresh workers.
        repeat, = invoke(root,RECOVER,payload)
        retry = prior.invoke(root,data,0)
        need(digest(ledger(parent/'consumed-admission'))==handoff['timingSha256']
             and repeat==dict(reason='RECOVERY_CONSUMED',state=final)
             and retry==dict(reason='CLAIM_CONSUMED',state=claim)
             and prior.snapshot(parent)=={'restart-state':original['restart-state']}
             and recovery_claim.inspect(root,identity,seal)==final,'REPLAY')
    need(not os.path.lexists(parent),'RESIDUAL')
    return dict(outcome,originalStop=result['reason'],forwardRestart=retry['reason'],
                cleanupReplay=repeat['reason'],privateFixtureRemoved=True,buildAdopted=False)


def report():
    gov = _reader(HERE.parent,GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
    interrupted = json.loads(get('interruption_results.json'))
    for name in interrupted['modules']:
        get(name)
    need(prior.modules()==interrupted['modules'],'PRIOR')
    expected = json.loads(get('bound_results.json'))
    record = json.loads(get('candidate_results.json'))
    continuous = json.loads(get('continuous_results.json'))
    for name in (*expected['modules'],*continuous['modules'],'review_controls.py','candidate_review.py',
                 'continuous_sources.py','disabled_operator.py','poll_worker.py','first_run_timing.py'):
        get(name)
    import bound_review
    import candidate_review as checked
    import continuous_review as proof
    from continuous_sources import audit
    need(bound_review.modules()==expected['modules'] and proof.code_hashes()==continuous['modules']
         and digest(get('candidate_results.json'))==expected['candidateRecordSha256']
         and checked.COMMIT==record['candidateCommit']==expected['candidateCommit'],'HISTORY')
    summary,args,windows = audit()
    need(continuous['sourceAudit']==summary,'AUDIT')
    review,old,packet,_,pins,_,_ = proof.pkg.prior.assemble()
    read = _reader(checked.ROOT,checked.COMMIT)
    files,counts,tools = checked.committed(read,pins)
    locations = checked.check_sources(read,files,review,packet)
    need(locations==record['sourceLocations'] and counts==record['links'] and tools==record['tools'],'SOURCES')
    code = modules()
    package = digest(dict(modules=code,bound=digest(expected),schedule=digest(windows)))
    inputs = record,packet,args,windows,old,files,read,expected
    cases = {name:scenario(name,inputs,package) for name in OFFSETS}
    need(prior.modules()==interrupted['modules'] and modules()==code and bound_review.modules()==expected['modules'] and
         checked.committed(read,pins)==(files,counts,tools) and digest(audit())==digest([summary,args,windows]),'DRIFT')
    return dict(proof.rule.HOLD,modules=code,packageSha256=package,cases=cases,governanceBase=GOV,
                candidateCommit=checked.COMMIT,boundSimulationSha256=expected['simulationSha256'],
                providerCleanupVerified=False,liveOperatorInstalled=False,historicalApprovalReusable=False,
                scope='DISPOSABLE_FIXTURE_ONLY',clock='SYNTHETIC')


def main(args):
    need(args in (['--check'],['--review']) and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode,'OFFLINE_ONLY')
    raw = (json.dumps(report(),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('Four synthetic cleanup recoveries verified. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
