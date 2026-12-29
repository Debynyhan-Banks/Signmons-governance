"""One decision at a time in a disposable synthetic Git history. No external entry."""
from contextlib import contextmanager, ExitStack
from copy import deepcopy
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import supervised_entry as s
import reviewed_sources as sources
import local_native
from supervised_entry import a, h, need, digest, encode, previous, records, supervisor
from operator_history import Snapshot
from integrated_records import TRIPLE, FINAL, _build
from test_attended_operator import O
from test_corrected_credential import sample as credential
from test_corrected_renewal import sample as renewal

BASE = '8c1a0003c02dd3349eb4e6e0496ac914655bdcc6'
SUPERVISED = 'a85095860fe1b78f60252c8fbc8193c021878af764c7f09a74799776bc863019'
LOCAL = ('local_operator.py','operator_history.py','local_native.py')
NS = a.clock.NS
RESERVE = 5
ANSWER = 'MISSING PERMITS PERMITS COMPLETE_ALLOW_DENY_NO_CONFLICT VERIFIED'


def ms(start):
    return (time.monotonic_ns()-start+999999)//1000000


class Sources:
    """Validate the review chain once, recheck its files around every stage."""
    def __init__(self):
        self.head = a.git('rev-parse','HEAD')
        need(BASE in a.git('rev-list','--first-parent','HEAD').decode().splitlines(),'BASE')
        paths = a.git('ls-tree','-rz','--name-only',BASE,'--',HERE.name)
        self.paths = [p for p in paths.decode().split('\0') if p.endswith(('.py','.json'))]
        self.local = self._local()
        self.verify()
        need(digest(s.OUTPUT.read_bytes())==SUPERVISED and
             s.OUTPUT.read_bytes()==a.prior.op.planner.encode(s.manifest()),'SUPERVISOR')

    def _local(self):
        return [digest((HERE/name).read_bytes()) for name in LOCAL]

    def verify(self):
        need(a.git('branch','--show-current').decode().strip()==a.BRANCH
             and self.head==a.git('rev-parse','HEAD') and self._local()==self.local,'SOURCE_CHANGED')
        read = s._reader(HERE.parent,BASE)
        for path in self.paths:
            name = Path(path).name
            if name in (*s.FILES[:2],s.activation.FILES[0],s.access.FILES[0],'operational_renewal.py'):
                sources.historical(name)
            else:
                read(path)
        s.N._checkout(s.N.ROOT,s.N.COMMIT)


class History:
    """Publish complete fixture groups to a fresh private repo with no remotes."""
    def __init__(self,root):
        need(isinstance(root,Path) and root.parent==Path('/private/tmp') and
             root.name.startswith('signmons-operator-') and h.identity(root) and not any(root.iterdir()),
             'FRESH_HISTORY')
        self.root,self.owner = root,h.identity(root)
        self.snap = None
        self.paths = []
        self.calls = 0
        self._git('init','--template=','-b','synthetic')
        self.review = self._commit({'README':b'SYNTHETIC ONLY. All approvals and results are fixtures.\n'})
        self.snap = Snapshot(root,self.review,self.review,[])
        need(self.snap.branch==b'# branch.head synthetic','BRANCH')

    def _git(self,*args):
        self.calls += 1
        env = dict(s.N.ENV,HOME=str(self.root),GIT_AUTHOR_NAME='Synthetic',GIT_COMMITTER_NAME='Synthetic',
                   GIT_AUTHOR_EMAIL='fixture@example.invalid',GIT_COMMITTER_EMAIL='fixture@example.invalid',
                   GIT_DIR=str(self.root/'.git'),GIT_WORK_TREE=str(self.root))
        return subprocess.run(['/usr/bin/git','--no-replace-objects','-c','core.hooksPath=/dev/null',
                               '-c','core.fsmonitor=false',*args],cwd=self.root,env=env,timeout=5,
                              input=b'',check=True,capture_output=True).stdout

    def _commit(self,files):
        need(self.owner==h.identity(self.root),'GIT_OWNER')
        with h._directory(self.root,True) as fd:
            for path,data in files.items():
                h._write(fd,path,data)
        self._git('add','--',*files)
        self._git('commit','-qm','Synthetic only','--no-gpg-sign')
        return a.revision(self._git('rev-parse','HEAD').decode().strip())

    def publish(self,sid,name,rows,kinds):
        need(set(rows)==set(kinds),'INCOMPLETE')
        before = self.snap
        before.verify()
        files = {a.filename(sid,name,k):encode(rows[k]) for k in kinds}
        head = self._commit(files)
        self.paths.extend(files)
        snap = Snapshot(self.root,self.review,head,self.paths)
        need(snap.branch==before.branch and snap.line[1:]==before.line,'COMMIT_ORDER')
        refs = {}
        for kind,path in zip(kinds,files):
            ref = snap.ref(path)
            need(ref['commit']==head and snap.read(ref,path,before.head)==files[path],'READBACK')
            refs[kind.lower()] = ref
        self.calls += before.git_calls
        self.snap = snap
        return refs

    def count(self):
        return self.calls+self.snap.git_calls


class Budget:
    """Count real elapsed time from before recording. Never extend a deadline."""
    def __init__(self):
        self.mono,self.wall = time.monotonic_ns(),time.time_ns()

    def remaining(self,reserve=0):
        mono,wall = time.monotonic_ns()-self.mono,time.time_ns()-self.wall
        need(min(mono,wall)>=0 and abs(mono-wall)<=2*NS,'CLOCK')
        left = (60-reserve)*NS-max(mono,wall)
        need(left>0,'TIMEOUT')
        return left

    def second(self,w):
        need(w['stop']==w['start']+60 and w['start']==w['recorded'],'POLICY_WINDOW')
        return w['start']+(60*NS-self.remaining())//NS


def choice_line(name,raw):
    need(raw==('simulate '+name+'\n').encode(),'CHOICE_LINE')
    return raw[:-1].decode('ascii')


def observation(budget,request,delay):
    # The sole manual input is a fresh, bounded terminal line after reservation.
    # The deterministic simulator exercises the same parser and deadline.
    challenge = os.urandom(8).hex()
    if delay is None:
        fd = sys.stdin.fileno()
        need(os.isatty(fd) and not select.select([fd],[],[],0)[0],'TERMINAL')
        print('Synthetic only. Do not contact a provider. Fixture request',json.dumps(request),
              '\nType the challenge then the five simulated findings\n'+challenge,flush=True)
        need(select.select([fd],[],[],budget.remaining(RESERVE)/NS)[0],'TIMEOUT')
        raw = os.read(fd,257)
    else:
        need(type(delay) in (int,float) and 0<=delay<budget.remaining(RESERVE)/NS,'TIMEOUT')
        time.sleep(delay)
        raw = (challenge+' '+ANSWER+'\n').encode()
    budget.remaining(RESERVE)
    return parse(raw,challenge)


def parse(raw,challenge):
    need(type(raw) is bytes and len(raw)<=256 and raw.endswith(b'\n') and raw.count(b'\n')==1,'LINE')
    fields = raw[:-1].decode('ascii').split(' ')
    need(len(fields)==6 and fields[0]==challenge and fields[-1]=='VERIFIED','FINDING')
    return dict(allow=fields[1],deny=fields[2],boundary=fields[3],visibility=fields[4],
                cleanupAuthorityReviewed=True)


def policy(local,task,budget,delay,metrics):
    b,w = task['binding'],task['window']
    folder = local.base/('signmons-attended-'+b['session'])/b['operationId']
    h.identity(folder.parent)
    folder.mkdir(mode=0o700)
    request = records.access.route(b,w,task['plan'],'forward',None,packet=task['packet']).args[0]['request']
    ticks = records._ticks(task,'forward',budget.second(w))
    records._clocked_recovery(ticks).reserve(folder,b,local.key)
    metrics['observationAvailableMs'] = budget.remaining(RESERVE)//1000000
    start = time.monotonic_ns()
    finding = observation(budget,request,delay)
    metrics['observationMs'] = ms(start)
    result = {k:b[k] for k in ('operationId','decisionCommit','decisionSha256','scopeSha256')}
    result.update({k:request[k] for k in ('principal','resource','permission','qualificationSha256')})
    result.update(finding,execution='EXTERNAL',status='POLICY_VERIFIED',completedAt=a.stamp(budget.second(w)))
    checked = records._inspect(folder,task,local.key,result)
    budget.remaining(RESERVE)
    return dict(checked,execution=records.LOCAL),dict(RESULT=result)


def access(local,i,task,prior,reader):
    b = task['binding']
    obs = (credential,renewal)[i](previous.route(task,'forward'))
    times = [O+n for n in ([1,61,64,64,72] if i==0 else [361])]
    proof = previous.verify_pair_stage(local.access_base,task,local.key,obs,times,O+(150,1418)[i],
            prior.get('credential'),records=reader,packet=task['packet'],inputs=local.inputs)
    rows = {k:dict(local.reader.data[a.filename(b['session'],b['name'],k)],
                   decisionCommit=b['decisionCommit']) for k in FINAL[b['name']]}
    rows['PURGE']['resultSha256'] = digest(rows['RESULT'])
    need(all(proof[k.lower()+'Sha256']==digest(row) for k,row in rows.items()),'ACCESS_PROOF')
    return proof,rows


class Operator:
    def __init__(self,roots,delay):
        self.closed = True
        self.sources = Sources()
        self.inputs = a.load_inputs()
        self.pins = digest(self.inputs[:3])
        self.local = s.Local(*roots[:2],self.inputs)
        self.repo = History(roots[2])
        fixture = self.local.reader
        self.sid = fixture.session
        self.setup = dict(fixture.data[fixture.packet['setup']['path']],review=self.repo.review)
        ref = self.repo.publish(self.sid,'SESSION',dict(REVIEW=self.setup),('REVIEW',))
        self.packet = dict(session=self.sid,setup=ref['review'],stages=[])
        self.groups,self.metrics = [],{}
        self.link = None
        self.closed,self.delay,self.complete = False,delay,False

    def _read(self,ref,name,kind,after):
        return h._object(self.repo.snap.read(ref,a.filename(self.sid,name,kind),after))

    def _decision(self,i,name):
        rows = {k:deepcopy(self.local.reader.data[a.filename(self.sid,name,k)]) for k in TRIPLE}
        approval = rows['APPROVAL']
        prior = self.packet['stages'][-1] if i else None
        if name=='BUILD':
            approval['window']['prior'] = records.access._timestamp(
                self._read(prior['result'],'policy','RESULT',prior['decision']['commit'])['completedAt'])
            q = self.packet['stages'][2]
            receipt = self._read(q['receipt'],'BUILD_QUALIFY','RECEIPT',q['decision']['commit'])
            plan = a.scope(self.inputs,self.setup,name,approval['window'],(q['receipt'],receipt))
            for row in rows.values():
                row['scopeSha256'] = digest({k:v for k,v in plan.items() if k!='decision'})
        approval.update(review=self.repo.review,sessionSha256=digest(self.setup),
                        priorEvidenceSha256=digest(prior),decisionSha256=digest(rows['DECISION']))
        refs = self.repo.publish(self.sid,name,rows,TRIPLE)
        self.packet['stages'].append(refs)
        return s._task(self.repo.snap,deepcopy(self.packet),self.inputs)

    def _validate(self,task,rows):
        b,w,p = task['binding'],task['window'],task['plan']
        name = b['name']
        need(set(rows)==set(FINAL[name]),'PARTIAL')
        if name=='BUILD':
            _build(p,b,w,rows,self.inputs[3].c)
        else:
            packet = task['packet']
            ref = packet['stages'][-1]['decision']
            body = self._read(ref,name,'DECISION',packet['setup']['commit'])
            a.completion(name,p,ref,body,w,rows['RESULT'],rows.get('PURGE'),self.inputs[0],self.inputs[3].c)
            if name=='BUILD_QUALIFY':
                a.exact(rows['RECEIPT'],rows['RESULT']['receipt'],'QUALIFICATION_RECEIPT')
            if name=='policy':
                need(rows['RESULT']['qualificationSha256']==packet['stages'][2]['receipt']['sha256'],'TARGET')

    def replay(self):
        self.local._check()
        self.repo.snap.verify()
        link,proofs = None,{}
        need(len(self.groups)==len(self.packet['stages']),'INCOMPLETE')
        for i,(task,expected) in enumerate(self.groups):
            name = a.ORDER[i]
            b = task['binding']
            link,ev = records.verify(self.local.base,task,self.local.key,link)
            refs = self.packet['stages'][i]
            triple = task['packet']['stages'][i]
            need(link==expected and name==b['name'] and refs==dict(triple,**ev['refs'])
                 and task['packet']==dict(self.packet,stages=self.packet['stages'][:i]+[triple]),'LINEAGE')
            rows = {k:self._read(refs[k.lower()],name,k,b['decisionCommit']) for k in FINAL[name]}
            need(digest(rows)==ev['rowsSha256'],'GROUP_BYTES')
            self._validate(task,rows)
            proof = proofs[name] = ev['proof']
            if name in a.NATIVE:
                # Keep fixture proof identity distinct from disposable Git identity.
                ft = self.local.tasks[i]
                self.local._validate(i,dict(ev,bindingSha256=digest(ft['binding']),
                    decision=ft['binding']['decisionSha256'],completion=list(FINAL[name])))
            else:
                base = self.local.base if name=='policy' else self.local.access_base
                folder = base/('signmons-attended-'+self.sid)/b['operationId']
                supervisor._sealed(folder,b,self.local.key,task['window'])
                need(proof['resultSha256']==digest(rows['RESULT']),'RESULT_PROOF')
                if name!='policy':
                    root = base/Path(previous.route(task,'purge')['root']).name
                    need(proof['purgeSha256']==digest(rows['PURGE']) and not os.path.lexists(root),'PURGE_PROOF')
        need(link==self.link,'LINK')
        return proofs

    def step(self,name,decision):
        start = time.monotonic_ns()
        budget = Budget()
        with h._directory(self.local.base/'supervisor',True) as fd:
            need(not self.closed,'CLOSED')
            self.closed = True
            i = len(self.groups)
            need(i<len(a.ORDER) and a.ORDER[i]==name and decision=='simulate '+name,'CHOICE')
            calls = self.repo.count()
            metrics = self.metrics[name] = {}
            self.sources.verify()
            fresh = a.load_inputs()
            need(digest(fresh[:3])==self.pins==digest(self.inputs[:3]),'PINS')
            metrics['sourceMs'] = ms(start)
            prior = self.replay()
            task = self._decision(i,name)
            h._write(fd,name,encode(dict(taskSha256=digest(task),execution=records.LOCAL)))
            metrics['throughDecisionMs'] = ms(start)
            # Also stop slow local setup before starting a virtual worker. These
            # are conservative local caps, not predictions of provider latency.
            budget.remaining()
            if name=='policy':
                proof,rows = policy(self.local,task,budget,self.delay,metrics)
            elif name in a.NATIVE:
                if name=='BUILD':
                    then = time.monotonic_ns()
                    archive = self.inputs[4].reconstruct(repo=s.N.ROOT)
                    need(archive==self.local.archive,'ARCHIVE')
                    self.local.archive = archive
                    metrics['archiveMs'] = ms(then)
                q = None if i==2 else prior['BUILD_QUALIFY']['qualification']
                budget.remaining()
                proof,rows = local_native.run(self.local,i,task,q)
                metrics.update(phaseMs=proof['phaseElapsedMs'],handoffMs=proof['handoffElapsedMs'])
            else:
                proof,rows = access(self.local,i,task,prior,self.repo.snap)
            then = time.monotonic_ns()
            self._validate(task,rows)
            self.sources.verify()
            if name=='policy':
                budget.remaining()
            refs = self.repo.publish(self.sid,name,rows,FINAL[name])
            self.packet['stages'][-1].update(refs)
            evidence = dict(execution=records.LOCAL,externalActionAuthorized=False,
                            proof=proof,refs=refs,rowsSha256=digest(rows))
            self.link = records.publish(self.local.base,task,self.local.key,evidence,self.link)
            self.groups.append((task,self.link))
            self.replay()
            metrics.update(publicationMs=ms(then),gitCalls=self.repo.count()-calls,elapsedMs=ms(start))
            if name=='policy':
                metrics['remainingMs'] = budget.remaining()//1000000
        self.closed = self.complete = i==len(a.ORDER)-1

    def finish(self):
        need(self.complete and self.closed and len(self.groups)==5 and len(self.repo.paths)==27,'INCOMPLETE')
        self.sources.verify()
        proofs = self.replay()
        need(proofs['BUILD']['simulatedSubmissions']==1 and len(self.repo.snap.line)==12,'TERMINAL')
        return dict(execution=records.LOCAL,release='DISABLED',status='HOLD',
                    externalActionAuthorized=False,providerCalls=0,approvedSpendUsd=0,
                    authentication='AUTH_OUTCOME_UNKNOWN',stages=self.metrics,records=27,
                    simulatedSubmissions=1,groups=5,terminalReadback=True,historyGitCalls=self.repo.count())


@contextmanager
def disposable(delay=0):
    roots = []
    try:
        with ExitStack() as stack:
            for name in ('operation','corrected','operator'):
                folder = stack.enter_context(tempfile.TemporaryDirectory(prefix='signmons-'+name+'-',dir='/private/tmp'))
                roots.append(Path(folder))
            op = Operator(roots,delay)
            try:
                yield op
            finally:
                op.closed = True
                op.local.key = None
    finally:
        need(not any(os.path.lexists(p) for p in roots),'RESIDUAL')


def main(args):
    need(args in (['--synthetic'],['--interactive']) and sys.flags.isolated and
         sys.dont_write_bytecode and __debug__,'SYNTHETIC_ONLY')
    os.environ.clear()
    os.environ.update(s.N.ENV)
    os.umask(0o077)
    manual = args==['--interactive']
    start = time.monotonic_ns()
    with disposable(None if manual else 29) as op:
        setup = ms(start)
        for name in a.ORDER:
            choice = 'simulate '+name
            if manual:
                need(os.isatty(0) and not select.select([0],[],[],0)[0],'TERMINAL')
                print('Synthetic only. Enter',choice,'to continue',flush=True)
                choice = choice_line(name,os.read(0,80))
            op.step(name,choice)
        result = op.finish()
        cleanup = time.monotonic_ns()
    print(json.dumps(dict(result,setupMs=setup,disposalMs=ms(cleanup),elapsedMs=ms(start),
                          disposableRootsAbsent=True),sort_keys=True))


if __name__=='__main__':
    main(sys.argv[1:])
