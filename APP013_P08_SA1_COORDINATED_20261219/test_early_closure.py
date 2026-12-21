"""Offline closure and early TR76 admission through the existing credential and R9 contracts."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tr76 as tr  # Installs the offline audit hook before importing application code.
from test_tr76 import d, c, stamp, reject, cases

ec = d.closure
CLOSED = int(c.timestamp('2026-12-21T12:16:00Z'))
RECORDED = CLOSED + 90
END = int(c.timestamp(d.PREVIOUS_END))


def checks(tmp, retired):
    # Only temporary identities, seals, config, cache and receipt paths.
    review = d.review()
    assert review['sessionId'] != ec.NEXT
    key = review['sessionId']
    receipt = tmp/ec.RECEIPT.name
    folder = tmp/ec.HERE.name
    folder.mkdir()
    reviewed = folder/d.REVIEW.name
    reviewed.write_bytes(c.canonical(review).encode())
    archived = {}
    git = d.git
    def snapshot(repo,*args):
        if repo == tmp:
            if args[0] == 'ls-tree':
                return b''
            assert args[0]=='show'
            rev,path=args[1].split(':')
            if path==ec.HERE.name+'/'+reviewed.name:
                return reviewed.read_bytes()
            assert path==receipt.name
            return archived.get(rev,b'')
        return git(repo,*args)

    request = dict(owner=d.OWNER,decision='CLOSE_TR75_ONLY',sessionId=retired['sessionId'],
                   successorReviewSha256=c.digest(review),noOverlapConfirmed=True,approvedAt=stamp(CLOSED-10))
    consent=tr.approval(review,RECORDED)
    with (patch.object(ec,'G',tmp), patch.object(ec,'HERE',folder), patch.object(ec,'NEXT',key),
          patch.object(ec,'RECEIPT',receipt), patch.object(d,'REVIEW',reviewed),
          patch.object(d,'RECORD',folder/d.RECORD.name), patch.object(d,'git',side_effect=snapshot)):
        reject('no closure','PRIOR_SESSION',d._timeline,review,consent,RECORDED)
        for label,updates,code in [
            ('wrong operator',dict(owner='another'),'CLOSURE_AUTHORITY'),
            ('overlap',dict(noOverlapConfirmed=False),'CLOSURE_AUTHORITY'),
            ('integer confirmation',dict(noOverlapConfirmed=1),'CLOSURE_AUTHORITY'),
            ('prior approval',dict(decision='APPROVE_TR75_ON_DEMAND_ONCE'),'CLOSURE_AUTHORITY'),
            ('extra permission',dict(build=True),'CLOSURE_AUTHORITY'),
            ('other session',dict(sessionId=key),'CLOSURE_AUTHORITY'),
            ('other review',dict(successorReviewSha256='0'*64),'CLOSURE_AUTHORITY'),
            ('before retirement',dict(approvedAt=retired['observedAt']),'CLOSURE_TIME'),
            ('future owner reply',dict(approvedAt=stamp(CLOSED+1)),'CLOSURE_TIME')]:
            reject(label,code,ec.expected,review,dict(request,**updates),stamp(CLOSED))
        reject('original end exclusive','CLOSURE_TIME',ec.expected,review,request,stamp(END))
        reject('different successor','CLOSURE_TARGET',ec.expected,d.review(),request,stamp(CLOSED))
        original=d.pinned
        def drift(name):
            raw=original(name)
            if name.endswith('TR75_LOCAL_CLOSEOUT_20261220.json'):
                return c.canonical(dict(c.strict_json(raw),rootAbsent=False)).encode()
            return raw
        with patch.object(d,'pinned',side_effect=drift):
            reject('purge drift','TR75_CLOSEOUT',ec.terminal)
        missing=d.prior.operator()
        with patch.object(d.prior,'operator',return_value=dict(missing,credential_proof=lambda *_:CLOSED)):
            reject('wrong purge time','RETIREMENT_ORDER',ec.terminal)
        with patch.object(os.path,'lexists',return_value=True):
            reject('prior attempt root','PRIOR_ROOT',ec.terminal)
        def stopped(path,reason):
            path.write_bytes(b'{}')
            reject(path.name,reason,ec.close,request)
            path.unlink()
        stopped(folder/'TR77_schedule.json','OTHER_SESSION')
        stopped(tmp/'APP013_P08_SA1_BQ22_RESULT_mock.json','DOWNSTREAM')
        stopped(tmp/(d.R9+'DECISION_mock.json'),'PRIOR_OPERATION')
        stopped(d.RECORD,'ALREADY_RESERVED')
        receipt.write_bytes(b'{}')
        reject('interrupted closure','CLOSURE_SHAPE',ec.proof,review,RECORDED)
        reject('no overwrite','ALREADY_RESERVED',ec.close,request)
        receipt.unlink()
        with patch.object(ec,'time') as clock:
            clock.time.side_effect=[CLOSED,CLOSED-1]
            clock.monotonic.return_value=1
            reject('clock reversal','CLOSURE_CLOCK',ec.close,request)
        assert not receipt.exists()
        def attempt(_):
            try:
                return ec.close(request)
            except c.Stop as exc:
                assert str(exc)=='ALREADY_RESERVED'
        with patch.object(ec.time,'time',return_value=CLOSED),ThreadPoolExecutor(2) as pool:
            results=[x for x in pool.map(attempt,range(2)) if x]
        assert len(results)==1 and results[0]['externalActionAuthorized'] is False
        assert not d.RECORD.exists()
        cases.append('exclusive local closure with no automatic start')
        raw=receipt.read_bytes()
        assert raw==c.canonical(results[0]).encode()
        reject('replay closure','ALREADY_RESERVED',ec.close,request)
        reject('uncommitted','CLOSURE_COMMIT',ec.proof,review,RECORDED)
        archived['HEAD']=raw
        reject('same second approval','CLOSURE_ORDER',ec.proof,review,CLOSED)
        reject('approval before closure','CLOSURE_ORDER',ec.proof,review,CLOSED-1)
        assert ec.proof(review,CLOSED+1)==c.digest(raw)
        cases.append('fresh separate decision boundary')
        receipt.write_bytes(c.canonical(dict(results[0],externalActionAuthorized=True)).encode())
        reject('forged receipt','CLOSURE_DRIFT',ec.proof,review,RECORDED)
        receipt.write_bytes(raw)
        reject('closure is not credential consent','READINESS',d._timeline,review,request,RECORDED)
        reject('credential overlap','READINESS',d._timeline,review,dict(consent,noOverlapConfirmed=False),RECORDED)
        with patch.object(d.time,'time',return_value=RECORDED):
            plan=d.record(review,consent)
            files=d.credential_files(plan)
            assert plan['credential']['priorClosureSha256']==c.digest(raw)
            assert plan['credential']['boundWindow']['start']==stamp(RECORDED+120)
            assert plan['sessionEnd']==stamp(RECORDED+7320)
            assert d.iam_preview(plan)['utc']['recordBefore']==stamp(RECORDED+660)
            cases.append('unchanged lead attendance and IAM cutoff')
            try:
                d.record(review,consent)
            except FileExistsError:
                cases.append('successor single use')
            else:
                raise AssertionError('replayed successor')
        revision='b'*40
        archived[revision]=raw
        reject('closure must precede worker commit','CLOSURE_COMMIT',ec.admit,plan['credential'],revision)
        archived[revision+'^']=raw
        reject('wrong closure digest','CLOSURE_BINDING',ec.admit,
               dict(plan['credential'],priorClosureSha256='0'*64),revision)
        with patch.object(tr,'R',RECORDED),patch.object(tr,'S',RECORDED+120):
            choice,result,closed=tr.credential(tmp,plan,files)
            handoff(plan,files,choice,result,closed,receipt,archived)


def handoff(plan,files,choice,result,closed,receipt,archived):
    proof=d.operator()['credential_proof']
    committed=proof.__globals__['committed']
    rows=dict(files)
    for kind,value in [('DECISION',choice),('RESULT',result),('LOCAL_CLOSEOUT',closed)]:
        rows[d.TR+kind+d.DAY+'.json']=c.canonical(value).encode()
    refs=dict(credentialCloseout='c'*40,review=d.BASE,credentialProofSha256=c.digest(result),
              credentialCloseoutSha256=c.digest(closed),sessionSha256=c.digest(plan['review']),sourceCommit=d.SOURCE)
    def read(rev,name):
        if name==receipt.name:
            return archived.get(rev,b'')
        if name.startswith(d.TR):
            assert rev in (refs['credentialCloseout'],result['decisionCommit'])
            return rows[name]
        return committed(rev,name)
    with patch.dict(proof.__globals__,committed=read):
        reject('R9 missing committed closure','R9_CLOSURE_SNAPSHOT',proof,plan['renewal'],refs)
        archived[refs['credentialCloseout']]=receipt.read_bytes()
        assert proof(plan['renewal'],refs)==RECORDED+181
        cases.append('early TR76 result and purge accepted by R9')
        archived['HEAD']=b'{}'
        reject('R9 replaced closure','CLOSURE_COMMIT',proof,plan['renewal'],refs)
        receipt.unlink()
        reject('R9 missing receipt','PRIOR_SESSION',proof,plan['renewal'],refs)


def main():
    assert len(sys.argv)==1 and not d.RECORD.exists() and not os.path.lexists(ec.RECEIPT)
    original=c.local_bytes(d.REVIEW)
    assert c.digest(original)=='8aab4c30656aa01a835dff159c2ce2a93ddb9643dc22ad0f366644fa1f83ccc8'
    ec.unused()
    retired=ec.terminal()
    with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
        checks(Path(tmp),retired)
    assert c.local_bytes(d.REVIEW)==original and not d.RECORD.exists()
    ec.unused()
    assert len(set(cases))==len(cases)
    print(json.dumps(dict(status='SYNTHETIC_ONLY',externalActionAuthorized=False,release='DISABLED',
        actualClosure=False,actualReservation=False,credentialReads=0,providerCalls=0,iamWrites=0,
        approvedSpendUsd=0,priorEnd=ec.END,reviewSha256=c.digest(original),backend=d.SOURCE,
        guardSha256=d.CLOSURE_PIN,testSha256=c.digest(c.local_bytes(__file__)),count=len(cases),
        cases=cases),sort_keys=True,indent=2))


if __name__=='__main__':
    main()
