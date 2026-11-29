import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys

B=Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery')
G=Path('/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery')
OUT=Path('/private/tmp/sa1-r2-proposal-20261129')
APP=B/'evidence/APP-013'
prefix='evidence/APP-013/p08-sa1-release-local-20261129/'
def sha(b):return hashlib.sha256(b).hexdigest()
def guard(event,args):
    if event in ('socket.connect','socket.getaddrinfo'):raise AssertionError('NO_NETWORK')
    if event=='subprocess.Popen':
        assert args[0]=='/usr/bin/git' and args[1][1] in ('show','rev-parse','ls-files','status'), 'READ_ONLY_GIT_ONLY'
sys.addaudithook(guard)
def git(root,*args):
    return subprocess.run(['/usr/bin/git',*args],cwd=root,capture_output=True,check=True,timeout=10).stdout
head=git(B,'rev-parse','HEAD').decode().strip()
assert head=='8bdfd7a8f113472bedacea9134f127178f1e0e60'
functional=[prefix+n for n in ('contract.py','artifact.py','transport.py','build.py','deployment.py','test_release.py','test_integration.py')]
functional+=['evidence/APP-013/p08-connected-packet-20261110/test_vm2_metadata_read.py']
new=[prefix+n for n in ('qualification.py','lifecycle.py','launch.py','test_qualification.py','test_lifecycle.py')]
manifests=[prefix+'source-manifest.json']+['evidence/APP-013/'+n for n in (
 'p08-https-output-category-local-20261029/source/source-manifest.json',
 'p08-native-entry-local-20261101/source/source-manifest.json',
 'p08-native-entry-local-20261101/source/test-manifest.json',
 'p08-key-correction-20261110/source-manifest.json',
 'p08-connected-packet-20261110/iq1-source-manifest.json',
 'p08-connected-packet-20261110/sq1-source-manifest.json',
 'p08-connected-packet-20261110/account-containment-source-manifest.json',
 'p08-connected-packet-20261110/account-containment-read-source-manifest.json',
 'p08-connected-packet-20261110/vm2-source-manifest.json')]
scope=[]
for n in functional+manifests:
    raw=(B/n).read_bytes();assert raw==git(B,'show',head+':'+n)
    scope.append({'path':n,'kind':'source-or-test' if n in functional else 'current-manifest','preimageSha256':sha(raw)})
for n in new:
    assert not (B/n).exists();scope.append({'path':n,'kind':'new','preimageSha256':None})
assert len(scope)==23 and len({v['path'] for v in scope})==23
reuse=[
 'p08-key-correction-20261110/correction.py','p08-restoration-local-20261028/source/legacy/controller.py',
 'p08-restoration-local-20261028/source/restore.py','p08-native-entry-local-20261101/source/entry.py',
 'p08-native-entry-local-20261101/source/native_io.py','p08-native-entry-local-20261101/source/authority.py',
 'p08-native-entry-local-20261101/source/private_inventory.py','p08-native-entry-local-20261101/source/handoff.py',
 'p08-narrow-access-check-local-20261101/source/access_check.py','p08-key-correction-20261110/binding.py']
reuse_pins={}
for name in reuse:
    raw=(APP/name).read_bytes();assert raw==git(B,'show',head+':evidence/APP-013/'+name)
    reuse_pins[name]=sha(raw)
prior=json.loads((G/'APP013_P08_SA1_R1_LOCAL_COMPLETION_20261129.json').read_bytes())
for n,h in prior['files'].items():assert sha((B/n).read_bytes())==h
for n,h in prior['historicalReceipts'].items():assert sha((G/n).read_bytes())==h
for n,h in prior['historicalAudits'].items():assert sha((B/n).read_bytes())==h
for n,pin in json.loads((B/(prefix+'build-inputs.json')).read_bytes())['files'].items():assert sha((B/n).read_bytes())==pin['sha256']
assert json.loads((B/(prefix+'release-binding.json')).read_bytes())=={'version':1,'status':'DISABLED'}
sys.path[:0]=[str(APP/'p08-connected-packet-20261110'),str(APP/'p08-sa1-release-local-20261129')]
import contract
contract.verify_local()
import iq1_identity_boundary as iq
import sq1_signing_boundary as sq
import vm2_metadata_read as vm
import account_containment_read as ct
results={}
for name,fn,m in [('IQ1',iq.source_guard,iq.MANIFEST),('SQ1',sq.source_guard,sq.MANIFEST),('CT2',ct.guard,ct.MANIFEST),('VM2',vm.source_guard,vm.MANIFEST)]:
    s={'sourceCommit':head,'manifestSha256':sha(m.read_bytes()),'iq1ManifestSha256':sha(iq.MANIFEST.read_bytes())}
    try:fn(s);results[name]='PASS'
    except Exception as e:results[name]=str(e)
assert results=={'IQ1':'PASS','SQ1':'PASS','CT2':'PASS','VM2':'VM2_SOURCE'},results
vmdata=json.loads(vm.MANIFEST.read_bytes())
removed={k:v for k,v in vmdata['files'].items() if k.startswith(prefix)}
assert len(removed)==10 and len(vmdata['files'])==12
vmkept=sorted(set(vmdata['files'])-set(removed))
assert vmkept==sorted(['evidence/APP-013/p08-connected-packet-20261110/'+n for n in ['vm2_metadata_read.py','test_vm2_metadata_read.py']])
edges=[]
for n in functional+manifests:
    h=sha((B/n).read_bytes())
    for target in manifests:
        if n!=target and h in (B/target).read_text():edges.append({'dependency':n,'manifest':target})
timing={
 'buildQualification':{'terms':[20*8,40*10,8,60],'available':900},
 'deployQualification':{'terms':[30*8,20*10,4*8,8,60],'available':900},
 'buildBeforeSubmit':{'terms':[8*8,6*30,420,30,30,60,60],'available':1200},
 'buildKnownLatestTerminalAndProvenance':{'terms':[1200,30,120,1200,30,60,8,30],'available':2700},
 'buildNormalCleanup':{'terms':[3*(8+30+8),30,30,6*10,5*2,30],'available':360},
 'buildIndependentCleanup':{'terms':[3*(8+30+8),2*30,30,6*10,5*2,30],'available':360},
 'deployForward':{'terms':[300,30,7*8,7*30,2*8,15*8,420,300,2*8,2*20,60],'available':1800},
 'deployRetirement':{'terms':[30,7*8,7*30,2*8,15*8,30,8,60],'available':600},
 'deployIndependentWorstFirstRetirement':{'terms':[30,7*8,7*30,2*8,15*8,30,8,60],'available':600}}
for row in timing.values():
    row['bound']=sum(row['terms']);row['margin']=row['available']-row['bound'];assert row['margin']>0
result={
 'changeId':'SA1-R2','status':'LOCAL_IMPLEMENTATION_PROPOSED_OWNER_DECISION_PENDING','preparedAtUtc':dt.datetime.now(dt.timezone.utc).isoformat(),
 'backendBase':head,'governanceBase':git(G,'rev-parse','HEAD').decode().strip(),
 'owner':'Debynyhan Banks','localImplementationAuthorized':False,'externalActionAuthorized':False,'attendanceScheduled':False,
 'scope':scope,'scopeCount':23,'existingPaths':18,'newPaths':5,'reuseSourcePins':reuse_pins,'currentHashEdges':edges,
 'actualCurrentGuardResults':results,'vm2Correction':{'currentFileCount':12,'requiredFileCount':2,'removeExactRedundantEntries':removed,'retainExactOwningPaths':vmkept,'validatorUnchanged':True},
 'preservation':{'approvedR1Paths':24,'imageInputFiles':416,'releaseBinding':'DISABLED','candidateSha256':sha((APP/'p08-key-correction-20261110/candidate.json').read_bytes()),'historicalReceipts':prior['historicalReceipts'],'historicalAudits':prior['historicalAudits'],'agentsEditSha256':sha((B/'AGENTS.md').read_bytes())},
 'proposedCeilings':{'BUILD_QUALIFY':{'cli':20,'https':40,'sql':0,'cache':1},'BUILD':{'cli':40,'https':220,'sql':0,'cache':0},'DEPLOY_QUALIFY':{'cli':30,'https':20,'sql':4,'cache':1},'DEPLOY':{'cli':140,'https':12,'sql':16,'cache':0}},
 'proposedRelativeSeconds':{'qualification':{'reads':900,'closeout':1020,'purge':1080},'build':{'submitCutoff':1200,'forward':2700,'normal':3060,'independent':3420,'purge':3480},'deployment':{'firstActivationCutoff':300,'forward':1800,'normal':2400,'independent':3000,'purge':3060},'diagnosticNotBeforeMinimumAfterDeployPurge':900,'diagnosticIntervalMaximum':4500},
 'timingArithmetic':timing,'timingEvidenceLimit':'Conservative design arithmetic; implementation must assert actual rendered vectors and all branches. Provider guarantees and actual latencies remain unknown.',
 'materialNewDependency':'Existing owner getAccessToken permission on the build identity and IAM Credentials API; absent authority stops, no new grant or API enablement permitted.',
 'proposalMdSha256':sha((OUT/'card.md').read_bytes()),'currentCloudFacts':'UNKNOWN','authentication':'AUTH_OUTCOME_UNKNOWN','acceptance':'4/8; 3A OPEN; R1 newly closed 0/27',
 'proposedImplementationTestsRun':False,'sourceMutated':False,'providerCalls':0}
(OUT/'readiness.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({'scopeCount':23,'existingPaths':18,'newPaths':5,'currentGuards':results,'timingAllPositiveMargin':True,'sourceMutated':False,'providerCalls':0},sort_keys=True))
