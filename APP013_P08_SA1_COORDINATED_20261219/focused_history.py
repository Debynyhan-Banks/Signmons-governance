"""Append one canonical record group and verify its committed bytes. Never resume."""
import fcntl
import hashlib
import os
from pathlib import Path
import subprocess
from uuid import UUID

import attended_operator as a
import operational_access
from integrated_records import TRIPLE, FINAL
from operator_history import Snapshot
from review_controls import digest, need

FOCUSED = Path('/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery')
GROUPS = [('SESSION',('REVIEW',))]+[(n,k) for n in a.ORDER for k in (TRIPLE,FINAL[n])]


def _identity():
    operational_access.require_dispatch()
    # Only the configured Git name and email. Do not inherit helpers, includes,
    # signing settings or other user config. Never print or publish the output.
    env = dict(a.prior.native.ENV,HOME=str(FOCUSED.parent.parent))
    del env['GIT_CONFIG_GLOBAL']
    variables = {}
    for key in ('user.name','user.email'):
        p = subprocess.run(['/usr/bin/git','config','--global','--no-includes','--get',key],
                           env=env,cwd=FOCUSED,capture_output=True,timeout=5)
        value = p.stdout.decode().removesuffix('\n')
        need(p.returncode==0 and value.strip() and value.isprintable(),'GIT_IDENTITY')
        variables[key] = value
    return variables


class History:
    """The caller validates record semantics. Only the next exact group can append."""
    _file = Snapshot._file
    _verify_objects = Snapshot._verify_objects
    ref = Snapshot.ref
    read = Snapshot.read

    def __init__(self,root:Path,review:str,sid:str):
        need(isinstance(root,Path) and root.resolve(strict=True)==root and
             (root==FOCUSED==a.HERE.parent or
              root.parent==Path('/private/tmp') and root.name.startswith('signmons-connected-')),'ROOT')
        need(type(sid) is str and str(UUID(sid))==sid and UUID(sid).version==4,'SESSION')
        self.root,self.sid,self.review = root,sid,a.revision(review)
        self.owner = root.stat()
        self.line,self.head = [review],review
        self._refs,self._data,self._objects = {},{},{}
        self.git_calls,self.stopped = 0,False
        self._status()
        self._objects[review] = 'commit'
        self._objects[self._git('rev-parse',review+'^{tree}').decode().strip()] = 'tree'
        self._verify_objects()
        need(not self._git('log','-1','--all','--full-history','--format=%H','--',
                           a.filename(sid,'*','*')),'REUSED_SESSION')
        if root!=FOCUSED:
            need(self._git('rev-list','--parents','-1',review).split()==[review.encode()]
                 and self._git('ls-tree','-r','--name-only',review) in (b'',b'README\n'),'FRESH_HISTORY')
        self._identity = None

    def _git(self,*args,data=b''):
        real = self.root==FOCUSED
        if args[0] in ('add','commit'):
            if real:
                operational_access.require_dispatch()
        else:
            need(args[0] in ('log','var','remote','rev-parse','rev-list','ls-tree','for-each-ref',
                             'status','diff','diff-tree','show','cat-file','symbolic-ref'),'COMMAND')
        env = dict(a.prior.native.ENV)
        options = ['-c','core.fsmonitor=false','-c','user.useConfigOnly=true']
        if real:
            if args[0] in ('var','commit'):
                selected = _identity()
                need(digest(selected)==self._identity,'GIT_IDENTITY_DRIFT')
                env.update(GIT_CONFIG_COUNT='2', GIT_CONFIG_KEY_0='user.name',
                           GIT_CONFIG_VALUE_0=selected['user.name'],GIT_CONFIG_KEY_1='user.email',
                           GIT_CONFIG_VALUE_1=selected['user.email'])
        else:
            need(self.root.parent==Path('/private/tmp') and self.root.name.startswith('signmons-connected-')
                 and (self.root/'.git').is_dir() and not (self.root/'.git').is_symlink(),'DISPOSABLE')
            env.update(GIT_DIR=str(self.root/'.git'),GIT_WORK_TREE=str(self.root))
            options.extend(('-c','user.name=Synthetic','-c','user.email=fixture@example.invalid',
                            '-c','core.hooksPath=/dev/null','-c','commit.gpgSign=false'))
        self.git_calls += 1
        try:
            p = subprocess.run(['/usr/bin/git','--no-replace-objects',*options,*args],input=data,
                               cwd=self.root,env=env,capture_output=True,timeout=10)
        except (OSError,subprocess.TimeoutExpired):
            raise ValueError('GIT_UNKNOWN') from None
        need(p.returncode==0,'GIT_UNKNOWN')
        return p.stdout

    def _status(self):
        root = self.root
        need(root.resolve(strict=True)==root and os.path.samestat(self.owner,root.stat()),'ROOT_DRIFT')
        if root!=FOCUSED:
            need(a.recovery.identity(root) and not self._git('remote'),'DISPOSABLE')
        info = self._git('rev-parse','--show-toplevel','--path-format=absolute',
                         '--git-common-dir','--is-shallow-repository').decode().splitlines()
        common = (FOCUSED.parent/'signmons-governance' if root==FOCUSED else root)/'.git'
        need(info==[str(root),str(common),'false'] and not any(os.path.lexists(common/p)
             for p in ('info/grafts','objects/info/alternates')) and
             not self._git('for-each-ref','--count=1','refs/replace/'),'REPOSITORY')
        need(self._git('symbolic-ref','--short','HEAD')==(a.BRANCH+'\n').encode()
             and self._git('rev-parse','HEAD').strip()==self.head.encode(),'HEAD_DRIFT')
        need(not self._git('status','--porcelain','--ignored','--untracked-files=all'),'DIRTY')

    def verify(self):
        need(not self.stopped,'STOPPED')
        self._status()
        need(all(self._file(p)==raw for p,raw in self._data.items()),'FILE_DRIFT')
        if self._objects:
            self._verify_objects()

    def current(self,sid,name):
        need(sid==self.sid and name in a.ORDER,'SESSION')
        Snapshot.current(self,sid,name)

    def packet(self,name):
        self.current(self.sid,name)
        def ref(n,k):
            return self.ref(a.filename(self.sid,n,k))
        stages = []
        for stage in a.ORDER:
            kinds = TRIPLE if stage==name else TRIPLE+FINAL[stage]
            stages.append({k.lower():ref(stage,k) for k in kinds})
            if stage==name:
                return dict(session=self.sid,setup=ref('SESSION','REVIEW'),stages=stages)

    def publish(self,name,bundle):
        if self.root==FOCUSED:
            operational_access.require_dispatch()
        self.verify()
        if self.root==FOCUSED and self._identity is None:
            self._identity = digest(_identity())
            for key in ('GIT_AUTHOR_IDENT','GIT_COMMITTER_IDENT'):
                need(self._git('var',key).strip(),'GIT_IDENTITY')
        step = len(self.line)-1
        need(step<len(GROUPS) and GROUPS[step][0]==name and type(bundle) is dict,'ORDER')
        paths = {a.filename(self.sid,name,k):k.lower() for k in GROUPS[step][1]}
        files = bundle.copy()
        need(files.keys()==paths.keys(),'GROUP')
        for raw in files.values():
            need(type(raw) is bytes and len(raw)<=131072 and a.recovery._object(raw) is not None,'RECORD')
        self.stopped = True
        fd = os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            need(os.path.samestat(self.owner,os.fstat(fd)),'ROOT_DRIFT')
            self._status()
            for path,raw in files.items():
                a.recovery._write(fd,path,raw)
            self._git('add','--',*paths)
            need(set(self._git('diff','--cached','--name-only','-z').decode().split('\0')[:-1])==set(paths)
                 and self._git('rev-parse','HEAD').strip()==self.head.encode()
                 and self._git('symbolic-ref','--short','HEAD').strip()==a.BRANCH.encode(),'STAGING')
            self._git('commit','--only','-qm','SA1 '+name+' '+next(iter(paths.values())),
                      '--',*paths)
            refs = self._readback(paths,files)
        finally:
            os.close(fd)
        self.stopped = False
        return refs

    def _readback(self,paths,files):
        line = self._git('show','-s','--format=%H %T %P','HEAD').decode().split()
        need(len(line)==3 and line[2]==self.head,'PARENT')
        head,tree,prior = line
        self._objects.update({head:'commit',tree:'tree'})
        self.line.insert(0,head)
        self.head = head
        changes = self._git('diff-tree','--no-commit-id','--raw','--no-abbrev','--no-renames','-r',head)
        expected = []
        for path in sorted(paths):
            raw = files[path]
            oid = hashlib.sha1(b'blob %d\0'%len(raw)+raw,usedforsecurity=False).hexdigest()
            expected.append(':000000 100644 '+'0'*40+' '+oid+' A\t'+path+'\n')
            self._objects[oid] = 'blob'
            self._refs[path] = dict(commit=head,path=path,sha256=digest(raw))
            self._data[path] = raw
        need(changes==''.join(expected).encode(),'COMMIT_DRIFT')
        self._status()
        self._verify_objects()
        need(all(self._file(p)==raw for p,raw in self._data.items()),'FILE_DRIFT')
        for path,raw in files.items():
            need(self.read(self.ref(path),path,prior)==raw,'READBACK')
        return {k:self.ref(p) for p,k in paths.items()}
