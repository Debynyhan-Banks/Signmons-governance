"""Bounded read-only reader for the disposable operator history. No dispatch."""
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess

import attended_operator as a
from operation_state import identity
from review_controls import digest, need

# One setup, five triples and eleven completion records. No unrelated history.
MAX_RECORDS = 27
RECORD = re.compile(r'APP013_P08_SA1_[A-F0-9]{32}_(?:SESSION|CREDENTIAL|RENEWAL|BUILD_QUALIFY|POLICY|BUILD)_'
                    r'(?:REVIEW|DECISION|APPROVAL|RESPONSE|RESULT|RECEIPT|INDEPENDENT|PURGE)\.json')


class Snapshot:
    """Verify immutable Git additions once. Call verify again at the handoff boundary."""
    def __init__(self, root: Path, review: str, head: str, paths: list[str]):
        need(isinstance(root,Path) and root.parent==Path('/private/tmp')
             and root.name.startswith('signmons-operator-'),'DISPOSABLE')
        self.root, self.owner = root, identity(root)
        self.review, self.head = a.revision(review), a.revision(head)
        need(type(paths) is list and len(paths)<=MAX_RECORDS and all(
            type(p) is str and RECORD.fullmatch(p) for p in paths) and len(set(paths))==len(paths),'PATHS')
        self.git_calls = 0
        self._refs, self._data = {}, {}
        self.branch = self._status()
        self._history(set(paths))
        self.verify()

    def _git(self,*args,data=b''):
        self.git_calls += 1
        try:
            result = subprocess.run(['/usr/bin/git','--no-replace-objects','-c','core.fsmonitor=false',
                                     '-c','core.hooksPath=/dev/null',*args],
                cwd=self.root,env=dict(a.prior.native.ENV,GIT_DIR=str(self.root/'.git'),
                                       GIT_WORK_TREE=str(self.root)),
                capture_output=True,input=data,timeout=5)
        except (OSError,subprocess.TimeoutExpired):
            raise ValueError('HISTORY') from None
        need(result.returncode==0,'HISTORY')
        return result.stdout

    def _status(self):
        repo = self.root/'.git'
        need(identity(self.root)==self.owner and repo.is_dir() and not repo.is_symlink()
             and not any(os.path.lexists(repo/p) for p in ('shallow','info/grafts','objects/info/alternates')),
             'REPOSITORY')
        need(not self._git('for-each-ref','--count=1','refs/replace/'),'REPLACEMENT')
        state = self._git('status','--porcelain=v2','--branch','--no-ahead-behind','-z',
                          '--ignored','--untracked-files=all').split(b'\0')
        need(state[0]==b'# branch.oid '+self.head.encode(),'HEAD_DRIFT')
        need(len(state)==3 and state[1].startswith(b'# branch.head ') and not state[2],'DIRTY')
        return state[1]

    def _history(self,paths):
        # NUL-delimited raw changes preserve exact names. No path filter or
        # rename detection can hide a deletion or a prior use of a record.
        raw = self._git('log','--first-parent','--format=%H %T %P','--raw','-z','--no-abbrev',
                        '--no-renames','--root','--max-count=29',self.head)
        rows = iter(raw.split(b'\0'))
        self.line = []
        commit = None
        self._objects = {}
        expected = self.head
        for item in rows:
            if not item:
                break
            if item.startswith((b'\n:',b':')):
                fields = item.split()
                need(commit and len(fields)==5 and fields[:2]==[b':000000',b'100644']
                     and fields[4]==b'A','IMMUTABLE')
                name = next(rows,b'').decode()
                need(name not in self._refs and (name=='README' if commit==self.review else name in paths),
                     'REUSED_PATH')
                data = self._file(name)
                oid = hashlib.sha1(b'blob %d\0'%len(data)+data,usedforsecurity=False).hexdigest()
                need(oid.encode()==fields[3],'BLOB_DRIFT')
                self._objects[oid] = 'blob'
                self._refs[name] = dict(path=name,commit=commit,sha256=digest(data))
                self._data[name] = data
            else:
                header = item.decode().split()
                need(len(header) in (2,3) and header[0]==expected,'ANCESTRY')
                commit,tree = header[:2]
                self._objects[commit] = 'commit'
                self._objects[tree] = 'tree'
                self.line.append(commit)
                expected = header[2] if len(header)==3 else None
        need(self.line and expected is None and self.line[-1]==self.review and
             set(self._refs)==paths|{'README'},'REVIEW_ANCESTRY')

    def _verify_objects(self):
        # A clean index and matching worktree do not establish that the
        # underlying receipts and their first-parent history are still present.
        query = b''.join(oid.encode()+b'\n' for oid in self._objects)
        raw = self._git('cat-file','--batch',data=query)
        pos = 0
        for oid,kind in self._objects.items():
            end = raw.find(b'\n',pos)
            header = raw[pos:end].split()
            need(end>=pos and len(header)==3 and header[:2]==[oid.encode(),kind.encode()]
                 and header[2].isdigit(),'MISSING_OBJECT')
            start = end+1
            end = start+int(header[2])
            need(raw[end:end+1]==b'\n','SHORT_OBJECT')
            digest_input = kind.encode()+b' '+header[2]+b'\0'+raw[start:end]
            need(hashlib.sha1(digest_input,usedforsecurity=False).hexdigest()==oid,'OBJECT_DRIFT')
            pos = end+1
        need(pos==len(raw),'EXTRA_OBJECT')

    def _file(self,name):
        path = self.root/name
        try:
            fd = os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
            with os.fdopen(fd,'rb') as f:
                info = os.fstat(fd)
                need(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1
                     and stat.S_IMODE(info.st_mode)==0o600 and info.st_size<=131072,'FILE')
                data = f.read(131073)
            need(len(data)==info.st_size and os.path.samestat(info,path.lstat()),'FILE_DRIFT')
            return data
        except OSError:
            raise ValueError('FILE') from None

    def ref(self,path):
        need(type(path) is str and path!='README' and path in self._refs,'REFERENCE')
        return self._refs[path].copy()

    def read(self,ref,path,after):
        need(type(ref) is dict and ref==self.ref(path),'REFERENCE')
        need(after in self.line and self.line.index(ref['commit'])<self.line.index(after),'ORDER')
        data = self._data[path]
        need(self._file(path)==data,'FILE_DRIFT')
        return data

    def current(self,session,name):
        need(name in a.ORDER,'STAGE')
        blocked = [a.filename(session,name,'RESULT')]
        blocked.extend(a.filename(session,n,'DECISION') for n in a.ORDER[a.ORDER.index(name)+1:])
        need(self._refs.keys().isdisjoint(blocked),'SUPERSEDED')
        self.verify()

    def verify(self):
        need(set(os.listdir(self.root))==self._refs.keys()|{'.git'} and
             all(self._file(p)==raw for p,raw in self._data.items()),'FILE_DRIFT')
        need(self._status()==self.branch,'BRANCH_DRIFT')
        self._verify_objects()
