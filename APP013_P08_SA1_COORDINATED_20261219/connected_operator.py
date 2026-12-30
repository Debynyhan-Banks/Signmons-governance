"""Attended operator wiring. Live stages require separate in-person decisions.

--check only reads public source and Git metadata. There is no CLI fixture,
key, response file, stage selector, recovery switch or release override.
"""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import select
import sys
import time
from uuid import uuid4

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
    # The reader and the CLI must use the same guarded Operator class.
    sys.modules['connected_operator'] = sys.modules[__name__]

import build_reserve
import attended_activation as gate
import reviewed_sources as sources
import connected_decision as decision
from focused_history import FOCUSED, History
import supervised_entry as s
from supervised_entry import a, h, supervisor, digest, encode, need
from integrated_records import FINAL, _build

BASE = '8fd482dcaded2bf749048aba233fd03d13652aca'
TMP = Path('/private/tmp')
NS = a.clock.NS
FILES = ('connected_operator.py','connected_decision.py','focused_history.py','operator_history.py')
SUPERVISED = 'a85095860fe1b78f60252c8fbc8193c021878af764c7f09a74799776bc863019'


def _policy_reader():
    """Load the exact sibling modules only after the focused source check."""
    folder = HERE.parent/sources.POLICY_DIR
    previous = sys.path[:]
    try:
        sys.path.insert(0,str(folder))
        import policy_review as reader
        import policy_source as source
    finally:
        sys.path[:] = previous
    for module in (reader,reader.explanation,reader.qualification,reader.compatibility,source):
        need(Path(module.__file__).resolve()==folder/(module.__name__+'.py'),'POLICY_SOURCE')
    need(reader.op is sys.modules[__name__],'OPERATOR_SOURCE')
    need(source is reader.policy_source and source.URL==reader.ENDPOINT
         and source.MASK==digest(reader.explanation.FIELDS.encode()),'POLICY_READER')
    return reader


def check_sources(review):
    """Bind both the original source chain and the reviewed connection."""
    need(HERE.parent==FOCUSED and a.git('rev-parse','HEAD').strip()==a.revision(review).encode()
         and a.git('rev-parse','origin/'+a.BRANCH).strip()==review.encode(),'REVIEW_HEAD')
    sources.verify(review,initial=True)
    reader = a.Records(review)
    need(BASE in reader.line[1:] and reader.head==review,'ANCESTRY')
    read = s._reader(FOCUSED,review)
    prior = s._reader(FOCUSED,BASE)
    for name in (*s.FILES,*s.access.FILES,*s.FIXTURES,s.OUTPUT.name,'operator_history.py'):
        path = HERE.name+'/'+name
        if name in ('supervised_entry.py','supervised_native.py','operational_access.py','operational_renewal.py'):
            need(read(path)==sources.compare(name),'SUPERVISOR_SOURCE')
        else:
            need(read(path)==prior(path),'SUPERVISOR_SOURCE')
    for name in FILES:
        read(HERE.name+'/'+name)
    need(digest(s.OUTPUT.read_bytes())==SUPERVISED and
         s.OUTPUT.read_bytes()==a.prior.op.planner.encode(s.manifest()),'SUPERVISOR')
    import build_policy
    reader = _policy_reader()
    need(build_policy.contract() == (reader.explanation, reader.policy_source), 'BUILD_POLICY_READER')
    inputs = a.load_inputs()
    # Confirm the receipt and expired predecessor before offering attendance.
    decision.predecessor(inputs[0],time.time_ns()//NS,())
    return inputs


def terminal(message,limit):
    fd = sys.stdin.fileno()
    need(os.isatty(fd) and os.isatty(sys.stdout.fileno())
         and not select.select([fd],[],[],0)[0],'TERMINAL')
    print(message,flush=True)
    wait = limit()
    need(wait>0 and select.select([fd],[],[],wait)[0],'TIMEOUT')
    blocking = os.get_blocking(fd)
    try:
        os.set_blocking(fd,False)
        raw = os.read(fd,257)
    finally:
        os.set_blocking(fd,blocking)
    need(len(raw)<=256 and raw.endswith(b'\n') and raw.count(b'\n')==1
         and not select.select([fd],[],[],0)[0] and limit()>0,'ONE_LINE')
    return raw[:-1].decode('ascii')


@contextmanager
def exclusive(directory):
    """Separate from the supervisor's private directory and Git writer lock."""
    fd = os.open(directory,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        need(os.path.samestat(os.fstat(fd),directory.lstat()),'LOCK_DIRECTORY')
        yield
    finally:
        os.close(fd)


def session_record(review,summary):
    return dict(owner=a.OWNER,review=a.revision(review),session=str(uuid4()),
                operations={name:str(uuid4()) for name in a.ORDER},
                reviewSha256=summary['reviewSha256'],toolCommit=summary['toolCommit'],
                applicationSource=summary['applicationSource'],externalActionAuthorized=False,
                packageSha256=digest(a.modules()))


def _window(task):
    w = task['window']
    return w['recorded']*NS,task['recordedNs']


def _limits(anchor,previous):
    wall,mono = decision._sample()
    projected = anchor[0]+mono-anchor[1]
    need(wall>=previous[0] and mono>=previous[1] and abs(wall-projected)<=2*NS,'CLOCK')
    return (wall,mono),min(wall,projected),max(wall,projected)


def _wait(anchor,first,stop):
    previous = anchor
    while True:
        previous,low,high = _limits(anchor,previous)
        need(high<stop*NS,'EXPIRED')
        if low>=first*NS:
            return
        time.sleep(min(1,(first*NS-low)/NS))


def _deadline(task,done=None):
    w = task['window']
    anchor = _window(task)
    now,_,high = _limits(anchor,anchor)
    end = min(w['purgeEnd'],w['attendedUntil'])
    if w['name'] in s.access.STAGES:
        end = min(end,w['cleanupEnd'])
    # Evidence cannot claim a future wall time. Monotonic time can lag the
    # rounded recording second, so use the stricter clock only for expiry.
    need(high<end*NS and (done is None or done*NS<=now[0]),'LATE_OR_FUTURE')


ACTIONS = {
    'credential':'Refresh owner credentials once with reviewed SDK retry, cache check and local cleanup.',
    'renewal':'Replace the expired conditional IAM grant once, verify it and clean up. No role change.',
    'BUILD_QUALIFY':'Read the reviewed Build prerequisites once and verify local cleanup. No Build.',
    'policy':'Check the policy and same-session cleanup evidence automatically after the claim.',
    'BUILD':'Authorize the reviewed temporary grants, refresh, upload, one Build, independent verification '
            'and cleanup. USD 1 allowance. Uncertain writes and retained resource costs remain possible.'
}


def _confirm(shown):
    def remaining():
        anchor = shown['issuedNs'],shown['issuedMonotonicNs']
        _,_,high = _limits(anchor,anchor)
        until = min(anchor[0]+shown['promptValidSeconds']*NS,
                    (shown['latestRecorded']+1)*NS if shown['latestRecorded'] is not None else 2**63)
        return (until-high)/NS
    message = ('Review this one action with '+a.OWNER+'. Confirm the reviewed request, attendance and no overlap.\n'
               +ACTIONS[shown['stage']]+'\n'+decision.describe(shown)
               +'\nOnly the present owner may enter '+decision.reply(shown)+'. Any other answer stops.')
    return terminal(message,remaining)


def _validate(task,rows,history,inputs):
    b,w,p = task['binding'],task['window'],task['plan']
    name = b['name']
    need(set(rows)==set(FINAL[name]),'INCOMPLETE')
    if name=='BUILD':
        done = _build(p,b,w,rows,inputs[3].c)
        build_reserve.primary_exit(w,s.access.access._timestamp(rows['RESULT']['completedAt']))
        return done
    ref = task['packet']['stages'][-1]['decision']
    body = h._object(history.read(ref,a.filename(b['session'],name,'DECISION'),history.review))
    done = a.completion(name,p,ref,body,w,rows['RESULT'],rows.get('PURGE'),inputs[0],inputs[3].c)
    if name=='BUILD_QUALIFY':
        a.exact(rows['RECEIPT'],rows['RESULT']['receipt'],'QUALIFICATION_RECEIPT')
    if name=='policy':
        need(rows['RESULT']['qualificationSha256']==task['packet']['stages'][2]['receipt']['sha256'],'TARGET')
    return done


class Operator:
    """One process keeps the handoff key. Any incomplete transition is terminal."""
    def __init__(self,history,session,inputs,base):
        if history.root==FOCUSED:
            s.require_dispatch()
            need(base==TMP,'BASE')
        else:
            need(base.parent==TMP and base.name.startswith('signmons-connection-test-')
                 and h.identity(base) and not any(base.iterdir()),'DISPOSABLE_ONLY')
        a.check_session(session,history.review,inputs[1])
        need(history.sid==session['session'] and len(history.line)==1,'NEW_SESSION')
        self.session,self.history,self.inputs = session,history,inputs
        self.base = base
        self.folder = base/('signmons-attended-'+history.sid)
        need(not os.path.lexists(self.folder),'CONSUMED')
        self.pin = digest([session,inputs[:3]])
        self.key = os.urandom(32)
        self.completed = []
        self.chain = digest(self.completed)
        self.verified = False
        self.stopped = True
        history.publish('SESSION',{a.filename(history.sid,'SESSION','REVIEW'):encode(session)})
        self.stopped = False

    def _source(self):
        self.history.verify()
        need(self.chain==digest(self.completed),'HISTORY_DRIFT')
        need(digest([self.session,self.inputs[:3]])==self.pin,'PIN_DRIFT')
        if self.history.root==FOCUSED:
            sources.verify(self.history.review)
            read = s._reader(FOCUSED,self.history.review)
            for name in (*FILES,*s.FILES,*s.access.FILES,s.OUTPUT.name):
                read(HERE.name+'/'+name)
            s.N._checkout(s.N.ROOT,s.N.COMMIT)

    def _evidence(self,task,link,bundle):
        b = task['binding']
        name = b['name']
        group = s._group(self.session,name,bundle)
        expected = dict(session=digest(self.session),previous=link,stage=name,
                        decision=task['packet']['stages'][-1]['decision'],rows=group)
        with h._directory(self.folder,True) as fd:
            raw = h._read(fd,'evidence-'+b['operationId'])
            need(h.hmac.compare_digest(h.hmac.digest(self.key,raw[32:],'sha256'),raw[:32])
                 and raw[32:]==encode(expected),'OUTBOX_AUTH')
            sealed = supervisor._sealed(self.folder/b['operationId'],b,self.key,task['window'])
        if name!='policy':
            prefix = {'BUILD_QUALIFY':'signmons-sa1-build-qualify-','BUILD':'signmons-sa1-build-',
                      **supervisor.worker.access.PREFIX}[name]
            root = self.base/(prefix+b['operationId'])
            need(not os.path.lexists(root) and sealed[h.PURGE]['path']==digest(str(root)),'ROOT_REMAINS')
        rows = {k:group[a.filename(self.history.sid,name,k)] for k in FINAL[name]}
        return digest(raw),_validate(task,rows,self.history,self.inputs),rows

    def _replay(self):
        self._source()
        link = prior = previous = qualification = None
        for i,(task,refs,expected) in enumerate(self.completed):
            name = a.ORDER[i]
            need(name==task['binding']['name'] and refs['decision']['commit']==task['binding']['decisionCommit']
                 and all(ref==self.history.ref(ref['path']) for ref in refs.values()),'STAGE_DRIFT')
            bundle = {}
            for kind in FINAL[name]:
                ref = refs[kind.lower()]
                bundle[ref['path']] = self.history.read(ref,a.filename(self.history.sid,name,kind),
                                                       refs['decision']['commit'])
            link,prior,rows = self._evidence(task,link,bundle)
            need(link==expected,'EVIDENCE_DRIFT')
            if name=='BUILD_QUALIFY':
                qualification = refs['receipt'],rows['RECEIPT']
            previous = refs
        return previous,prior,qualification,link

    def _policy(self,task):
        """Interpret one fresh reply after the owner's decision. No questionnaire."""
        if self.base==TMP:
            s.require_dispatch()
            gate.match(self.session,task,self.key)
        b,w = task['binding'],task['window']
        need(b['name']=='policy' and b['session']==self.history.sid,'POLICY_ONLY')
        a.clock.check('policy',w,w['recorded'],task['recordedNs'],'forward')
        findings,when = _policy_reader().observe(self,task)
        folder = self.folder/b['operationId']
        request = s.records.access.route(b,w,task['plan'],'forward',None,
                                         packet=task['packet']).args[0]['request']
        result = {k:b[k] for k in ('operationId','decisionCommit','decisionSha256','scopeSha256')}
        result.update({k:request[k] for k in ('principal','resource','permission','qualificationSha256')})
        result.update(execution='EXTERNAL',status='POLICY_VERIFIED',completedAt=when,**findings)
        checked = s.records._inspect(folder,task,self.key,result)
        need(checked['finished']<=a.clock.check('policy',w,w['recorded'],task['recordedNs'],'forward'),
             'FUTURE_OBSERVATION')
        self._source()
        fresh = a.load_inputs()
        need(digest(fresh[:3])==digest(self.inputs[:3]),'REVIEW_DRIFT')
        a.exact(s._task(self.history,self.history.packet('policy'),fresh),task,'REPLAY')
        _validate(task,dict(RESULT=result),self.history,fresh)
        return {a.filename(b['session'],'policy','RESULT'):encode(result)}

    def _worker(self,task):
        s.require_dispatch()
        need(self.history.root==FOCUSED and self.base==TMP,'OPERATIONAL_ROOT')
        with gate.stage(self.session,task,self.key,self.history.head):
            name = task['binding']['name']
            if name!='policy':
                return s.attended(self.session,name,self.key)
            s._publication(self.session,task,self.key)
            bundle = self._policy(task)
            s._publication(self.session,task,self.key,s._group(self.session,name,bundle))
            return bundle

    def step(self,name):
        need(not self.stopped and len(self.completed)<len(a.ORDER),'STOPPED')
        self.stopped = True
        index = len(self.completed)
        need(name==a.ORDER[index],'ORDER')
        previous,prior,q,link = self._replay()
        origin = self.completed[0][0]['window']['origin'] if index else None
        first,last = decision.bounds(name,origin,prior)
        if index:
            _wait(_window(self.completed[0][0]),first,last+1)
        self._source()
        if self.history.root==FOCUSED:
            fresh = a.load_inputs()
            need(digest(fresh[:3])==digest(self.inputs[:3]),'INPUT_DRIFT')
        args = self.session,name,self.inputs,previous,prior,q if name=='BUILD' else None
        display = decision.preview(*args,origin=origin)
        retained = encode(display)
        answer = _confirm(display)
        need(retained==encode(display) and answer==decision.reply(display),'DECLINED')
        bundle = decision.prepare(*args,dict(preview=display,text=answer,affirmativeReviewed=True))
        self._source()
        sid = self.history.sid
        approval = h._object(bundle[a.filename(sid,name,'APPROVAL')])
        w = approval['window']
        anchor = (w['recorded']*NS,approval['recordedMonotonicNs'])
        limit = w['stop'] if name=='policy' else w['start']
        need(_limits(anchor,anchor)[2]<limit*NS,'LATE_DECISION')
        triple = self.history.publish(name,bundle)
        task = s._task(self.history,self.history.packet(name),self.inputs)
        a.exact(task['packet']['stages'][-1],triple,'TRIPLE')
        need(task['window']==w and (not index or w['origin']==origin)
             and _limits(anchor,anchor)[2]<limit*NS,'LATE_DECISION')
        for mode in supervisor.worker.MODES[name]:
            supervisor.worker.inspect_task(dict(binding=task['binding'],window=w,plan=task['plan'],
                                                packet=task['packet'],mode=mode))
        _wait(anchor,w['start'],w['stop'])
        self._replay()
        a.clock.check(name,w,w['recorded'],task['recordedNs'],'forward')
        frozen = digest(task)
        result = self._worker(task)
        need(digest(task)==frozen and self.history.head==task['binding']['decisionCommit'],'BINDING_DRIFT')
        self._source()
        tag,done,_ = self._evidence(task,link,result)
        _deadline(task,done)
        refs = self.history.publish(name,result)
        need(self.chain==digest(self.completed) and digest(task)==frozen,'HISTORY_DRIFT')
        self.completed.append((task,dict(triple,**refs),tag))
        self.chain = digest(self.completed)
        self._replay()
        _deadline(task,done)
        self.stopped = self.verified = name=='BUILD'
        return done

    def finish(self):
        need(self.verified and self.stopped and len(self.completed)==len(a.ORDER) and len(self.history.line)==12,'INCOMPLETE')
        self._replay()
        _deadline(self.completed[-1][0])
        return self.history.head


def attended(review):
    """No permissions until the owner confirms attendance on the terminal."""
    gate.entry(review)
    inputs = check_sources(review)
    with exclusive(gate.COMMON):
        expected = 'ATTEND '+review+' '+os.urandom(8).hex()
        start = time.monotonic()
        message = ('The operator must independently verify '+a.OWNER+' is present as decision maker and '
                   'has accepted this exact revision for the receipt-based renewal and automatic policy check, '
                   'can stay 122 minutes from credential approval without overlap, '
                   'and accepts single-process key custody. No retry or automatic recovery. '
                   'Confirm only those facts with '+expected)
        need(terminal(message,lambda:600-(time.monotonic()-start))==expected,'ATTENDANCE')
        session = session_record(review,inputs[1])
        with gate.operator(session):
            return _session(review,session,inputs)


def _session(review,session,inputs):
    s.require_dispatch()
    history = History(FOCUSED,review,session['session'])
    operator = Operator(history,session,inputs,TMP)
    try:
        for name in a.ORDER:
            operator.step(name)
            print('Read back',name,history.head,flush=True)
        return operator.finish()
    finally:
        operator.stopped = True
        operator.key = None


def main(args):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,'ISOLATION')
    if args==['--check']:
        review = a.git('rev-parse','HEAD').decode().strip()
        check_sources(review)
        # A fixed sentinel for the read-only unused-path check. Never create a session.
        History(FOCUSED,review,'00000000-0000-4000-8000-000000000000').verify()
        print('Focused sources, last verified renewal, automatic policy reader, Build policy reader and history verified. No session or live authority. HOLD.')
        return
    if len(args)==2 and args[0]=='--attend':
        return attended(args[1])
    raise ValueError('DISPATCH_DISABLED')


if __name__=='__main__':
    try:
        main(sys.argv[1:])
    except (Exception,KeyboardInterrupt):
        raise SystemExit('Stopped. Preserve any existing claims and reconcile. Never retry.') from None
