"""RL2 reviewed one-operation log read. No default execution or unapproved mode."""
import datetime,hashlib,json,os,re,signal,sys,time
from decimal import Decimal
from pathlib import Path
B=Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery');G=Path('/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery')
sys.path.insert(0,str(B/'evidence/APP-013/p08-connected-packet-20261110'))
import packet as p
q=p.q;a=q.current_module('authority');acl=q.current_module('acl')
SCOPE='APP013_P08_RL2_WARNING_READ_SCOPE_20261129.json'
TEMPLATE='APP013_P08_RL2_WARNING_READ_TEMPLATE_20261129.py'
DECISION='APP013_P08_RL2_OWNER_DECISION_20261129.json'
def need(ok,code):
 if not ok:raise q.model.Stop(code)
def warning_category(value,s):
 if type(value) is not str or len(value)>8192:return 'UNCLASSIFIED_WARNING'
 clean=re.sub(r'\x1b\[[0-9;]*m','',value).rstrip('\n')
 prefix,found,payload=clean.partition(s['marker'])
 if not found or not re.fullmatch(r'\[Nest\] [1-9][0-9]*  - [^\r\n\x1b]{1,100} +WARN \[SanitizedExceptionFilter\] ',prefix):return 'UNCLASSIFIED_WARNING'
 try:diagnostic=q.strict_json(payload.encode())
 except Exception:return 'UNCLASSIFIED_WARNING'
 if type(diagnostic) is not dict or set(diagnostic)!={'message','error','statusCode'}:return 'UNCLASSIFIED_WARNING'
 if type(diagnostic['statusCode']) is not int or diagnostic['statusCode']!=401 or diagnostic['error']!='Unauthorized' or type(diagnostic['message']) is not str:return 'UNCLASSIFIED_WARNING'
 return s['messageCategories'].get(diagnostic['message'],'UNCLASSIFIED_WARNING')
def project(raw,s):
 need(isinstance(raw,bytes) and len(raw)<=65536,'LOG_OUTPUT_BOUND')
 value=q.strict_json(raw);need(type(value) is list and len(value)<=20,'LOG_OUTPUT_SHAPE');rows=[]
 for row in value:
  need(type(row) is dict and set(row)<= {'timestamp','resource','logName','textPayload'} and set(row)>={'timestamp','resource','logName'},'LOG_ROW_SHAPE')
  stamp=row['timestamp'];need(type(stamp) is str and re.fullmatch(r'2026-11-29T11:17:[0-5][0-9](?:\.[0-9]{1,9})?Z',stamp),'LOG_TIMESTAMP')
  resource=row['resource'];need(type(resource) is dict and set(resource)=={'labels'} and resource['labels']==s['resourceLabels'],'LOG_RESOURCE')
  need(row['logName']==s['logName'],'LOG_LOGNAME')
  rows.append({'timestamp':stamp,'category':warning_category(row.get('textPayload'),s)})
 known=sum(row['category']!='UNCLASSIFIED_WARNING' for row in rows)
 return {'classification':'NO_MATCHING_WARNING_OBSERVED' if not rows else 'WARNING_LIMIT_REACHED' if len(rows)==20 else 'WARNING_CLASSIFICATIONS_OBSERVED','rows':rows,'count':len(rows),'classifiedCount':known,'unclassifiedCount':len(rows)-known,'completeness':'UNKNOWN' if len(rows)==20 else 'BOUNDED_QUERY_ONLY','exactR72CorrelationProven':False,'authenticationProven':False,'underlyingSdkCauseProven':False}
def verify_local(s):
 need(s['sourceCommit']=='371fa859cd0d022732e6aa491b6810e66b74ddc0' and s['executionAuthorized'] is False,'LOG_SOURCE')
 p.renewal_tree_check(s['sourceCommit']);m=q.model.verify_local_manifest();q.model.verify_locked_sources();a.verify_sources();q.verify_qualification_sources(s['sourceCommit'],m,a.committed)
 for path,digest in {**s['sdkFiles'],**s['reviewFiles']}.items():need(hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,'LOG_SDK_DRIFT')
 need(s['argv'][0]==q.GCLOUD and hashlib.sha256(json.dumps(s['argv'],separators=(',',':')).encode()).hexdigest()==s['argvSha256'],'LOG_COMMAND')
 return q.sdk_environment(os.environ),acl.config_snapshot(acl.CONFIG_ROOT,os.environ)
def preflight(commit,clock=time.time,reader=None):
 reader=reader or a.committed;need(re.fullmatch('[0-9a-f]{40}',commit),'LOG_DECISION_REFERENCE')
 raw=reader(G,commit,SCOPE);s=q.strict_json(raw);d=q.strict_json(reader(G,commit,DECISION));code=reader(G,commit,TEMPLATE)
 need(hashlib.sha256(raw).hexdigest()==d['scopeSha256'] and hashlib.sha256(code).hexdigest()==s['templateSha256'] and hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==s['templateSha256'],'LOG_REVIEW_BINDING')
 need(set(d)=={'owner','decision','operationId','sourceCommit','scopeSha256','approvedAt','launchBefore','noOverlapConfirmed','fourMinuteReachabilityConfirmed','sdkException','externalReadAuthorized'},'LOG_DECISION_SHAPE')
 need(d['owner']=='Debynyhan Banks' and d['decision']=='APPROVE_EXACT_RL2_HISTORICAL_LOG_READ' and d['operationId']==s['operationId'] and d['sourceCommit']==s['sourceCommit'] and d['sdkException']==s['sdkException'] and d['externalReadAuthorized'] is True and d['noOverlapConfirmed'] is True and d['fourMinuteReachabilityConfirmed'] is True,'LOG_DECISION')
 now=clock();approved=q.model.timestamp(d['approvedAt']);end=q.model.timestamp(d['launchBefore']);need(approved<=now<end<=approved+600,'LOG_APPROVAL_EXPIRED')
 q.model.exact_uuid(s['operationId'],'LOG_OPERATION_ID');env,config=verify_local(s);root=Path('/private/tmp/p08-rl2-'+s['operationId']);need(not os.path.lexists(root),'LOG_ATTEMPT_CONSUMED')
 return s,d,env,config,root
class OwnedIO(q.NativeIO):
 def __init__(self,clock,operation):super().__init__(clock,operation);self.receipts={}
 def _finish(self,child,deadline):
  ok=super()._finish(child,deadline);self.receipts[child.pid]={'pid':child.pid,'pgid':child.pid,'leaderReaped':child.poll() is not None,'closedWithinBound':ok};return ok
def run(commit):
 s,d,env,config,root=preflight(commit);S=time.time();read_end=S+120;close_end=S+240
 os.umask(0o077);root.mkdir(mode=0o700);io=OwnedIO(time.time,s['operationId']);raw=None;observation=None;failure=None;closed=False;unchanged=False
 def interrupted(*args):raise q.model.Stop('INTERRUPTED')
 old={sig:signal.signal(sig,interrupted) for sig in (signal.SIGINT,signal.SIGTERM)}
 result={'sourceCommit':s['sourceCommit'],'operationId':s['operationId'],'decisionCommit':commit,'startedAt':S,'readEnd':read_end,'closeoutEnd':close_end,'cliReserved':0,'providerRequestCount':'UNKNOWN_SDK_PAGINATION_RETRIES','sdkException':s['sdkException']}
 try:
  q.model.reserve(root/'attempt.json',{**result,'argvSha256':s['argvSha256'],'executorSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
  need(time.time()<read_end,'LOG_READ_DEADLINE');need(time.time()<q.model.timestamp(d['launchBefore']),'LOG_APPROVAL_EXPIRED');result['cliReserved']=1
  q.model.reserve(root/'read-reservation.json',{'argvSha256':s['argvSha256'],'ordinal':1})
  # This operation's exact approved argv is checked above; core cli allowlist remains untouched.
  raw=io._owned_run(s['argv'],env,min(read_end,time.time()+30));observation=project(raw,s);raw=None
 except BaseException as error:
  code=error.args[0] if isinstance(error,q.model.Stop) and len(error.args)==1 else None
  failure=code if code in {'LOG_APPROVAL_EXPIRED','PROCESS_DEADLINE','INTERRUPTED','LOG_READ_DEADLINE','LOG_OUTPUT_BOUND','LOG_OUTPUT_SHAPE','LOG_ROW_SHAPE','LOG_TIMESTAMP','LOG_RESOURCE','LOG_LOGNAME','PROCESS_TIMEOUT','PROCESS_OUTPUT_LIMIT','PROCESS_REFUSED','PROCESS_UNCONFIRMED','PROCESS_CLEANUP_UNCONFIRMED','CLOCK_ROLLBACK'} else 'LOG_READ_UNCONFIRMED'
 finally:
  raw=None
  try:closed=io.close(close_end)
  except BaseException:closed=False
  try:unchanged=acl.config_snapshot(acl.CONFIG_ROOT,os.environ)==config
  except BaseException:unchanged=False
  on_time=time.time()<close_end
  result.update(status='LOG_METADATA_OBSERVED' if failure is None and closed and unchanged and on_time else 'LOG_READ_UNCONFIRMED',failure=failure,observation=observation,ownedChildren=list(io.receipts.values()),normalProcessCloseout=closed,configurationUnchanged=unchanged,completedAt=time.time(),onTime=on_time,rawOutputPersisted=False)
  q.model.reserve(root/'result.json',result)
  for sig,handler in old.items():signal.signal(sig,handler)
 print(json.dumps({'status':result['status'],'failure':failure,'receiptRoot':str(root)}))
 return 0 if result['status']=='LOG_METADATA_OBSERVED' else 2
if __name__=='__main__':
 try:
  need(len(sys.argv)==3 and sys.argv[1] in ['--preflight','--execute'],'LOG_ARGUMENTS')
  if sys.argv[1]=='--preflight':preflight(sys.argv[2]);print('{"status":"PREFLIGHT_PASS_NO_RESERVATION","providerCalls":0}')
  else:raise SystemExit(run(sys.argv[2]))
 except Exception:print('{"status":"LOG_REFUSED_OR_UNCONFIRMED"}');raise SystemExit(2)
