"""Replay the polling projection offline. No external mode or live decision input."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
from review_controls import _reader, digest, need, APP
import advance_review as prior
import diagnostic_timing as timing
from operational_proposal import replacement

BASE = '30bc7d49de1a0b893484e88f550e905e4b59ee22'
BACKEND = '0bc93273cc4d7832ec5bc09fbfb06ec759ccac64'
POLL = 'evidence/APP-013/p08-polling-review-20261226/'
WORKER = '4728ec4ffb1a781e00f8fc786da481c26cdf7d25f119d63a05794de8bf63a4bf'
OUT = HERE/'polling_results.json'


def inputs():
    read = _reader(HERE.parent,BASE)
    def get(name):
        return read(HERE.name+'/'+name)
    get('advance_review.py')
    get('handoff_worker.py')
    old = prior.load_static()
    need(prior.encoded(old)==get('advance_review.json'),'PRIOR')
    before = json.loads(get('handoff_samples.json'))
    need(before['extraWholeSecondsAtLastEntry']['workEnd']==-40 and
         before['stressStop']=='BUILD_DEADLINE_workEnd','BASELINE')
    backend = _reader(prior.ROOT,BACKEND)
    backend(POLL+'poll_projection.py')
    record = json.loads(backend(POLL+'poll_projection.json'))
    sys.path.insert(0,str(prior.ROOT/POLL))
    import poll_projection as proj
    need(proj.HERE==prior.ROOT/POLL and record['release']=='DISABLED'
         and record['externalActionAuthorized'] is False,'PROJECTION')
    pins = record['candidateSha256']
    renewal = json.loads(read('APP013_P08_SA1_IT1_R11_EXECUTION_PACKAGE_20261221.json'))['sourceFiles']
    deps = json.loads(get('build_package.json'))['dependencies']
    names = sorted([*old['renewalSources']['replacements'],proj.BUILD])
    need(renewal[proj.BUILD]==proj.BEFORE,'PREDECESSOR')
    packet = dict(old,backendReview=BACKEND,projectionSha256=record['projectionSha256'],
                  proposedSourceManifest=pins[proj.MANIFEST],
                  renewalSources=replacement(renewal,pins,names),
                  buildDependencies=replacement(deps,pins,sorted(deps),APP))
    return old,packet,proj


def single(old, packet, proj):
    with TemporaryDirectory(prefix='signmons-poll-proof-') as tmp:
        root = Path(tmp).resolve()
        prior.persist(root,packet)
        archive = prior.prepare_archive(root,old)
        record = proj.stage(root)
        need(record['projectionSha256']==packet['projectionSha256'],'DRIFT')
        worker = HERE/'poll_worker.py'
        need(not worker.is_symlink() and digest(worker.read_bytes())==WORKER,'WORKER')
        code = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import poll_worker
data=sys.stdin.buffer
print(json.dumps(poll_worker.run(Path.cwd(),json.loads(data.readline()),data.read())))"""
        proc = subprocess.run([sys.executable,'-IB','-c',code,str(HERE)],cwd=root,timeout=80,
            env=dict(PATH='/usr/bin:/bin',HOME=str(root),TMPDIR=str(root)),capture_output=True,
            input=json.dumps(packet).encode()+b'\n'+archive)
        need(proc.returncode==0 and not proc.stderr and len(proc.stdout)<8192,'WORKER_REFUSED')
        runs = json.loads(proc.stdout)
    need(not os.path.lexists(root),'RESIDUAL')
    return runs


def verify_cases(rows):
    expected = [('success',1,420),('lastPoll',164,1756.0),('permissionDenied',0,0),
                ('interrupted',0,420),('capsFirst',135,2670),('capsLast',135,2670)]
    for row,(name,polls,elapsed) in zip(rows,expected,strict=True):
        offset = 59 if name=='capsLast' else 0
        seconds = dict(throughSubmission=1000,finalPollOffset=1340,observation=1390,
                       normalCleanup=184,independentCleanup=96,workEndOffset=2390+offset,
                       extraWholeWorkSeconds=309-offset) if polls==135 else {}
        want = dict(case=name,entryOffset=offset,virtualSeconds=seconds,forwardPolls=polls,
                    simulatedSubmissions=int(polls>0),virtualElapsedSeconds=elapsed,
                    proofStatus='BUILT' if polls else 'BUILD_UNCONFIRMED',
                    residuals=0,proofRootsAbsent=True,lateAndReplayRejected=True)
        need(digest(row)==digest(want),'OUTCOME')


def report():
    old,packet,proj = inputs()
    runs = [single(old,packet,proj) for _ in range(3)]
    for rows in runs:
        verify_cases(rows)
    # A penultimate call begun before the final target can finish up to
    # ten seconds later. Add the final call and both verification calls.
    observed = runs[0][-1]['virtualSeconds']
    envelope = 1336+10+10+40
    model = timing.report(dict(timing.EXAMPLE,buildObservation=envelope,
                               buildCleanup=observed['normalCleanup'],
                               independentCleanup=observed['independentCleanup']))
    margin = model['offsetsSeconds']['buildExtraWholeSeconds']
    need(model['reason']=='MODEL_FIT_ONLY' and model['fullWindow'] is True
         and margin['workEnd']==244 and margin['cutoff']==140,'MODEL')
    return dict(scope=packet['scope'],mode='OFFLINE_ONLY',governanceBase=BASE,backend=BACKEND,
                workerSha256=WORKER,reviewerSha256=digest(Path(__file__).read_bytes()),
                previousWorkMarginSeconds=-40,projectionSha256=packet['projectionSha256'],
                proposedSourceManifest=packet['proposedSourceManifest'],archive=packet['archive'],
                renewalSources=packet['renewalSources'],buildDependencies=packet['buildDependencies'],
                repetitions=len(runs),cases=runs[0],outerRootsAbsent=True,
                mixedLatencyObservationSeconds=envelope,extraWholeSecondsAtLastEntry=margin,
                assumedDurationsOnly=True,model=model['reason'],status='HOLD',
                release='DISABLED',externalActionAuthorized=False,approvedSpendUsd=0,
                providerCalls=0,session=None,liveMeasurements=None,authentication='AUTH_OUTCOME_UNKNOWN')


def main(args):
    need(args in (['--check'],['--review']),'OFFLINE_ONLY')
    raw = prior.encoded(report())
    if args==['--check']:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'EVIDENCE')
        print('Three offline repetitions verified. HOLD. AUTH_OUTCOME_UNKNOWN.')
    else:
        sys.stdout.buffer.write(raw)


if __name__=='__main__':
    main(sys.argv[1:])
