"""Process-local attendance, one committed action and one-use child handoffs.

No configuration or command can supply an approval. The operator retains the
key. A child receives it only through its existing private stdin pipe, after
the parent records a tag for that exact process and packet.
"""
from contextlib import contextmanager
import fcntl
import hmac
import os
from pathlib import Path
import stat
import sys
import threading
from uuid import UUID

import attended_operator as a
import reviewed_sources as sources
from integrated_worker import MODES
from operation_state import encode
from review_controls import digest, need

HERE = Path(__file__).resolve().parent
PYTHON = Path('/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
COMMON = HERE.parent.parent/'signmons-governance'/'.git'
DISABLED = 'DISPATCH_DISABLED'
h = a.recovery
_active = threading.local()


def _runtime(script,args,worker):
    path = HERE/script
    need(sys.platform=='darwin' and sys.version_info[:3]==(3,14,2)
         and Path(sys.executable).resolve()==PYTHON and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode and sys.flags.no_site==worker
         and getattr(sys.modules['__main__'],'__file__',None)==str(path)
         and Path(sys.argv[0]).absolute()==path and sys.argv[1:]==args
         and sys.orig_argv[1:]==['-IBS' if worker else '-IB',*sys.argv]
         and Path.cwd()==(a.prior.native.ROOT if worker else HERE)
         and getattr(_active,'pid',None) is None,DISABLED)


def _terminal():
    need(sys.stdin is sys.__stdin__ and sys.stdout is sys.__stdout__
         and sys.stdin.fileno()==0 and sys.stdout.fileno()==1
         and os.isatty(0) and os.isatty(1) and os.ttyname(0)==os.ttyname(1)
         and os.tcgetpgrp(0)==os.getpgrp(),DISABLED)


def entry(review):
    """Direct interactive invocation only. Does not open any permission."""
    _runtime('connected_operator.py',['--attend',review],False)
    _terminal()


def _locked():
    # A separately opened descriptor must conflict with the operator lock.
    fd = os.open(COMMON,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return
        raise ValueError(DISABLED)
    finally:
        os.close(fd)


@contextmanager
def operator(session):
    """Called after the interactive challenge inside the existing exclusive lock."""
    entry(session['review'])
    _locked()
    sources.verify(session['review'],initial=True)
    _active.pid = os.getpid()
    try:
        _active.session = digest(session)
        _active.index = 0
        _active.stage = None
        _active.parent = None
        yield
    finally:
        vars(_active).clear()


class _Action:
    """Pure checks on an already resolved decision. Holds no dispatch authority."""
    def __init__(self,session,task,key,head,index):
        from supervised_records import _task
        b = _task(task)
        name = b['name']
        need(type(key) is bytes and len(key)==32 and any(key) and a.ORDER.index(name)==index
             and session['review']==b['review'] and session['session']==b['session']
             and session['operations'][name]==b['operationId']
             and session['operations']['BUILD']==b['targetOperationId']
             and task['packet']['setup']['sha256']==digest(session)
             and b['decisionCommit']==head and task['window']['name']==name,'ACTION_BINDING')
        self.pin = digest([session,task,key.hex()])
        self.name = name
        self.head = head
        self.modes = list(MODES[name]) if name!='policy' else []

    def match(self,session,task,key):
        need(self.pin==digest([session,task,key.hex()]),'ACTION_DRIFT')

    def take(self,raw,task):
        data = h._object(raw)
        self.match(data['session'],task,bytes.fromhex(data['key']))
        field = 'taskSha256' if self.name in a.NATIVE else 'bindingSha256'
        need(self.modes and data['name']==self.name and data['head']==self.head
             and data[field]==digest(task) and data['mode']==self.modes[0],'CHILD_ORDER')
        self.modes.pop(0)
        return data


def allowed(code):
    """Only the selected entry points in the current process and thread."""
    if getattr(_active,'pid',None)!=os.getpid():
        return False
    return _route(_active,code,os.getppid())


def _route(state,code,parent):
    name = code.co_qualname
    path = Path(code.co_filename)
    if path.parent!=HERE:
        return False
    script = path.name
    if state.parent is not None:
        if state.parent!=parent:
            return False
        data = state.data
        native = data['name'] in a.NATIVE
        if script==('supervised_entry.py' if native else 'operational_access.py'):
            if name in ('_child','_resolve'):
                return not state.checked
            if not state.checked or native:
                return False
            return name in (('_prior','_forward') if data['mode']=='forward' else ('_purge',))
        if not state.checked:
            return False
        if native:
            return script=='supervised_native.py' and name=='run_external'
        return (data['mode']=='forward' and script=='operational_'+data['name']+'.py' and name=='run')
    if state.stage is None:
        if script=='connected_operator.py':
            return name in ('_session','Operator.__init__','Operator._worker')
        return script=='focused_history.py' and name in ('History.publish','History._git','_identity')
    if script=='connected_operator.py':
        return name=='Operator._policy' and state.stage.name=='policy'
    if script=='supervised_entry.py':
        return name=='_publication' or (state.stage.name!='policy' and name in
            ('attended','_resolve','_native','_spawn','_wait','_capture'))
    return (script=='operational_access.py' and state.stage.name in ('credential','renewal')
            and name in ('execute','_prior','_spawn','_capture','_wait_for_purge','_finish'))


@contextmanager
def stage(session,task,key,head):
    need(getattr(_active,'pid',None)==os.getpid() and _active.parent is None
         and _active.stage is None and _active.session==digest(session),DISABLED)
    _terminal()
    _locked()
    action = _Action(session,task,key,head,_active.index)
    sources.verify(session['review'])
    need(a.git('rev-parse','HEAD').strip()==head.encode(),'DECISION_HEAD')
    _active.stage = action
    _active.index = -1  # Failure consumes this entry. No retry or recovery path.
    try:
        yield
        action.match(session,task,key)
        need(not action.modes and a.git('rev-parse','HEAD').strip()==head.encode(),'INCOMPLETE_ACTION')
        _active.index = a.ORDER.index(action.name)+1
    finally:
        _active.stage = None


def match(session,task,key):
    need(getattr(_active,'pid',None)==os.getpid() and _active.parent is None
         and _active.stage is not None,DISABLED)
    _active.stage.match(session,task,key)


def _marker(data,raw,parent,pid):
    name,mode,session = data['name'],data['mode'],data['session']
    need(name in MODES and name!='policy' and mode in MODES[name] and 1<parent!=pid and pid>1,'HANDOFF')
    sid,op = session['session'],session['operations'][name]
    need(all(str(UUID(v))==v and UUID(v).version==4 for v in (sid,op)),'HANDOFF_PATH')
    key = bytes.fromhex(data['key'])
    need(len(key)==32 and any(key) and raw==encode(data),'HANDOFF_PACKET')
    directory = Path('/private/tmp')/('signmons-attended-'+sid)
    tag = hmac.digest(key,encode(['attended-child-v1',parent,pid,digest(raw)]),'sha256')
    return directory,'child-'+op+'-'+mode,tag


def issue(pid,task,raw):
    """Reserve before transmitting. No key or payload is written to the marker."""
    need(getattr(_active,'pid',None)==os.getpid() and _active.parent is None
         and _active.stage is not None,DISABLED)
    _terminal()
    _locked()
    data = _active.stage.take(raw,task)
    directory,label,tag = _marker(data,raw,os.getpid(),pid)
    with h._directory(directory,True) as fd:
        h._write(fd,label,tag)


def _consume(directory,label,tag):
    with h._directory(directory,True) as fd:
        need(hmac.compare_digest(h._read(fd,label),tag),'CHILD_AUTH')
        h._write(fd,label+'-used',tag)


@contextmanager
def child(script):
    _runtime(script,['--child'],True)
    parent = os.getppid()
    need(parent>1 and os.getsid(0)==os.getpid()
         and all(stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in (0,1,2)),DISABLED)
    _locked()
    raw = sys.stdin.buffer.read(65537)
    need(0<len(raw)<=65536,'CHILD_SIZE')
    data = h._object(raw)
    need(script==('supervised_entry.py' if data['name'] in a.NATIVE else 'operational_access.py'),DISABLED)
    _consume(*_marker(data,raw,parent,os.getpid()))
    sources.verify(data['session']['review'])
    need(parent==os.getppid() and a.git('rev-parse','HEAD').strip()==data['head'].encode(),'CHILD_PARENT')
    _active.pid = os.getpid()
    try:
        _active.parent = parent
        _active.data = data
        _active.checked = False
        yield
    finally:
        vars(_active).clear()


def packet():
    need(getattr(_active,'pid',None)==os.getpid() and _active.parent==os.getppid()
         and not _active.checked,DISABLED)
    return _active.data


def check_child(task):
    """After independent reconstruction, before any installed SDK or provider access."""
    data = packet()
    name = data['name']
    _Action(data['session'],task,bytes.fromhex(data['key']),data['head'],a.ORDER.index(name))
    need(task['binding']['name']==name,'CHILD_STAGE')
    _locked()
    need(_active.parent==os.getppid() and a.git('rev-parse','HEAD').strip()==data['head'].encode(),
         'CHILD_DRIFT')
    w = task['window']
    a.clock.check(name,w,w['recorded'],task['recordedNs'],data['mode'])
    _active.checked = True
