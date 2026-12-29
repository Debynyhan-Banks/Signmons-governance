"""Credential and renewal workers for a single supervised decision."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import attended_activation as admission
import reviewed_sources as sources
import corrected_access as previous
from corrected_access import a, access, digest, encode, h, need, supervisor, _reader

BASE = 'b1df1ea1ebb7907e1887a42452303ab94ccfbef4'
PRIOR = 'b7f3792ddfc8068eb12113a5fce40b793599874afa1c54cae1094f6a60836cd4'
FILES = ('operational_access.py','operational_credential.py','operational_renewal.py')
OUTPUT = HERE/'operational_access_results.json'
NATIVE = supervisor.native
STAGES = ('credential','renewal')


def require_dispatch():
    """No standalone worker, background automation, replay or recovery entry."""
    if admission.allowed(sys._getframe(1).f_code):
        return
    raise ValueError('DISPATCH_DISABLED')


def _inventory(name,plan):
    need(name in STAGES,'STAGE')
    filename = (access.TR+'SCOPE_20261220.json' if name=='credential'
                else access.R11+'EXECUTION_PACKAGE_20261221.json')
    pin = plan['reviewedTermsSha256' if name=='credential' else 'priorPackageSha256']
    sdk = json.loads(access._read(HERE.parent/filename,pin))['sdkFiles']
    need(len(sdk)==plan['sdkFiles'] and digest(sdk)==plan['sdkInventorySha256'],'SDK_INVENTORY')
    return sdk


def manifest():
    """Only committed public inventories are opened. Installed SDK files remain uninspected."""
    read = _reader(HERE.parent,BASE)
    raw = read(HERE.name+'/'+previous.OUTPUT.name)
    need(digest(raw)==PRIOR and raw==a.prior.op.planner.encode(previous.manifest()),'CORRECTION')
    for name in previous.FILES:
        read(HERE.name+'/'+name)
    plans = a.load_inputs()[0]
    pins = {name:digest(_inventory(name,plans[name]['forward'])) for name in STAGES}
    historical = (FILES[0],'operational_renewal.py')
    modules = {k:digest(sources.historical(k) if k in historical else (HERE/k).read_bytes()) for k in FILES}
    return dict(base=BASE,priorSha256=PRIOR,modules=modules,
                toolCommit=NATIVE.COMMIT,inventory=pins,installationVerified=False,
                stages=list(STAGES),release='DISABLED',status='HOLD',providerCalls=0,
                externalActionAuthorized=False,session=None,approvedSpendUsd=0,
                authentication='AUTH_OUTCOME_UNKNOWN')


def _resolve(session,name):
    need(name in STAGES,'STAGE')
    records = a.Records(session['review'])
    need(BASE in records.line and records.line.index(records.review)<records.line.index(BASE),'BASE')
    read = _reader(HERE.parent,records.review)
    for path in (*FILES,OUTPUT.name):
        read(HERE.name+'/'+path)
    need(OUTPUT.read_bytes()==a.prior.op.planner.encode(manifest()),'PACKAGE')
    inputs = a.load_inputs()
    refs = supervisor.writer.packet(records,session,name)
    task = previous.prepare(records,refs,inputs)
    prior = previous._credential_prefix(records,refs,inputs) if name=='renewal' else None
    need(task['binding']['name']==name and a.git('rev-parse','HEAD').decode().strip()==records.head,
         'HEAD_DRIFT')
    return task,prior,records.head,inputs[0][name]['forward']


def _bounds(w,phase):
    if phase=='purge':
        return w['stop'],w['purgeEnd']
    key = {'entry':'stop','work':'workEnd','cleanup':'cleanupEnd'}
    if w['name']=='renewal':
        key.update(preliminary='preliminaryStop',write='cutoff')
    need(phase in key,'PHASE')
    return w['start'],w[key[phase]]


def _clock(task):
    """Both clocks must remain inside the same half-open interval on every call."""
    w = task['window']
    previous_sample = (w['recorded']*a.clock.NS,task['recordedNs'])
    def gate(phase):
        nonlocal previous_sample
        first,stop = _bounds(w,phase)
        wall,mono = time.time_ns(),time.monotonic_ns()
        projected = w['recorded']*a.clock.NS+mono-task['recordedNs']
        need(wall>=previous_sample[0] and mono>=previous_sample[1]
             and abs(projected-wall)<=2*a.clock.NS and first*a.clock.NS<=min(wall,projected)
             and max(wall,projected)<stop*a.clock.NS,'DEADLINE')
        previous_sample = wall,mono
        return max(wall,projected)/a.clock.NS
    return gate


def _paths(task):
    ctx = previous.route(task,'forward')
    b = ctx['binding']
    folder = Path('/private/tmp')/('signmons-attended-'+b['session'])/b['operationId']
    return folder,Path(ctx['root'])


def _prior(task,prior,key,write=False,rows=None):
    """Authenticate successful credential cleanup separately from the public references."""
    require_dispatch()
    b = prior['binding']
    folder,root = _paths(prior)
    need(b['name']=='credential' and b['session']==task['binding']['session']
         and b['targetOperationId']==task['binding']['targetOperationId']
         and not os.path.lexists(root),'PRIOR_ROOT')
    ledger = supervisor._sealed(folder,b,key,prior['window'])['PURGE']
    need(ledger['path']==digest(str(root)),'PRIOR_PATH')
    if write:
        hashes = [digest(rows[k]) for k in ('RESULT','PURGE')]
    else:
        refs = task['packet']['stages'][0]
        hashes = [refs[k]['sha256'] for k in ('result','purge')]
    tag = h.hmac.digest(key,encode(['attended-credential',prior,ledger,hashes]),'sha256')
    marker = 'completed-'+b['operationId']
    with h._directory(folder.parent,True) as fd:
        if write:
            h._write(fd,marker,tag)
        need(h.hmac.compare_digest(h._read(fd,marker),tag),'CREDENTIAL_COMPLETION')


def _forward(task,key,plan,gate,head):
    require_dispatch()
    import operational_credential, operational_renewal
    ctx = previous.route(task,'forward')
    b = ctx['binding']
    folder,root = _paths(task)
    gate('entry')
    for path,pin in _inventory(b['name'],plan).items():
        need(Path(path).is_absolute() and digest(Path(path).read_bytes())==pin,'SDK_DRIFT')
    NATIVE._checkout(NATIVE.ROOT,NATIVE.COMMIT)
    need(not os.path.lexists(root) and a.git('rev-parse','HEAD').decode().strip()==head,'DRIFT')
    gate('entry')
    h.reserve(folder,b,key)
    root.mkdir(mode=0o700)
    proof = encode(ctx['attempt'])
    allowed = (['cache-reservation.json'] if b['name']=='credential' else
               ['cli-reservation.json']+[f'http-{i}.json' for i in range(9)])
    with h._directory(root,True) as fd:
        h._write(fd,'entry.lock',b'')
        lock = os.open('entry.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            h._write(fd,'attempt.json',proof)
            def reserve(name):
                need(allowed and name==allowed.pop(0),'RESERVATION_ORDER')
                h._write(fd,name,proof)
            worker = operational_credential if b['name']=='credential' else operational_renewal
            gate('entry')
            result = worker.run(ctx,reserve,gate)
            h._write(fd,'result.json',encode(result))
            return dict(resultSha256=digest(result),owner=h.identity(root))
        finally:
            os.close(lock)


def _purge(task,key,gate,expected):
    require_dispatch()
    ctx = previous.route(task,'purge')
    folder,root = _paths(task)
    b = ctx['binding']
    gate('purge')
    receipt = h.recover(folder,b,key,root,'PURGE')
    with h._directory(root,True) as fd:
        lock = os.open('entry.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            ledger = h._ledger(fd,root,b,'PURGE')
            need(digest(ledger)==expected==receipt['ledgerSha256'] and
                 receipt['bindingSha256']==digest(b) and receipt['status']=='CLEANUP_ONLY'
                 and receipt['mode']=='PURGE','SEALED_ATTEMPT')
            # entry.lock remains until the other verified records have been removed.
            for name in sorted(ledger['files'],key=lambda n:n=='entry.lock'):
                need(digest(h._read(fd,name))==ledger['files'][name],'FILE_CHANGED')
                gate('purge')
                os.unlink(name,dir_fd=fd)
            os.fsync(fd)
        finally:
            os.close(lock)
    need(h.identity(root)==ledger['owner'],'ROOT_DRIFT')
    gate('purge')
    root.rmdir()
    need(not os.path.lexists(root),'ROOT_REMAINS')
    return dict(recovery=receipt,completedAt=a.stamp(int(gate('purge'))))


def _child():
    require_dispatch()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
         and Path.cwd()==NATIVE.ROOT,'ISOLATION')
    os.umask(0o077)
    data = admission.packet()
    a.require_fields(data,'session name mode head bindingSha256 key ledgerSha256')
    name,mode,key = data['name'],data['mode'],bytes.fromhex(data['key'])
    need(mode in ('forward','purge') and len(key)==32 and any(key),'CHILD')
    task,prior,head,plan = _resolve(data['session'],name)
    need(sys.version_info[:3]==(3,14,2) and sys.platform=='darwin'
         and Path(sys.executable).resolve()==Path(sys.modules['transport'].PYTHON),'RUNTIME')
    need(data['head']==head and digest(task)==data['bindingSha256'],'CHANGED_INPUT')
    admission.check_child(task)
    sys.path.insert(0,str(NATIVE.ROOT/NATIVE.SA1))
    gate = _clock(task)
    if mode=='forward':
        need(data['ledgerSha256'] is None,'FORWARD_ONLY')
        if prior is not None:
            _prior(task,prior,key)
        result = _forward(task,key,plan,gate,head)
    else:
        result = _purge(task,key,gate,data['ledgerSha256'])
    sys.stdout.buffer.write(encode(dict(result,taskSha256=digest(task),mode=mode)))


def _spawn(session,task,mode,head,key,ledger=None):
    require_dispatch()
    w = task['window']
    need(mode in ('forward','purge'),'MODE')
    gate = _clock(task)
    deadline = w['cleanupEnd' if mode=='forward' else 'purgeEnd']
    raw = encode(dict(session=session,name=w['name'],mode=mode,head=head,key=key.hex(),
                      bindingSha256=digest(task),ledgerSha256=ledger))
    need(len(raw)<=65536,'SIZE')
    env = dict(NATIVE.ENV,HOME='/Users/debynyhanbanks',PATH='/usr/bin:/bin:/opt/homebrew/bin',
               LANG='en_US.UTF-8',PYTHONDONTWRITEBYTECODE='1')
    phase = 'entry' if mode=='forward' else 'purge'
    gate(phase)
    with subprocess.Popen([sys.executable,'-IBS',str(HERE/'operational_access.py'),'--child'],
            env=env,cwd=NATIVE.ROOT,start_new_session=True,stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
        admission.issue(child.pid,task,raw)
        result = supervisor._collect(child,raw,deadline-gate(phase))
    need(result.pop('taskSha256')==digest(task) and result.pop('mode')==mode,'CHILD_RESULT')
    return result


def _wait_for_purge(task):
    require_dispatch()
    w = task['window']
    # Early completion cannot consume cleanup while forward admission is still open.
    while True:
        wall,mono = time.time_ns(),time.monotonic_ns()
        projected = w['recorded']*a.clock.NS+mono-task['recordedNs']
        need(abs(wall-projected)<=2*a.clock.NS and min(wall,projected)>=w['start']*a.clock.NS
             and max(wall,projected)<w['purgeEnd']*a.clock.NS,'WAIT')
        if min(wall,projected)>=w['stop']*a.clock.NS:
            _clock(task)('purge')
            return
        time.sleep(.1)


def _finish(session,task,key,head,raw,ledger):
    require_dispatch()
    b,w = task['binding'],task['window']
    folder,root = _paths(task)
    reply = _spawn(session,task,'purge',head,key,digest(ledger))
    a.require_fields(reply,'completedAt recovery')
    a.exact(ledger,supervisor._sealed(folder,b,key,w)['PURGE'],'CLEANUP_LEDGER')
    need(not os.path.lexists(root),'PURGE_UNKNOWN')
    done = access._timestamp(reply['completedAt'])
    # Keep an uncertain result distinct from confirmed local removal.
    ctx = previous.route(task,'purge')
    try:
        public = access._primary(ctx,raw)
        closed = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',operationId=b['operationId'],
            decisionCommit=b['decisionCommit'],resultSha256=digest(public),completedAt=reply['completedAt'],
            workerExitConfirmed=True,rootAbsent=True,providerCleanupCalls=0,retry=False,
            beforePurgeEnd=done<w['purgeEnd'],beforeCloseoutEnd=done<w['cleanupEnd'],sdkCachePreserved=True)
        private = dict(raw=raw,ledger=ledger,closeout=closed,recovery=reply['recovery'])
        rows = dict(RESULT=public,PURGE=closed)
        bundle = supervisor.completion(session,b['name'],rows,private,key=key)
    except (KeyError,ValueError,TypeError,AttributeError):
        return dict(status='OUTCOME_UNKNOWN_LOCAL_PURGE_CONFIRMED',resultSha256=digest(raw),retry=False)
    if b['name']=='credential':
        _prior(task,task,key,write=True,rows=rows)
    return bundle


def _check_exit(name,raw):
    result = h._object(raw)
    need(name in STAGES,'STAGE')
    if name=='credential':
        need(result.get('leaderReaped') is True and result.get('groupAbsent') is True,'UNVERIFIED_EXIT')
    else:
        # The staged owned_process raises on uncertain closeout. No stronger claim is available.
        need(result.get('independentGroupAbsence')=='NOT_MEASURED','EXIT_EVIDENCE')


def _capture(task):
    require_dispatch()
    folder,root = _paths(task)
    with h._attempt(folder,root,task['binding'],'PURGE') as ledger:
        with h._directory(root) as fd:
            raw = h._read(fd,'result.json')
            need(digest(raw)==ledger['files']['result.json'],'OUTPUT_DRIFT')
    _check_exit(task['binding']['name'],raw)
    return raw,ledger


def execute(session,name,key):
    """One independently approved action plus its own cleanup. No stage chaining."""
    require_dispatch()
    need(type(key) is bytes and len(key)==32 and any(key),'KEY')
    task,prior,head,_ = _resolve(session,name)
    admission.match(session,task,key)
    gate = _clock(task)
    gate('entry')
    folder,root = _paths(task)
    need(not os.path.lexists(root),'CONSUMED')
    if prior is not None:
        _prior(task,prior,key)
    else:
        folder.parent.mkdir(mode=0o700)
    h.identity(folder.parent)
    folder.mkdir(mode=0o700)
    # Only _collect can establish exit. Uncertainty leaves the consumed attempt on hold.
    result = _spawn(session,task,'forward',head,key)
    raw,ledger = _capture(task)
    a.exact(result,dict(resultSha256=digest(raw),owner=ledger['owner']),'WORKER_EXIT')
    _wait_for_purge(task)
    saved = h.save(folder,task['binding'],key,root,True,'PURGE')
    need(saved['ledgerSha256']==digest(ledger),'CHANGED_ATTEMPT')
    return _finish(session,task,key,head,raw,ledger)


def recover(session,name,key):
    """Only a previously sealed, exited attempt can enter independent cleanup."""
    require_dispatch()
    task,_,head,_ = _resolve(session,name)
    _clock(task)('purge')
    raw,ledger = _capture(task)
    return _finish(session,task,key,head,raw,ledger)


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    if args==['--child']:
        with admission.child('operational_access.py'):
            try:
                _child()
            except BaseException:
                raise SystemExit(1) from None
        return
    need(args in (['--review'],['--check']),'DISPATCH_DISABLED')
    data = a.prior.op.planner.encode(manifest())
    if args==['--review']:
        sys.stdout.buffer.write(data)
    else:
        need(data==OUTPUT.read_bytes(),'DRIFT')
        print('Historical access manifest and replacement pins verified. No session. HOLD.')


if __name__=='__main__':
    main(sys.argv[1:])
