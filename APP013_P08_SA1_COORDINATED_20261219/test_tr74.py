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
import on_demand_74 as d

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
    return dict(owner=d.OWNER, reviewSha256=c.digest(review), decision='APPROVE_TR74_ON_DEMAND_ONCE',
                approvedAt=stamp(recorded-15), noOverlapConfirmed=True, attendThroughEnd=True)


def bind():
    r = d.review()
    consent = approval(r,R)
    d.REVIEW.write_bytes(c.canonical(r).encode())
    other = d.review()
    reject('wrong untimed review','UNTIMED_REVIEW',d.record,other,approval(other,R))
    old = c.strict_json(d.pinned(d.HERE.name+'/TR73_PLAN.json'),1048576)
    reject('retired session','RETIRED_SESSION',d._review,old['review']['sessionId'])
    reject('retired consent','READINESS',d.record,r,old['consent'])
    reject('old seal','RETIRED_SESSION',d.pending,old)
    reject('old decision type','READINESS',d.record,r,dict(consent,decision='APPROVE_TR73_ON_DEMAND_ONCE'))
    original = c.local_bytes
    def changed(path):
        if Path(path).name=='APP013_P08_SA1_BQ21_BUILD_EXPIRED_UNEXECUTED_20261220.md':
            return b'{}'
        return original(path)
    with patch.object(c,'local_bytes',side_effect=changed):
        reject('tampered retirement','SUCCESSOR_DRIFT',d._review,r['sessionId'])
    end = int(c.timestamp(old['sessionEnd']))
    reject('prior session still active','PRIOR_SESSION',d._timeline,r,dict(consent,approvedAt=stamp(end-1)),end)
    assert d._timeline(r,dict(consent,approvedAt=stamp(end)),end)['recordedAt']==stamp(end)
    reject('TR72 replay','RETIRED_SESSION',d._review,c.strict_json(d.pinned(d.HERE.name+'/TR72_PLAN.json'),1048576)['review']['sessionId'])
    assert not d.RECORD.exists()
    assert 'start' not in r and r['decision'] is None and not r['externalActionAuthorized']
    for label, change in [
        ('no attendance', dict(attendThroughEnd=False)), ('overlap',dict(noOverlapConfirmed=1)),
        ('wrong owner',dict(owner='other')), ('unrelated approval',dict(decision='APPROVE_EXACT_IT1_R7_RENEWAL_ONCE')),
        ('old scope',dict(reviewSha256=c.digest(d.saved('TR71_SCOPE')))), ('injected time',dict(start=stamp(R))),
    ]:
        reject(label,'READINESS',d.record,r,dict(consent,**change))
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
    for k,field in [('credential','earliestStart'),('renewal','expiry'),('BUILD','purgeEnd'),('BUILD_QUALIFY','start')]:
        drift = copy.deepcopy(p)
        drift[k][field] = stamp(S+1)
        reject('shift '+k,'TIMELINE',d.pending,drift)
    reject('rebind record time','SEAL',d.pending,d._timeline(r,consent,R+1))
    with patch.object(time,'time',return_value=S):
        reject('late preparation','PREPARATION_CLOSED',d.credential_files,p)
    return p, d.credential_files(p)


def credential(folder, plan, files):
    for name,raw in files.items():
        (folder/name).write_bytes(raw)
    scope = plan['credential']
    w = scope['boundWindow']
    decision = {k:scope[k] for k in ('owner','reservation','sourceCommit','operationId','reviewSha256','approvedAt')}
    decision.update({k:w[k] for k in ('start','cutoff','closeoutEnd','purgeEnd','validThrough')})
    decision.update(decision=scope['authority'], externalActionAuthorized=True, noOverlapConfirmed=True,
                    scopeSha256=c.digest(scope), approvalRecordedAt=stamp(R),
                    reachableFrom=stamp(R), reachableUntil=stamp(S+7200))
    template = files[d.TR+'OPERATOR_TEMPLATE'+d.DAY+'.py.txt']
    purge = runpy.run_path(str(folder/(d.TR+'CLOSEOUT'+d.DAY+'.py.txt')))['purge']
    commit = 'b'*40
    root = Path('/private/tmp/signmons-tr74-'+scope['operationId'])
    assert not os.path.lexists(root)
    config = folder/'config'
    (config/'configurations').mkdir(mode=0o700, parents=True)
    (config/'active_config').write_text('default\n')
    (config/'configurations/config_default').write_text('[core]\naccount = debynyhan@signmons.com\nproject = signmons\n')
    def simulate(label, failure=None, offset=0, **changes):
        raw = c.canonical(dict(decision,**changes)).encode()
        path = folder/'fixture.py'
        path.write_bytes(template.replace(b'PENDING_EXACT_TR74_APPROVAL',commit.encode(),1)
                         .replace(b'PENDING_EXACT_TR74_APPROVAL',c.digest(raw).encode(),1))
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
            return type('Process',(),dict(pid=123456,poll=lambda self:0,returncode=0))()
        ns['subprocess'] = SimpleNamespace(Popen=cli,DEVNULL=subprocess.DEVNULL)
        out = io.StringIO()
        with (patch.object(ns['authority'],'committed',side_effect=read),
              patch.object(packet,'renewal_preflight',side_effect=check),
              patch.dict(os.environ,{'HOME':'/Users/debynyhanbanks'},clear=True),
              patch.object(ns['acl'],'CONFIG_ROOT',config),
              patch.object(ns['acl'],'read_cached_token',return_value='SIMULATED_ONLY') as cache,
              patch.object(q,'NativeIO',return_value=SimpleNamespace(children=set(),close=lambda _:True)),
              patch.object(os,'killpg',side_effect=ProcessLookupError()),
              patch.object(time,'time',return_value=S+offset),
              patch.object(sys,'argv',[str(path)]),redirect_stdout(out)):
            def refused(code):
                try:
                    ns['main']()
                except m.Stop as exc:
                    assert str(exc) == 'TR74_'+code,exc
                else:
                    raise AssertionError(label)
            if failure:
                refused(failure)
                assert not calls and not cache.called and not root.exists()
            else:
                ns['main']()
                refused('CONSUMED')
                assert len(calls)==1 and 'SIMULATED_ONLY' not in out.getvalue()
                cache.assert_called_once_with(config,S+3060)
        cases.append(label)
        if not failure:
            return json.loads(out.getvalue())
    simulate('consumed TR73 decision','AUTHORITY',operationId=c.strict_json(d.pinned(d.HERE.name+'/TR73_REVIEW.json'))['operations']['credential'])
    simulate('consumed TR72 decision','AUTHORITY',operationId=d.saved('TR72_SCOPE')['operationId'])
    simulate('old TR71 decision','AUTHORITY',operationId=d.saved('TR71_SCOPE')['operationId'])
    simulate('wrong review','BOUND_WINDOW',reviewSha256='0'*64)
    simulate('shift recording','BOUND_WINDOW',approvalRecordedAt=stamp(R+1))
    simulate('substitute earlier approval','BOUND_WINDOW',approvedAt=stamp(R-16))
    simulate('absent live permission','AUTHORITY',externalActionAuthorized=False)
    simulate('short attendance','READINESS',reachableUntil=stamp(S+7199))
    simulate('short credential horizon','BOUND_WINDOW',validThrough=stamp(S+3059))
    simulate('too early','WINDOW',offset=-1)
    simulate('admission expired','WINDOW',offset=60)
    result = simulate('credential entry and replay')
    with patch.object(time,'time',return_value=S+61):
        closed = purge(scope,decision,commit,True)
    assert result == closed['result'] and not root.exists()
    cases.append('independent credential purge')
    return result,closed['closeout']


def downstream(plan, result, closed):
    # The native stage suite applies a narrower Git allowlist after credential preflight.
    import session_review as prior
    with patch.object(time,'time',return_value=S+100):
        reject('malformed purge','CLEANUP',d.renewal_candidate,plan,result,dict(closed,providerCleanupCalls=False))
        reject('malformed exit code','CREDENTIAL_PROOF',d.renewal_candidate,plan,dict(result,exitCode=False),closed)
        reject('missing purge','CLEANUP',d.renewal_candidate,plan,result,dict(closed,rootAbsent=False))
        reject('coverage failure','CREDENTIAL_PROOF',d.renewal_candidate,plan,dict(result,status='UNKNOWN'),closed)
        reject('reused result','CREDENTIAL_PROOF',d.renewal_candidate,plan,d.saved('TR69_RESULT'),closed)
        reject('retired TR72 closeout','CLEANUP',d.renewal_candidate,plan,d.saved('TR72_RESULT'),d.saved('TR72_LOCAL_CLOSEOUT'))
        renewal = d.renewal_candidate(plan,result,closed)
    with patch.object(time,'time',return_value=S+300):
        reject('renewal deadline','CREDENTIAL_PROOF',d.renewal_candidate,plan,result,closed)
    r7 = runpy.run_path(str(d.G/(d.R7+'OPERATOR_TEMPLATE'+d.DAY+'.py.txt')))
    assert r7['validate_schedule'](renewal)==S+300
    prior.refused('R7_UNBOUND',r7['preflight'])
    cases.append('unbound renewal refused')
    def simulated(kind):
        raw = d.pinned('APP013_P08_SA1_IT1_R6_TR73_'+kind+'_20261220.json')
        return dict(c.strict_json(raw),operationId=renewal['operationId'])
    rr = dict(simulated('RESULT'),scopeSha256=c.digest(renewal),completedAt=stamp(S+780))
    rc = dict(simulated('LOCAL_CLOSEOUT'),completedAt=stamp(S+790))
    with patch.object(time,'time',return_value=S+900):
        reject('old IAM closeout','CLEANUP',d.qualification_candidate,plan,rr,d.saved('SA1_IT1_R5_1555_LOCAL_CLOSEOUT'))
        reject('unknown write','RENEWAL_PROOF',d.qualification_candidate,plan,
               dict(rr,observation=dict(rr['observation'],policyWrite='UNKNOWN')),rc)
        reject('unverified permissions','RENEWAL_PROOF',d.qualification_candidate,plan,
               dict(rr,observation=dict(rr['observation'],finalPermissions={})),rc)
        reject('skipped propagation','RENEWAL_PROOF',d.qualification_candidate,plan,dict(rr,completedAt=stamp(S+719)),rc)
        q = d.qualification_candidate(plan,rr,rc)
    assert q['decision'] is None and q['qualification'] is None and q['allowanceUsd']==0
    prior.validate_fixture(q,'run')
    cases.append('native qualification with separate decision')
    old = d.saved('SA1_BQ20_QUALIFICATION_RECEIPT')
    obs = dict(old['observations'],credentialCoveredUntil=stamp(S+3060))
    receipt = dict(old,operationId=q['operationId'],targetOperationId=q['resources']['targetOperationId'],
                   checkedAt=stamp(S+2050),qualifiedUntil=stamp(S+6900),observations=obs,resourcesSha256=c.digest(obs),
                   sourceManifestSha256=q['sourceManifestSha256'],inventorySha256=c.digest(q['inventory']),
                   stageScopeSha256=c.digest({k:v for k,v in q.items() if k!='decision'}))
    qc = dict(d.saved('SA1_BQ20_LOCAL_CLOSEOUT'),operationId=q['operationId'],completedAt=stamp(S+2100),
              canonicalRoot=str(d.launch.canonical_root(q)))
    def candidate(evidence, close=qc):
        raw = c.canonical(evidence).encode()
        ref = dict(commit='0'*40,path='APP013_P08_SA1_FIXTURE_RECEIPT.json',sha256=c.digest(raw))
        with patch.object(c,'read_receipt',return_value=raw):
            return d.build_candidate(plan,ref,close)
    with patch.object(time,'time',return_value=S+3000):
        reject('prior qualification','QUALIFICATION_SCOPE',candidate,old)
        reject('wrong target','QUALIFICATION_SCOPE',candidate,dict(receipt,targetOperationId=q['operationId']))
        reject('short validity','QUALIFICATION_SCOPE',candidate,dict(receipt,qualifiedUntil=stamp(S+6899)))
        reject('wrong inventory','QUALIFICATION_SCOPE',candidate,dict(receipt,inventorySha256='0'*64))
        reject('wrong stage scope','QUALIFICATION_SCOPE',candidate,dict(receipt,stageScopeSha256='0'*64))
        reject('cleanup incomplete','CLEANUP',candidate,receipt,dict(qc,workerExitConfirmedByTool=False))
        reject('wrong cleanup path','QUALIFICATION_SCOPE',candidate,receipt,dict(qc,canonicalRoot='wrong'))
        build = candidate(receipt)
    with patch.object(time,'time',return_value=S+3420):
        reject('late Build preparation','QUALIFICATION_SCOPE',candidate,receipt)
    assert build['decision'] is None and build['operationId']==receipt['targetOperationId']
    assert build['limits']==dict(cli=40,https=220,cache=2,sql=0) and build['allowanceUsd']==1
    assert build['retention']['privatePurge']==stamp(S+6900)
    assert build['resources']['upload']['templateSha256'] != d.saved('SA1_BQ20_BUILD_PLAN_CANDIDATE')['resources']['upload']['templateSha256']
    for phase in ('run','closeout'):
        prior.validate_fixture(dict(build,qualification=None),phase,receipt)
    cases.append('native Build and independent closeout with separate approval')
    import build_timing as gate
    raw = c.canonical(receipt).encode()
    ref = dict(commit='0'*40,path='APP013_P08_SA1_FIXTURE_RECEIPT.json',sha256=c.digest(raw))
    def early(**changes):
        values = dict(clear_policy=True,cleanup_verified=True,cost_reviewed=True,
                      attended_until=S+7200,no_overlap=True,policy_at=S+2140)
        with patch.object(c,'read_receipt',return_value=raw):
            return d.build_review(plan,ref,qc,**dict(values,**changes))
    with patch.object(time,'time',return_value=S+2141):
        inputs = early()
        assert inputs[0]['execution']=='PROOF_ONLY' and inputs[0]['decision'] is None
        assert inputs[-1].cleanup_at==S+2100
        cases.append('early review after independent purge')
        reject('policy before verified purge','ORDER',lambda:early(policy_at=S+2099))
        reject('future policy','POLICY_TIME',lambda:early(policy_at=S+2142))
        reject('new attendance required','POLICY_TIME',lambda:early(attended_until=S+7199))
        for key in ('clear_policy','cleanup_verified','cost_reviewed','no_overlap'):
            reject('Build review '+key,'REVIEW',lambda:early(**{key:False}))
    scope, stop = gate.review(*inputs)
    assert stop == S+3620
    # Same 1,190-second policy-to-record gap as the Dec 20 missed handoff.
    decision = gate.Decision(scope,S+3320,S+3330,d.OWNER,'SIMULATE_ONE_BUILD')
    slot = gate.interval(*inputs,decision)
    assert (slot.first,slot.stop)==(S+3450,S+3510)
    with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
        root=Path(tmp).resolve()
        gate.reserve(root,inputs,decision,S+3330)
        gate.admit(root,inputs,decision,S+3450,120)
        reject('one Build entry','ENTRY_CONSUMED',gate.admit,root,inputs,decision,S+3451,121)
    cases.append('earlier review absorbs 1190 seconds')
    late = gate.Decision(scope,S+4200,S+4200,d.OWNER,'SIMULATE_ONE_BUILD')
    reject('BQ21 arrival still refused','NO_ENTRY_TIME',gate.interval,*inputs,late)
    assert build['decision'] is plan['review']['decision'] is None
    return [len(x['inventory']) for x in (q,build)]


def main():
    with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
        folder = Path(tmp)
        with patch.object(d,'RECORD',folder/'seal.json'), patch.object(d,'REVIEW',folder/'review.json'):
            with patch.object(time,'time',return_value=R):
                plan, files = bind()
            result, closed = credential(folder,plan,files)
            counts = downstream(plan,result,closed)
            d.RECORD.write_text('{}')
            reject('interrupted seal','SEAL',d.pending,plan)
    assert len(set(cases))==len(cases)
    print(json.dumps(dict(status='LOCAL_ONLY', release='DISABLED', externalActionAuthorized=False,
                          actualStart=None, credentialReads=0, providerCalls=0, iamWrites=0, approvedSpendUsd=0,
                          cases=cases, count=len(cases), inventories=counts, backend=d.SOURCE, governanceBase=d.BASE,
                          plannerSha256=c.digest(Path(d.__file__).read_bytes()), testSha256=c.digest(Path(__file__).read_bytes()),
                          simulatedScopeOnly=True, liveState='UNKNOWN'),sort_keys=True,indent=2))


if __name__=='__main__':
    main()
