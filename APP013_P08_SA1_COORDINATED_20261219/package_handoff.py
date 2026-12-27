"""One private same-boot handoff from a stopped synthetic Build to cleanup."""
from contextlib import contextmanager
import hmac
import json
import os
from pathlib import Path
import stat
import time

import bound_closeout
from bound_operator import private
import bound_sources
import interruption_review as prior
import recovery_claim
import recovery_worker
from review_controls import digest, need

FOLDER = 'cleanup-envelope'
LIMIT = 512000


def _check(root, identity, payload):
    """Reject anything except recovery_review.scenario's stopped attempt."""
    try:
        need(type(payload) is bytes and 0<len(payload)<=LIMIT,'HANDOFF_SIZE')
        data = json.loads(payload)
        need(type(data) is list and json.dumps(data,allow_nan=False).encode()==payload,'HANDOFF_JSON')
        record,pins,run,handoff,result,token = data
        need(run==identity and set(handoff)=={'plan','fixture','case','at','ownerVerified','seal','timingSha256'}
             and not os.path.lexists(root.parent/recovery_claim.STATE),'HANDOFF_SCOPE')
        binding = bound_sources.verify(root,record,pins)
        need(binding==bound_closeout.BINDING and token==digest([identity,binding,handoff,result]),'HANDOFF_LINK')
        recovery_claim._forward(root,identity,handoff['seal'])
        recovery_claim._attempt(root,handoff['seal'])
        plan,case = handoff['plan'],handoff['case']
        recovery_worker.limits(case,handoff['at'])
        prior.interrupted(root,case,result)
        need(plan['execution']=='PROOF_ONLY' and plan['stage']=='BUILD'
             and handoff['ownerVerified'] is case.startswith('cleanup')
             and bound_closeout._read(root/'build'/'attempt.json')==
                 dict(operationId=plan['operationId'],planSha256=digest(plan))
             and recovery_worker.timing(root,plan)[1]==handoff['timingSha256'],'HANDOFF_ATTEMPT')
    except (ValueError,KeyError,TypeError,AttributeError,RecursionError):
        raise ValueError('HANDOFF_INPUT') from None


@contextmanager
def _directory(root,identity,key,create):
    need(isinstance(root,Path) and root.is_absolute() and root.name=='signmons-continuous-candidate'
         and root.parent.name.startswith('signmons-candidate-')
         and not any(os.path.lexists(p/'.git') for p in (root,*root.parents)),'PRIVATE_ROOT')
    need(bound_closeout._pin(identity) and type(key) is bytes and len(key)==32 and any(key),'HANDOFF_KEY')
    folder = root.parent/FOLDER
    try:
        owner = private(root,root)
        private(root.parent,root.parent)
        if create:
            folder.mkdir(mode=0o700)
            parent = os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                os.fsync(parent)
            finally:
                os.close(parent)
        location = private(folder,folder)
        fd = os.open(folder,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            need(os.path.samestat(folder.lstat(),os.fstat(fd)),'HANDOFF_DIR')
            need('consumed' not in os.listdir(fd),'HANDOFF_CONSUMED')
            yield fd,digest(['SYNTHETIC_CLEANUP_V1',identity,owner,location]).encode()
            need(private(folder,folder)==location and private(root,root)==owner,'HANDOFF_DIR')
        finally:
            os.close(fd)
    except FileExistsError:
        raise ValueError('HANDOFF_CONSUMED') from None
    except OSError:
        raise ValueError('HANDOFF_IO') from None


def _read(fd):
    handle = os.open('envelope',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
    try:
        info = os.fstat(handle)
        need(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode)==0o600 and info.st_nlink==1
             and info.st_uid==os.getuid() and 48<info.st_size<=LIMIT+48,'HANDOFF_FILE')
        raw = os.read(handle,info.st_size+1)
        need(len(raw)==info.st_size and os.path.samestat(info,os.stat('envelope',dir_fd=fd,
             follow_symlinks=False)),'HANDOFF_CHANGED')
        return raw
    finally:
        os.close(handle)


def save(root,identity,payload,key,expires_ns):
    """Persist authenticated fixture bytes. Only the caller retains the random key."""
    start = time.monotonic_ns()
    need(type(expires_ns) is int and start<expires_ns<2**63,'HANDOFF_EXPIRED')
    with _directory(root,identity,key,True) as (fd,scope):
        _check(root,identity,payload)
        body = start.to_bytes(8)+expires_ns.to_bytes(8)+payload
        raw = hmac.digest(key,scope+body,'sha256')+body
        with os.fdopen(os.open('envelope',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,
                              0o600,dir_fd=fd),'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.fsync(fd)
        need(_read(fd)==raw and start<=time.monotonic_ns()<expires_ns,'HANDOFF_SAVE')


def load(root,identity,key):
    """Consume before returning bytes. No restart, including on a later failure."""
    with _directory(root,identity,key,False) as (fd,scope):
        raw = _read(fd)
        need(hmac.compare_digest(raw[:32],hmac.digest(key,scope+raw[32:],'sha256')),'HANDOFF_AUTH')
        start,expires = int.from_bytes(raw[32:40]),int.from_bytes(raw[40:48])
        now = time.monotonic_ns()
        need(start<=now<expires,'HANDOFF_EXPIRED')
        _check(root,identity,raw[48:])
        marker = os.open('consumed',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
        os.close(marker)
        os.fsync(fd)
        need(set(os.listdir(fd))=={'consumed','envelope'} and _read(fd)==raw,'HANDOFF_CHANGED')
        os.unlink('envelope',dir_fd=fd)
        os.fsync(fd)
        need(now<=time.monotonic_ns()<expires,'HANDOFF_EXPIRED')
        return raw[48:]
