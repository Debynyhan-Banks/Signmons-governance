"""Exercise the scheduled proof path with SA1's real collectors, guards and journal."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import session_review as offline  # installs the isolated Python and offline audit checks
import build_timing as gate
import test_qualification as qual
import test_release as r
from build_timing import c, launch, t

S = r.NOW
checks = []


def rejects(name, code, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == code, (name, exc)
        checks.append(name)
    else:
        raise AssertionError(name)


def fixture():
    p = r.plan()
    q = r.plan('BUILD_QUALIFY')
    q['operationId'] = r.JOB
    q['window'] = {k:r.iso(S - 1440 + d) for k,d in zip(c.WINDOW_KEYS, c.OFFSETS[q['stage']], strict=True)}
    q['retention']['privatePurge'] = q['window']['purgeEnd']
    q['resources'].update(targetOperationId=p['operationId'], qualifiedUntil=p['window']['purgeEnd'])
    with TemporaryDirectory() as folder:
        result = launch.execute(q, q['stage'], ports=qual.Ports(q), root=Path(folder).resolve(),
                                clock=lambda:S-1424, monotonic=lambda:0, pause=lambda _:None)
        assert not result['residuals'] and result['status'] == 'BUILD_PREREQUISITES_QUALIFIED'
        receipt = result['receipt']
    p['resources']['qualificationResourcesSha256'] = receipt['resourcesSha256']
    facts = gate.Review(S-1380, S-410, S+3540, S+3780, True, True, True, True)
    return p, q, receipt, facts


def simulate(inputs, approved, recorded):
    scope, _ = gate.review(*inputs)
    return gate.Decision(scope, S+approved, S+recorded, inputs[0]['owner'], 'SIMULATE_ONE_BUILD')


def timing(inputs):
    p,q,receipt,facts = inputs
    d = simulate(inputs, -180, -160)
    first = gate.interval(*inputs, d)
    assert (first.first, first.stop) == (S,S+60)
    delayed = simulate(inputs, 10, 20)
    slot = gate.interval(*inputs, delayed)
    assert (slot.first, slot.stop) == (S+140,S+200)
    for name, delta, age, code in [
        ('early',139,119,'CLOCK'), ('cutoff',200,180,'ENTRY'), ('clock jump',140,123,'CLOCK'),
        ('wall rollback',141,124,'CLOCK'), ('elapsed beyond submission margin',199,180,'ENTRY'),
        ('boolean time',140,True,'TIME')]:
        rejects(name,code,gate.check_entry,*inputs,delayed,slot,S+delta,age)
    gate.check_entry(*inputs,delayed,slot,S+199,179)
    last = gate.interval(*inputs,simulate(inputs,79,79))
    assert (last.first,last.stop) == (S+199,S+200)
    for name, approve, record, code in [
        ('before policy',-411,-300,'DECISION_ORDER'), ('future approval',15,14,'DECISION_ORDER'),
        ('late recording',78,80,'NO_ENTRY_TIME'), ('BQ21 return',780,780,'NO_ENTRY_TIME')]:
        rejects(name,code,gate.interval,*inputs,simulate(inputs,approve,record))
    for field, value in [('owner','someone else'),('action','proceed'),('review_sha256','a'*64)]:
        rejects('wrong '+field,'DECISION',gate.interval,*inputs,replace(d,**{field:value}))
    for field in ('clear_policy','cleanup_verified','cost_reviewed','no_overlap'):
        rejects('missing '+field,'REVIEW',gate.review,p,q,receipt,replace(facts,**{field:False}))
    for field, value, code in [('attended_until',S+3779,'COVERAGE'),('grant_until',S+3539,'COVERAGE'),
                               ('grant_until',S+3541,'COVERAGE'),('policy_at',S+80,'NO_RECORDING_TIME'),
                               ('cleanup_at',S-360,'ORDER'),('policy_at',S-1381,'ORDER')]:
        rejects(field+' '+str(value-S),code,gate.review,p,q,receipt,replace(facts,**{field:value}))
    early = p,q,receipt,replace(facts,policy_at=S-900)
    assert gate.interval(*early,simulate(early,-600,-500)).stop == S+1
    rejects('stale','NO_ENTRY_TIME',gate.interval,*early,simulate(early,-601,-500))
    rejects('changed evidence','DECISION',gate.interval,*early,d)
    rejects('altered slot','SEAL',gate.check_entry,*inputs,delayed,replace(slot,stop=S+201),S+140,120)
    rejects('new recording','SEAL',gate.check_entry,*inputs,replace(delayed,recorded_at=S+21),slot,S+141,120)
    rejects('live plan','LOCAL_ONLY',gate.review,dict(p,execution='EXTERNAL'),q,receipt,facts)
    rejects('live receipt','LOCAL_ONLY',gate.review,p,q,dict(receipt,execution='EXTERNAL'),facts)
    rejects('shifted end','STAGE_WINDOW',gate.review,dict(p,window=dict(p['window'],cutoff=r.iso(S+1201))),q,receipt,facts)
    rejects('other target','QUALIFICATION_BINDING',gate.review,p,q,dict(receipt,targetOperationId=r.JOB),facts)
    rejects('short qualification','QUALIFICATION',gate.review,p,q,dict(receipt,qualifiedUntil=r.iso(S+3479)),facts)
    rejects('owner access','QUALIFICATION_FACTS',gate.review,p,q,dict(receipt,checks=dict(receipt['checks'],ownerEffectiveAccess=False)),facts)
    rejects('inventory','QUALIFICATION',gate.review,p,q,dict(receipt,inventorySha256='0'*64),facts)
    rejects('recorded in past','RECORD_TIME',gate.reserve,None,inputs,delayed,S+21)
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        def record(_):
            try:
                gate.reserve(root,inputs,delayed,S+20)
                return 'ok'
            except c.Stop as exc:
                return str(exc)
        with ThreadPoolExecutor(2) as pool:
            assert sorted(pool.map(record,range(2))) == ['ALREADY_RESERVED','ok']
        def enter(_):
            try:
                gate.admit(root,inputs,delayed,S+140,120)
                return 'ok'
            except c.Stop as exc:
                return str(exc)
        with ThreadPoolExecutor(2) as pool:
            assert sorted(pool.map(enter,range(2))) == ['ENTRY_CONSUMED','ok']
        rejects('admission replay','ENTRY_CONSUMED',gate.admit,root,inputs,delayed,S+141,121)
        rejects('second decision','ALREADY_RESERVED',gate.reserve,root,inputs,d,S-160)
        rejects('other decision','SEAL',gate.admit,root,inputs,d,S,160)
        seal, = root.glob('*.timing.json')
        seal.write_bytes(b'{')
        rejects('partial record','SEAL',gate.admit,root,inputs,delayed,S+140,120)
        rejects('interrupted retry','ALREADY_RESERVED',gate.reserve,root,inputs,delayed,S+20)
    return delayed, slot


def review_delay(inputs):
    # Reproduce the observed gap, without treating the late message as approval.
    p,q,receipt,facts = inputs
    observed = 780 - facts.policy_at + S
    assert observed == 1190
    # For this same review latency, find the latest feasible policy result.
    _, stop = gate.review(*inputs)
    last = stop - gate.LEAD - 1
    early = replace(facts, policy_at=last-observed)
    shifted = p,q,receipt,early
    boundary = last-S
    one = gate.interval(*shifted,simulate(shifted,boundary,boundary))
    assert one.stop-one.first == 1
    rejects('same delay one second later','NO_ENTRY_TIME',gate.interval,*shifted,
            simulate(shifted,boundary+1,boundary+1))
    ample = p,q,receipt,replace(facts,policy_at=S-1320)
    decision = simulate(ample,observed-1320,observed-1320)
    full = gate.interval(*ample,decision)
    assert (full.first, full.stop) == (S,S+60)
    gate.check_entry(*ample,decision,full,S,S-decision.recorded_at)
    return dict(policyToRecordSeconds=observed,latestPolicySecondsFromStart=early.policy_at-S,
                earlierPolicyResultSecondsNeeded=facts.policy_at-early.policy_at,
                earliestDecisionSeconds=-gate.FRESH, latestRecordingSeconds=boundary,
                earlyPolicySeconds=-1320, earlyPolicySlotSeconds=full.stop-full.first)


def exercise(inputs, d, slot, kind):
    case = r.BuildTests()
    case.setUp()
    try:
        case.p = inputs[0]
        case.ports = ports = r.Ports(case.p,case.archive)
        case.now = S + 199
        directory = TemporaryDirectory()
        case.addCleanup(directory.cleanup)
        root = Path(directory.name).resolve()
        gate.reserve(root,inputs,d,d.recorded_at)
        gate.admit(root,inputs,d,case.now,case.now-d.recorded_at)
        assert case.now == slot.stop - 1
        original = ports.call
        def latency(name, variables, deadline, cleanup):
            if not cleanup and name != 'poll' and ('submit',False) not in ports.calls:
                case.pause(t.call_seconds(name,case.p['inventory'][name]))
            if name == 'cache' and kind == 'short_token' and not cleanup:
                ports.calls.append((name,cleanup))
                return {'horizonVerified':False}
            if name == 'owner_permissions' and variables['kind'] == 'identity':
                if kind == 'slow':
                    case.pause(1)
                if kind == 'interrupted':
                    raise KeyboardInterrupt()
            value = original(name,variables,deadline,cleanup)
            if name == 'build_token':
                value['expiresAt'] = case.now + 600
            if name == 'submit':
                assert case.now == S+1199
            return value
        ports.call = latency
        driver = case.driver()
        assert driver.p['execution'] == 'PROOF_ONLY' and ports.proof
        result = driver.run()
        writes = [n for n,cleanup in ports.calls if not cleanup and
                  (n.endswith('_add') or n in ('build_token','upload','submit'))]
        if kind == 'success':
            assert case.now == S+1199
            assert result['status'] == 'BUILD_AWAITING_INDEPENDENT' and writes == [
                'bucket_add','repository_add','project_add','build_token','upload','submit']
        else:
            assert not writes and not driver.j['intents'] and result['status']=='BUILD_UNCONFIRMED'
        prior = list(ports.calls)
        try:
            case.driver().run()
        except FileExistsError:
            pass
        else:
            raise AssertionError('replay')
        assert ports.calls == prior
        case.now = max(case.now,S+3060)
        closed = case.driver(mode='closeout').closeout()
        assert not any(ports.members.values()) and not closed['residuals']
        assert closed['grantsAbsent'] == (kind == 'success')
        state = 'VERIFIED_ABSENT' if kind == 'success' else 'NOT_OWNED'
        assert closed['cleanup'] == dict.fromkeys(ports.members,state)
        assert (closed['status']=='BUILT') == (kind=='success')
        with patch.object(launch,'canonical_root',return_value=case.root):
            launch.purge(case.p,case.root,clock=lambda:S+3479)
        assert not case.root.exists()
        return dict(outcome=closed['status'], cleanup=state, replayBlocked=True,
                    submissions=writes.count('submit'), forwardMutations=len(writes), purged=True)
    finally:
        case.doCleanups()


def main():
    assert offline.git(offline.B,'rev-parse','HEAD').decode().strip() == offline.SOURCE
    assert c.verify_local() and c.strict_json(c.local_bytes(c.HERE/'release-binding.json')) == c.DISABLED
    old = json.loads((HERE/'owner_results.json').read_bytes())['cases']['last_success']
    assert old['nominalThroughSubmit'] == gate.THROUGH_SUBMIT and old['fromFirstWrite']==758
    assert c.OFFSETS['BUILD']==(0,1200,2700,3060,3420,3480)
    assert t.BUILD_RESERVE == dict(cli=12,https=28,cache=1)
    with patch.object(t.NativeTransport,'__init__',side_effect=AssertionError('no native')), \
         patch.object(t,'owned_process',side_effect=AssertionError('no SDK')), \
         patch.object(t,'bounded_http',side_effect=AssertionError('no HTTP')):
        r.BuildTests.archive = r.upload_fixture()[0]
        inputs = fixture()
        d,slot = timing(inputs)
        comparison = review_delay(inputs)
        runs = {name:exercise(inputs,d,slot,name) for name in ('success','slow','interrupted','short_token')}
    print(json.dumps(dict(externalActionAuthorized=False,approvedSpendUsd=0,actualStart=None,
                          backend=offline.SOURCE,sourceSha256=c.digest((HERE/'build_timing.py').read_bytes()),
                          throughSubmit=gate.THROUGH_SUBMIT, timingComparison=comparison,
                          oneConcurrentWinner=True, delayedEntrySeconds=[slot.first-S,slot.stop-S], refused=checks, runs=runs),
                     indent=2,sort_keys=True))


if __name__ == '__main__':
    main()
