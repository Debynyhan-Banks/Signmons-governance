"""Local planning entry. Bind all four routes before returning any unbound inputs."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))

from review_controls import _reader, digest, need
import stage_native as native
import stage_review
import planner_access
import planner_build

GOV = '8f53ae2dd999a1a8e3909677174b11a35e5b2751'
RECEIPT = '4fa25245f501095e49cc977145c7751a2362c45a567cf8fc738cbe7105619d00'
OUTPUT = HERE/'planner_results.json'
ROUTES = {'credential':planner_access,'renewal':planner_access,
          'BUILD_QUALIFY':planner_build,'BUILD':planner_build}
MODES = ('forward','cleanup')


def credential_sources():
    """Use the staged qualifier and access module directly, never packet.B."""
    need(sys.flags.isolated and sys.dont_write_bytecode and Path.cwd()==native.ROOT,'ROOT')
    sys.addaudithook(native._offline)
    app = native.ROOT/native.APP
    sys.path.insert(0,str(app/native.QUAL))
    import qualification_launch as q
    authority = q.current_module('authority')
    acl = q.current_module('acl')
    need(q.model.ROOT==app/native.QUAL and acl.APP==app and authority.BACKEND==native.ROOT,'CHECKOUT')
    manifest = q.model.verify_local_manifest()
    q.model.verify_locked_sources()
    current = authority.verify_sources()
    need(q.model.SOURCE_HASHES==manifest['lockedSources'],'QUALIFIER_LOCKS')
    files = {path:manifest['lockedSources'][key] for key,path in q.model.SOURCE_PATHS.items()}
    old = acl.HERE/native.MANIFEST
    tests = acl.HERE/'test-manifest.json'
    locked = json.loads(old.read_bytes())
    need(json.loads(tests.read_bytes())['runtimeManifestSha256']==digest(old.read_bytes()),'ACCESS_LOCK')
    files.update({acl.HERE/k:v for k,v in locked['files'].items()})
    for name,pin in locked['lockedSources'].items():
        # Preserve the reviewed authority mapping in packet.renewal_preflight.
        if name==native.NATIVE+'authority.py':
            pin = current['files']['authority.py']
        need(files.setdefault(app/name,pin)==pin,'ACCESS_CONFLICT')
    for path in (old,tests,authority.HERE/native.MANIFEST):
        files[path] = digest(path.read_bytes())
    return {str(p.relative_to(native.ROOT)):v for p,v in files.items()}


def credential_tree():
    # Same evidence boundary as renewal_tree_check, with an explicit repository.
    native._git('diff','--quiet',native.COMMIT,'--','evidence/APP-013')
    run = subprocess.run([sys.executable,'-IBS',str(HERE/'execution_planner.py'),'--source-child'],
                         cwd=native.ROOT,env=dict(native.ENV,HOME=str(native.ROOT)),
                         stdin=subprocess.DEVNULL,capture_output=True,timeout=20,check=True)
    need(not run.stderr and len(run.stdout)<8192,'QUALIFIER')
    pins = json.loads(run.stdout)
    read = _reader(native.ROOT,native.COMMIT)
    # Two shared dependencies occur in both source inventories.
    need(digest(pins)=='47e5219ea7041372529d350b751f4f16a5eed09771e791d78d879c8575442c4c'
         and all(k.startswith(native.APP) and '..' not in Path(k).parts
                             and digest(read(k))==v for k,v in pins.items()),'ACCESS_SOURCES')
    return dict(checkout=native.ROOT.name,toolCommit=native.COMMIT,qualifiedFiles=len(pins),
                dependenciesSha256=digest(pins),sdkFilesRead=False)


def inputs():
    read = _reader(HERE.parent,GOV)
    def get(name):
        return read(HERE.name+'/'+name)
    for name in ('stage_review.py','stage_native.py','stage_inputs.py','review_controls.py'):
        get(name)
    raw = get('stage_results.json')
    need(digest(raw)==RECEIPT,'STAGE_RECEIPT')
    stage = json.loads(raw)
    need(digest(stage_review.report())==digest(stage),'STAGE_DRIFT')
    review = json.loads(get('integrated_review.json'))['review']
    d = review['descriptors']
    forms = review['forms']
    need(set(forms)=={'credential','renewal','qualification','policy','build'}
         and all(row['decision'] is None and row['externalActionAuthorized'] is False
                 and all(v is None for v in row['required'].values()) for row in forms.values()),'DECISIONS')
    need(digest(d['build'])==d['qualification']['buildPackageSha256']==d['policy']['buildPackageSha256']
         and digest(d['qualification'])==d['renewal']['qualificationTermsSha256']==d['policy']['qualificationTermsSha256']
         and digest(d['renewal'])==d['credential']['renewalReviewSha256']
         and d['policy']['requirements']==d['build']['reviewRequirements']
         and d['policy']['verified'] is d['policy']['decision'] is None,'CHAIN')
    return stage,d,forms


def validate(routes, stage, d):
    need(routes.keys()==ROUTES.keys() and stage['revision']['commit']==native.COMMIT,'ROUTES')
    q,b = d['qualification'],d['build']
    app = stage['sourceInputs']['BUILD']['sourceCommit']
    horizon = b['stages']['BUILD']['secondsFromStart']
    need(d['credential']['offsets']['validThrough']==q['coverageThrough']
         and q['latestStart']+q['stageOffsets']['purgeEnd']==q['coverageThrough']
         and q['coverageThrough']+q['minimumGap']==horizon['start']
         and horizon['purgeEnd']==q['targetHorizon']<q['grantExpiry']==d['renewal']['relativeSeconds']['expiry']
         and q['grantExpiry']<q['attendanceEnd']==b['timing']['attendanceEnd'],'HORIZON')
    need(routes['renewal']['forward']['credentialPlanSha256']==digest(routes['credential'])
         and routes['BUILD_QUALIFY']['forward']['renewalReviewSha256']==digest(d['renewal'])
         and routes['BUILD']['forward']['qualificationPlanSha256']==digest(routes['BUILD_QUALIFY'])
         and routes['BUILD']['forward']['policy']==d['policy'],'PAIR_LINK')
    for name,pair in routes.items():
        need(set(pair)==set(MODES) and pair['cleanup']['forwardSha256']==digest(pair['forward']),'CLEANUP_LINK')
        for mode,item in pair.items():
            need(item['mode']==mode and item.get('name',item.get('stage'))==name,'ROUTE_ID')
            need(item['decision'] is item['operationId'] is None and item['externalActionAuthorized'] is False
                 and type(item['approvedSpendUsd']) is int and item['approvedSpendUsd']==0
                 and item['release']=='DISABLED','AUTHORITY')
            need(item['toolCommit']==native.COMMIT and item['sourceManifestSha256']==b['sourceManifest']
                 and (item['sourceCommit']==app if ROUTES[name] is planner_build else
                      item['sourceCommit']==native.COMMIT and item['applicationSource']==app),'ROUTE_SOURCE')


def assemble():
    stage,d,forms = inputs()
    access = credential_tree()
    plans = planner_access.plan(stage,d) | planner_build.plan(stage,d)
    validate(plans,stage,d)
    # Link newly resolved requests, never historical decision or result receipts.
    chain = {}
    for name in ('credential','renewal','BUILD_QUALIFY','policy','BUILD'):
        key = {'BUILD_QUALIFY':'qualification','BUILD':'build'}.get(name,name)
        item = d['policy'] if name=='policy' else plans[name]
        link = dict(name=name,requestSha256=digest(item),requiredEvidence=sorted(forms[key]['required']),
                    previousReviewSha256=digest(chain) if chain else None,decision=None)
        if name=='credential':
            link['sources'] = access
        chain[name] = link
    native._checkout(native.ROOT,native.COMMIT)
    return stage,d,plans,chain


def checked_plan(name,mode):
    need(name in ROUTES and mode in MODES,'ROUTE')
    stage,d,plans,chain = assemble()
    request = plans[name][mode]
    need(OUTPUT.read_bytes()==encode(summary(stage,d,plans,chain)),'RESULT_DRIFT')
    refuse(stage,d,name,mode,request)
    return dict(plan=request,reviews=chain,reviewSha256=digest(chain))


def modules():
    return {m.name:digest(m.read_bytes()) for m in (HERE/'execution_planner.py',
            HERE/'planner_build.py',HERE/'planner_access.py')}


def refuse(stage,d,name,mode,request):
    try:
        ROUTES[name].admit(stage,d,name,mode,request)
    except ValueError as exc:
        need(str(exc)=='MISSING_AUTHORITY','UNEXPECTED_REFUSAL')
        return
    raise ValueError('UNAUTHORIZED')


def encode(record):
    return (json.dumps(record,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def summary(stage,d,plans,chain):
    routes = {}
    for name in ROUTES:
        routes[name] = {}
        for mode in MODES:
            request = plans[name][mode]
            routes[name][mode] = dict(planSha256=digest(request),refusal='MISSING_AUTHORITY')
    validate(plans,stage,d)
    native._checkout(native.ROOT,native.COMMIT)
    return dict(governanceInput=GOV,stageSha256=RECEIPT,toolCommit=native.COMMIT,checkout=native.ROOT.name,
                applicationSource=d['build']['application'],archive=stage['archive'],
                modules=modules(),
                decisionOrder=list(chain),reviews=chain,reviewSha256=digest(chain),routes=routes,
                status='HOLD',release='DISABLED',approvedSpendUsd=0,externalActionAuthorized=False,
                session=None,providerCalls=0,authentication='AUTH_OUTCOME_UNKNOWN',liveOperatorInstalled=False)


def review():
    stage,d,plans,chain = assemble()
    for name,pair in plans.items():
        for mode,request in pair.items():
            refuse(stage,d,name,mode,request)
    return summary(stage,d,plans,chain)


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    if args==['--source-child']:
        native._checkout(native.ROOT,native.COMMIT)
        print(json.dumps(credential_sources(),sort_keys=True))
        return
    if len(args)==3 and args[0]=='--plan':
        name,mode = args[1:]
        print(json.dumps(checked_plan(name,mode),
                         sort_keys=True,indent=2,allow_nan=False))
        return
    need(args in (['--check'],['--review']),'LOCAL_ONLY')
    raw = encode(review())
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(raw==OUTPUT.read_bytes(),'RESULT_DRIFT')
        print('Four local planners and four cleanup routes verified. Missing authority. HOLD.')


if __name__=='__main__':
    main(sys.argv[1:])
