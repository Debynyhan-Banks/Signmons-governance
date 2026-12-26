"""Static review and local timing only. No live command, credential, date or target inputs."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
from review_controls import _reader, digest, need

BASE = '22f3bf5de35324d73e66e15a91ea9940ebdd7f2e'
BACKEND = 'a7e49284f603c2feddf81751df8c18d01ec43735'
ROOT = HERE.parent.parent/'signmons-backend-r08-recovery'
WORKER = 'b3389f18c2fe2b0c4531125ea3dd2254339441d17d474fc061343c967914d0c4'
PACKET = HERE/'advance_review.json'
EVIDENCE = HERE/'handoff_samples.json'
STEPS = {
    'credential': ['attendedThroughCleanup','noOverlap','freshSourceReview','accountBinding'],
    'renewal': ['credentialResult','credentialPurge','predecessorMatch','policyDelta','expiry'],
    'qualification': ['renewalReadback','renewalPurge','credentialHorizon','inventory','buildTarget'],
    'policy': ['qualificationReceipt','qualificationPurge','principalAndPermission','readScope'],
    'build': ['visibility','cleanupRights','currentQualification','inputs','target','requestTemplate',
              'remainingTime','costDecision','retentionReview','noOverlap'],
}
TIMES = ['qualification','qualificationPurge','bindAndRender','reviewAndBoundaries',
         'proofAdmission','primaryWithCleanup','independentCloseout','buildPurge']


def encoded(data):
    return (json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def load_static():
    read = _reader(HERE.parent, BASE)
    def get(name):
        return read(HERE.name+'/'+name)
    for name in ('review_controls.py','operational_proposal.py','verify_diagnostic.py','decision_timing.py',
                 'diagnostic_timing.py','build_timing.py','assess_handoff.py','timing_margins.py'):
        get(name)
    backend = _reader(ROOT,BACKEND)
    backend('evidence/APP-013/p08-auth-diagnostic-20261226/mirror.py')
    read('APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt')
    import operational_proposal as op
    import diagnostic_timing as timing
    import timing_margins as margins
    proposed = op.proposal(ROOT)
    op.compare(proposed,get('operational_proposal.json'))
    need(encoded(margins.report())==get('timing_margins.json'),'HISTORY')
    saved = json.loads(get('auth_diagnostic_results.json'))
    need(saved['timing']==timing.report() and saved['backendDiagnostic']==BACKEND
         and saved['timing']['reason']=='MEASUREMENTS_MISSING','TIMING')
    spec,session = [json.loads(get(f+'.json')) for f in ('build_package','qualification_session')]
    controls = proposed['reviewedControls']
    need(digest(spec)==controls['priorBuildSha256'] and spec['approvedSpendUsd']==0
         and spec['proposedAllowanceUsd']==1 and not any(v is not None for v in controls['pending'].values())
         and len(controls['pending'])==11 and controls['requirements']['cleanupAuthorityReviewed'] is None
         and not proposed['externalActionAuthorized'] and proposed['release']=='DISABLED','AUTHORITY')
    cred,renew = session['credential'],session['renewal']
    forms = {}
    for stage,fields in STEPS.items():
        forms[stage] = dict(decision=None,externalActionAuthorized=False,
            required=dict.fromkeys(['session','operation','owner','reviewDigest','window','freshEvidence']+fields))
    return dict(scope=proposed['scope'],governanceBase=BASE,backendReview=BACKEND,
        candidateSource=proposed['candidateSource'],archive=proposed['sourceArchive'],
        proposedSourceManifest=proposed['proposedSourceManifest'],projectionSha256=proposed['projectionSha256'],
        renewalSources=proposed['renewalSources'],buildDependencies=proposed['buildDependencies'],
        installationReview=proposed['installation'],pending=controls['pending'],forms=forms,
        credential={k:cred[k] for k in ('attendanceFromRecording','lead','limits','offsets')},
        renewal={k:renew[k] for k in ('ownerCliCalls','directHttps','policyWrites','roleWrites',
            'permissions','settleSeconds','relativeSeconds','serviceAccountTokens','automaticRollback','retry')},
        deadlinesSeconds=saved['timing']['deadlinesSeconds'],stages=spec['stages'],request=spec['request'],
        requirements=controls['requirements'],cleanupReserve=controls['cleanupReserve'],
        roles=spec['proposedRoles'],ownerPermissions=spec['ownerPermissions'],timing=spec['timing'],
        externalActionAuthorized=False,release='DISABLED',approvedSpendUsd=0,proposedBuildAllowanceUsd=1,
        reusableApproval=False,automaticRetryAllowed=False,measurements=None,status='HOLD')


def prepare_archive(root, packet):
    import gzip
    import io
    import tarfile
    sys.path.insert(0,str(ROOT/'evidence/APP-013/p08-auth-diagnostic-20261226'))
    import mirror
    changes = mirror.populate(root)
    need(digest({name:digest(raw) for name,raw in changes.items()})==packet['projectionSha256'],'PROJECTION')
    inventory = json.loads(changes[mirror.verify.INPUTS])
    # Rebuild deterministic archive in memory from the independently Git-checked blobs.
    from review_lib import read
    body = io.BytesIO()
    with tarfile.open(fileobj=body,mode='w',format=tarfile.USTAR_FORMAT) as out:
        for name,pin in sorted(inventory['files'].items()):
            raw = read(name)
            need(digest(raw)==pin['sha256'] and len(raw)==pin['bytes'],'ARCHIVE_BLOB')
            entry = tarfile.TarInfo(name)
            entry.mode,entry.size = pin['mode'],len(raw)
            out.addfile(entry,io.BytesIO(raw))
    packed = io.BytesIO()
    with gzip.GzipFile(fileobj=packed,mode='wb',filename='',mtime=0) as stream:
        stream.write(body.getvalue())
    archive = packed.getvalue()
    need(digest(archive)==packet['archive']['archiveSha256'],'SOURCE')
    return archive


def persist(folder, packet):
    # Each blank form is reviewed independently. No usable approval or seal is written.
    times = {}
    need(packet['externalActionAuthorized'] is False and packet['approvedSpendUsd']==0 and
         packet['status']=='HOLD' and packet['release']=='DISABLED' and
         set(packet['forms'])==set(STEPS),'HOLD')
    for key in STEPS:
        then = monotonic_ns()
        form = packet['forms'][key]
        required = {'session','operation','owner','reviewDigest','window','freshEvidence',*STEPS[key]}
        need(set(form)=={'required','decision','externalActionAuthorized'}
             and set(form['required'])==required and form['decision'] is None and form['externalActionAuthorized'] is False
             and all(v is None for v in form['required'].values()),'BOUND')
        raw = encoded(dict(form=form,stage=key,staticSha256=digest(packet)))
        path = folder/(key+'.json')
        with path.open('xb') as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
        need(path.read_bytes()==raw,'READBACK')
        times[key] = monotonic_ns()-then
    return times


def single():
    begin = monotonic_ns()
    packet = load_static()
    need(not PACKET.is_symlink() and PACKET.read_bytes()==encoded(packet),'STATIC_DRIFT')
    checked = monotonic_ns()
    with TemporaryDirectory(prefix='signmons-static-') as tmp:
        root = Path(tmp).resolve()
        forms = persist(root,packet)
        start = monotonic_ns()
        archive = prepare_archive(root,packet)
        prepared = monotonic_ns()
        worker = HERE/'handoff_worker.py'
        need(not worker.is_symlink() and digest(worker.read_bytes())==WORKER,'WORKER')
        code = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import handoff_worker
data=sys.stdin.buffer
print(json.dumps(handoff_worker.run(Path.cwd(),json.loads(data.readline()),data.read())))"""
        proc = subprocess.run([sys.executable,'-IB','-c',code,str(HERE)],cwd=root,timeout=80,
            env=dict(PATH='/usr/bin:/bin',HOME=str(root),TMPDIR=str(root)),capture_output=True,
            input=json.dumps(packet).encode()+b'\n'+archive)
        need(proc.returncode==0 and not proc.stderr and len(proc.stdout)<8192,'WORKER_REFUSED')
        runs = json.loads(proc.stdout)
    need(not os.path.lexists(root),'RESIDUAL')
    return dict(staticChecksNs=checked-begin,formWriteReadbackNs=forms,mirrorAndArchiveNs=prepared-start,
                cases=runs,outerRootAbsent=True,totalNs=monotonic_ns()-begin)


def validate_run(row):
    need(set(row)=={'staticChecksNs','formWriteReadbackNs','mirrorAndArchiveNs','cases','outerRootAbsent','totalNs'}
         and row['outerRootAbsent'] is True and set(row['formWriteReadbackNs'])==set(STEPS),'CLEANUP')
    parts = [row['staticChecksNs'],row['mirrorAndArchiveNs'],*row['formWriteReadbackNs'].values()]
    expected = [
        ('success',1,1,420,True),('lastPoll',164,1,1756,True),
        ('permissionDenied',0,0,0,False),('interrupted',0,0,420,False),
        ('capsFirst',164,1,2960,True),('capsLast',164,1,2950,False)]
    for actual,(name,polls,count,elapsed,success) in zip(row['cases'],expected,strict=True):
        ns = actual['localNs']
        need(set(ns)==set(TIMES),'SEGMENTS')
        parts.extend(ns.values())
        caps = dict(throughSubmission=1000,observation=50 if polls==1 else 1680,
                    normalCleanup=184,independentCleanup=96) if success else {}
        want = dict(case=name,localNs=ns,forwardPolls=polls,simulatedSubmissions=count,
                    virtualElapsedSeconds=1756.0 if name=='lastPoll' else elapsed,
                    proofStatus='BUILT' if success else 'BUILD_UNCONFIRMED',
                    sourceBudgetSeconds=caps,residuals=0,proofRootsAbsent=True,lateAndReplayRejected=True)
        need(digest(want)==digest(actual),'UNEXPECTED_OUTCOME')
    need(all(type(x) is int and x>0 for x in parts+[row['totalNs']])
         and sum(parts)<row['totalNs'],'MEASUREMENT')


def summarize(rows):
    need(len(rows)==3 and len({digest(row) for row in rows})==3,'REPETITION')
    for row in rows:
        validate_run(row)
    import diagnostic_timing as timing
    budget = rows[0]['cases'][4]['sourceBudgetSeconds']
    model = timing.report(dict(timing.EXAMPLE,buildObservation=budget['observation'],
        buildCleanup=budget['normalCleanup'],independentCleanup=budget['independentCleanup']))
    need(model['reason']=='BUILD_DEADLINE_workEnd' and model['fullWindow'] is False,'STRESS')
    def span(values):
        return [min(values),max(values)]
    return dict(scope='APP-013 / 3A / P08 / SA1',mode='OFFLINE_ONLY',status='HOLD',
                governanceBase=BASE,backend=BACKEND,packetSha256=digest(PACKET.read_bytes()),
                workerSha256=WORKER,reviewerSha256=digest(Path(__file__).read_bytes()),
                release='DISABLED',externalActionAuthorized=False,approvedSpendUsd=0,
                providerCalls=0,session=None,liveMeasurements=None,authentication='AUTH_OUTCOME_UNKNOWN',
                stressStop=model['reason'],extraWholeSecondsAtLastEntry=model['offsetsSeconds']['buildExtraWholeSeconds'],
                rangeNs=dict(wholeIteration=span([r['totalNs'] for r in rows]),
                    fiveBlankForms=span([sum(r['formWriteReadbackNs'].values()) for r in rows]),
                    binding=span([case['localNs']['bindAndRender'] for r in rows for case in r['cases']])),
                iterations=rows)


def main(args):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode,'ISOLATION')
    need(args in (['--rehearse'],['--check'],['--packet']),'ARGUMENTS')
    if args==['--packet']:
        sys.stdout.buffer.write(encoded(load_static()))
        return
    if args==['--check']:
        need(not EVIDENCE.is_symlink() and EVIDENCE.is_file() and EVIDENCE.stat().st_size<65536,'RECORD')
        raw = EVIDENCE.read_bytes()
        previous = json.loads(raw)
        need(raw==encoded(summarize(previous['iterations'])),'RECORD_DRIFT')
        validate_run(single())
        print('Static packet and saved samples verified. Six offline cases repeated. HOLD.')
    else:
        sys.stdout.buffer.write(encoded(summarize([single() for _ in range(3)])))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Exception as error:
        detail = str(error) if type(error) is ValueError and str(error) in {
            'STATIC_DRIFT','HOLD','RECORD','RECORD_DRIFT','ARGUMENTS','MEASUREMENT',
            'ISOLATION','WORKER_REFUSED','PROJECTION','WORKER','CLEANUP','RESIDUAL'
        } else 'UNCONFIRMED'
        raise SystemExit('Offline handoff stopped. HOLD. '+detail) from None
