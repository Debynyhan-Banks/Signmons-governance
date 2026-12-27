"""Proof-only decision records, immutable local history and one-use claims."""
import json
import os
from pathlib import Path
import stat
import subprocess
import uuid

from review_controls import digest, need
import stage_native as native

ORDER = ('credential','renewal','BUILD_QUALIFY','policy','BUILD')
# Virtual seconds relative to credential entry, never wall-clock appointments.
# Each fixture decision is issued separately after its predecessor closes.
TIMES = {
    'credential': (-130,-120,0,1,150),
    'renewal': (210,240,360,361,1418),
    'BUILD_QUALIFY': (1600,1658,1778,1779,2857),
    'policy': (2890,2900,2950,2950,None),
    'BUILD': (3200,3260,3420,3421,6209),
}
PURGE = dict(credential=240,renewal=1620,BUILD_QUALIFY=2858,BUILD=6900)
PROOF = 'PROOF_ONLY'


def encode(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def identity(path):
    info = path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISDIR(info.st_mode) and
         info.st_uid==os.getuid() and stat.S_IMODE(info.st_mode)==0o700,'PRIVATE_ROOT')
    return [info.st_dev,info.st_ino]


def snapshot(root):
    owner = identity(root)
    rows = {}
    for path in root.iterdir():
        info = path.lstat()
        need(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1
             and stat.S_IMODE(info.st_mode)==0o600 and info.st_size<=1048576,'PRIVATE_FILE')
        rows[path.name] = digest(path.read_bytes())
    need({'attempt.json','result.json','entry.lock'}<=rows.keys(),'ATTEMPT_FILES')
    return dict(owner=owner,files=rows)


def issue(name,ids,summary,previous):
    approved,recorded,start,_,_ = TIMES[name]
    return dict(execution=PROOF,action='SIMULATE_ONCE',session=ids['session'],name=name,
                operationId=ids[name],targetOperationId=ids['BUILD'],reviewSha256=summary['reviewSha256'],
                requestSha256=summary['reviews'][name]['requestSha256'],previousSha256=digest(previous),
                toolCommit=summary['toolCommit'],applicationSource=summary['applicationSource'],
                approved=approved,recorded=recorded,start=start,attendedUntil=7200,noOverlap=True,
                role='synthetic-owner',externalActionAuthorized=False,approvedSpendUsd=0,retry=False)


def check_time(row,prior,now,elapsed,cleanup=False):
    approved,recorded,start = (row[k] for k in ('approved','recorded','start'))
    name = row['name']
    need(all(type(i) is int for i in (prior,approved,recorded,start,now,elapsed))
         and prior<approved<=recorded and 0<=elapsed and abs(recorded+elapsed-now)<=2,'CLOCK')
    lead = 0 if name=='policy' else 120
    need(elapsed>=lead and start>=recorded+lead and start+59<=approved+600,'FRESHNESS')
    if name=='credential':
        need(start==0 and recorded==-120,'CREDENTIAL_TIME')
    elif name=='renewal':
        need(start==max(300,recorded+120) and start+60<=660,'RENEWAL_TIME')
    elif name=='BUILD_QUALIFY':
        need(720<=prior<1560 and start==max(prior+360,recorded+120)
             and start+1080<=3060 and start+1080+360<=3420,'QUALIFICATION_TIME')
    elif name=='policy':
        need(prior<start<3300,'POLICY_TIME')
    else:
        need(name=='BUILD' and approved>=3000 and recorded<=3300 and start==3420,'BUILD_TIME')
    first,end = (start+60,PURGE[name]) if cleanup else (start,start+60)
    need(first<=min(now,recorded+elapsed) and max(now,recorded+elapsed)<end,'WINDOW')


class Session:
    """One private Git history. No changes to either project or global Git settings."""
    def __init__(self,folder,summary):
        self.folder,self.summary = folder,summary
        self.owner = identity(folder)
        need(folder.name.startswith('signmons-operation-') and not any(folder.iterdir()),'NEW_SESSION')
        self.ids = {k:str(uuid.uuid4()) for k in ('session',*ORDER)}
        need(len(set(self.ids.values()))==6 and summary['decisionOrder']==list(ORDER),'IDENTITIES')
        need(digest((json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())==
             'bdb0e9024848e7e952f85f049b7d53eeb4b488ce989d052ea93a2904d1a17e09','PLANNER_RESULT')
        self.binding = digest([self.ids,summary,self.owner,TIMES,PURGE])
        self.log = []
        self.pending = None
        self.git('init','--bare','--quiet','--template=','.')
        (folder/'claims').mkdir(mode=0o700)
        self.claim_root = identity(folder/'claims')

    def git(self,*args,data=b''):
        need(identity(self.folder)==self.owner,'ROOT_CHANGED')
        env = dict(native.ENV,HOME=str(self.folder),GIT_AUTHOR_NAME='Local Proof',
                   GIT_COMMITTER_NAME='Local Proof',GIT_AUTHOR_EMAIL='proof@example.invalid',
                   GIT_COMMITTER_EMAIL='proof@example.invalid')
        return subprocess.run(['/usr/bin/git','--no-replace-objects',*args],cwd=self.folder,env=env,
                              input=data,capture_output=True,check=True,timeout=10).stdout

    def previous(self):
        return self.log[-1] if self.log else None

    def verify_binding(self):
        need(digest([self.ids,self.summary,self.owner,TIMES,PURGE])==self.binding,'SESSION_DRIFT')

    def expected(self,name):
        self.verify_binding()
        need(len(self.log)<len(ORDER) and name==ORDER[len(self.log)],'ORDER')
        return issue(name,self.ids,self.summary,self.previous())

    def commit(self,row):
        name = row['name']
        raw = encode(row)
        need(self.pending is None and raw==encode(self.expected(name)),'DECISION')
        blob = self.git('hash-object','-w','--stdin',data=raw).strip()
        tree = self.git('mktree',data=b'100644 blob '+blob+b'\tdecision.json\n').decode().strip()
        parent = ['-p',self.previous()['commit']] if self.log else []
        revision = self.git('commit-tree',tree,*parent,'-m','Proof only '+name).decode().strip()
        self.git('update-ref','refs/heads/proof',revision,parent[-1] if parent else '0'*40)
        self.pending = revision
        return revision

    def verify(self,name,revision,now,elapsed,cleanup=False):
        need(revision==self.pending and type(revision) is str,'REFERENCE')
        row = self.expected(name)
        prior = self.previous()['finished'] if self.log else -600
        check_time(row,prior,now,elapsed,cleanup)
        need(self.git('rev-parse','refs/heads/proof').decode().strip()==revision
             and self.git('show',revision+':decision.json')==encode(row),'COMMITTED_DECISION')
        return row

    def claim(self,name,mode,record):
        folder = self.folder/'claims'
        need(identity(folder)==self.claim_root and name in ORDER and mode in ('forward','cleanup','complete'),'CLAIM')
        path = folder/(name+'-'+mode)
        try:
            fd = os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
        except FileExistsError:
            raise ValueError('CONSUMED') from None
        with os.fdopen(fd,'wb') as stream:
            stream.write(encode(record))
            stream.flush()
            os.fsync(stream.fileno())
        fd = os.open(folder,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def confirm(self,name,mode,record):
        folder = self.folder/'claims'
        need(identity(folder)==self.claim_root and name in ORDER
             and mode in ('forward','cleanup','forward.used','cleanup.used','complete'),'CLAIM_ROOT')
        path = folder/(name+'-'+mode)
        info = path.lstat()
        need(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode)==0o600 and info.st_nlink==1
             and info.st_uid==os.getuid() and path.read_bytes()==encode(record),'CLAIM_DRIFT')
