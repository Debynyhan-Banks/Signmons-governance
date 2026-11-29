"""Inert RL2 boundary tests. All provider/client/process command entry is mocked."""
import contextlib,tempfile,signal,copy,datetime,hashlib,importlib.util,io,json,os,sys,time,types,unittest,uuid
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).parent
TP=ROOT/'rl2-template.py';SP=ROOT/'rl2-scope.json'
if not TP.exists():
 TP=ROOT/'APP013_P08_RL2_WARNING_READ_TEMPLATE_20261129.py';SP=ROOT/'APP013_P08_RL2_WARNING_READ_SCOPE_20261129.json'
spec=importlib.util.spec_from_file_location('rl2',TP);rl=importlib.util.module_from_spec(spec);spec.loader.exec_module(rl)
s=json.loads(SP.read_bytes());sdk=Path('/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib');sys.path[:0]=[str(sdk),str(sdk/'third_party')]
from surface.logging.read import Read
from googlecloudsdk.api_lib.logging import common,util
from googlecloudsdk.generated_clients.apis.logging.v2 import logging_v2_messages as messages
from googlecloudsdk.core.resource import resource_printer
FIXTURE=ROOT/'rl2-logger-fixture.json'
if not FIXTURE.exists():FIXTURE=ROOT/'APP013_P08_RL2_LOGGER_FIXTURE_20261129.json'
fixtures=json.loads(FIXTURE.read_text())['rows']
ROW={'timestamp':'2026-11-29T11:17:25.123456789Z','resource':{'labels':s['resourceLabels']},'logName':s['logName'],'textPayload':fixtures[0]['output']}
class Boundaries(unittest.TestCase):
 def project(self,rows):return rl.project(json.dumps(rows).encode(),s)
 def rejected(self,row):
  with self.assertRaises(rl.q.model.Stop):self.project([row])
 def test_actual_application_filter_logger_classification(self):
  self.assertEqual(len(fixtures),14)
  for fixture in fixtures:
   row=copy.deepcopy(ROW);row['textPayload']=fixture['output'];r=self.project([row]);self.assertEqual(r['rows'][0]['category'],fixture['expected']);self.assertNotIn('PRIVATE_SENTINEL',json.dumps(r));self.assertFalse(r['underlyingSdkCauseProven'])
 def test_actual_sdk_proto_projection(self):
  labels=messages.MonitoredResource.LabelsValue(additionalProperties=[messages.MonitoredResource.LabelsValue.AdditionalProperty(key=k,value=v) for k,v in s['resourceLabels'].items()])
  entry=messages.LogEntry(timestamp=ROW['timestamp'],resource=messages.MonitoredResource(type='cloud_run_revision',labels=labels),logName=s['logName'],textPayload=ROW['textPayload'],httpRequest=messages.HttpRequest(requestUrl='PRIVATE_SENTINEL'))
  out=io.StringIO();resource_printer.Print([entry],s['format'],out=out);self.assertNotIn('PRIVATE_SENTINEL',out.getvalue());self.assertEqual(rl.project(out.getvalue().encode(),s)['rows'][0]['category'],'MISSING_BEARER')
 def test_projection_and_transient_unknown_payload_privacy(self):
  row=copy.deepcopy(ROW);row['textPayload']=fixtures[-1]['output'];row['jsonPayload']={'token':'PRIVATE_FIELD_SENTINEL'};row['httpRequest']={'requestUrl':'PRIVATE_FIELD_SENTINEL'}
  out=io.StringIO();resource_printer.Print([row],s['format'],out=out);self.assertNotIn('PRIVATE_FIELD_SENTINEL',out.getvalue());r=rl.project(out.getvalue().encode(),s);self.assertNotIn('PRIVATE_SENTINEL',json.dumps(r));self.assertEqual(r['rows'][0]['category'],'UNCLASSIFIED_WARNING')
 def test_empty_limit_missing_null(self):
  self.assertEqual(self.project([])['classification'],'NO_MATCHING_WARNING_OBSERVED');self.assertEqual(self.project([ROW]*20)['completeness'],'UNKNOWN')
  with self.assertRaises(rl.q.model.Stop):self.project([ROW]*21)
  for text in [None,False,7,{},'','PRIVATE_SENTINEL','x'*8193]:
   row=copy.deepcopy(ROW);row['textPayload']=text;self.assertEqual(self.project([row])['unclassifiedCount'],1)
  row=copy.deepcopy(ROW);del row['textPayload'];self.assertEqual(self.project([row])['unclassifiedCount'],1)
 def test_unknown_malformed_and_wrong_route_messages(self):
  prefix=ROW['textPayload'].split(s['marker'])[0]+s['marker']
  for obj in [{'message':'Invalid bearer token.','error':'Unauthorized','statusCode':True},{'message':'Invalid bearer token.','error':'Unauthorized','statusCode':403},{'message':['Invalid bearer token.'],'error':'Unauthorized','statusCode':401},{'message':'Invalid bearer token.','error':'Unauthorized','statusCode':401,'token':'PRIVATE_SENTINEL'}]:
   self.assertEqual(rl.warning_category(prefix+json.dumps(obj),s),'UNCLASSIFIED_WARNING')
  for text in [prefix+'{',prefix+'{"message":"Invalid bearer token.","message":"x"}',ROW['textPayload']+'PRIVATE_SENTINEL',ROW['textPayload'].replace(s['routeSuffix'],'/foreign'),ROW['textPayload'].replace('WARN','ERROR'),ROW['textPayload'].replace('[SanitizedExceptionFilter]','[Other]'),s['marker']+'{}']:
   self.assertEqual(rl.warning_category(text,s),'UNCLASSIFIED_WARNING')
 def test_scope_and_json_refusals(self):
  cases=[]
  row=copy.deepcopy(ROW);row['resource']['labels']['revision_name']='foreign';cases.append(row)
  row=copy.deepcopy(ROW);row['logName']='projects/signmons/logs/run.googleapis.com%2Fstderr';cases.append(row)
  row=copy.deepcopy(ROW);row['jsonPayload']={};cases.append(row)
  for key in ['timestamp','resource','logName']:row=copy.deepcopy(ROW);del row[key];cases.append(row)
  for stamp in ['2026-11-29T11:18:00Z','2026-11-29T11:16:59Z',None]:row=copy.deepcopy(ROW);row['timestamp']=stamp;cases.append(row)
  for row in cases:self.rejected(row)
  for raw in [b'null',b'{}',b'{',b' '*65537,b'[{"timestamp":1,"timestamp":2}]']:
   with self.assertRaises(Exception):rl.project(raw,s)
 def test_actual_sdk_run_pagination_and_limit(self):
  calls=[]
  class Service:
   def List(self,request,global_params=None):
    calls.append({'filter':request.filter,'resources':list(request.resourceNames),'pageSize':request.pageSize,'order':request.orderBy,'pageToken':request.pageToken})
    if len(calls)==1:return messages.ListLogEntriesResponse(entries=[],nextPageToken='FICTIONAL_PAGE')
    return messages.ListLogEntriesResponse(entries=[messages.LogEntry(timestamp=ROW['timestamp']) for _ in range(21)],nextPageToken='UNUSED_PAGE')
  client=types.SimpleNamespace(MESSAGES_MODULE=messages,entries=Service())
  args=types.SimpleNamespace(order='asc',log_filter=s['argv'][3],limit=20,resource_names=None,IsSpecified=lambda _:False)
  with patch.object(util,'GetParentFromArgs',return_value='projects/signmons'),patch.object(util,'GetClient',return_value=client):out=list(Read._Run(None,args))
  self.assertEqual(len(out),20);self.assertEqual(len(calls),2)
  self.assertEqual(calls[0],{'filter':s['argv'][3],'resources':['projects/signmons'],'pageSize':20,'order':'timestamp asc','pageToken':None});self.assertEqual(calls[1]['pageToken'],'FICTIONAL_PAGE')
 def test_exact_preflight_and_denials_no_reservation(self):
  now=time.time();iso=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
  d={'owner':'Debynyhan Banks','decision':'APPROVE_EXACT_RL2_HISTORICAL_LOG_READ','operationId':s['operationId'],'sourceCommit':s['sourceCommit'],'scopeSha256':hashlib.sha256(SP.read_bytes()).hexdigest(),'approvedAt':iso(now-1),'launchBefore':iso(now+300),'noOverlapConfirmed':True,'fourMinuteReachabilityConfirmed':True,'sdkException':s['sdkException'],'externalReadAuthorized':True}
  def reader(repo,commit,file):
   if file==rl.SCOPE:return SP.read_bytes()
   if file==rl.TEMPLATE:return TP.read_bytes()
   if file==rl.DECISION:return json.dumps(d).encode()
   raise AssertionError('UNEXPECTED_LOCAL_READ')
  result=rl.preflight('a'*40,clock=lambda:now,reader=reader);self.assertFalse(result[-1].exists());self.assertEqual(len(s['sdkFiles']),75)
  for key,value in [('scopeSha256','0'*64),('externalReadAuthorized',False),('noOverlapConfirmed',False),('fourMinuteReachabilityConfirmed',False),('launchBefore',iso(now-1)),('launchBefore',iso(now+601))]:
   original=d[key];d[key]=value
   with self.assertRaises(Exception):rl.preflight('a'*40,clock=lambda:now,reader=reader)
   d[key]=original
  with patch.object(rl.os.path,'lexists',return_value=True):
   with self.assertRaises(rl.q.model.Stop):rl.preflight('a'*40,clock=lambda:now,reader=reader)
  self.assertFalse(result[-1].exists())
 def test_actual_owned_transport(self):
  original=rl.q.subprocess.Popen;children=[]
  for code,expected in [('print("[]")',None),('raise SystemExit(7)','PROCESS_REFUSED'),('print("x"*65537)','PROCESS_OUTPUT_LIMIT'),('import time;time.sleep(20)','PROCESS_TIMEOUT')]:
   def inert(argv,**kwargs):
    self.assertEqual(argv,s['argv']);child=original([sys.executable,'-I','-B','-c',code],**kwargs);children.append(child);return child
   owned=rl.OwnedIO(time.time,str(uuid.uuid4()))
   with patch.object(rl.q.subprocess,'Popen',side_effect=inert):
    if expected:
     with self.assertRaises(rl.q.model.Stop) as error:owned._owned_run(s['argv'],rl.q.sdk_environment(os.environ),time.time()+3)
     self.assertEqual(str(error.exception),expected)
    else:self.assertEqual(owned._owned_run(s['argv'],rl.q.sdk_environment(os.environ),time.time()+3).strip(),b'[]')
   self.assertTrue(owned.close(time.time()+3));self.assertTrue(all(c.poll() is not None for c in children));self.assertTrue(all(v['closedWithinBound'] for v in owned.receipts.values()))
 def test_main_interruption_and_single_attempt_closeout(self):
  with tempfile.TemporaryDirectory(prefix='rl2-inert-') as temp:
   root=Path(temp)/'attempt';d={'launchBefore':datetime.datetime.fromtimestamp(time.time()+60,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')};env=rl.q.sdk_environment(os.environ);calls=[]
   def interrupt(owned,argv,environment,deadline):
    calls.append(argv);os.kill(os.getpid(),signal.SIGTERM)
   with patch.object(rl,'preflight',return_value=(s,d,env,{'fictional':True},root)),patch.object(rl.OwnedIO,'_owned_run',interrupt),patch.object(rl.acl,'config_snapshot',return_value={'fictional':True}),contextlib.redirect_stdout(io.StringIO()):
    self.assertEqual(rl.run('a'*40),2)
   result=json.loads((root/'result.json').read_text());self.assertEqual(len(calls),1);self.assertEqual(result['cliReserved'],1);self.assertEqual(result['failure'],'INTERRUPTED');self.assertTrue(result['normalProcessCloseout']);self.assertEqual(sorted(x.name for x in root.iterdir()),['attempt.json','read-reservation.json','result.json'])
 def test_owned_interruption_cleanup(self):
  import selectors
  original=rl.q.subprocess.Popen;children=[]
  def inert(argv,**kwargs):
   child=original([sys.executable,'-I','-B','-c','import time;time.sleep(20)'],**kwargs);children.append(child);return child
  owned=rl.OwnedIO(time.time,str(uuid.uuid4()))
  with patch.object(rl.q.subprocess,'Popen',side_effect=inert),patch.object(selectors.DefaultSelector,'select',side_effect=rl.q.model.Stop('INTERRUPTED')):
   with self.assertRaises(rl.q.model.Stop) as error:owned._owned_run(s['argv'],rl.q.sdk_environment(os.environ),time.time()+3)
   self.assertEqual(str(error.exception),'INTERRUPTED')
  self.assertTrue(owned.close(time.time()+3));self.assertTrue(all(c.poll() is not None for c in children))
if __name__=='__main__':unittest.main(verbosity=2)
