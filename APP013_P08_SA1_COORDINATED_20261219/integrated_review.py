"""Compose and verify detached operational inputs. No operator or scheduling mode."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import auth_diagnostic as auth
import poll_rehearsal as poll
import integrated_timing as timing
from review_controls import APP, SA1, R11, _reader, digest, need

BASE = '251ea5acd8f67d9294ca6c09a08b60877cee3a76'
OUT = HERE/'integrated_review.json'
ROOT = poll.prior.ROOT
encoded = poll.prior.encoded


def apply_map(source, delta, pins, prefix=''):
    need(len(source)==delta['count'] and digest(source)==delta['originalSha256'],'MAP_BASE')
    updated = {k:pins.get(prefix+k,v) for k,v in source.items()}
    edits = {k:dict(before=v,proposed=updated[k]) for k,v in source.items() if updated[k]!=v}
    need(edits==delta['replacements'] and digest(updated)==delta['proposedSha256'],'MAP_DELTA')
    return updated


def assemble():
    read = _reader(HERE.parent,BASE)
    def get(name):
        return read(HERE.name+'/'+name)
    for name in ('poll_rehearsal.py','poll_worker.py','auth_diagnostic.py','diagnostic_timing.py',
                 'build_package.py','test_build_package.py','build_timing.py','review_controls.py'):
        get(name)
    auth.sources()
    old,packet,proj = poll.inputs()
    saved = json.loads(get('polling_results.json'))
    backend = _reader(ROOT,poll.BACKEND)
    pins = json.loads(backend(poll.POLL+'poll_projection.json'))['candidateSha256']
    need(digest(pins)==packet['projectionSha256']==saved['projectionSha256']
         and saved['backend']==poll.BACKEND and saved['archive']==packet['archive']
         and saved['workerSha256']==poll.WORKER and saved['release']=='DISABLED','POLLING')
    for key in ('renewalSources','buildDependencies','proposedSourceManifest'):
        need(saved[key]==packet[key],'POLL_LINK')
    raw = json.loads(get('build_package.json'))
    terms = json.loads(get('qualification_terms.json'))
    session = json.loads(get('qualification_session.json'))
    renewal = json.loads(read(R11+'EXECUTION_PACKAGE_20261221.json'))
    original = json.loads(get('auth_diagnostic_results.json'))
    links = json.loads(get('TR78_REVIEW.json'))
    need(digest(raw)==terms['buildPackageSha256']==session['buildPackageSha256']
         and digest(terms)==session['qualificationTermsSha256']
         and digest(renewal)==links['renewalPackageSha256'],'OLD_CHAIN')
    sources = apply_map(renewal['sourceFiles'],saved['renewalSources'],pins)
    deps = apply_map(raw['dependencies'],saved['buildDependencies'],pins,APP)
    need(len(sources)==31 and len(deps)==2 and pins[proj.MANIFEST]==sources[proj.MANIFEST]
         and pins[proj.native.RUNTIME]
         !=original['syntheticNative']['manifestSha256'],'STALE')
    # Bind prior source locks as history only. The new map covers the review descriptors.
    need(len(session['sources'])==11 and all(digest(get(n))==pin for n,pin in session['sources'].items()),
         'SESSION_HISTORY')
    # The review commit contains a projection. No executable commit exists for it.
    build = {k:v for k,v in raw.items() if k not in (
        'previous','plannerSha256','governanceBase','backend','status')}
    build.update(application=packet['candidateSource'],archiveSha256=packet['archive']['archiveSha256'],
                 dependencies=deps,sourceManifest=pins[proj.MANIFEST],toolCommit=None)
    q = {k:v for k,v in terms.items() if k not in (
        'backend','governanceBase','plannerSha256','predecessorEnd','previousGrantExpiry','status')}
    q.update(buildPackageSha256=digest(build),sourceManifest=build['sourceManifest'],toolCommit=None,
             retiredIds=sorted(set(q['retiredIds'])|set(session['operations'].values())|{session['sessionId']}))
    # Carry the prior condition only as a comparison for a future fresh readback.
    iam = dict(session['renewal'],operationId=None,newTitle=None,sourceCommit=None,
               sourceFiles=sources,operatorSha256=None,closeoutSha256=None,
               priorPackageSha256=digest(renewal),qualificationTermsSha256=digest(q))
    iam['expectedPredecessor'] = iam.pop('replaceOnly')
    credential = dict(packet['credential'],scopeSha256=links['credentialScopeSha256'],
                      renewalReviewSha256=digest(iam),decision=None)
    policy = dict(requirements=packet['requirements'],qualificationTermsSha256=digest(q),
                  buildPackageSha256=digest(build),decision=None,verified=None)
    native = dict(runtimeSha256=pins[proj.native.RUNTIME],sourceManifest=build['sourceManifest'],
                  buildPackageSha256=digest(build),connectedReadObserved=False,decision=None)
    bundle = dict(build=build,qualification=q,renewal=iam,credential=credential,policy=policy,
                  authentication=native)
    durations = timing.report(json.loads(get('timing_margins.json')),saved,session,q,build)
    review = dict(scope=packet['scope'],governanceBase=BASE,backendReview=poll.BACKEND,
                  projectionSha256=digest(pins),sourceArchive=packet['archive'],descriptors=bundle,
                  fixedEntrySeconds=build['timing']['entrySeconds'],
                  credentialScopeSha256=links['credentialScopeSha256'],sdkFileCount=session['sdkFiles'],
                  descriptorSha256={k:digest(v) for k,v in bundle.items()},forms=packet['forms'],
                  operationalSourceCommit=None,operations=dict.fromkeys(session['operations']),
                  status='HOLD',session=None,start=None,reservation=None,decision=None,
                  automaticRetryAllowed=False,release='DISABLED',approvedSpendUsd=0,
                  externalActionAuthorized=False,historicalApprovalReusable=False,
                  authentication='AUTH_OUTCOME_UNKNOWN',timingEvidence=durations,
                  historicalSessionSha256=digest(session),historicalSourceLocks=session['sources'],
                  reviewerSources={p.name:digest(p.read_bytes()) for p in (Path(__file__),Path(timing.__file__))})
    verify_review(review,packet,pins,proj)
    return review,old,packet,proj,pins,original,saved


def verify_review(review,packet,pins,proj):
    b = review['descriptors']
    build,q,iam = b['build'],b['qualification'],b['renewal']
    need(all(v.get('decision') is None for v in b.values()) and
         q['start'] is q['session'] is q['target'] is b['policy']['verified'] is None
         and b['authentication']['connectedReadObserved'] is False,'BOUND')
    need(review['release']=='DISABLED' and review['status']=='HOLD'
         and review['approvedSpendUsd']==build['approvedSpendUsd']==q['approvedSpendUsd']==0
         and all(review[k] is False for k in ('externalActionAuthorized','historicalApprovalReusable',
                                              'automaticRetryAllowed'))
         and all(r['externalActionAuthorized'] is False for r in (build,iam,q))
         and all(review[k] is None for k in ('start','decision','reservation','session','operationalSourceCommit'))
         and all(x is None for x in review['operations'].values())
         and iam['operationId'] is iam['newTitle'] is iam['operatorSha256'] is iam['closeoutSha256']
         is iam['sourceCommit'] is build['toolCommit'] is q['toolCommit'] is None,'BOUND')
    need(review['forms']==packet['forms'] and set(review['forms'])==set(poll.prior.STEPS)
         and all(f['decision'] is None and f['externalActionAuthorized'] is False
                 and all(v is None for v in f['required'].values()) for f in review['forms'].values())
         and build['pending']==packet['pending'] and len(build['pending'])==11
         and all(v is None for v in build['pending'].values()),'DECISION')
    need(digest(build)==q['buildPackageSha256']==b['policy']['buildPackageSha256']
         ==b['authentication']['buildPackageSha256']
         and digest(q)==iam['qualificationTermsSha256']==b['policy']['qualificationTermsSha256']
         and digest(iam)==b['credential']['renewalReviewSha256']
         and digest(iam['sourceFiles'])==packet['renewalSources']['proposedSha256']
         and digest(build['dependencies'])==packet['buildDependencies']['proposedSha256'],'CHAIN')
    need(pins[proj.MANIFEST]==build['sourceManifest']==q['sourceManifest']
         ==b['authentication']['sourceManifest']==packet['proposedSourceManifest']
         and pins[proj.native.RUNTIME]==b['authentication']['runtimeSha256']
         and build['application']==packet['candidateSource']
         and build['archiveSha256']==packet['archive']['archiveSha256']
         and all(build[k]==packet[k] for k in ('stages','request','timing','ownerPermissions','cleanupReserve'))
         and review['descriptorSha256']=={k:digest(v) for k,v in b.items()},'BINDING')
    evidence = review['timingEvidence']
    need(evidence['measuredResult']['reason']=='MEASUREMENTS_MISSING'
         and all(row['measuredSeconds'] is None for row in evidence['observations'].values()),'TIMING')


def verify_tree(root, review, pins):
    bundle = review['descriptors']
    need(digest(pins)==review['projectionSha256'] and
         {k:digest(v) for k,v in bundle.items()}==review['descriptorSha256'],'TREE')
    for mapping,prefix in [(pins,''),(bundle['renewal']['sourceFiles'],''),
                           (bundle['build']['dependencies'],APP)]:
        for name,pin in mapping.items():
            path = root/(prefix+name)
            need(path.resolve()==path and root in path.parents and path.is_file()
                 and digest(path.read_bytes())==pin,'SOURCE')
    need(json.loads((root/SA1/'release-binding.json').read_bytes())==
         dict(status='DISABLED',version=1),'RELEASE')


def child(cmd, root, data=b''):
    proc = subprocess.run(cmd,cwd=root,env=dict(PATH='/usr/bin:/bin',HOME=str(root),TMPDIR=str(root)),
                          input=data,timeout=110,capture_output=True)
    need(proc.returncode==0 and not proc.stderr and len(proc.stdout)<=8192,'OFFLINE_WORKER')
    return json.loads(proc.stdout)


def rehearse():
    review,old,packet,proj,pins,original,saved = assemble()
    bundle = review['descriptors']
    with TemporaryDirectory(prefix='signmons-integrated-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-poll-proof-integrated'
        root.mkdir(mode=0o700)
        archive = poll.prior.prepare_archive(root,old)
        need(proj.stage(root)['candidateSha256']==pins,'STAGE')
        # Renewal also uses files outside the native fixture's smaller inventory.
        for name in bundle['renewal']['sourceFiles']:
            path = root/name
            if not path.exists():
                need(name not in pins and path.resolve()==path and root in path.parents,'SOURCE_PATH')
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as stream:
                    stream.write(proj.read(name))
        verify_tree(root,review,pins)
        poll.prior.persist(root,packet)
        code = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import poll_worker
data=sys.stdin.buffer
print(json.dumps(poll_worker.run(Path.cwd(),json.loads(data.readline()),data.read())))"""
        cases = child([sys.executable,'-IB','-c',code,str(HERE)],root,
                      json.dumps(packet).encode()+b'\n'+archive)
        poll.verify_cases(cases)
        need(cases==saved['cases'],'BUILD')
        # The two proof harnesses require different private root prefixes.
        renamed = parent/'signmons-auth-review-integrated'
        root.rename(renamed)
        verify_tree(renamed,review,pins)
        native = child([sys.executable,'-IB',str(ROOT/auth.PREFIX/'admission.py')],renamed)
        verify_tree(renamed,review,pins)
        guardRoot = parent/'guard'
        guardRoot.mkdir(mode=0o700)
        guard = auth.isolated([auth.NODE,auth.PREFIX+'diagnostic.mjs','--rehearse'],str(guardRoot))
        need(not any(guardRoot.iterdir()),'GUARD_RESIDUAL')
        auth.validate(original['syntheticNative'],guard)
        expected = dict(original['syntheticNative'],manifestSha256=bundle['authentication']['runtimeSha256'])
        need(expected.pop('disposableMirrorPurged') is True and digest(native)==digest(expected),'NATIVE')
    need(not os.path.lexists(parent),'RESIDUAL')
    auth.sources()
    return dict(review=review,reviewSha256=digest(review),proof=dict(
        sameProjection=True,renewalSourcesVerified=31,buildDependenciesVerified=2,
        syntheticBuild=cases,syntheticNative=native,syntheticGuard=guard,
        privateRootPurged=True,providerCalls=0,providerCleanupVerified=False))


def main(args):
    need(args in (['--check'],['--review']),'OFFLINE_ONLY')
    result = encoded(rehearse())
    if args==['--review']:
        sys.stdout.buffer.write(result)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==result,'REVIEW_DRIFT')
        print('Integrated offline review verified. HOLD. MEASUREMENTS_MISSING. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
