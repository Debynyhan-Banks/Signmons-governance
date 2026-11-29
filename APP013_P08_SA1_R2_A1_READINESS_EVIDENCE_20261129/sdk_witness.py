import io,json,os,socket,sys,tempfile
from pathlib import Path
from unittest.mock import patch
SDK=Path('/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk')
B=Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery')
def audit(event,args):
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):
        raise AssertionError('EXTERNAL_BOUNDARY_REFUSED')
    if event=='open' and isinstance(args[0],(str,bytes)):
        name=os.fsdecode(args[0])
        if '/.config/gcloud/' in name or '/.aws/' in name or '/.netrc' in name:
            raise AssertionError('PRIVATE_CONFIG_REFUSED')
sys.addaudithook(audit)
os.environ['CLOUDSDK_CONFIG']='/private/tmp/sa1-build-qualify-review-20261129/synthetic-config'
Path(os.environ['CLOUDSDK_CONFIG']).mkdir(mode=0o700,exist_ok=True)
os.environ['CLOUDSDK_CORE_DISABLE_FILE_LOGGING']='true'
sys.path[:0]=[str(SDK/'lib'),str(SDK/'lib/third_party'),str(B/'evidence/APP-013/p08-sa1-release-local-20261129')]
from apitools.base.py import encoding
from googlecloudsdk.generated_clients.apis.iam.v1 import iam_v1_messages as iam
from googlecloudsdk.core.resource import resource_printer
import test_qualification as tests
import contract as c
import qualification as q
rows=[]
def project(value,fmt,single=True):
    out=io.StringIO();resource_printer.Print(value,fmt,out=out,single=single)
    return c.strict_json(out.getvalue())
for disabled in (False,True,None):
    fields={'email':tests.t.IDENTITY}
    if disabled is not None:fields['disabled']=disabled
    value=project(encoding.DictToMessage(fields,iam.ServiceAccount),'json(email,disabled)')
    result,_=tests.CollectorTests().run_case({'identity':value})
    rows.append({'case':'identity_'+str(disabled),'projected':value,'status':result['status']})
from googlecloudsdk.command_lib.artifacts import docker_util
from googlecloudsdk.command_lib.artifacts import requests as ar
from types import SimpleNamespace
messages=ar.GetMessages()
repo=messages.Repository(name=tests.t.REPOSITORY,format=messages.Repository.FormatValueValuesEnum.DOCKER)
tag=messages.Tag(name=tests.t.REPOSITORY+'/packages/signmons-calldesk-backend/tags/existing',version=tests.t.REPOSITORY+'/packages/signmons-calldesk-backend/versions/sha256:'+'a'*64)
with patch.object(ar,'GetClient',return_value=object()),patch.object(ar,'GetRepository',return_value=repo),patch.object(ar,'ListTags',return_value=[tag]),patch.object(docker_util.log.status,'Print'):
    values=docker_util.ListDockerTags(SimpleNamespace(IMAGE_PATH=c.IMAGE_PREFIX,page_size=None))
tags=project(values,'json(tag,version)',False)
result,_=tests.CollectorTests().run_case({'tags':tags})
assert result['status']=='BUILD_PREREQUISITES_QUALIFIED'
rows.append({'case':'actual_sdk_tag_projection','status':result['status']})
assert rows[0]['status']=='BUILD_PREREQUISITES_QUALIFIED'
assert rows[1]['status']==rows[2]['status']=='QUALIFICATION_UNKNOWN'
print(json.dumps({'status':'PASS','cases':rows},indent=2))
