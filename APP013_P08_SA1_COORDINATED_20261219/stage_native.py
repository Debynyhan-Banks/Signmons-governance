"""Read-only source portion of SA1 transport admission, isolated from operational inputs."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent/'signmons-backend-sa1-stage-20261227'
COMMIT = '0a1e6261b257cd28288d006642678f87eb693a1f'
PARENT = '566de6765a5a1735cd2ada3293ab40e347a46863'
TREE = '5d1b04d950771a3c78ced98f30dd4de8d0fd5d54'
APP = 'evidence/APP-013/'
SA1 = APP+'p08-sa1-release-local-20261129/'
NATIVE = 'p08-native-entry-local-20261101/source/'
QUAL = 'p08-https-output-category-local-20261029/source/'
MANIFEST = 'source-manifest.json'
ENV = dict(PATH='/usr/bin:/bin',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,
           GIT_NO_LAZY_FETCH='1',GIT_ALLOW_PROTOCOL='',GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _git(*args):
    return subprocess.run(['/usr/bin/git','--no-replace-objects',*args],cwd=ROOT,env=ENV,
                          capture_output=True,check=True,timeout=20).stdout


def _checkout(root, commit):
    need(root==ROOT and ROOT.resolve(strict=True)==ROOT, 'STAGE_PATH')
    need(type(commit) is str and commit==COMMIT, 'STAGE_COMMIT')
    revision = _git('show','-s','--format=%H %P %T','HEAD').decode().split()
    need(revision==[COMMIT,PARENT,TREE], 'STAGE_TREE')
    need(not _git('branch','--show-current').strip(), 'DETACHED')
    need(not _git('status','--porcelain','--untracked-files=all','--ignored'), 'STAGE_DRIFT')


def _sources(read):
    # Match the native entries exactly, including only path-shaped lockedSources.
    release = json.loads(read(SA1+MANIFEST))
    pins = {SA1+k:v for k,v in release['files'].items()}
    pins.update({APP+k:v for k,v in release['reuse'].items()})
    pins[SA1+MANIFEST] = '2aedfef71856f52716837ba5b131f73135a1ff657312500c8d2ec7745f9e4852'
    for prefix, expected in ((QUAL,'5e9f5b71f5fea324a6df58ac62e97f9b084912db5194f4b9bf362bac4d8cff3d'),
                             (NATIVE,'26301220fc6b4b2fc7bf52bc4a69c193196897241b89a6f99d486f70e7075637')):
        path = APP+prefix+MANIFEST
        pins[path] = expected
        dep = json.loads(read(path))
        for group,base in (('files',APP+prefix),('lockedSources',APP),('producerDependencies',APP)):
            for name,pin in dep.get(group,{}).items():
                if group!='lockedSources' or '/' in name:
                    need(pins.setdefault(base+name,pin)==pin, 'CONFLICT')
    for name,pin in pins.items():
        info = (ROOT/name).lstat()
        need(info.st_nlink==1 and stat.S_ISREG(info.st_mode) and not info.st_mode & 0o111, 'SOURCE_TYPE')
        need(hashlib.sha256(read(name)).hexdigest()==pin, 'BUILD_COMMITTED_SOURCE')
    need(json.loads(read(SA1+'release-binding.json'))==dict(version=1,status='DISABLED'),'RELEASE')
    return pins


# Historical restoration verifies this exact 20-file lock from its fixed
# backend path, including compiled output and two local pg library files.
BACKEND = ROOT.parent/'signmons-backend-r08-recovery'
LOCK = '28f5e9ecb42c864a671c20cbc4217da1b5b3ef022441dc5ded06d8b0e7100880'


def _locks():
    raw = (ROOT/APP/'p08-restoration-local-20261028/source/auth/reuse/backend-lock.json').read_bytes()
    need(hashlib.sha256(raw).hexdigest()==LOCK, 'RESTORE_LOCK')
    return {BACKEND/name for name in json.loads(raw)}


def _offline(event, args):
    if event.startswith(('socket.','subprocess.','sqlite3.')) or event in ('os.system','os.exec','os.posix_spawn'):
        raise RuntimeError('OFFLINE')
    if event=='open':
        if len(args)!=3 or not isinstance(args[0],(str,bytes)) or type(args[2]) is not int or (
                args[2] & (os.O_CREAT|os.O_APPEND|os.O_TRUNC|os.O_RDWR|os.O_WRONLY)):
            raise RuntimeError('SOURCE_ONLY')
        path = Path(os.fsdecode(args[0])).absolute()
        target = path.resolve()
        if path.is_relative_to(BACKEND) and target==path and path in _locks():
            return
        if not any(path.is_relative_to(base) and target.is_relative_to(base.resolve())
                   for base in (ROOT/APP,Path(sys.base_prefix))):
            raise RuntimeError('SOURCE_ONLY')


def _native():
    need(sys.flags.isolated and sys.dont_write_bytecode and Path.cwd()==ROOT,'ISOLATION')
    sys.addaudithook(_offline)
    passed = []
    check = 'contract.verify_local'
    try:
        sys.path.insert(0,str(ROOT/SA1))
        import contract as c
        need(c.BACKEND==ROOT and c.DEPENDENCY_MANIFESTS==(QUAL+MANIFEST,NATIVE+MANIFEST),'SOURCE_ROOT')
        c.verify_local()
        passed.append(check)
        check = 'authority.verify_sources'
        sys.path[:0] = [str(ROOT/APP/NATIVE),str(ROOT/APP/QUAL)]
        import authority
        need(authority.BACKEND==ROOT, 'SOURCE_ROOT')
        authority.verify_sources()
        passed.append(check)
        check = 'qualification.model.verify_local_manifest'
        import qualification_launch as q
        need(q.model.ROOT==ROOT/APP/QUAL, 'SOURCE_ROOT')
        q.model.verify_local_manifest()
        passed.append(check)
        check = 'qualification.model.verify_locked_sources'
        q.model.verify_locked_sources()
        passed.append(check)
    except Exception as exc:
        code = str(exc) if re.fullmatch('[A-Z][A-Z0-9_]{1,75}',str(exc)) else type(exc).__name__
        return dict(status='REFUSED',firstRefusal=dict(check=check,reason=code),validators=passed)
    return dict(status='VERIFIED',firstRefusal=None,validators=passed)


def verify(root: Path, commit: str) -> dict:
    _checkout(root,commit)
    from review_controls import digest, _reader
    pins = _sources(_reader(root,commit))
    child = subprocess.run([sys.executable,'-IBS',str(HERE/'stage_native.py')],cwd=root,
                           env=dict(ENV,HOME=str(root)),stdin=subprocess.DEVNULL,
                           capture_output=True,timeout=30)
    need(child.returncode==0 and not child.stderr and len(child.stdout)<1024, 'SOURCE_CHILD')
    _checkout(root,commit)
    return dict(json.loads(child.stdout),committedFiles=len(pins),sourcePinsSha256=digest(pins),
                release='DISABLED',externalActionAuthorized=False,restorationLockSha256=LOCK,
                restorationCheckout=BACKEND.name,restorationFiles=len(_locks()))


if __name__=='__main__':
    need(len(sys.argv)==1, 'NO_ARGUMENTS')
    _checkout(ROOT,COMMIT)
    print(json.dumps(_native(),allow_nan=False))
