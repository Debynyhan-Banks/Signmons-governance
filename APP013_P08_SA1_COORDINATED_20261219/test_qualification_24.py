"""BQ24 simulation. Real validation, synthetic history, clock, receipts and transport."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
import time
import uuid
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_tr78 as fixture  # Install deny-network and read-only process audit before imports.
import qualification_24 as q
from qualification_24 import session as d, c, stamp, G, Q, builder
import preflight_review as offline
import test_qualification as qual
import test_release as r
from test_qualification_integration import race

T = fixture.S
A,B,C,D,E,F,H = (letter*40 for letter in 'abcdef0')
checks = fixture.cases
reject = fixture.reject


def encode(value):
    return c.canonical(value).encode()


def history(review,plan):
    m = runpy.run_path(str(G/(d.R11+'VALIDATION'+d.DAY+'.py.txt')))
    assert m['T']==T
    with patch.object(uuid,'uuid4',return_value=uuid.UUID(review['sessionId'])):
        scope,choice,objects,files = m['fixture']()
    assert scope==plan['renewal']
    objects[d.TR+'REVIEW']=review
    objects[d.TR+'SCOPE']=plan['credential']
    objects[d.TR+'DECISION'].update(scopeSha256=c.digest(plan['credential']),reviewSha256=c.digest(review))
    objects[d.TR+'RESULT'].update(scopeSha256=c.digest(plan['credential']))
    choice.update(sessionSha256=c.digest(review),credentialProofSha256=c.digest(objects[d.TR+'RESULT']))
    def sample(kind):
        return c.strict_json(d.pinned('APP013_P08_SA1_IT1_R10_'+kind+d.DAY+'.json'))
    result,closed = sample('RESULT'),sample('LOCAL_CLOSEOUT')
    result.update(operationId=scope['operationId'],decisionCommit=D,decisionSha256=c.digest(choice),
                  scopeSha256=c.digest(scope),entry=choice['entry'],completedAt=stamp(T+1230))
    closed.update(operationId=scope['operationId'],decisionSha256=c.digest(choice),completedAt=stamp(T+1235))
    objects.update({d.R11+'RESULT':result,d.R11+'LOCAL_CLOSEOUT':closed})
    files.update({n+d.DAY+'.json':encode(v) for n,v in objects.items()})
    files.update({q.ADVANCE:encode(review),q.HERE.name+'/TR78_PLAN.json':encode(plan),
                  q.HERE.name+'/TR78_schedule.json':d.RECORD.read_bytes()})
    return files,choice,result,closed


def simulate(folder):
    review = c.strict_json(c.local_bytes(d.REVIEW))
    plan = d._timeline(review,fixture.approval(review,fixture.R),fixture.R)
    d.RECORD.write_bytes(encode(dict(sessionId=review['sessionId'],recordedAt=plan['recordedAt'],
                                     planSha256=c.digest(plan))))
    files,rd,result,closed = history(review,plan)
    op = d.operator()
    def read(rev,path):
        return files[path] if path in files else (G/path).read_bytes()
    def git(repo,cmd,*args):
        assert repo==G
        if cmd=='rev-list':
            refs=[A,B,C,D,E,F,H]
            last=args[0].rstrip('^')
            i=len(refs) if last=='HEAD' else refs.index(last)+int(last==args[0])
            return '\n'.join(refs[:i]).encode()
        if cmd=='rev-parse':
            return B.encode()
        if cmd=='ls-tree':
            return b''
        assert cmd=='show'
        if args[0]=='-s':
            return str(T+1450).encode()
        return read(*args[0].split(':',1))
    def snapshot(rev,path):
        return c.strict_json(read(rev,path),1048576)
    with patch.object(q,'git',git),patch.object(q,'snapshot',snapshot),patch.object(d,'operator',lambda:op), \
         patch.dict(op['authority'].__globals__,committed=read),patch.object(time,'time',return_value=T+1290):
        assert q.prerequisites(A,C,D,E)==(plan,T+1235)
        args = (plan,rd,result,closed,A,C,D)
        reject('missing IAM purge','BQ24_PURGE',q.verify_renewal,plan,rd,result,
               dict(closed,beforeCloseoutEnd=False),A,C,D)
        reject('unconfirmed policy','BQ24_RENEWAL_RESULT',q.verify_renewal,plan,rd,
               dict(result,observation=None),*args[3:])
        reject('scope substitution','BQ24_EVIDENCE',q.verify_renewal,plan,rd,
               dict(result,scopeSha256='0'*64),*args[3:])
        reject('unordered commits','ORDER',q.prerequisites,E,C,D,A)
        checks.append('reconstructed R11 through independent purge')
        exercise(folder,plan,files)


def exercise(folder,plan,files):
    ids=plan['review']['operations']
    def approval(at,record):
        return dict(owner=d.OWNER,decision='APPROVE_BQ24_ON_DEMAND_ONCE',noOverlapConfirmed=True,
                    approvalRecordedAt=stamp(T+record),approvedAt=stamp(T+at),recordedMonotonicNs=10**9,
                    operationId=ids[Q],targetOperationId=ids['BUILD'],review=A,credentialCloseout=C,
                    renewalDecision=D,renewalCloseout=E,sessionSha256=c.digest(plan),
                    reachableThrough=plan['sessionEnd'],retry=False,approvedSpendUsd=0,
                    externalActionAuthorized=True)
    consent=approval(1360,1400)
    for done,at,record,first in [(909,950,1000,1269),(909,1772,1832,1952),(1235,1800,1860,1980)]:
        candidate=q.schedule(plan,T+done,approval(at,record))
        assert candidate['window']['start']==stamp(T+first)
        checks.append('start +'+str(first))
    for label,at,record,reason in [('before cleanup',1235,1400,'ORDER'),('stale',1250,1800,'COVERAGE'),
                                   ('one second late',1801,1861,'COVERAGE'),
                                   ('late purge plus prior delay',2098,2158,'COVERAGE')]:
        reject(label,'BQ24_'+reason,q.schedule,plan,T+1235,approval(at,record))
    for key,value in dict(approvedSpendUsd=1,owner='other',retry=True,externalActionAuthorized=False,
                          noOverlapConfirmed=False,sessionSha256='1'*64,reachableThrough=stamp(T+7199),
                          operationId=ids['BUILD'],targetOperationId=ids[Q]).items():
        reject(key,'BQ24_AUTHORITY',q.schedule,plan,T+1235,dict(consent,**{key:value}))
    candidate=q.reconstruct(consent)
    assert candidate['window']['start']==stamp(T+1595)
    offline.validate_fixture(candidate,'run')
    checks.append('native preflight with synthetic receipt')
    worker=runpy.run_path(str(G/q.name('OPERATOR_TEMPLATE','.py.txt')))
    reject('unbound worker','BQ24_UNBOUND',worker['main'])
    with patch.object(q,'reconstruct',lambda a:candidate if a==consent else None):
        def clocks(at,delta=0):
            time.time.return_value=T+at
            time.monotonic_ns.return_value=(at-1400+1+delta)*10**9
        clocks(1401)
        p=race(q.reserve,(consent,),'BQ24_OCCUPIED')
        assert p==candidate and q.SLOT.read_bytes()==encode(q.seal(consent,p))
        owner=dict(owner=d.OWNER,decision='APPROVE_EXACT_SA1_BUILD_QUALIFY',externalActionAuthorized=True,
                   operationId=p['operationId'],scopeSha256=q.scope(p))
        digest=c.digest(owner)
        ref=dict(commit=F,path=q.name('OWNER_DECISION'),sha256=digest)
        final=dict(p,decision=ref)
        files.update({q.name('OWNER_DECISION'):encode(owner),q.name('APPROVAL_RECEIPT'):encode(consent),
                      q.HERE.name+'/BQ24_schedule.json':q.SLOT.read_bytes(),q.name('FINAL_PLAN'):encode(final)})
        local=c.local_bytes
        def disk(path,*args):
            if Path(path)==G/q.name('FINAL_PLAN'):
                return files[q.name('FINAL_PLAN')]
            return local(path,*args)
        with patch.object(c,'local_bytes',disk):
            reject('decision mismatch','BQ24_BINDING',q.validate_bound,F,'0'*64)
            for at,delta,error in [(1594,0,'ENTRY'),(1595,3,'CLOCK'),(1655,0,'ENTRY')]:
                clocks(at,delta)
                reject(str(at),'BQ24_'+error,q.admit,F,digest)
            assert not q.ENTRY.exists()
            clocks(1595)
            assert race(q.admit,(F,digest),'BQ24_REPLAY')==final
            assert q.ENTRY.read_bytes()==q.SLOT.read_bytes()
            checks.extend(['one reservation winner','one entry winner'])
            downstream(folder,plan,final,files,digest)


def downstream(folder,plan,p,files,digest):
    import datetime
    import io
    import os
    from contextlib import redirect_stdout
    import artifact

    start=T+1595
    root=folder.resolve()/'qualification'
    root.mkdir(mode=0o700)
    resources=dict(r.plan(Q)['resources'],targetOperationId=p['resources']['targetOperationId'],
                   qualifiedUntil=p['resources']['qualifiedUntil'])
    proof=dict(p,execution='PROOF_ONLY',decision=None,sdkReview=None,resources=resources)
    ports=qual.Ports(proof)
    result=builder.launch.execute(proof,Q,ports=ports,root=root,clock=lambda:start,monotonic=lambda:0,
                                  pause=lambda _:None)
    assert ports.closed and result['status']=='BUILD_PREREQUISITES_QUALIFIED' and not result['residuals']
    assert result['execution']=='PROOF_ONLY' and result==c.strict_json(c.local_bytes(root/'result.json'))
    checks.append('qualification on proof ports only')

    # Independently exercise the export schema with synthetic input. Rebind only
    # disposable journal copies for the template. Never run an external plan.
    result['execution']='EXTERNAL'
    rec=result['receipt']
    obs=rec['observations']
    pins={k:p['resources'][k] for k in ('projectNumberSha256','billingAccountSha256')}
    obs.update(pins)
    rec.update(execution='EXTERNAL',resourcesSha256=c.digest(obs),stageScopeSha256=q.scope(p))
    (root/'result.json').write_bytes(encode(result))
    for path in [root/'attempt.json',*root.glob('call-*.json')]:
        data=c.strict_json(c.local_bytes(path))
        assert data['planSha256']==c.digest(proof)
        path.write_bytes(encode(dict(data,planSha256=c.digest(p))))
    export=folder.resolve()/'export'
    export.mkdir(mode=0o700)
    template=G/q.name('CLOSEOUT_TEMPLATE','.py.txt')
    original='/private/tmp/signmons-bq24-'+p['operationId']
    source=template.read_text()
    assert source.count(original)==1
    code=compile(source.replace(original,str(export)),str(template),'exec')
    class Date(datetime.datetime):
        @classmethod
        def now(cls,tz=None):
            return cls.fromtimestamp(start+61,tz)
    time.time.return_value=start+61
    purge=builder.launch.purge
    mask=os.umask(0o077)
    try:
        with patch.object(builder.launch,'canonical_root',return_value=root),patch.object(datetime,'datetime',Date), \
             patch.object(builder.launch,'purge',lambda plan,path:purge(plan,path,clock=lambda:start+61)), \
             patch.object(sys,'argv',[str(template),'--worker-exit-confirmed',c.digest(p)]),redirect_stdout(io.StringIO()):
            exec(code,dict(__file__=str(template)))
    finally:
        os.umask(mask)
    assert not root.exists()
    closed=json.loads((export/'actual-closeout.json').read_text())
    assert closed['canonicalRoot']==str(root)
    closed['canonicalRoot']=str(builder.launch.canonical_root(p))
    retained=json.loads((export/'actual-result.json').read_text())
    assert retained['result']==result
    checks.append('independent template export and real disposable purge')
    files.update({q.name('RESULT'):encode(retained),q.name('LOCAL_CLOSEOUT'):encode(closed),
                  q.name('QUALIFICATION_RECEIPT'):encode(rec),q.HERE.name+'/BQ24_admission.json':q.ENTRY.read_bytes()})
    b=r.plan()
    window=plan['BUILD']
    sdk=c.strict_json(d.pinned('APP013_P08_SA1_BQ22_BUILD_PLAN_CANDIDATE_20261221.json'),1048576)['sdkReview']
    b.update(operationId=rec['targetOperationId'],toolCommit=d.SOURCE,window=window,sdkReview=sdk,
             execution='EXTERNAL',qualification=dict(commit=H,path=q.name('QUALIFICATION_RECEIPT'),sha256=c.digest(rec)))
    b['retention']['privatePurge']=window['purgeEnd']
    _,upload=artifact.prepared_upload(b['operationId'],obs['resolvedInputs'])
    b['resources'].update(pins,qualificationResourcesSha256=c.digest(obs),resolvedInputs=obs['resolvedInputs'],
                          upload=upload)
    b['inventory']=q.t.vectors(b)
    pending=q.review_target(F,digest,H,b)
    assert pending=='PENDING_SEPARATE_POLICY_CLEANUP_COST_AND_BUILD_REVIEW'
    checks.append('target and local upload pins pending separate review')
    reject('absent cleanup proof','BQ24_CLEANUP',q.verify_target,p,result,dict(closed,rootAbsent=False),b)
    reject('qualification unknown','BQ24_TARGET',q.verify_target,p,dict(result,status='QUALIFICATION_UNKNOWN'),closed,b)
    reject('wrong target','BQ24_TARGET',q.verify_target,p,
           dict(result,receipt=dict(rec,targetOperationId=p['operationId'])),closed,b)
    files[q.name('QUALIFICATION_RECEIPT')]=encode(dict(rec,stageScopeSha256='0'*64))
    reject('receipt substitution','BQ24_RESULT',q.review_target,F,digest,H,b)


def main():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        with patch.object(d,'RECORD',root/'session'),patch.object(q,'SLOT',root/'schedule'), \
             patch.object(q,'ENTRY',root/'entry'),patch.object(time,'monotonic_ns'):
            simulate(root)
    print(json.dumps(dict(status='OFFLINE_REVIEW_ONLY',checks=checks,providerCalls=0,approvedSpendUsd=0,
                          decision=None,liveState='UNKNOWN',release='DISABLED',testSha256=c.digest(c.local_bytes(__file__)),
                          packageSha256=c.digest(c.local_bytes(q.__file__)),reviewSha256=c.digest(c.local_bytes(d.REVIEW))),
                     sort_keys=True,indent=2))


if __name__=='__main__':
    main()
