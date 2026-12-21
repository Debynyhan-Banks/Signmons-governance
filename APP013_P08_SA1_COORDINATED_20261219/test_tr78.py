"""Isolated simulations for the single attended session. No live plan or authority is saved."""
import copy
import datetime
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Requires python3 -I -B')


def offline(event, args):
    if event.startswith('socket.') or event in ('os.system','os.exec','os.posix_spawn','sqlite3.connect'):
        raise AssertionError('No provider or database access')
    if event == 'subprocess.Popen':
        assert args[0] == '/usr/bin/git' and args[1][1] in ('diff','show','rev-parse','cat-file','ls-tree')
    if event == 'open' and isinstance(args[0], (str,bytes)):
        assert not any(x in os.fsdecode(args[0]) for x in
                       ('/.config/gcloud','/.aws/','/.netrc','access_tokens.db','credentials.db'))


sys.addaudithook(offline)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import on_demand_78 as d

c = d.c
stamp = d.stamp
cases = []
R = int(c.timestamp('2027-01-01T23:59:37Z'))
S = R + 120


def reject(label, reason, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == reason, (label,exc)
        cases.append(label)
    else:
        raise AssertionError(label)


def approval(review, recorded):
    return dict(owner=d.OWNER, reviewSha256=c.digest(review), decision='APPROVE_TR78_ON_DEMAND_ONCE',
                approvedAt=stamp(recorded-15), noOverlapConfirmed=True, attendThroughEnd=True)


def bind():
    r = d.review()
    consent = approval(r,R)
    d.REVIEW.write_bytes(c.canonical(r).encode())
    other = d.review()
    reject('wrong untimed review','UNTIMED_REVIEW',d.record,other,approval(other,R))
    old = c.strict_json(d.pinned(d.HERE.name+'/TR77_PLAN.json'),1048576)
    reject('retired session','RETIRED_SESSION',d._review,old['review']['sessionId'])
    reject('retired consent','READINESS',d.record,r,old['consent'])
    reject('old seal','RETIRED_SESSION',d.pending,old)
    end=int(c.timestamp(d.PREVIOUS_END))
    reject('prior attendance active','PRIOR_SESSION',d._timeline,r,dict(consent,approvedAt=stamp(end-1)),end)
    assert d._timeline(r,dict(consent,approvedAt=stamp(end)),end)['recordedAt']==stamp(end)
    cases.append('prior attendance boundary')
    reject('previous TR77 approval','READINESS',d.record,r,dict(consent,decision='APPROVE_TR77_ON_DEMAND_ONCE'))
    reject('wrong Build source','REVIEW',d.record,dict(r,buildPackageSha256='a'*64),consent)
    reject('earlier R10 binding','REVIEW',d.record,dict(r,advanceIam=old['review']['advanceIam']),consent)
    reject('prior approval type','READINESS',d.record,r,dict(consent,decision='APPROVE_TR75_ON_DEMAND_ONCE'))
    original=c.local_bytes
    def drift(path,*args):
        if Path(path).name==d.R11+'EXECUTION_PACKAGE'+d.DAY+'.json':
            return b'{}'
        return original(path,*args)
    with patch.object(c,'local_bytes',side_effect=drift):
        reject('package substitution','TR78_SOURCE',d._review,r['sessionId'])
    for label, change in [
        ('no attendance', dict(attendThroughEnd=False)), ('overlap',dict(noOverlapConfirmed=1)),
        ('wrong owner',dict(owner='other')), ('unrelated approval',dict(decision='APPROVE_EXACT_IT1_R11_RENEWAL_ONCE')),
        ('old scope',dict(reviewSha256=c.digest(d.prior.prior.saved('TR71_SCOPE')))), ('injected time',dict(start=stamp(R))),
    ]:
        reject(label,'READINESS',d.record,r,dict(consent,**change))
    reject('advance IAM substitution','REVIEW',d.record,dict(r,advanceIam=dict(r['advanceIam'],roleWrites=1)),consent)
    reject('other review','REVIEW',d.record,dict(r,leadSeconds=1),consent)
    reject('stale approval','DECISION_AGE',d.record,r,dict(consent,approvedAt=stamp(R-481)))
    reject('future approval','DECISION_AGE',d.record,r,dict(consent,approvedAt=stamp(R+1)))
    reject('ambiguous local time','SCOPE_TIME',d.record,r,dict(consent,approvedAt='2027-01-01 18:59'))
    for label, delta in [('clock rollback',-1),('clock jump',40),('recording overrun',120)]:
        with patch.object(d,'time',SimpleNamespace(time=iter([R,R+delta]).__next__,monotonic=lambda:0)):
            reject(label,'RECORD_CLOCK',d.record,r,consent)
    assert not d.RECORD.exists()
    for when in ('2027-03-14T06:59:11Z','2027-11-07T05:59:22Z','2027-12-31T23:59:59Z'):
        epoch = int(c.timestamp(when))
        other = d.review()
        test = d._timeline(other, approval(other,epoch),epoch)
        assert test['credential']['boundWindow']['start'] == stamp(epoch+120)
        assert test['sessionEnd'] == stamp(epoch+7320)
        assert test['renewal']['expiry'] == stamp(epoch+7080)
    cases.append('arbitrary seconds, year and DST transitions')
    def attempt(_):
        try:
            return d.record(r,consent)
        except FileExistsError:
            return None
    with ThreadPoolExecutor(max_workers=2) as pool:
        wins = [p for p in pool.map(attempt,range(2)) if p]
    assert len(wins)==1 and attempt(0) is None
    cases.append('concurrent reservation and replay')
    p = wins[0]
    assert d.pending(p) == p and not p['externalActionAuthorized']
    assert p['credential']['boundWindow']['start'] == '2027-01-02T00:01:37Z'
    assert p['credential']['boundWindow']['validThrough'] == p['BUILD_QUALIFY']['purgeEnd'] == stamp(S+3060)
    assert p['BUILD']['purgeEnd'] == stamp(S+6900) < p['renewal']['expiry'] < p['sessionEnd']
    assert p['renewal']['start']==stamp(S+300) and p['BUILD']['start']==stamp(S+3420)
    assert p['BUILD_QUALIFY']['start']==stamp(S+1980)
    cases.append('midnight UTC, one timeline')
    preview = d.iam_preview(p)
    assert preview['decision'] is None and preview['externalActionAuthorized'] is False
    assert preview['packageSha256'] == d.PACKAGE and preview['reviewSha256'] == c.digest(r)
    assert preview['utc'] == {key:stamp(S+n) for key,n in dict(
        anchor=300,recordFullThrough=480,recordBefore=540,entryBefore=660,writeBefore=900,
        verifyBefore=1500,cleanupEnd=1560,purgeEnd=1620,expiry=6960).items()}
    assert preview['sessionEnd'] == p['sessionEnd']
    cases.append('absolute IAM preview from sealed plan only')
    reject('shifted IAM expiry','TIMELINE',d.iam_preview,dict(p,renewal=dict(p['renewal'],expiry=stamp(S+6961))))
    for k,field in [('credential','earliestStart'),('renewal','expiry'),('BUILD','purgeEnd'),('BUILD_QUALIFY','start')]:
        drift = copy.deepcopy(p)
        drift[k][field] = stamp(S+1)
        reject('shift '+k,'TIMELINE',d.pending,drift)
    reject('rebind record time','SEAL',d.pending,d._timeline(r,consent,R+1))
    with patch.object(time,'time',return_value=S):
        reject('late preparation','PREPARATION_CLOSED',d.credential_files,p)
    return p, d.credential_files(p)


def credential(folder, plan, files, fault=None):
    for name,raw in files.items():
        (folder/name).write_bytes(raw)
    scope = plan['credential']
    w = scope['boundWindow']
    terms=d.credential_terms(plan)
    assert terms['decision'] is None and terms['externalActionAuthorized'] is False
    decision=dict(terms,decision=scope['authority'],externalActionAuthorized=True,noOverlapConfirmed=True)
    template = files[d.TR+'OPERATOR_TEMPLATE'+d.DAY+'.py.txt']
    purge = runpy.run_path(str(folder/(d.TR+'CLOSEOUT'+d.DAY+'.py.txt')))['purge']
    commit = 'b'*40
    root = Path('/private/tmp/signmons-tr78-'+scope['operationId'])
    assert not os.path.lexists(root)
    config = folder/'config'
    (config/'configurations').mkdir(mode=0o700, parents=True)
    (config/'active_config').write_text('default\n')
    (config/'configurations/config_default').write_text('[core]\naccount = debynyhan@signmons.com\nproject = signmons\n')
    def simulate(label, failure=None, offset=0, fault=None, **changes):
        raw = c.canonical(dict(decision,**changes)).encode()
        path = folder/'fixture.py'
        path.write_bytes(template.replace(b'PENDING_EXACT_TR78_APPROVAL',commit.encode(),1)
                         .replace(b'PENDING_EXACT_TR78_APPROVAL',c.digest(raw).encode(),1))
        ns = runpy.run_path(str(path))['main'].__globals__
        ns['G'] = folder
        packet, q, m = ns['p'], ns['q'], ns['m']
        real = packet.renewal_preflight
        def read(repo, rev, name):
            if repo in (folder, packet.G):
                assert rev == commit and name == d.TR+'DECISION'+d.DAY+'.json'
                return raw
            assert repo == packet.B and rev==d.SOURCE
            return subprocess.check_output(['/usr/bin/git','show',rev+':'+name],
                                           cwd=repo,stderr=subprocess.PIPE)
        def check(src, ref, decision):
            result = real(src,ref,decision,config_root=config,environment={},read_commit=read)
            assert result['sdkFilesVerified']==51 and not result['credentialStoresRead'] and not result['providerCalls']
        class Clock(datetime.datetime):
            @classmethod
            def now(cls,tz=None):
                return cls.fromtimestamp(S+offset,tz)
        ns['datetime'] = SimpleNamespace(datetime=Clock,timezone=datetime.timezone)
        calls = []
        def cli(args,**kwargs):
            assert args == scope['argv'] and all(kwargs[k]==subprocess.DEVNULL for k in ('stdin','stdout','stderr'))
            calls.append(args)
            if fault=='interrupted':
                raise KeyboardInterrupt()
            code=1 if fault=='nonzero' else 0
            return type('Process',(),dict(pid=123456,poll=lambda self:code,returncode=code))()
        ns['subprocess'] = SimpleNamespace(Popen=cli,DEVNULL=subprocess.DEVNULL)
        out = io.StringIO()
        def fake_cache(root, horizon):
            assert horizon==S+3060
            if fault=='short':
                raise ns['acl'].Stop('CACHED_TOKEN_EXPIRED')
            return 'SIMULATED_ONLY'
        with (patch.object(ns['authority'],'committed',side_effect=read),
              patch.object(packet,'renewal_preflight',side_effect=check),
              patch.dict(os.environ,{'HOME':'/Users/debynyhanbanks'},clear=True),
              patch.object(ns['acl'],'CONFIG_ROOT',config),
              patch.object(ns['acl'],'read_cached_token',side_effect=fake_cache) as cache,
              patch.object(q,'NativeIO',return_value=SimpleNamespace(children=set(),close=lambda _:True)),
              patch.object(os,'killpg',side_effect=ProcessLookupError()),
              patch.object(time,'time',return_value=S+offset),
              patch.object(sys,'argv',[str(path)]),redirect_stdout(out)):
            def refused(code):
                try:
                    ns['main']()
                except m.Stop as exc:
                    assert str(exc) == 'TR78_'+code,exc
                else:
                    raise AssertionError(label)
            if failure:
                refused(failure)
                assert not calls and not cache.called and not root.exists()
            else:
                ns['main']()
                refused('CONSUMED')
                assert len(calls)==1 and 'SIMULATED_ONLY' not in out.getvalue()
                if fault in ('interrupted','nonzero'):
                    cache.assert_not_called()
                else:
                    cache.assert_called_once_with(config,S+3060)
        cases.append(label)
        if not failure:
            return json.loads(out.getvalue())
    if fault is None:
        simulate('consumed TR77 decision','AUTHORITY',operationId=c.strict_json(d.pinned(d.HERE.name+'/TR77_REVIEW.json'))['operations']['credential'])
        simulate('consumed TR75 decision','AUTHORITY',operationId=c.strict_json(d.pinned(d.HERE.name+'/TR75_REVIEW.json'))['operations']['credential'])
        simulate('consumed TR73 decision','AUTHORITY',operationId=c.strict_json(d.pinned(d.HERE.name+'/TR73_REVIEW.json'))['operations']['credential'])
        simulate('consumed TR72 decision','AUTHORITY',operationId=d.prior.prior.saved('TR72_SCOPE')['operationId'])
        simulate('old TR71 decision','AUTHORITY',operationId=d.prior.prior.saved('TR71_SCOPE')['operationId'])
        simulate('wrong review','BOUND_WINDOW',reviewSha256='0'*64)
        simulate('shift recording','BOUND_WINDOW',approvalRecordedAt=stamp(R+1))
        simulate('substitute earlier approval','BOUND_WINDOW',approvedAt=stamp(R-16))
        simulate('absent live permission','AUTHORITY',externalActionAuthorized=False)
        simulate('short attendance','READINESS',reachableUntil=stamp(S+7199))
        simulate('short credential horizon','BOUND_WINDOW',validThrough=stamp(S+3059))
        simulate('too early','WINDOW',offset=-1)
        simulate('admission expired','WINDOW',offset=60)
    result = simulate('credential entry and replay' if fault is None else fault,fault=fault)
    if fault is None:
        for label,offset,exited in [('early cleanup',59,True),('unconfirmed exit',61,False),('expired cleanup',240,True)]:
            with patch.object(time,'time',return_value=S+offset):
                try:
                    purge(scope,decision,commit,exited)
                except AssertionError:
                    assert root.exists()
                    cases.append(label)
                else:
                    raise AssertionError(label)
    with patch.object(time,'time',return_value=S+61):
        closed = purge(scope,decision,commit,True)
    assert result == closed['result'] and not root.exists()
    cases.append('independent credential purge '+(fault or 'success'))
    return decision,result,closed['closeout']


def handoff(plan,files,choice,result,closed,fault):
    op=d.operator()
    committed=op['credential_proof'].__globals__['committed']
    revision='c'*40
    rows=dict(files)
    for kind,value in [('RESULT',result),('LOCAL_CLOSEOUT',closed),('DECISION',choice)]:
        rows[d.TR+kind+d.DAY+'.json']=c.canonical(value).encode()
    def read(rev,name):
        if name=='APP013_P08_SA1_TR78_ADVANCE_20261221.json':
            assert rev==d.BASE
            return c.canonical(plan['review']).encode()
        if name.startswith(d.TR):
            assert rev in (revision,result['decisionCommit'])
            return rows[name]
        return committed(rev,name)
    refs=dict(credentialCloseout=revision,review=d.BASE,credentialProofSha256=c.digest(result),
              credentialCloseoutSha256=c.digest(closed),sessionSha256=c.digest(plan['review']),sourceCommit=d.SOURCE)
    # No R11 authorization, preflight, policy call or operator dispatch.
    with patch.dict(op['credential_proof'].__globals__,committed=read):
        proof=op['credential_proof']
        renewal=plan['renewal']
        if fault:
            assert result['status']!='VALID_THROUGH_CUTOFF'
            reject('blocked '+fault,'R11_CREDENTIAL_PROOF',proof,renewal,refs)
            return
        done=proof(renewal,refs)
        assert done==S+61
        cases.append('accepted R11 credential contract')
        # Exercise the actual renewal guard with the displayed deadlines, including R8's delay.
        dates = d.iam_preview(plan)['utc']
        anchor = c.timestamp(dates['anchor'])
        def probe(recorded):
            first = max(anchor,recorded+120)
            decision = dict(approvedAt=stamp(recorded),approvalRecordedAt=stamp(recorded),
                            reachableFrom=plan['recordedAt'],reachableUntil=plan['sessionEnd'],
                            noOverlapConfirmed=True,entry=dict(first=stamp(first),
                            stopExclusive=stamp(min(first+60,c.timestamp(dates['entryBefore']))),
                            preliminaryStop=stamp(min(first+240,c.timestamp(dates['writeBefore'])-50))))
            a,b,_ = op['interval'](anchor,decision,done)
            return b-a
        assert probe(c.timestamp(dates['recordFullThrough'])) == 60
        assert probe(c.timestamp(dates['recordBefore'])-1) == 1
        cases.append('full entry and last recording second')
        reject('IAM decision at purge','R11_READINESS',probe,done)
        reject('IAM cutoff exclusive','R11_INTERVAL',probe,c.timestamp(dates['recordBefore']))
        reject('previous 631 second delay','R11_INTERVAL',probe,done+631)
        for kind,change,code in [
            ('REVIEW',dict(advanceIam=None),'R11_SESSION'),
            ('REVIEW',dict(operations={}), 'R11_SESSION'),
            ('DECISION',dict(approvalScope='TR75_ONCE_ONLY'),'R11_CREDENTIAL_DECISION'),
            ('SCOPE',dict(automaticRetryAllowed=True),'R11_CREDENTIAL_DECISION'),
            ('RESULT',dict(validThrough=stamp(S+3059)),'R11_CREDENTIAL_PROOF'),
            ('LOCAL_CLOSEOUT',dict(rootAbsent=False),'R11_CREDENTIAL_PROOF')]:
            name=d.TR+kind+d.DAY+'.json'
            saved=rows[name]
            rows[name]=c.canonical(dict(c.strict_json(saved,1048576),**change)).encode()
            reject('R11 substituted '+kind+' '+next(iter(change)),code,proof,renewal,refs)
            rows[name]=saved
        reject('unbound R11','R11_UNBOUND',op['preflight'])


def main():
    saved_review=c.local_bytes(d.REVIEW)
    assert c.digest(saved_review)=='7621d7cceb5bd3d307fd2c84b5459753ce8485a46184d50d7cf89e1b4955dc87'
    checked=c.strict_json(saved_review)
    assert d._review(checked['sessionId'])==checked
    # Recreate the reviewed proposal in memory only, without reserving its identifiers.
    example = d._timeline(checked,approval(checked,R),R)
    assert example['credential']['reviewSha256']==c.digest(saved_review)
    assert example['renewal']['operationId']==checked['operations']['renewal']
    assert example['renewal']['packageSha256']==d.PACKAGE
    assert example['credential']['boundWindow']['validThrough']==example['BUILD_QUALIFY']['purgeEnd']
    cases.append('exact untimed proposal compatibility')
    assert not d.RECORD.exists() and not any(d.G.glob(d.TR+'*'))
    with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
        base=Path(tmp)
        for fault in (None,'short','nonzero','interrupted'):
            folder=base/str(fault)
            folder.mkdir(mode=0o700)
            with patch.object(d,'RECORD',folder/'seal'),patch.object(d,'REVIEW',folder/'review'):
                with patch.object(time,'time',return_value=R):
                    if fault is None:
                        plan,files=bind()
                    else:
                        r=d.review()
                        d.REVIEW.write_bytes(c.canonical(r).encode())
                        plan=d.record(r,approval(r,R))
                        files=d.credential_files(plan)
                assert plan['review']['sessionId']!=checked['sessionId']
                assert files[d.TR+'REVIEW'+d.DAY+'.json']==d.REVIEW.read_bytes()
                choice,result,closed=credential(folder,plan,files,fault)
                handoff(plan,files,choice,result,closed,fault)
                if fault is None:
                    d.RECORD.write_bytes(b'{}')
                    reject('partial seal','SEAL',d.pending,plan)
    assert saved_review==c.local_bytes(d.REVIEW) and not d.RECORD.exists() and not any(d.G.glob(d.TR+'*'))
    assert len(set(cases))==len(cases)
    print(json.dumps(dict(status='LOCAL_ONLY',release='DISABLED',externalActionAuthorized=False,
                          actualStart=None,credentialReads=0,providerCalls=0,iamWrites=0,approvedSpendUsd=0,
                          cases=cases,count=len(cases),backend=d.SOURCE,governanceBase=d.BASE,
                          reviewSha256=c.digest(saved_review),renewalPackageSha256=d.PACKAGE,
                          plannerSha256=c.digest(c.local_bytes(d.__file__)),testSha256=c.digest(c.local_bytes(__file__)),
                          simulatedScopeOnly=True,liveState='UNKNOWN'),sort_keys=True,indent=2))


if __name__=='__main__':
    main()
