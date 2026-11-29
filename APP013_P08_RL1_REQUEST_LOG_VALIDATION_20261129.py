"""Inert RL1 boundary tests. All provider/client/process command entry is mocked."""
import contextlib,tempfile,signal,copy,datetime,hashlib,importlib.util,io,json,os,sys,time,types,unittest,uuid
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).parent
TP=ROOT/'rl1-template.py';SP=ROOT/'rl1-scope.json'
if not TP.exists():
 TP=ROOT/'APP013_P08_RL1_REQUEST_LOG_TEMPLATE_20261129.py';SP=ROOT/'APP013_P08_RL1_REQUEST_LOG_SCOPE_20261129.json'
spec=importlib.util.spec_from_file_location('rl1',TP);rl=importlib.util.module_from_spec(spec);spec.loader.exec_module(rl)
s=json.loads(SP.read_bytes());sdk=Path('/opt/homebrew/Caskroom/gcloud-cli/583.0.0/google-cloud-sdk/lib');sys.path[:0]=[str(sdk),str(sdk/'third_party')]
from surface.logging.read import Read
from googlecloudsdk.api_lib.logging import common,util
from googlecloudsdk.generated_clients.apis.logging.v2 import logging_v2_messages as messages
from googlecloudsdk.core.resource import resource_printer
ROW={'timestamp':'2026-11-29T11:17:18.123456789Z','resource':{'labels':s['resourceLabels']},'httpRequest':{'requestMethod':'GET','status':504,'latency':'5.1s'}}
class Boundaries(unittest.TestCase):
 def project(self,rows):return rl.project(json.dumps(rows).encode(),s)
 def rejected(self,row):
  with self.assertRaises(rl.q.model.Stop):self.project([row])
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
 def test_actual_sdk_projection_privacy(self):
  row=copy.deepcopy(ROW);row['httpRequest'].update(requestUrl='PRIVATE_SENTINEL',remoteIp='PRIVATE_SENTINEL');row['jsonPayload']={'token':'PRIVATE_SENTINEL'}
  out=io.StringIO();resource_printer.Print([row],s['format'],out=out);raw=out.getvalue().encode()
  self.assertNotIn(b'PRIVATE_SENTINEL',raw);self.assertEqual(rl.project(raw,s)['rows'],[{k:ROW['timestamp'] if k=='timestamp' else ROW['httpRequest'][k] for k in ['timestamp','status','latency']}])
 def test_actual_sdk_proto_projection(self):
  labels=messages.MonitoredResource.LabelsValue(additionalProperties=[messages.MonitoredResource.LabelsValue.AdditionalProperty(key=k,value=v) for k,v in s['resourceLabels'].items()])
  entry=messages.LogEntry(timestamp=ROW['timestamp'],resource=messages.MonitoredResource(type='cloud_run_revision',labels=labels),httpRequest=messages.HttpRequest(requestMethod='GET',status=504,latency='5.1s',requestUrl='PRIVATE_SENTINEL'))
  out=io.StringIO();resource_printer.Print([entry],s['format'],out=out);self.assertNotIn('PRIVATE_SENTINEL',out.getvalue());self.assertEqual(rl.project(out.getvalue().encode(),s)['rows'][0]['status'],504)
 def test_empty_and_limit(self):
  self.assertEqual(self.project([])['classification'],'NO_MATCHING_METADATA_OBSERVED');r=self.project([ROW]*20);self.assertEqual(r['classification'],'METADATA_LIMIT_REACHED');self.assertEqual(r['completeness'],'UNKNOWN')
  with self.assertRaises(rl.q.model.Stop):self.project([ROW]*21)
 def test_missing_null_zero(self):
  for values in [{},{'status':None,'latency':None},{'status':0,'latency':'0s'}]:
   row=copy.deepcopy(ROW);row['httpRequest']={'requestMethod':'GET',**values};r=self.project([row]);self.assertEqual(r['rows'][0]['status'],values.get('status'));self.assertFalse(r['authenticationProven'])
 def test_invalid_status(self):
  for value in [True,'200',99,600,-1]:
   with self.subTest(value=value):row=copy.deepcopy(ROW);row['httpRequest']['status']=value;self.rejected(row)
 def test_invalid_latency(self):
  for value in [True,5,'-1s','nan','1.1234567890s','315576000001s']:
   with self.subTest(value=value):row=copy.deepcopy(ROW);row['httpRequest']['latency']=value;self.rejected(row)
 def test_foreign_scope_missing_and_extra_fields(self):
  cases=[]
  r=copy.deepcopy(ROW);r['resource']['labels']['revision_name']='foreign';cases.append(r)
  r=copy.deepcopy(ROW);r['httpRequest']['requestMethod']='POST';cases.append(r)
  r=copy.deepcopy(ROW);r['httpRequest']['requestUrl']='PRIVATE_SENTINEL';cases.append(r)
  r=copy.deepcopy(ROW);r['jsonPayload']={};cases.append(r)
  for key in ROW:r=copy.deepcopy(ROW);del r[key];cases.append(r)
  for row in cases:self.rejected(row)
 def test_out_of_window_and_bad_json(self):
  for stamp in ['2026-11-29T11:18:00Z','2026-11-29T11:16:59Z','2026-11-29T11:17:60Z',None]:
   row=copy.deepcopy(ROW);row['timestamp']=stamp;self.rejected(row)
  for raw in [b'{}',b'null',b'{',b' '*65537,b'[{"timestamp":1,"timestamp":2}]']:
   with self.assertRaises(Exception):rl.project(raw,s)
 def test_exact_preflight_and_denials_no_reservation(self):
  now=time.time();iso=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
  d={'owner':'Debynyhan Banks','decision':'APPROVE_EXACT_RL1_HISTORICAL_LOG_READ','operationId':s['operationId'],'sourceCommit':s['sourceCommit'],'scopeSha256':hashlib.sha256(SP.read_bytes()).hexdigest(),'approvedAt':iso(now-1),'launchBefore':iso(now+300),'noOverlapConfirmed':True,'fourMinuteReachabilityConfirmed':True,'sdkException':s['sdkException'],'externalReadAuthorized':True}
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
  with tempfile.TemporaryDirectory(prefix='rl1-inert-') as temp:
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
