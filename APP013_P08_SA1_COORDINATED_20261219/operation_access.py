"""Proof-only access workers. All observations are local fixtures, never SDK data."""
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import stat
from uuid import UUID

from operator_access import PAIRS
from review_controls import digest, need

BUILD = '8be8b4452cdc13477cfda204fd531680b43ad409b937d2136bf45dde09eaa49b'
QUAL_INVENTORY = 'c3a5649a7188004a83db5570769d9c36fd72c2dd9f677c63302868e583b59a9a'
IDS = ('session','operationId','targetOperationId')
# One reviewed rehearsal only. Offsets from credential start, no wall clock.
SCHEDULE = {'credential':(0,1,150),'renewal':(360,361,1418),'policy':(2950,2950,None)}


def _bind(name,pair,ctx,closing=False):
    need(name in SCHEDULE and digest(pair)==(BUILD if name=='policy' else PAIRS[name]),'ACCESS_PAIR')
    start,entry,close = SCHEDULE[name]
    need(set(ctx)==set(IDS)|{'start','now','execution'} and ctx['execution']=='PROOF_ONLY'
         and type(ctx['start']) is type(ctx['now']) is int and ctx['start']==start
         and ctx['now']==(close if closing else entry),'ACCESS_CONTEXT')
    need(all(type(ctx[k]) is str and str(UUID(ctx[k]))==ctx[k] and UUID(ctx[k]).version==4 for k in IDS)
         and len({ctx[k] for k in IDS})==3,'ACCESS_IDENTITY')
    return {k:ctx[k] for k in (*IDS,'execution')}


def _credential(ctx,p,reserve):
    # An opaque refresh exit followed by a conditional coverage check. No token fixture.
    times = p['relativeSeconds']
    need(ctx['now']<times['cutoff'],'ENTRY_CLOSED')
    exit_code,group_absent,unchanged = _refresh()
    need(type(exit_code) is int and exit_code==0 and group_absent is True and unchanged is True,'PROCESS')
    reserve('cache-reservation.json')
    expires = _coverage()
    need(type(expires) is int and expires>times['validThrough'],'COVERAGE')
    finished = ctx['now']+times['sdkRuntime']+times['groupCleanup']+times['cacheCheck']
    need(finished<times['closeoutEnd'],'CREDENTIAL_LATE')
    return dict(status='VALID_THROUGH_CUTOFF',finished=finished,validThrough=times['validThrough'],
                cliReserved=1,cacheReserved=1,configurationUnchanged=True,groupAbsent=True)


def _refresh():
    return 0,True,True


def _coverage():
    return 3300


class _Exchange:
    """One conditional replacement in memory with an unrelated row retained."""
    def __init__(self,p):
        self.p = p
        self.state = dict(etag='proof-1',bindings=[dict(unrelated=True),p['expectedPredecessor']])
        self.role = dict(name=p['role'],permissions=p['permissions'])

    def request(self,step,proposal=None):
        p = self.p
        if step=='SERVICE_ACCOUNT':
            return p['accountIdSha256']
        if step in ('ROLE','FINAL_ROLE'):
            return self.role
        if step=='ACCOUNT_PERMISSIONS':
            return sorted(set(p['accountPermissions'])-set(p['permissions']))
        if step=='POLICY_WRITE':
            need(proposal['etag']==self.state['etag'],'ETAG')
            self.state = dict(proposal,etag='proof-2')
        if step=='FINAL_PERMISSIONS':
            return p['finalPermissions'] if self.state['etag']=='proof-2' else []
        need(step in ('ACCOUNT_POLICY','POLICY_FRESH','POLICY_WRITE','FINAL_POLICY'),'UNKNOWN_STEP')
        return self.state


def _renewal(ctx,p,reserve):
    t = p['relativeSeconds']
    write = ctx['now']+150
    verify = write+10+p['settleSeconds']
    need(ctx['now']<t['entryBefore'] and write<t['writeBefore']
         and verify+60<t['verifyBefore']<t['expiry'],'RENEWAL_LATE')
    reserve('cli-reservation.json')
    port = _Exchange(p)
    steps = []
    def call(step,proposal=None):
        index = len(steps)
        need(p['steps'][index]==step,'ORDER')
        reserve(f'http-{index}.json')
        steps.append(step)
        return port.request(step,proposal)
    role = dict(name=p['role'],permissions=p['permissions'])
    need(call('SERVICE_ACCOUNT')==p['accountIdSha256'] and call('ROLE')==role
         and call('ACCOUNT_PERMISSIONS')==sorted(set(p['accountPermissions'])-set(p['permissions'])),'IDENTITY')
    first = digest(call('ACCOUNT_POLICY'))
    fresh = call('POLICY_FRESH')
    prior = p['expectedPredecessor']
    rows = fresh['bindings']
    need(digest(fresh)==first and rows.count(prior)==1 and fresh['etag']
         and [r for r in rows if r.get('role')==p['role'] or p['member'] in r.get('members',[])]==[prior],
         'PREDECESSOR')
    replacement = dict(prior,condition=dict(proofOnly=ctx['operationId'],expires=t['expiry']))
    proposed = dict(fresh,bindings=[replacement if r==prior else r for r in rows])
    expected = digest(dict(proposed,etag='proof-2'))
    need(digest(call('POLICY_WRITE',proposed))==expected,'ACK')
    need(call('FINAL_ROLE')==role and digest(call('FINAL_POLICY'))==expected
         and call('FINAL_PERMISSIONS')==p['finalPermissions'] and steps==p['steps'],'READBACK')
    return dict(status='REPAIR_VERIFIED',finished=verify+60,expiry=t['expiry'],cliReserved=2,
                directHttps=len(steps),writes=steps.count('POLICY_WRITE'),settledAt=verify,
                policyDeltaVerified=True,roleWrites=0,serviceAccountTokens=0)


def _private(root,ctx):
    cwd = Path.cwd()
    need(cwd.name.startswith('signmons-operation-') and root==cwd/('work-'+ctx['operationId'])
         and not any(os.path.lexists(f/'.git') for f in (cwd,*cwd.parents))
         and stat.S_IMODE(cwd.lstat().st_mode)==0o700 and cwd.lstat().st_uid==os.getuid(),'ROOT_PATH')
    info = root.lstat()
    need(stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode)==0o700
         and info.st_uid==os.getuid(),'ROOT_OWNER')
    return [info.st_dev,info.st_ino]


def _raw(data):
    return json.dumps(data,sort_keys=True,separators=(',',':')).encode()


def _write(path,data):
    fd = os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        raw = _raw(data)
        need(os.write(fd,raw)==len(raw),'WRITE')
        os.fsync(fd)
    finally:
        os.close(fd)


def _check(path,expected):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1
         and stat.S_IMODE(info.st_mode)==0o600,'FILE_OWNER')
    fd = os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        raw = _raw(expected)
        need(os.path.samestat(info,os.fstat(fd)) and os.read(fd,len(raw)+1)==raw,'FILE_DRIFT')
    finally:
        os.close(fd)
    return info


def _valid_credential(result):
    expected = dict(status='VALID_THROUGH_CUTOFF',finished=72,validThrough=3060,
                    cliReserved=1,cacheReserved=1,configurationUnchanged=True,groupAbsent=True,
                    pairSha256=PAIRS['credential'],priorSha256=digest(None))
    return type(result) is dict and set(result)==set(expected)|set(IDS)|{'execution','rootIdentity'} and (
        digest({k:result[k] for k in expected})==digest(expected))


def run(name,pair,ctx,root,prior=None):
    need(name in PAIRS,'ROUTE')
    ids = _bind(name,pair,ctx)
    p = pair['forward']
    if name=='renewal':
        need(_valid_credential(prior) and prior.get('execution')=='PROOF_ONLY'
             and prior.get('session')==ctx['session']
             and prior.get('targetOperationId')==ctx['targetOperationId']
             and prior.get('operationId') not in (None,*ids.values())
             and prior.get('pairSha256')==p['credentialPlanSha256'],'PRIOR')
    else:
        need(prior is None,'PRIOR')
    attempt = dict(ids,pairSha256=digest(pair),rootIdentity=_private(root,ctx),priorSha256=digest(prior))
    need(not any(root.iterdir()),'ROOT_USED')
    lock = os.open(root/'entry.lock',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        def reserve(filename):
            _write(root/filename,attempt)
        reserve('attempt.json')
        worker = _credential if name=='credential' else _renewal
        result = dict(attempt,**worker(ctx,p,reserve))
        _write(root/'result.json',result)
        return result
    finally:
        os.close(lock)


def cleanup(name,pair,ctx,root,primary):
    """Independent process. Require exact finished-worker evidence before any unlink."""
    need(name in PAIRS,'ROUTE')
    ids = _bind(name,pair,ctx,True)
    p = pair['cleanup']
    attempt = dict(ids,pairSha256=digest(pair),rootIdentity=_private(root,ctx),priorSha256=primary['priorSha256'])
    status = 'VALID_THROUGH_CUTOFF' if name=='credential' else 'REPAIR_VERIFIED'
    t = p['relativeSeconds']
    need(all(primary.get(k)==v for k,v in attempt.items()) and primary['status']==status
         and type(primary['finished']) is int and primary['finished']<ctx['now']<t['purgeEnd']
         and ctx['now']<t.get('closeoutEnd',t.get('cleanupEnd')),'CLOSEOUT')
    if name=='credential':
        need(_valid_credential(primary),'CREDENTIAL_RESULT')
    else:
        expected = dict(attempt,status=status,finished=1001,expiry=t['expiry'],cliReserved=2,directHttps=9,
                        writes=1,settledAt=941,policyDeltaVerified=True,roleWrites=0,serviceAccountTokens=0)
        need(digest(primary)==digest(expected),'RENEWAL_RESULT')
    files = set(p['requiredFiles']+p['optionalReservations'])
    need({s.name for s in root.iterdir()}==files,'FILES')
    lock = os.open(root/'entry.lock',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        info = os.fstat(lock)
        need(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode)==0o600 and info.st_size==0
             and info.st_uid==os.getuid() and info.st_nlink==1,'LOCK')
        checked = {'entry.lock':info}
        for filename in files-{'entry.lock'}:
            checked[filename] = _check(root/filename,primary if filename=='result.json' else attempt)
        need(_private(root,ctx)==attempt['rootIdentity'] and {s.name for s in root.iterdir()}==files,'DRIFT')
        for filename in sorted(files-{'entry.lock'})+['entry.lock']:
            path = root/filename
            need(os.path.samestat(checked[filename],path.lstat()),'REPLACED')
            path.unlink()
        root.rmdir()
        need(not os.path.lexists(root),'ROOT_REMAINS')
    finally:
        os.close(lock)
    return dict(ids,status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',finished=ctx['now'],rootAbsent=True,
                primarySha256=digest(primary),providerCleanupCalls=0,filesRemoved=len(files))


def _visibility():
    return dict(principal='serviceAccount:signmons-build@signmons.iam.gserviceaccount.com',
                project='signmons',permission='serviceusage.services.use',complete=True,
                allow='MISSING',deny='PERMITS',boundary='PERMITS')


def policy(pair,ctx,qualification):
    ids = _bind('policy',pair,ctx)
    p = pair['forward']
    need(type(qualification) is dict and type(qualification.get('receipt')) is dict,'QUALIFICATION')
    q = qualification['receipt']
    need(set(q)=={'version','execution','operationId','targetOperationId','status','sourceManifestSha256',
                  'checkedAt','qualifiedUntil','resourcesSha256','observations','checks','inventorySha256',
                  'stageScopeSha256','principal'} and type(q['version']) is int and q['version']==2,'RECEIPT')
    obs = q['observations']
    # Staged test_release.NOW is the synthetic Build start.
    def stamp(offset):
        return datetime.fromtimestamp(1795950000-3420+offset,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    checks = ('owner','billing','services','resources','ownerEffectiveAccess','retention')
    need(qualification['session']==ctx['session'] and q['execution']=='PROOF_ONLY'
         and qualification['status']==q['status']=='BUILD_PREREQUISITES_QUALIFIED'
         and q['operationId']==qualification['operationId'] and q['operationId'] not in ids.values()
         and q['targetOperationId']==ctx['targetOperationId'] and q['principal']==p['nativeInputs']['ownerPrincipal']
         and q['sourceManifestSha256']==p['sourceManifestSha256'] and q['inventorySha256']==QUAL_INVENTORY
         and q['stageScopeSha256']==qualification['stageScopeSha256']
         and type(qualification['finished']) is int and qualification['finished']==2017
         and q['checkedAt']==stamp(qualification['finished']) and q['qualifiedUntil']==stamp(6900)
         and q['resourcesSha256']==digest(obs)=='7d0419f8d306308ebcc364b6437821836ae2a2b2288a87c23304ca7c8013bc79'
         and obs['projectNumberSha256']==digest('123456789012')
         and obs['billingAccountSha256']==digest(b'billingAccounts/ABCDEF-123456-ABCDEF')
         and obs['buildPrincipalAccess']=='PENDING_POST_GRANT'
         and obs['credentialCoverageScope']=='THIS_QUALIFICATION_ONLY' and obs['credentialCoveredUntil']==stamp(2858)
         and digest(q['checks'])==digest(dict.fromkeys(checks,True)),'QUALIFICATION')
    need(digest(_visibility())==digest(dict(principal=p['principal'],project='signmons',
         permission='serviceusage.services.use',complete=True,allow='MISSING',deny='PERMITS',boundary='PERMITS')),
         'VISIBILITY')
    perms = p['ownerPermissions']
    need(sum(map(len,perms.values()))==21 and all(any(i.endswith('.'+action+'IamPolicy') for i in perms[k])
         for k in ('project','repository','bucket') for action in ('get','set')),'CLEANUP_ACCESS')
    return dict(ids,status='POLICY_VERIFIED',finished=ctx['now']+1,qualificationSha256=digest(q),
                visibility=p['policy']['requirements']['visibility'],cleanupAuthorityReviewed=True,
                cleanup=p['policy']['requirements']['cleanup'],ownerPermissions=21)
