"""Credential and renewal entry and purge under the reviewed contracts. Synthetic I/O only."""
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import corrected_credential
import corrected_renewal
import integrated_access as access
import integrated_dispatch as supervisor
from integrated_access import a, digest, encode, need
from review_controls import _reader

BASE = '3dc423f9f3a841075ac9933133020dcc80aa6d7d'
PRIOR = 'fd933474232ebf8ef973982bb8ce640bc0b475b445f2abd574c0f77be4b3e893'
OUTPUT = HERE/'corrected_results.json'
FILES = ('corrected_access.py','corrected_credential.py','corrected_renewal.py')
PROCEDURES = dict(credential=corrected_credential.run,renewal=corrected_renewal.run)
h = a.recovery


def manifest():
    read = _reader(HERE.parent,BASE)
    data = read(HERE.name+'/'+supervisor.OUTPUT.name)
    need(digest(data)==PRIOR and data==a.prior.op.planner.encode(supervisor.manifest()),'INTEGRATION')
    for filename in supervisor.FILES:
        read(HERE.name+'/'+filename)
    return dict(base=BASE,priorSha256=PRIOR,toolCommit=supervisor.native.COMMIT,
                modules={name:digest((HERE/name).read_bytes()) for name in FILES},
                approvalOrder=list(a.ORDER),status='HOLD',release='DISABLED',execution='SYNTHETIC_ONLY',
                providerCalls=0,externalActionAuthorized=False,approvedSpendUsd=0,session=None,
                authentication='AUTH_OUTCOME_UNKNOWN')


def prepare(records,packet,inputs):
    """Replay the complete prior evidence including the credential purge for renewal."""
    b,w,mono,p = a.resolve(records,packet,inputs)
    need(b['name'] in PROCEDURES and b['toolCommit']==supervisor.native.COMMIT,'ACCESS_ONLY')
    return json.loads(encode(dict(binding=b,window=w,plan=p,packet=packet,recordedNs=mono)))


def route(task,mode):
    a.require_fields(task,'binding window plan packet recordedNs')
    b,w = task['binding'],task['window']
    name = b['name']
    need(name in PROCEDURES and mode in ('forward','purge') and type(task['recordedNs']) is int
         and b['expiresNs']==task['recordedNs']+(w['purgeEnd']-w['recorded'])*a.clock.NS,'ENTRY')
    need('0'*40 not in (b['review'],b['decisionCommit']),'EMPTY_REVISION')
    root = Path('/private/tmp')/(access.PREFIX[name]+b['operationId'])
    return access.route(b,w,task['plan'],mode,root,packet=task['packet']).args[0]


def _ticks(task,mode,utc):
    w = task['window']
    need(type(utc) is int,'UTC')
    wall = utc*a.clock.NS
    mono = task['recordedNs']+(utc-w['recorded'])*a.clock.NS
    a.clock.evaluate(task['binding']['name'],w,w['recorded'],task['recordedNs'],mode,wall,mono)
    return SimpleNamespace(time_ns=lambda:wall,monotonic_ns=lambda:mono)


def _clocked_recovery(clock):
    # Private module instance so synthetic timestamps never change another worker's clock.
    spec = importlib.util.spec_from_file_location('synthetic_recovery',HERE/'attended_recovery.py')
    isolated = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(isolated)
    isolated.time = clock
    return isolated


def _forward(root,ctx,observations,times):
    name = ctx['binding']['name']
    proof = encode(ctx['attempt'])
    names = (['cache-reservation.json'] if name=='credential' else
             ['cli-reservation.json']+[f'http-{i}.json' for i in range(9)])
    root.mkdir(mode=0o700)
    with h._directory(root,True) as fd:
        h._write(fd,'entry.lock',b'')
        lock = os.open('entry.lock',os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            h._write(fd,'attempt.json',proof)
            def reserve(path):
                need(names and path==names.pop(0),'RESERVATION_ORDER')
                h._write(fd,path,proof)
            clock = iter(times)
            private = PROCEDURES[name](ctx,reserve,observations,lambda:next(clock))
            need(not names and next(clock,None) is None,'INCOMPLETE')
            h._write(fd,'result.json',encode(private))
            return dict(status='SYNTHETIC_EXIT',resultSha256=digest(private),owner=h.identity(root))
        finally:
            os.close(lock)


def _purge(root,folder,ctx,key,deadline):
    """Only remove the exact sealed inventory from the private fixture directory."""
    b,w = ctx['binding'],ctx['plan']['window']
    receipt = h.recover(folder,b,key,root,'PURGE')
    with h._directory(root,True) as fd:
        lock = os.open('entry.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            ledger = h._ledger(fd,root,b,'PURGE')
            a.exact(receipt,dict(status='CLEANUP_ONLY',mode='PURGE',bindingSha256=digest(b),
                                 ledgerSha256=digest(ledger)),'CLEANUP')
            raw = h._read(fd,'result.json')
            public = access._primary(ctx,raw)
            need(access._timestamp(public['completedAt'])<=deadline<w['purgeEnd'],'CLEANUP_TIME')
            a.exact(ledger,h._ledger(fd,root,b,'PURGE'),'LEDGER')
            for file,pin in ledger['files'].items():
                need(digest(h._read(fd,file))==pin,'FILE_CHANGED')
                os.unlink(file,dir_fd=fd)
            os.fsync(fd)
        finally:
            os.close(lock)
    need(h.identity(root)==ledger['owner'],'OWNER')
    root.rmdir()
    need(not os.path.lexists(root),'ROOT_REMAINS')
    return dict(status='PURGED',ledger=ledger,recovery=receipt,rawSha256=digest(raw),
                completedAt=a.stamp(deadline),onTime=deadline<w['cleanupEnd'])


def _child():
    base = Path.cwd()
    need(sys.flags.no_site and base.name.startswith('signmons-corrected-') and base==Path.home()
         and base.parent==Path('/private/tmp') and base==Path(os.environ['TMPDIR']),
         'DISPOSABLE_ONLY')
    os.umask(0o077)
    raw = sys.stdin.buffer.read(131073)
    data = h._object(raw)
    need(len(raw)<=131072 and data['execution']=='SYNTHETIC_ONLY' and data['owner']==h.identity(base),'INPUT')
    task,mode = data['task'],data['mode']
    ctx = route(task,mode)
    b = ctx['binding']
    root = base/Path(ctx['root']).name
    folder = base/('signmons-attended-'+b['session'])/b['operationId']
    need(data['ctxSha256']==digest(ctx),'CONTEXT')
    # Synthetic UTC is scoped to this child. The parent measures actual process timeout.
    h.time = _ticks(task,mode,data['times'][0])
    if mode=='forward':
        key = bytes.fromhex(data['key'])
        h.reserve(folder,b,key)
        result = _forward(root,ctx,data['observations'],data['times'])
    else:
        need(len(data['times'])==1 and data['observations'] is None,'PURGE_ONLY')
        result = _purge(root,folder,ctx,bytes.fromhex(data['key']),data['times'][0])
    sys.stdout.buffer.write(encode(dict(result,inputSha256=digest(raw))))


def _worker(base,task,mode,key,times,observations=None):
    ctx = route(task,mode)
    raw = encode(dict(execution='SYNTHETIC_ONLY',task=task,ctxSha256=digest(ctx),key=key.hex(),
                      mode=mode,times=times,observations=observations,owner=h.identity(base)))
    need(len(raw)<=131072 and base.parent==Path('/private/tmp') and base.name.startswith('signmons-corrected-'),'DISPOSABLE_ONLY')
    env = dict(supervisor.native.ENV,HOME=str(base),TMPDIR=str(base))
    with subprocess.Popen([sys.executable,'-IBS',str(HERE/'corrected_access.py'),'--synthetic-child'],
             cwd=base,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
             start_new_session=True) as child:
        result = supervisor._collect(child,raw,15)
    need(result.pop('inputSha256')==digest(raw),'CHILD_INPUT')
    return result


def _completed(base,key,task,summary,write):
    """Require the original same-session, same-key claim chain and matching public projection."""
    b,w = task['binding'],task['window']
    need(b['name']=='credential','PRIOR_STAGE')
    root = base/Path(route(task,'purge')['root']).name
    folder = base/('signmons-attended-'+b['session'])/b['operationId']
    need(not os.path.lexists(root) and folder.is_dir(),'PRIOR_ROOT')
    ledger = supervisor._sealed(folder,b,key,w)['PURGE']
    need(ledger['path']==digest(str(root)),'PRIOR_LOCATION')
    # Keep the claim directory unchanged so _sealed can verify its exact contents.
    tag = h.hmac.digest(key,encode(['credential-completion',h.identity(base),task,ledger,summary]),'sha256')
    marker = 'completed-'+b['operationId']
    with h._directory(folder.parent,True) as fd:
        if write:
            h._write(fd,marker,tag)
        need(h.hmac.compare_digest(h._read(fd,marker),tag),'PRIOR_COMPLETION')


def _credential_prefix(records,packet,inputs):
    # The entire current packet (including prior evidence) has just been resolved.
    # Reconstruct the original forward binding solely for verifying consumed claims.
    refs = packet['stages'][0]
    prefix = dict(packet,stages=[{k:refs[k] for k in ('approval','response','decision')}])
    def previous(session,name):
        need(name=='credential' and session==packet['session'],'PREFIX')
    reader = SimpleNamespace(read=records.read,review=records.review,current=previous)
    return prepare(reader,prefix,inputs)


def verify_pair_stage(base,task,key,observations,times,purge_at,prior=None,*,records,packet,inputs):
    """Two dedicated local children. Never publish simulated results or usable authority."""
    need(base.name.startswith('signmons-corrected-') and h.identity(base)
         and base.parent==Path('/private/tmp'),'DISPOSABLE_ONLY')
    fresh = prepare(records,packet,inputs)
    a.exact(task,fresh,'REPLAY')
    task = fresh
    ctx = route(task,'forward')
    b,w = ctx['binding'],ctx['plan']['window']
    folder = base/('signmons-attended-'+b['session'])/b['operationId']
    root = base/Path(ctx['root']).name
    if b['name']=='renewal':
        first = task['packet']['stages'][0]
        a.exact(prior,dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,files=4,
                resultSha256=first['result']['sha256'],purgeSha256=first['purge']['sha256']),'CREDENTIAL_PAIR')
        _completed(base,key,_credential_prefix(records,task['packet'],inputs),prior,False)
    else:
        need(prior is None,'UNEXPECTED_PRIOR')
    need(observations.get('execution')=='SYNTHETIC_ONLY' and observations.get('routeSha256')==digest(ctx),
         'SYNTHETIC_INPUT')
    folder.parent.mkdir(mode=0o700,exist_ok=True)
    h.identity(folder.parent)
    folder.mkdir(mode=0o700)
    result = _worker(base,task,'forward',key,times,observations)
    with h._attempt(folder,root,b,'PURGE') as snapshot:
        raw = (root/'result.json').read_bytes()
        a.exact(result,dict(status='SYNTHETIC_EXIT',resultSha256=digest(raw),owner=snapshot['owner']),'EXIT')
    public = access._primary(ctx,raw)
    need(access._timestamp(public['completedAt'])<=purge_at,'EXIT_ORDER')
    recovery = _clocked_recovery(_ticks(task,'purge',purge_at))
    saved = recovery.save(folder,b,key,root,True,'PURGE')
    need(saved['ledgerSha256']==digest(snapshot),'SAVE_DRIFT')
    check = _worker(base,task,'purge',key,[purge_at])
    sealed = supervisor._sealed(folder,b,key,w)
    need(check['status']=='PURGED' and not os.path.lexists(root) and check['rawSha256']==digest(raw)
         and check['completedAt']==a.stamp(purge_at) and check['onTime'] is True
         and purge_at<w['cleanupEnd'],'LATE_OR_UNKNOWN')
    a.exact(check['ledger'],sealed['PURGE'],'SEALED')
    a.exact(snapshot,sealed['PURGE'],'EXIT_LEDGER')
    closed = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',operationId=b['operationId'],
        decisionCommit=b['decisionCommit'],rootAbsent=True,workerExitConfirmed=True,retry=False,
        providerCleanupCalls=0,beforePurgeEnd=True,beforeCloseoutEnd=True,sdkCachePreserved=True,
        completedAt=check['completedAt'],resultSha256=digest(public))
    # The simulated directory lives beneath base. Bind its actual path for the
    # evidence check without changing a byte of the sealed ledger or original plan.
    purge = dict(route(task,'purge'),root=str(root))
    evidence = dict(ledger=sealed['PURGE'],recovery=check['recovery'],raw=raw,closeout=closed)
    verified = access.purge(purge,digest(purge),evidence)
    need(verified['resultSha256']==digest(public) and verified['finished']==purge_at,'FINAL')
    summary = dict(execution='SYNTHETIC_ONLY',resultSha256=digest(public),purgeSha256=digest(closed),
                   files=len(snapshot['files']),externalActionAuthorized=False)
    if b['name']=='credential':
        _completed(base,key,task,summary,True)
    return summary


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    if args==['--synthetic-child']:
        _child()
        return
    need(args in (['--check'],['--review']),'NO_LIVE_MODE')
    data = a.prior.op.planner.encode(manifest())
    if args==['--review']:
        sys.stdout.buffer.write(data)
    else:
        need(OUTPUT.read_bytes()==data,'SOURCE_DRIFT')
        print('Access corrections verified. Synthetic only. HOLD. Release DISABLED.')


if __name__=='__main__':
    main(sys.argv[1:])
