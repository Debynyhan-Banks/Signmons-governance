"""Inert BR1 regressions. Audit hook denies network and private credential access."""
import contextlib, copy, datetime, fcntl, importlib.util, io, json, os, pathlib, subprocess, sys, tempfile, time, unittest, uuid
from unittest.mock import patch
HERE = pathlib.Path(__file__).resolve().parent
PYTHON = '/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14'
def audit(event, args):
    if event in ('socket.connect','socket.getaddrinfo','socket.bind','os.system'):
        raise AssertionError('EXTERNAL_FORBIDDEN')
    if event == 'subprocess.Popen' and args[0] not in (PYTHON, '/usr/bin/git'):
        raise AssertionError('EXTERNAL_PROCESS_FORBIDDEN')
    if event == 'open' and isinstance(args[0], (str,bytes)) and any(s in os.fsdecode(args[0]) for s in ('/.config/gcloud','/.aws/','/.netrc')):
        raise AssertionError('PRIVATE_PATH_FORBIDDEN')
sys.addaudithook(audit)
spec = importlib.util.spec_from_file_location('br1', HERE/'APP013_P08_SA1_BR1_OPERATOR_TEMPLATE_20261203.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c, t = m.c, m.t
NUMBER = '123456789012'
TOKEN = 'SYNTHETIC_SECRET_DO_NOT_RETAIN_12345'
def base_policy():
    return {'version':3,'kind':'storage#policy','resourceId':m.RESOURCE,'etag':'synthetic-original',
            'bindings':[{'role':'roles/storage.objectCreator','members':['user:other@example.test']},
                        {'role':'roles/storage.objectViewer','members':['user:conditional@example.test'],
                         'condition':{'title':'unrelated','expression':'true'}}]}
def scope():
    return {'limits':m.LIMITS,'relativeSeconds':m.TIMES,'permissions':list(m.PERMISSIONS),
            'projectArgv':m.PROJECT_ARGV,'tokenArgv':m.TOKEN_ARGV,'urls':m.URLS,'member':m.MEMBER,'role':m.ROLE,
            'bucket':m.BUCKET,'persistent':True,'projectNumberSha256':c.digest(NUMBER),
            'sourceFiles':{},'sdkFiles':{},'sourceCommit':'e01ef47a39204acd8c232053b97d0a5e73fc2710',
            'operatorTemplateSha256':c.digest(pathlib.Path(m.__file__).read_bytes())}
def stamp(n):
    return datetime.datetime.fromtimestamp(n,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def decision(s, S):
    return {'owner':'Debynyhan Banks','decision':'APPROVE_EXACT_BR1_REPAIR_ONCE','externalActionAuthorized':True,
            'noOverlapConfirmed':True,'scopeSha256':c.digest(s),'operationId':str(uuid.uuid4()),'start':stamp(S),
            'approvedAt':stamp(S-20),'latestStart':stamp(S+5),'reachableFrom':stamp(S-30),'reachableUntil':stamp(S+480)}
class Fake:
    def __init__(self):
        self.calls=[]; self.original=base_policy(); self.current=copy.deepcopy(self.original)
        self.before=list(m.PERMISSIONS[:-1]); self.after=list(m.PERMISSIONS)
        self.fail={}; self.overrides={}; self.puts=0; self.commit=True
    def __call__(self, name, body=None):
        self.calls.append(name)
        if name == 'WRITE':
            self.puts+=1
            if self.commit: self.current=copy.deepcopy(body); self.current['etag']='synthetic-next'
        if name in self.fail: raise self.fail[name]
        values={'ROLE':{'name':m.ROLE,'includedPermissions':['storage.objects.get'],'stage':'GA'},
                'BUCKET':{'name':m.BUCKET,'id':m.BUCKET,'projectNumber':NUMBER},'POLICY':self.original,
                'PRECHECK':{'permissions':self.before},'WRITE':{'writeStatus':'ACKNOWLEDGED'},
                'READBACK':self.current,'POSTCHECK':{'permissions':self.after}}
        return copy.deepcopy(self.overrides.get(name,values[name]))


class PolicyTests(unittest.TestCase):
    def test_new_binding_exact_delta(self):
        original=base_policy(); saved=copy.deepcopy(original); new=m.propose(original)
        self.assertEqual(original,saved); self.assertEqual(new['bindings'][:-1],original['bindings'])
        self.assertEqual(new['bindings'][-1],{'role':m.ROLE,'members':[m.MEMBER]})
        self.assertEqual(new['etag'],original['etag'])
    def test_append_only_one_member(self):
        p=base_policy(); p['bindings'].append({'role':m.ROLE,'members':['user:existing@example.test']})
        new=m.propose(p); self.assertEqual(new['bindings'][-1]['members'],['user:existing@example.test',m.MEMBER])
        self.assertEqual(len(new['bindings']),len(p['bindings']))
    def test_existing_ineffective_binding_stops(self):
        p=base_policy(); p['bindings'].append({'role':m.ROLE,'members':[m.MEMBER]})
        with self.assertRaises(c.Stop): m.propose(p)
    def test_conditional_target_stops(self):
        for role, member in [(m.ROLE,'user:other@example.test'),('roles/storage.objectViewer',m.MEMBER)]:
            with self.subTest(role=role):
                p=base_policy(); p['bindings'].append({'role':role,'members':[member],'condition':{'title':'target','expression':'true'}})
                with self.assertRaises(c.Stop): m.propose(p)
    def test_malformed_policies(self):
        cases=[]
        for key,value in [('etag',''),('etag',None),('version',True),('version',2),('bindings',{}),('resourceId','wrong'),('kind','wrong')]:
            p=base_policy();p[key]=value;cases.append(p)
        p=base_policy();del p['etag'];cases.append(p)
        p=base_policy();p['newUnknownField']='secret';cases.append(p)
        p=base_policy();p['bindings'].append(copy.deepcopy(p['bindings'][0]));cases.append(p)
        p=base_policy();p['bindings'][0]['members']*=2;cases.append(p)
        p=base_policy();p['bindings'][0]['condition']=None;cases.append(p)
        for p in cases:
            with self.subTest(p=p):
                with self.assertRaises(c.Stop):m.propose(p)
    def test_semantic_order_and_etag_only(self):
        p=base_policy();q=copy.deepcopy(p);q['etag']='new';q['bindings'].reverse()
        self.assertEqual(m.semantic(p),m.semantic(q))
        q['bindings'][0]['condition']['expression']='false'
        self.assertNotEqual(m.semantic(p),m.semantic(q))
    def test_default_version_and_response_fields(self):
        p={'bindings':[],'etag':'x'};q=copy.deepcopy(p);q.update(version=1,kind='storage#policy',resourceId=m.RESOURCE)
        self.assertEqual(m.semantic(p),m.semantic(q))
    def test_permission_shapes(self):
        for p in ({},{'permissions':['other']},{'permissions':[m.PERMISSIONS[0]]*2},{'permissions':None},{'permissions':[],'kind':'wrong'}):
            with self.subTest(p=p):
                with self.assertRaises(c.Stop):m.permissions(p)


class RepairTests(unittest.TestCase):
    def test_verified_repair(self):
        f=Fake(); r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'REPAIR_VERIFIED');self.assertEqual(f.calls,list(m.ORDER));self.assertEqual(f.puts,1)
    def test_noop(self):
        f=Fake();f.before=list(m.PERMISSIONS);r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'ALREADY_SUFFICIENT');self.assertEqual(f.puts,0);self.assertEqual(len(f.calls),4)
    def test_role_and_bucket_drift(self):
        cases=[('ROLE',{'name':m.ROLE,'includedPermissions':['storage.objects.get','storage.objects.list'],'stage':'GA'}),
               ('ROLE',{'name':'wrong','includedPermissions':['storage.objects.get'],'stage':'GA'}),
               ('ROLE',{'name':m.ROLE,'includedPermissions':['storage.objects.get'],'stage':'GA','deleted':True}),
               ('BUCKET',{'name':m.BUCKET,'id':m.BUCKET,'projectNumber':'999999999999'}),
               ('BUCKET',{'name':'wrong','id':m.BUCKET,'projectNumber':NUMBER})]
        for name,value in cases:
            with self.subTest(name=name,value=value):
                f=Fake();f.overrides[name]=value;r=m.run_repair(f,NUMBER)
                self.assertEqual(r['outcome'],'PREFLIGHT_REFUSED');self.assertEqual(f.puts,0)
    def test_unexpected_gap(self):
        f=Fake();f.before=[];r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'PREFLIGHT_REFUSED');self.assertEqual(f.puts,0)
    def test_preflight_failure_each_stage(self):
        for name in m.ORDER[:4]:
            with self.subTest(name=name):
                f=Fake();f.fail[name]=TimeoutError();r=m.run_repair(f,NUMBER)
                self.assertEqual(r['outcome'],'PREFLIGHT_REFUSED');self.assertEqual(f.puts,0)
    def test_conflict_no_retry(self):
        f=Fake();f.commit=False;f.fail['WRITE']=m.WriteRejected();r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'MUTATION_REJECTED');self.assertEqual(f.puts,1);self.assertEqual(len(f.calls),5)
    def test_timeout_after_commit_reconciles(self):
        f=Fake();f.fail['WRITE']=TimeoutError();r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'REPAIR_VERIFIED');self.assertEqual(r['writeState'],'UNKNOWN');self.assertEqual(f.puts,1)
    def test_timeout_without_commit_unknown(self):
        f=Fake();f.commit=False;f.fail['WRITE']=TimeoutError();r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'MUTATION_OUTCOME_UNKNOWN');self.assertEqual(f.puts,1)
    def test_concurrent_policy_change(self):
        f=Fake();f.overrides['READBACK']=base_policy();r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'READBACK_MISMATCH');self.assertEqual(f.puts,1)
    def test_permission_propagation_unverified(self):
        f=Fake();f.after=list(m.PERMISSIONS[:-1]);r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'PERMISSION_NOT_VERIFIED')
    def test_readback_timeout_unknown(self):
        f=Fake();f.fail['READBACK']=TimeoutError();r=m.run_repair(f,NUMBER)
        self.assertEqual(r['outcome'],'MUTATION_OUTCOME_UNKNOWN')
    def test_oversize_write_refuses_before_dispatch(self):
        f=Fake();f.original['bindings'][0]['members']=['user:'+str(i)+'x'*1000 for i in range(80)]
        r=m.run_repair(f,NUMBER);self.assertEqual(f.puts,0);self.assertEqual(r['outcome'],'PREFLIGHT_REFUSED')


class AuthorityTests(unittest.TestCase):
    def test_valid_and_expired(self):
        s=scope();d=decision(s,1000)
        self.assertEqual(m.authorize(s,d,1020),1000)
        for now in (999,1060,1500):
            with self.subTest(now=now):
                with self.assertRaises(c.Stop):m.authorize(s,d,now)
    def test_scope_and_readiness_refusal(self):
        s=scope();d=decision(s,1000)
        for key,value in [('noOverlapConfirmed',False),('externalActionAuthorized',False),('scopeSha256','0'*64),
                          ('owner','wrong'),('reachableUntil',stamp(1479)),('latestStart',stamp(999)),('operationId','../escape')]:
            with self.subTest(key=key):
                bad=copy.deepcopy(d);bad[key]=value
                with self.assertRaises(c.Stop):m.authorize(s,bad,1020)
        bad=copy.deepcopy(s);bad['member']='user:debynyhan@gmail.com'
        with self.assertRaises(c.Stop):m.authorize(bad,decision(bad,1000),1020)
    def test_unapproved_template_cannot_launch(self):
        with patch.object(c,'read_receipt',side_effect=c.Stop('RECEIPT_REFERENCE')), patch.object(c,'local_bytes',return_value=b'{"scope":{}}'):
            with self.assertRaises(c.Stop):m.preflight()
    def test_preflight_integrity(self):
        s=scope();S=int(time.time());d=decision(s,S)
        raw_template=pathlib.Path(m.__file__).read_bytes();s['sourceFiles']={'fixture.py':'1'*64};s['sdkFiles']={'/fixture-sdk':'2'*64}
        d['scopeSha256']=c.digest(s); package=c.canonical({'scope':s}).encode();d['packageSha256']=c.digest(package)
        raw=c.canonical(d).encode();commit='a'*40;dh=c.digest(raw)
        bound=raw_template.replace(b'PENDING_EXACT_BR1_APPROVAL',commit.encode(),1).replace(b'PENDING_EXACT_BR1_APPROVAL',dh.encode(),1)
        def local(p,*args):
            if str(p).endswith('VALIDATION_20261203.json'):return package
            if str(p)==m.__file__:return bound
            if str(p).endswith('OPERATOR_TEMPLATE_20261203.py'):return raw_template
            return b'fixture'
        for code in ('SOURCE_DRIFT','COMMITTED_SOURCE_DRIFT','SDK_DRIFT','PASS'):
            with self.subTest(code=code):
                s['sourceFiles']={'fixture.py':c.digest(b'fixture')};s['sdkFiles']={'/fixture-sdk':c.digest(b'sdk')}
                if code=='SOURCE_DRIFT':s['sourceFiles']['fixture.py']='1'*64
                d['scopeSha256']=c.digest(s);package=c.canonical({'scope':s}).encode();d['packageSha256']=c.digest(package)
                raw=c.canonical(d).encode();dh=c.digest(raw)
                bound=raw_template.replace(b'PENDING_EXACT_BR1_APPROVAL',commit.encode(),1).replace(b'PENDING_EXACT_BR1_APPROVAL',dh.encode(),1)
                with patch.object(m,'__file__',str(HERE/'synthetic-bound.py')),patch.object(m,'COMMIT',commit),patch.object(m,'DECISION_SHA256',dh),patch.object(c,'local_bytes',side_effect=local),patch.object(c,'read_receipt',return_value=raw),patch.object(subprocess,'check_output',return_value=b'bad' if code=='COMMITTED_SOURCE_DRIFT' else b'fixture'),patch.object(pathlib.Path,'read_bytes',return_value=b'bad' if code=='SDK_DRIFT' else b'sdk'):
                    if code=='PASS':self.assertEqual(m.preflight()[2],S)
                    else:
                        with self.assertRaisesRegex(c.Stop,code):m.preflight()


class NativeTests(unittest.TestCase):
    def test_exact_native_sequence_and_single_put(self):
        f=Fake();counts={'directHttps':0,'writes':0};reservations=[]
        with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
            adapter=m.NativeRequests(TOKEN,time.time(),pathlib.Path(tmp),lambda p,v:reservations.append(p.name),{},counts)
            def http(method,url,body,headers,deadline,limit):
                name=m.ORDER[len(f.calls)]
                self.assertEqual(url,m.URLS[name]);self.assertEqual(method,'PUT' if name=='WRITE' else 'GET')
                self.assertLessEqual(deadline-time.monotonic(),30);self.assertEqual(limit,65536)
                v=f(name,json.loads(body) if body else None)
                return 200,{},json.dumps(v).encode()
            with patch.object(t,'bounded_http',side_effect=http):r=m.run_repair(adapter,NUMBER)
        self.assertEqual(r['outcome'],'REPAIR_VERIFIED');self.assertEqual(counts,{'directHttps':7,'writes':1})
        self.assertEqual(len(reservations),7);self.assertNotIn(TOKEN,json.dumps(r))
    def test_http_statuses_no_redirect_or_retry(self):
        for status in (301,302,400,401,403,404,409,412,429,500,503):
            with self.subTest(status=status):
                a=m.NativeRequests(TOKEN,time.time(),pathlib.Path('/private/tmp'),lambda *x:None,{}, {'directHttps':0,'writes':0});a.index=4
                with patch.object(t,'bounded_http',return_value=(status,{},b'PRIVATE_ERROR')) as http:
                    with self.assertRaises((c.Stop,m.WriteRejected)):a('WRITE',m.propose(base_policy()))
                    self.assertEqual(http.call_count,1)
    def test_call_order_window_and_token(self):
        a=m.NativeRequests(TOKEN,time.time()-301,pathlib.Path('/private/tmp'),lambda *x:None,{}, {'directHttps':0,'writes':0})
        with self.assertRaises(c.Stop):a('ROLE')
        a=m.NativeRequests('bad',time.time(),pathlib.Path('/private/tmp'),lambda *x:None,{}, {'directHttps':0,'writes':0})
        with self.assertRaises(c.Stop):a('ROLE')
        with self.assertRaises(c.Stop):a('WRITE',base_policy())
    def test_actual_transport_closes_and_bounds(self):
        class Response:
            code=200;headers={};closed=False
            def read(self,n):return b'x'*n
            def close(self):self.closed=True
        r=Response()
        with patch.object(m.t.urllib.request,'build_opener') as build:
            build.return_value.open.return_value=r
            with self.assertRaises(c.Stop):t.bounded_http('GET',m.URLS['ROLE'],None,{},time.monotonic()+2,limit=32)
        self.assertTrue(r.closed)
        self.assertIsNone(t.NoRedirect().redirect_request(None,None,None,None,None,None))
    def test_clock_jump_and_call_replay(self):
        a=m.NativeRequests(TOKEN,time.time(),pathlib.Path('/private/tmp'),lambda *x:None,{}, {'directHttps':0,'writes':0})
        with patch.object(time,'time',return_value=a.wall-1):
            with self.assertRaises(c.Stop):a('ROLE')
        with patch.object(time,'time',return_value=a.wall+10):
            with self.assertRaises(c.Stop):a('ROLE')
        with patch.object(t,'bounded_http',return_value=(200,{},b'{}')):
            a('ROLE')
            with self.assertRaises(c.Stop):a('ROLE')


class ClosureTests(unittest.TestCase):
    def test_current_committed_source_and_sdk_pins(self):
        s=json.loads((m.G/'APP013_P08_SA1_BP2_SCOPE_20261203.json').read_text())
        self.assertEqual(s['sourceCommit'],'e01ef47a39204acd8c232053b97d0a5e73fc2710')
        for name,h in s['sourceFiles'].items():
            self.assertEqual(c.digest(c.local_bytes(m.B/name)),h,name)
            raw=subprocess.check_output(['/usr/bin/git','show',s['sourceCommit']+':'+name],cwd=m.B,timeout=5)
            self.assertEqual(c.digest(raw),h,name)
        for name,h in s['sdkFiles'].items():self.assertEqual(c.digest(pathlib.Path(name).read_bytes()),h,name)
        runtime={str(pathlib.Path(mod.__file__).resolve().relative_to(m.B)) for mod in tuple(sys.modules.values())
                 if getattr(mod,'__file__',None) and str(pathlib.Path(mod.__file__).resolve()).startswith(str(m.B)+'/') and
                 pathlib.Path(mod.__file__).suffix=='.py' and not pathlib.Path(mod.__file__).name.startswith('test_')}
        self.assertLessEqual(runtime,set(s['sourceFiles']))


class EntryCleanupTests(unittest.TestCase):
    def run_entry(self, *, failure=None, full=False):
        s=scope();S=int(time.time());d=decision(s,S)
        tmp=tempfile.TemporaryDirectory(dir='/private/tmp');self.addCleanup(tmp.cleanup)
        root=pathlib.Path(tmp.name)/'owned';out=io.StringIO();f=Fake()
        full_context=contextlib.ExitStack()
        if full:
            pins=json.loads((m.G/'APP013_P08_SA1_BP2_SCOPE_20261203.json').read_text())
            s['sourceFiles']=pins['sourceFiles'];s['sdkFiles']=pins['sdkFiles'];d['scopeSha256']=c.digest(s)
            package=c.canonical({'scope':s}).encode();d['packageSha256']=c.digest(package)
            raw=c.canonical(d).encode();commit='b'*40;digest=c.digest(raw)
            template=pathlib.Path(m.__file__).read_bytes();g=pathlib.Path(tmp.name)/'governance';g.mkdir()
            (g/(m.PREFIX+'VALIDATION_20261203.json')).write_bytes(package)
            (g/(m.PREFIX+'OPERATOR_TEMPLATE_20261203.py')).write_bytes(template)
            bound=g/'bound.py';bound.write_bytes(template.replace(b'PENDING_EXACT_BR1_APPROVAL',commit.encode(),1).replace(b'PENDING_EXACT_BR1_APPROVAL',digest.encode(),1))
            for obj,key,value in [(m,'G',g),(m,'__file__',str(bound)),(m,'COMMIT',commit),(m,'DECISION_SHA256',digest)]:full_context.enter_context(patch.object(obj,key,value))
            full_context.enter_context(patch.object(c,'read_receipt',return_value=raw))
        acl=t.load('p08-narrow-access-check-local-20261101/source/access_check.py','br1_config')
        restore=t.load('p08-restoration-local-20261028/source/restore.py','br1_environment')
        real_load=t.load
        def loader(path,name):
            if name=='br1_config':return acl
            if name=='br1_environment':return restore
            return real_load(path,name)
        def process(argv,*args,**kwargs):
            if argv==m.PROJECT_ARGV:return json.dumps({'projectId':'signmons','lifecycleState':'ACTIVE','projectNumber':NUMBER}).encode()
            self.assertEqual(argv,m.TOKEN_ARGV)
            return TOKEN.encode()
        def http(method,url,body,headers,deadline,limit):
            name=m.ORDER[len(f.calls)]
            if failure==name:raise KeyboardInterrupt()
            value=f(name,json.loads(body) if body else None)
            return 200,{},json.dumps(value).encode()
        admission=contextlib.nullcontext() if full else patch.object(m,'preflight',return_value=(s,d,S))
        with full_context,admission,patch.object(m,'root_for',return_value=root),patch.object(sys,'argv',['operator']),patch.object(t,'load',side_effect=loader),patch.object(acl,'config_snapshot',return_value='inert'),patch.object(restore,'local_environment_gate',return_value=None),patch.object(t,'owned_process',side_effect=process),patch.object(t,'bounded_http',side_effect=http),contextlib.redirect_stdout(out):m.main()
        result=json.loads(out.getvalue());self.assertNotIn(TOKEN,out.getvalue());self.assertNotIn('other@example',out.getvalue())
        return s,d,S,root,result
    def test_full_source_bound_entry(self):
        s,d,S,root,r=self.run_entry(full=True)
        self.assertEqual(r['category'],'REPAIR_VERIFIED');self.assertEqual(r['directHttps'],7);self.assertEqual(r['writes'],1)
    def test_actual_entry_and_independent_purge(self):
        s,d,S,root,r=self.run_entry();self.assertEqual(r['category'],'REPAIR_VERIFIED');self.assertTrue(r['configurationUnchanged'])
        with patch.object(m,'root_for',return_value=root),patch.object(time,'time',return_value=S+340):
            close=m.purge(s,d,worker_exited=True)
        self.assertTrue(close['rootAbsent']);self.assertFalse(root.exists())
    def test_interrupt_retains_unknown_and_cleans(self):
        s,d,S,root,r=self.run_entry(failure='WRITE');self.assertEqual(r['category'],'MUTATION_OUTCOME_UNKNOWN');self.assertEqual(r['writes'],1)
        with patch.object(m,'root_for',return_value=root),patch.object(time,'time',return_value=S+340):self.assertTrue(m.purge(s,d,worker_exited=True)['rootAbsent'])
    def test_purge_refuses_early_or_unconfirmed_exit(self):
        s,d,S,root,r=self.run_entry()
        for now,exited in [(S+100,True),(S+340,False),(S+480,True)]:
            with self.subTest(now=now,exited=exited),patch.object(m,'root_for',return_value=root),patch.object(time,'time',return_value=now):
                with self.assertRaises(c.Stop):m.purge(s,d,worker_exited=exited)
                self.assertTrue(root.exists())
    def test_purge_refuses_unknown_file_symlink_and_bad_binding(self):
        for bad in ('extra','symlink','binding'):
            with self.subTest(bad=bad):
                s,d,S,root,r=self.run_entry()
                if bad=='extra':(root/'unowned').write_text('preserve')
                if bad=='symlink':(root/'result.json').unlink();(root/'result.json').symlink_to(root/'attempt.json')
                if bad=='binding':(root/'attempt.json').write_text('{}')
                with patch.object(m,'root_for',return_value=root),patch.object(time,'time',return_value=S+340):
                    with self.assertRaises(c.Stop):m.purge(s,d,worker_exited=True)
                self.assertTrue(root.exists())
    def test_lock_and_duplicate_admission(self):
        s,d,S,root,r=self.run_entry()
        with self.assertRaises(FileExistsError):root.mkdir(mode=0o700)
        fd=os.open(root/'entry.lock',os.O_WRONLY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            with patch.object(m,'root_for',return_value=root),patch.object(time,'time',return_value=S+340):
                with self.assertRaises(BlockingIOError):m.purge(s,d,worker_exited=True)
        finally:os.close(fd)
    def test_result_rejects_untrusted_fields(self):
        s,d,S,root,r=self.run_entry();r['rawPolicy']='private'
        with self.assertRaises(c.Stop):m.validate_result(r,m.proof_for(s,d))


def load_tests(loader, tests, pattern):
    import test_release
    tests.addTests(loader.loadTestsFromTestCase(test_release.ProcessTests))
    return tests


if __name__=='__main__':
    with patch.object(sys,'executable',PYTHON):unittest.main(verbosity=2)
