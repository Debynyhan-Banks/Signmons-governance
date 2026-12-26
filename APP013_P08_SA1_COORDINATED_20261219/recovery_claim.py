"""One disposable cleanup admission. Never finish or replace the forward claim."""
from contextlib import contextmanager
import os
from pathlib import Path

from bound_closeout import _pin
from bound_operator import private
from interruption_review import snapshot
import restart_claim as prior
from review_controls import digest, need

STATE = 'recovery-state'


def _summary(seal):
    return dict(mode='PROOF_ONLY', attemptSha256=seal, independent=True, grantsAbsent=True,
                residuals=[], purged=True, forwardRetryAllowed=False, externalActionAuthorized=False)


def _forward(root, identity, seal):
    need(_pin(seal), 'ATTEMPT')
    need(isinstance(root, Path) and root.is_absolute() and root.name=='signmons-continuous-candidate'
         and root.parent.name.startswith('signmons-candidate-')
         and not any(os.path.lexists(p/'.git') for p in (root,*root.parents)), 'PRIVATE_PATH')
    owner = private(root, root)
    folder = root.parent/'restart-state'
    need(prior.inspect_claim(folder,identity)['status']=='CLAIMED', 'NOT_INTERRUPTED')
    with prior._state(folder,identity) as (fd,scope):
        claim = prior._read(fd,prior.CLAIM)
        need(claim[:64]==scope, 'CLAIM_SCOPE')
    return digest([owner, identity, digest(claim), _summary(seal)])


def _attempt(root, seal):
    need(not os.path.lexists(root/'qualification'), 'QUALIFICATION_PENDING')
    build = root/'build'
    private(build,build)
    rows = snapshot(root.parent)
    files = rows[root.name+'/build']
    need({'attempt.json','journal.json','entry.lock','call-0001.json'}<=files.keys()
         and 'independent-result.json' not in files and digest(rows)==seal, 'ATTEMPT')


@contextmanager
def _state(root, identity, seal, create=False):
    try:
        forward = _forward(root,identity,seal)
        folder = root.parent/STATE
        if create:
            need(not os.path.lexists(folder), 'RECOVERY_CONSUMED')
            _attempt(root,seal)
            folder.mkdir(mode=0o700)  # The directory consumes even a torn reservation.
        owner = private(folder,folder)
        fd = os.open(folder, os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            need(os.path.samestat(folder.lstat(),os.fstat(fd)), 'STATE_REPLACED')
            yield fd,digest(['CLEANUP_ONLY',forward,owner]).encode()
            need(private(folder,folder)==owner and _forward(root,identity,seal)==forward, 'DRIFT')
        finally:
            os.close(fd)
    except FileExistsError:
        raise ValueError('RECOVERY_CONSUMED') from None
    except OSError:
        raise ValueError('RECOVERY_IO') from None


class _Claim:
    def __init__(self, root, identity, seal, nonce):
        self.args = root,identity,seal
        self._nonce,self._pid = nonce,os.getpid()

    def finish(self, summary):
        root,_,seal = self.args
        need(self._pid==os.getpid(), 'RECOVERY_OWNER')
        with _state(*self.args) as (fd,scope):
            need(set(os.listdir(fd))=={prior.CLAIM}, 'RECOVERY_CONSUMED')
            need(prior._read(fd,prior.CLAIM)==prior._seal(scope,self._nonce), 'STALE_RECOVERY')
            need(type(summary) is dict and digest(summary)==digest(_summary(seal)), 'INCOMPLETE')
            prior._purged(root.parent/STATE)
            prior._write(fd,prior.DONE,scope+self._nonce)
        return inspect(*self.args)


def reserve(root, identity, seal):
    with _state(root,identity,seal,create=True) as (fd,scope):
        nonce = os.urandom(32).hex().encode()
        prior._write(fd,prior.CLAIM,prior._seal(scope,nonce))
        _attempt(root,seal)
    return _Claim(root,identity,seal,nonce)


def inspect(root, identity, seal):
    with _state(root,identity,seal) as (fd,scope):
        files = set(os.listdir(fd))
        need(files in ({prior.CLAIM},{prior.CLAIM,prior.DONE}), 'RECOVERY_INVENTORY')
        claim = prior._read(fd,prior.CLAIM)
        need(claim[:64]==scope, 'RECOVERY_SCOPE')
        done = prior.DONE in files
        if done:
            proof = prior._read(fd,prior.DONE)
            need(proof[:64]==scope and claim==prior._seal(scope,proof[64:]), 'STALE_RECOVERY')
            prior._purged(root.parent/STATE)
    return dict(status='RECOVERED' if done else 'CLAIMED',cleanupStillRequired=not done,
                forwardRetryAllowed=False,externalActionAuthorized=False)
