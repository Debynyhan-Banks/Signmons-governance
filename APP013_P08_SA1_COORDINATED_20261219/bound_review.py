"""Rehearse a pinned disabled operator and independent closeout. No connected mode."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
from review_controls import digest, need, _reader

GOV = '66a6f81612b46ba4608938a9a5b88c8bd4771bee'
OUT = HERE/'bound_results.json'
CHILD = """import sys
sys.path.insert(0,sys.argv[1])
import bound_operator
bound_operator.child()"""


def modules():
    names = ('bound_review.py','bound_operator.py','bound_sources.py','bound_closeout.py')
    need(all((HERE/n).resolve()==HERE/n for n in names),'MODULE_PATH')
    return {n:digest((HERE/n).read_bytes()) for n in names}


def report():
    gov = _reader(HERE.parent,GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
    record = json.loads(get('candidate_results.json'))
    proof_record = json.loads(get('continuous_results.json'))
    for name in ('candidate_review.py','disabled_operator.py','review_controls.py','poll_worker.py',
                 *proof_record['modules']):
        get(name)
    import candidate_review as checked
    import continuous_review as proof
    from continuous_sources import audit
    import bound_sources
    code = modules()
    need(checked.COMMIT==bound_sources.COMMIT==record['candidateCommit']
         and digest(get('candidate_results.json'))==bound_sources.RECORD,'COMMIT')
    summary,args,windows = audit()
    need(proof_record['sourceAudit']==summary and proof_record['modules']==proof.code_hashes(),'INPUT')
    prior = proof.pkg.prior
    review,old,packet,_,pins,_,_ = prior.assemble()
    read = _reader(checked.ROOT,checked.COMMIT)
    files,counts,tools = checked.committed(read,pins)
    locations = checked.check_sources(read,files,review,packet)
    need(record['sourceLocations']==locations and record['candidateFiles']==pins
         and record['links']==counts and record['tools']==tools,'SOURCES')
    with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-continuous-candidate'
        root.mkdir(mode=0o700)
        archive = prior.poll.prior.prepare_archive(root,old)
        need(digest(archive)==record['archive']['archiveSha256'],'ARCHIVE')
        checked.stage(root,files,locations,read)
        prior.verify_tree(root,review,pins)
        mirror = checked.snapshot(root,read,files)
        binding = bound_sources.verify(root,record,mirror)
        identity = digest(dict(binding=binding,modules=code,intervals=digest(windows)))
        header = [record,mirror,packet,args,identity,windows]
        data = json.dumps(header,allow_nan=False).encode()+b'\n'+archive
        result = prior.child([sys.executable,'-IB','-c',CHILD,str(HERE)],root,data)
        proof.validate(result['run'],identity,windows)
        op = result['operator']
        need(result['run']['result']==record['continuous']['result']
             and op['bindingSha256']==op['closeout']['bindingSha256']==binding
             and op['bothRootsAbsent'] is True and op['closeout']['providerCleanupVerified'] is False
             and op['steps']==['BUILD_QUALIFY','QUALIFY_PURGE','BUILD','BUILD_CLOSEOUT','BUILD_PURGE']
             and op['closeout']['status']=='BUILT' and op['execution']=='PROOF_ONLY','CLOSEOUT')
        need(checked.snapshot(root,read,files)==mirror and
             bound_sources.verify(root,record,mirror)==binding,'MIRROR_DRIFT')
    need(not os.path.lexists(parent),'RESIDUAL')
    need(code==modules() and checked.committed(read,pins)==(files,counts,tools)
         and checked.check_sources(read,files,review,packet)==locations
         and digest(audit())==digest([summary,args,windows]),'DRIFT')
    return dict(proof.rule.HOLD,governanceBase=GOV,candidateCommit=checked.COMMIT,
                candidateRecordSha256=bound_sources.RECORD,sourceLocationsSha256=digest(locations),
                mirrorSha256=digest(mirror),modules=code,simulationSha256=identity,
                privateRootPurged=True,providerCleanupVerified=False,liveOperatorInstalled=False,
                historicalApprovalReusable=False,operationalSourceCommit=None,toolCommit=None,**result)


def main(args):
    need(args in (['--review'],['--check']) and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode,'OFFLINE_ONLY')
    raw = (json.dumps(report(),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('Bound operator and closeout verified offline. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
