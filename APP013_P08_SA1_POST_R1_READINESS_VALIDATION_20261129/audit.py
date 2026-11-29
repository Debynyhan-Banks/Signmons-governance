import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

B = Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery')
G = Path('/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery')
OUT = Path('/private/tmp/sa1-release-readiness-20261129')
SDK = Path('/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib')
R = B / 'evidence/APP-013/p08-sa1-release-local-20261129'

def guard(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        raise AssertionError('NETWORK_FORBIDDEN')
    if event == 'subprocess.Popen':
        assert args[0] == '/usr/bin/git', 'NATIVE_PROVIDER_FORBIDDEN'
        assert args[1][1] in ('show', 'ls-tree', 'cat-file', 'rev-parse', 'status'), 'GIT_MUTATION_FORBIDDEN'

sys.addaudithook(guard)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def git(root, *args):
    return subprocess.run(['/usr/bin/git', *args], cwd=root, check=True, capture_output=True, timeout=10).stdout

sys.path[:0] = [str(R), str(SDK), str(SDK/'third_party')]
import contract, artifact, transport
contract.verify_local()
prior = json.loads((G/'APP013_P08_SA1_R1_LOCAL_COMPLETION_20261129.json').read_text())
assert git(B, 'rev-parse', 'HEAD').decode().strip() == prior['backendCommit']
for name, value in prior['files'].items():
    assert sha((B/name).read_bytes()) == value
    assert sha(git(B, 'show', prior['backendCommit']+':'+name)) == value
for name, value in prior['historicalReceipts'].items(): assert sha((G/name).read_bytes()) == value
for name, value in prior['historicalAudits'].items(): assert sha((B/name).read_bytes()) == value
assert sha((B/'AGENTS.md').read_bytes()) == '26d9e44fa5af183f80f35b2110424448a0e0326d7ae107af68d3388089797ddc'
assert json.loads((R/'release-binding.json').read_bytes()) == {'version':1,'status':'DISABLED'}
inputs = json.loads((R/'build-inputs.json').read_bytes())
for name, pin in inputs['files'].items(): assert sha((B/name).read_bytes()) == pin['sha256']
archive = artifact.reconstruct()
assert sha(archive) == artifact.SHA256 and len(archive) == 610516

# Call installed SDK methods only with injected synthetic messages/clients.
# No CLI, SDK client initialization, credential access or network request.
from googlecloudsdk.generated_clients.apis.iam.v1 import iam_v1_messages as iam
from googlecloudsdk.core.resource import resource_printer
shapes = {}
for label, fields in [('omitted', {}), ('false', {'disabled':False}), ('true', {'disabled':True})]:
    out = io.StringIO()
    resource_printer.Print(iam.ServiceAccount(email=transport.IDENTITY, **fields),
                           'json(email,disabled)', out=out, single=True)
    shapes[label] = json.loads(out.getvalue())
assert shapes['omitted'] == {'email':transport.IDENTITY}
assert shapes['false'] == {'email':transport.IDENTITY,'disabled':False}

from googlecloudsdk.api_lib.storage import storage_api
from googlecloudsdk.generated_clients.apis.storage.v1 import storage_v1_messages as storage
from apitools.base.py import exceptions
calls = []
class Buckets:
    def Get(self, request):
        calls.append('GET')
        raise exceptions.HttpNotFoundError({'status':'404'}, b'{}', 'https://synthetic.invalid')
    def Insert(self, request):
        assert request.project == 'signmons' and request.bucket.name == 'signmons_cloudbuild'
        calls.append('INSERT')
fake = SimpleNamespace(client=SimpleNamespace(buckets=Buckets()), messages=storage)
storage_api.StorageClient.CreateBucketIfNotExists(fake, 'signmons_cloudbuild', project='signmons', check_ownership=False)
assert calls == ['GET','INSERT']

source_pins = {str(p.relative_to(B)):sha(p.read_bytes()) for p in R.iterdir() if p.is_file()}
for name in ['cloudbuild.deploy.yaml','Dockerfile','evidence/APP-013/p08-key-correction-20261110/ports.py','evidence/APP-013/p08-key-correction-20261110/candidate.json']:
    source_pins[name] = sha((B/name).read_bytes())
sdk_paths = ['googlecloudsdk/command_lib/builds/submit_util.py','googlecloudsdk/api_lib/storage/storage_api.py',
 'surface/storage/buckets/describe.py','googlecloudsdk/core/resource/resource_printer.py',
 'googlecloudsdk/generated_clients/apis/iam/v1/iam_v1_messages.py',
 'googlecloudsdk/command_lib/storage/resources/resource_util.py']
sdk_pins = {str(SDK/name):sha((SDK/name).read_bytes()) for name in sdk_paths}
draft = dict(archivePath='<UNBOUND_PRIVATE_ROOT>/source.tar.gz',configPath='<UNBOUND_PRIVATE_ROOT>/cloudbuild.deploy.yaml',
             machine='e2-standard-2',providerTimeoutSeconds=1200,tag='<FRESH_BUILD_TAG>')
inventory = transport.vectors(draft)
result = {
 'version':1,'status':'READINESS_REVIEW_COMPLETE_EXECUTION_BLOCKED',
 'checkedAtUtc':dt.datetime.now(dt.timezone.utc).isoformat(),
 'backendCommit':prior['backendCommit'],'governanceBase':git(G,'rev-parse','HEAD').decode().strip(),
 'authority':'LOCAL_PREPARATION_ONLY','externalActionAuthorized':False,'attendanceScheduled':False,
 'sourcePins':source_pins,'sdkInspectedPins':sdk_pins,'sdkReviewComplete':False,
 'approvedImplementationPathsUnchanged':len(prior['files']),'imageInputsUnchanged':len(inputs['files']),
 'archiveSha256':sha(archive),'archiveBytes':len(archive),'archivePersisted':False,
 'historicalReceipts':prior['historicalReceipts'],'historicalAudits':prior['historicalAudits'],
 'releaseStatus':'DISABLED','candidateSha256':source_pins['evidence/APP-013/p08-key-correction-20261110/candidate.json'],
 'witnesses':{'sdkBucketMissing':{'method':'StorageClient.CreateBucketIfNotExists','syntheticClientCalls':calls,'realRequests':0},
 'sdkIdentityFormatting':shapes,'formatterInitialHarnessFailure':'resource_printer.Format does not exist; corrected to inspected Print interface; no repository source change',
 'queueLifetime':{'configHasQueueTtl':False,'documentedDefaultSeconds':3600,'proposedBuildTimeoutSeconds':1200,
                  'possibleQueuePlusBuildSeconds':4800,'transportMaximumWindowSeconds':3600,'cancelVectorPresent':False}},
 'reviewOnlyBuildParameters':draft,'unboundCurrentBuildInventory':inventory,
 'qualificationReceipt':None,'approvalReceipt':None,'launchWindow':None,
 'blockers':['SDK_IMPLICIT_BUCKET_CREATION','PROVIDER_QUEUE_LIFETIME','QUALIFICATION_PRODUCER_AND_EFFECTIVE_ACCESS','DEPLOYMENT_LIFECYCLE_AND_SCOPE_WINDOW','RESOLVED_BUILD_INPUT_PROVENANCE'],
 'currentCloudFacts':'UNKNOWN','authentication':'AUTH_OUTCOME_UNKNOWN','acceptedWalkthrough':'4/8','section':'3A OPEN','R1NewlyClosed':'0/27'
}
(OUT/'audit.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({'status':result['status'],'archiveSha256':sha(archive),'pathsUnchanged':len(prior['files']),
                  'imageInputsUnchanged':416,'bucketWitness':calls,'providerCalls':0},sort_keys=True))
