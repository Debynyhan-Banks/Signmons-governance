"""Disposable proof only. An interrupted reservation never licenses forward work."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import stat

import first_run_timing as rule
from disabled_operator import RULE
from review_controls import digest, need

# Canonical bound_results.json operator and timing.stageEnds respectively.
OPERATOR = '2575f836f0f9ac35a830699f5735670803ba75232cf16a98e06ea90ba42516af'
ENDS = '094b402bbd212d2e483af0e34e0346fd7429dc26bdc4eb45f3ec120e03ac139a'
CLAIM, DONE = 'claim', 'complete'


@contextmanager
def _state(folder, identity):
    need(type(identity) is str and re.fullmatch('[0-9a-f]{64}',identity)
         and identity!='0'*64,'IDENTITY')
    need(isinstance(folder,Path) and folder.is_absolute() and folder.name=='restart-state'
         and folder.parent.name.startswith('signmons-candidate-'),'PRIVATE_PATH')
    try:
        need(folder.resolve(strict=True)==folder,'PRIVATE_PATH')
        for path in (folder.parent,folder):
            info = path.lstat()
            need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.getuid()
                 and stat.S_IMODE(info.st_mode)==0o700,'PRIVATE_MODE')
        fd = os.open(folder,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            need(os.path.samestat(info,os.fstat(fd)),'STATE_REPLACED')
            yield fd,digest(['PROOF_ONLY',identity,info.st_dev,info.st_ino]).encode()
            need(os.path.samestat(info,folder.lstat()),'STATE_REPLACED')
        finally:
            os.close(fd)
    except FileExistsError:
        raise ValueError('CLAIM_CONSUMED') from None
    except OSError:
        raise ValueError('CLAIM_IO') from None


def _write(fd,name,raw):
    # Fixed names, independent of identity. A short or torn write stays consumed.
    raw += hashlib.sha256(raw).hexdigest().encode()
    handle = os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
    try:
        need(os.write(handle,raw)==len(raw),'SHORT_WRITE')
        os.fsync(handle)
    finally:
        os.close(handle)
    os.fsync(fd)


def _read(fd,name):
    handle = os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
    try:
        info = os.fstat(handle)
        need(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode)==0o600
             and info.st_uid==os.getuid() and info.st_nlink==1,'PRIVATE_RECORD')
        data = os.read(handle,193)
        need(re.fullmatch(b'[0-9a-f]{192}',data)
             and hashlib.sha256(data[:128]).hexdigest().encode()==data[128:],'CLAIM_FORMAT')
        return data[:128]
    finally:
        os.close(handle)


def _seal(scope,nonce):
    return scope+hashlib.sha256(scope+nonce).hexdigest().encode()


def _purged(folder):
    root = folder.parent/'signmons-continuous-candidate'
    need(root.is_dir() and root.resolve()==root and all(not os.path.lexists(root/name)
         for name in ('qualification','build')),'PURGE_PENDING')


def _complete(identity,operator,timing):
    fixture = 'synthetic-'+identity+'-continuous'
    elapsed = dict(buildSubmission=1000000,buildObservation=1390000,
                   buildCleanup=184000,independentCleanup=96000)
    transcript = digest([RULE,identity,fixture,rule.fixture_events(fixture,elapsed)])
    expected = dict(rule.HOLD,reason='SYNTHETIC_COMPLETE',stopped=False,completedFields=25,
                    pendingField=None,packageSha256=identity,fixture=fixture,transcriptSha256=transcript,
                    cleanupStillRequired=False,stopForward=True)
    need(digest(operator)==OPERATOR and type(timing) is dict and set(timing)=={'stageEnds','status'}
         and digest(timing['stageEnds'])==ENDS and digest(timing['status'])==digest(expected),'INCOMPLETE')


class _Claim:
    def __init__(self,folder,identity,nonce):
        self.folder,self.identity,self._nonce,self._pid = folder,identity,nonce,os.getpid()

    def finish(self,operator,timing):
        need(self._pid==os.getpid(),'CLAIM_OWNER')
        with _state(self.folder,self.identity) as (fd,scope):
            need(set(os.listdir(fd))=={CLAIM},'CLAIM_CONSUMED')
            need(_read(fd,CLAIM)==_seal(scope,self._nonce),'STALE_CLAIM')
            _complete(self.identity,operator,timing)
            _purged(self.folder)
            _write(fd,DONE,scope+self._nonce)
        return inspect_claim(self.folder,self.identity)


def reserve(folder,identity):
    """Keep the per-reservation nonce in the winning process until verified purge."""
    with _state(folder,identity) as (fd,scope):
        need(not os.listdir(fd),'CLAIM_CONSUMED')
        nonce = os.urandom(32).hex().encode()
        _write(fd,CLAIM,_seal(scope,nonce))
    return _Claim(folder,identity,nonce)


def inspect_claim(folder,identity):
    with _state(folder,identity) as (fd,scope):
        files = set(os.listdir(fd))
        need(files in ({CLAIM},{CLAIM,DONE}),'CLAIM_INVENTORY')
        claim = _read(fd,CLAIM)
        need(claim[:64]==scope,'CLAIM_SCOPE')
        complete = DONE in files
        if complete:
            done = _read(fd,DONE)
            need(done[:64]==scope and claim==_seal(scope,done[64:]),'STALE_COMPLETION')
            _purged(folder)
    return dict(status='COMPLETE' if complete else 'CLAIMED',cleanupStillRequired=not complete,
                forwardRetryAllowed=False,externalActionAuthorized=False)
