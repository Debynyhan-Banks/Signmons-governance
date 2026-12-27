"""One-use disposable claims and authenticated cleanup handoffs. No worker launch."""
from contextlib import contextmanager
import fcntl
import hmac
import json
import os
from pathlib import Path
import re
import stat
import time
from uuid import UUID

from operation_state import ORDER, encode, identity
from review_controls import digest, need

FILES = {'attempt.json','result.json','entry.lock'}
# Staged Build.closeout and Build.cleanup call paths only, never fresh submission.
CLEANUP_CALLS = frozenset(('owner','owner_token','cache','poll','reconcile','cancel','quota_account',
    'quota_role','project_policy','project_remove','repository_policy','repository_remove',
    'bucket_policy','bucket_remove'))
CLOSE, PURGE = 'BUILD_CLOSEOUT','PURGE'


def _scope(folder,b,key):
    need(type(b) is dict and b.get('name') in ORDER and type(key) is bytes and len(key)==32
         and any(key) and type(b.get('expiresNs')) is int and 0<b['expiresNs']<2**63,'RECOVERY_INPUT')
    session,operation = b['session'],b['operationId']
    need(all(type(v) is str and str(UUID(v))==v and UUID(v).version==4 for v in (session,operation))
         and session!=operation and isinstance(folder,Path) and folder.is_absolute()
         and folder.name==operation and folder.parent.name=='signmons-attended-'+session
         and not any(os.path.lexists(p/'.git') for p in (folder,*folder.parents)),'RECOVERY_PATH')
    return digest(['ATTENDED_HANDOFF_V1',str(folder),identity(folder.parent),identity(folder),b])


def _read(fd,name):
    stream = os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
    try:
        info = os.fstat(stream)
        need(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1
             and stat.S_IMODE(info.st_mode)==0o600 and info.st_size<=1048576,'RECORD_OWNER')
        data = os.read(stream,info.st_size+1)
        need(len(data)==info.st_size and os.path.samestat(info,os.stat(name,dir_fd=fd,follow_symlinks=False)),
             'RECORD_CHANGED')
        return data
    finally:
        os.close(stream)


def _write(fd,name,data):
    # Even a failed or short write burns the fixed name.
    handle = os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
    try:
        need(os.write(handle,data)==len(data),'SHORT_WRITE')
        os.fsync(handle)
    finally:
        os.close(handle)
    os.fsync(fd)
    need(_read(fd,name)==data,'RECORD_CHANGED')


@contextmanager
def _directory(path,lock=False):
    owner = identity(path)
    fd = os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        if lock:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        need(os.path.samestat(path.lstat(),os.fstat(fd)),'DIR_CHANGED')
        yield fd
        need(identity(path)==owner,'DIR_CHANGED')
    finally:
        os.close(fd)


def _object(raw):
    value = json.loads(raw)
    need(type(value) is dict and encode(value)==raw,'RECORD_JSON')
    return value


def _ledger(fd,root,b,mode):
    names = set(os.listdir(fd))
    need(FILES<=names and len(names)<=300 and not _read(fd,'entry.lock'),'ATTEMPT')
    hashes = {'entry.lock':digest(b'')}
    def read(name):
        raw = _read(fd,name)
        hashes[name] = digest(raw)
        return _object(raw)
    attempt,result = read('attempt.json'),read('result.json')
    native = b['name'] in ('BUILD','BUILD_QUALIFY')
    field = 'planSha256' if native else 'scopeSha256'
    need(attempt['operationId']==result['operationId']==b['operationId']
         and (field not in b or (re.fullmatch('[a-f0-9]{64}',b[field]) and attempt[field]==b[field])),
         'ATTEMPT_BINDING')
    if not native and 'decisionCommit' in b:
        proof = dict(operationId=b['operationId'],scopeSha256=b['scopeSha256'],decisionCommit=b['decisionCommit'])
        if b['name']=='renewal':
            proof.update(decisionSha256=b['decisionSha256'],entry=b['entry'])
        need(encode(attempt)==encode(proof) and all(k in result and encode(result[k])==encode(v)
                                                   for k,v in proof.items()),'ACCESS_DECISION')
    if native:
        need(attempt.items()<=read('journal.json').items() and type(result['calls']) is int
             and 0<result['calls']<=262 and result.get('independent',False) is False,'JOURNAL')
        total = result['calls']
        if b['name']=='BUILD' and mode==PURGE:
            closed = read('independent-result.json')
            need(read('independent-attempt.json')==attempt and closed['operationId']==b['operationId']
                 and closed['independent'] is True and type(closed['calls']) is int
                 and total<closed['calls']<=262,'INDEPENDENT')
            total = closed['calls']
        for i in range(1,total+1):
            row = read(f'call-{i:04d}.json')
            need(attempt.items()<=row.items() and type(row['cleanup']) is bool
                 and type(row['name']) is str and row['name']
                 and (not row['cleanup'] or row['name'] in CLEANUP_CALLS)
                 and (i<=result['calls'] or row['cleanup']),'CALL_LEDGER')
        for name in names-hashes.keys():
            need(b['name']=='BUILD' and re.fullmatch(
                r'(bucket-grant|(bucket|repository|project)-(absent|cleanup-check|remove-attempt))\.json',name)
                and attempt.items()<=read(name).items(),'EXTRA_FILE')
    else:
        extra = set()
        if b['name']=='credential':
            n = result.get('cacheReserved',0)
            need(type(n) is int and n in (0,1),'CACHE')
            if n:
                extra.add('cache-reservation.json')
        else:
            count = result.get('directHttps',0)
            cli = result.get('cliReservations',result.get('cliReserved',0))
            need(type(count) is type(cli) is int and 0<=count<=9 and 0<=cli<=2
                 and (not count or cli==2),'RENEWAL')
            if cli:
                extra.add('cli-reservation.json')
            extra.update(f'http-{i}.json' for i in range(count))
        need(all(read(name)==attempt for name in extra),'RESERVATION')
    need(names==hashes.keys()==set(os.listdir(fd)),'LEDGER_INVENTORY')
    return dict(path=digest(str(root)),owner=identity(root),files=hashes)


@contextmanager
def _attempt(folder,root,b,mode):
    need(isinstance(root,Path) and root.is_absolute() and not root.is_relative_to(folder)
         and not folder.is_relative_to(root) and not any(os.path.lexists(p/'.git') for p in (root,*root.parents)),
         'ATTEMPT_PATH')
    with _directory(root) as fd:
        handle = os.open('entry.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            state = _ledger(fd,root,b,mode)
            yield state
            need(state==_ledger(fd,root,b,mode) and os.path.samestat(os.fstat(handle),
                 os.stat('entry.lock',dir_fd=fd,follow_symlinks=False)),'LEDGER_CHANGED')
        finally:
            os.close(handle)


def _clock(b,prior):
    now,wall = time.monotonic_ns(),time.time_ns()
    need(now<b['expiresNs'] and (prior is None or (now>=prior[0] and wall>=prior[1]
         and abs((wall-prior[1])-(now-prior[0]))<=2_000_000_000)),'HANDOFF_EXPIRED')
    return [now,wall]


def _step(folder,b,key,root,worker_exited,action,mode):
    scope = _scope(folder,b,key)
    build = b['name']=='BUILD'
    stages = ['FORWARD']+(['BUILD_CLOSEOUT.ready',CLOSE] if build else [])+['PURGE.ready',PURGE]
    if action=='RESERVED':
        mode = 'FORWARD'
    else:
        mode = (CLOSE if build else PURGE) if mode is None else mode
        need(mode in (CLOSE,PURGE) and (build or mode==PURGE) and b['name']!='policy'
             and worker_exited is True,'CLEANUP_ONLY')
    current = mode+('.ready' if action=='SAVED' else '')
    previous = stages[:stages.index(current)]
    with _directory(folder.parent) as parent, _directory(folder,True) as fd:
        need(set(os.listdir(fd))==set(previous),'CONSUMED_OR_MISSING')
        # Parent markers outlive accidental replacement of the control directory.
        def marker(name):
            return 'claimed-'+folder.name+'-'+name
        link,clock,ledger = scope,None,None
        for name in previous:
            raw = _read(fd,name)
            mac = hmac.digest(key,encode([link,name])+raw[32:],'sha256')
            need(hmac.compare_digest(mac,raw[:32]) and _read(parent,marker(name))==mac,'HANDOFF_AUTH')
            record = _object(raw[32:])
            link,clock = digest(raw),record['clock']
            ledger = record['ledger']
        now = _clock(b,clock)
        def persist(snapshot):
            body = encode(dict(clock=now,ledger=snapshot))
            mac = hmac.digest(key,encode([link,current])+body,'sha256')
            _write(parent,marker(current),mac)
            _write(fd,current,mac+body)
            need(set(os.listdir(fd))==set(previous+[current]) and _scope(folder,b,key)==scope,'CLAIM_DRIFT')
        if action=='RESERVED':
            persist(None)
        else:
            with _attempt(folder,root,b,mode) as snapshot:
                if action=='CLEANUP_ONLY':
                    need(snapshot==ledger,'HANDOFF_DRIFT')
                elif build and mode==PURGE:
                    need(snapshot['owner']==ledger['owner'] and snapshot['path']==ledger['path']
                         and ledger['files'].items()<=snapshot['files'].items(),'PREFIX_DRIFT')
                persist(snapshot)
                ledger = snapshot
        _clock(b,now)
    return dict(status=action,mode=mode,bindingSha256=digest(b),ledgerSha256=digest(ledger))


def _transition(*args):
    try:
        return _step(*args)
    except (OSError,KeyError,TypeError,RecursionError,OverflowError):
        raise ValueError('HANDOFF_IO') from None


def reserve(folder,binding,key):
    """One durable claim. The caller retains the ephemeral key and exact binding."""
    return _transition(folder,binding,key,None,None,'RESERVED',None)


def save(folder,binding,key,root,worker_exited,mode=None):
    """Seal a complete exited attempt. Never infer exit from an unlocked directory."""
    return _transition(folder,binding,key,root,worker_exited,'SAVED',mode)


def recover(folder,binding,key,root,mode=None):
    """Consume before returning a cleanup-only receipt. This performs no cleanup."""
    return _transition(folder,binding,key,root,True,'CLEANUP_ONLY',mode)
