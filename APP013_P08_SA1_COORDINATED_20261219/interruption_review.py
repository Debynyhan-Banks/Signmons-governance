"""Offline process interruption and one-use replay on the bound candidate."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
from review_controls import digest, need, _reader

GOV = '519369478de31a414ca34316f26aa499273b4a09'
OUT = HERE/'interruption_results.json'
CHILD = """import sys
sys.path.insert(0,sys.argv[1])
import interruption_worker
interruption_worker.child()"""


def modules():
    names = ('interruption_review.py','interruption_worker.py','restart_claim.py','pending_clock.py')
    need(all((HERE/name).resolve()==HERE/name for name in names),'MODULE_PATH')
    return {name:digest((HERE/name).read_bytes()) for name in names}


def invoke(root,data,code):
    proc = subprocess.run([sys.executable,'-IB','-c',CHILD,str(HERE)],cwd=root,
                          env=dict(HOME=str(root),TMPDIR=str(root),PATH='/usr/bin:/bin'),
                          input=data,timeout=110,capture_output=True)
    need(proc.returncode==code and not proc.stderr and len(proc.stdout)<=8192,'CHILD')
    return json.loads(proc.stdout)


def snapshot(folder):
    from bound_operator import ledger
    return {name:ledger(folder/name) for name in ('restart-state','signmons-continuous-candidate/build')
            if os.path.lexists(folder/name)}


def interrupted(root,case,outcome):
    field = 'independentCleanup' if case.startswith('cleanup') else 'buildObservation'
    reason = 'TIMEOUT' if case.endswith('Expiry') else 'INTERRUPTED'
    need(digest(outcome)==digest(dict(field=field,reason=reason,cleanupStillRequired=True)),'STOP')
    build = root/'build'
    from bound_operator import ledger, private
    from bound_closeout import _read
    private(build,root/'build')
    ledger(build)
    def load(name):
        return _read(build/name)
    primary = field=='independentCleanup'
    need((build/'result.json').exists() is primary and
         (build/'independent-attempt.json').exists() is primary and
         not os.path.lexists(build/'independent-result.json'),'STAGE')
    attempt = load('attempt.json')
    journal = load('journal.json')
    need(set(attempt)=={'operationId','planSha256'} and all(type(v) is str for v in attempt.values()) and
         re.fullmatch('[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}',attempt['operationId'])
         and re.fullmatch('[0-9a-f]{64}',attempt['planSha256']) and attempt.items()<=journal.items()
         and journal['submitted'] is True and journal['failure'] is None,'JOURNAL')
    if primary:
        result = load('result.json')
        need(load('independent-attempt.json')==attempt and result['operationId']==attempt['operationId']
             and result['status']=='BUILD_AWAITING_INDEPENDENT' and result['independent'] is False
             and result['execution']=='PROOF_ONLY' and result['failure'] is None and not result['residuals']
             and result['grantsAbsent'] is True and journal['terminal']=='SUCCESS','CLEANUP')
    names = sorted(path.name for path in build.glob('call-*.json'))
    # 43 submission calls, then the first poll. Independent readback
    # follows another 137 observation and 14 normal cleanup calls.
    count = 43 + (137+14 if primary else 0) + 1
    need(names==[f'call-{index:04d}.json' for index in range(1,count+1)],'CALL_SEQUENCE')
    rows = [load(name) for name in names]
    need(all(attempt.items()<=row.items() and type(row['cleanup']) is bool for row in rows)
         and [row['cleanup'] for row in rows if row['name']=='submit']==[False]
         and rows[-1]['cleanup'] is primary and rows[-1]['name']==('owner' if primary else 'poll')
         and (not primary or result['calls']==count-1),'LAST_CALL')


def scenario(case,inputs,package):
    import candidate_review as checked
    import continuous_review as proof
    import restart_claim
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
        need(digest(pins)==expected['mirrorSha256'],'MIRROR')
        # The package reproduces. The individual transcript belongs only to
        # this attempt. Keep the same identity on restart and never publish it.
        identity = digest([package,case,os.urandom(32).hex()])
        header = [record,pins,packet,args,identity,windows]
        data = json.dumps([case,header],allow_nan=False).encode()+b'\n'+archive
        result = invoke(root,data,CASES[case][1])
        done = case=='complete'
        claim = restart_claim.inspect_claim(state,identity)
        need(digest(claim)==digest(dict(status='COMPLETE' if done else 'CLAIMED',
             cleanupStillRequired=not done,forwardRetryAllowed=False,externalActionAuthorized=False)),'STATE')
        if done:
            proof.validate(result['run'],identity,windows)
            need(result['operator']==expected['operator'] and result['run']['result']==expected['run']['result']
                 and result['state']==claim and set(result['samples'])==set(windows)
                 and all(type(n) is int and n>0 for n in result['samples'].values()),'COMPLETE')
            result = dict(samples=result['samples'],reason='SYNTHETIC_COMPLETE')
        else:
            interrupted(root,case,result)
        before = snapshot(parent)
        # Use the real admission code again with a fresh process and the same
        # inputs. No previous process, in-memory latch or operation ID survives.
        retry = invoke(root,data,0)
        need(digest(retry)==digest(dict(reason='CLAIM_CONSUMED',state=claim))
             and snapshot(parent)==before,'REPLAY')
        import bound_sources
        need(bound_sources.verify(root,record,pins)==expected['operator']['bindingSha256'],'FINAL_MIRROR')
    need(not os.path.lexists(parent),'RESIDUAL')
    return dict(result=result,state=claim,restart=retry['reason'],privateFixtureRemoved=True)


def report():
    gov = _reader(HERE.parent,GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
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
    cases = {name:scenario(name,inputs,package) for name in
             ('complete','observationInterrupt','cleanupInterrupt','observationExpiry','cleanupExpiry')}
    need(modules()==code and bound_review.modules()==expected['modules'] and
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
        print('Five synthetic restarts refused. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
