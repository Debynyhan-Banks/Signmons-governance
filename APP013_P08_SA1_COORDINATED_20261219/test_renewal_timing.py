"""Synthetic UTC, private temporary seals and the unbound R7 policy exchange."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tr74 as offline  # enforces isolated mode and blocks network, SDK, database and cache
import renewal_timing as gate

c, d, stamp, T = offline.c, offline.d, offline.stamp, offline.S
checks = []


def reject(label, code, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == code, (label, exc)
        checks.append(label)
    else:
        raise AssertionError(label)


def fixture():
    past = gate._history()
    def history(kind, pin):
        raw = d.git(d.G, 'show', gate.BASE + ':' + d.TR + kind + d.DAY + '.json')
        assert c.digest(raw) == past[pin]
        return c.strict_json(raw)
    close = history('LOCAL_CLOSEOUT', 'credentialCloseoutSha256')
    result = history('RESULT', 'credentialResultSha256')
    delay = gate._second(past['observedAt']) - gate._second(close['completedAt'])
    assert delay == 382 and past['ownerSubmissionTime'] == 'UNKNOWN'
    candidate = d.review()
    plan = d._timeline(candidate, offline.approval(candidate, offline.R), offline.R)
    w = plan['credential']['boundWindow']
    result.pop('decisionCommit')
    result.update(operationId=plan['credential']['operationId'], scopeSha256=c.digest(plan['credential']),
                  execution='PROOF_ONLY', validThrough=w['validThrough'], completedAt=stamp(T+1))
    close.update(operationId=result['operationId'], execution='PROOF_ONLY', completedAt=stamp(T+60))
    inputs = (plan, result, close)
    scope, done, anchor, latest = gate.review(*inputs)
    assert done == T+60 and anchor == T+300 and latest == T+660
    approved = done + delay
    decision = gate.Decision(scope, approved, approved+20, d.OWNER, True, T+7200, 'SIMULATE_ONE_RENEWAL')
    return inputs, decision


def limits(inputs, decision):
    plan, result, close = inputs
    slot = gate.interval(*inputs, decision)
    assert (slot.first, slot.stop) == (T+582, T+642)
    def changed(approved, recorded):
        return replace(decision, approved_at=T+approved, recorded_at=T+recorded)
    early = gate.interval(*inputs, changed(61, 62))
    assert (early.first, early.stop) == (T+300, T+360)
    last = gate.interval(*inputs, changed(442, 539))
    assert (last.first, last.stop) == (T+659, T+660)
    assert gate.interval(*inputs, changed(442, 480)).stop == T+660
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        gate.reserve(root, inputs, changed(442, 539), T+539)
        boundary = gate.admit(root, inputs, changed(442, 539), T+659, 120)
        assert exchange(plan['renewal'], T+659, boundary, 'fit')['secondsBeforeWriteCutoff'] == 115
    for label, code, other in [
        ('same second as purge', 'ORDER', changed(60, 70)),
        ('before purge', 'ORDER', changed(59, 70)),
        ('approval after recording', 'ORDER', changed(443, 442)),
        ('no prewrite reserve', 'NO_ENTRY_TIME', changed(442, 540)),
        ('stale and insufficient reserve', 'NO_ENTRY_TIME', changed(61, 542)),
        ('changed review', 'DECISION', replace(decision, review_sha256='0'*64)),
        ('wrong owner', 'DECISION', replace(decision, owner='other')),
        ('ambiguous overlap', 'DECISION', replace(decision, no_overlap=1)),
        ('attendance ends early', 'DECISION', replace(decision, attend_until=T+7199)),
        ('live instruction', 'DECISION', replace(decision, action='APPROVE')),
        ('non-integer time', 'TIME', replace(decision, recorded_at=True))]:
        reject(label, code, gate.interval, *inputs, other)
    prior = c.strict_json(c.local_bytes(d.HERE / 'TR74_PLAN.json'), 1048576)
    assert c.digest(prior) == gate._history()['sessionPlanSha256']
    reject('retired session', 'RETIRED', gate.review, prior, result, close)
    for key in prior['review']['operations']:
        copy = deepcopy(plan)
        copy['review']['operations'][key] = prior['review']['operations'][key]
        reject('retired '+key, 'RETIRED', gate.review, copy, result, close)
    for name, stage, field in [
        ('qualification delay', 'BUILD_QUALIFY','start'), ('qualification purge','BUILD_QUALIFY','purgeEnd'),
        ('Build cutoff','BUILD','cutoff'), ('independent cleanup','BUILD','cleanupEnd'),
        ('Build purge','BUILD','purgeEnd'), ('grant extension','renewal','expiry'),
        ('grant shortening','renewal','expiry'), ('policy drift','renewal','packageSha256')]:
        copy = deepcopy(plan)
        previous = copy[stage][field]
        copy[stage][field] = '0'*64 if field=='packageSha256' else stamp(
            gate._second(previous) + (-1 if name=='grant shortening' else 1))
        reject(name, 'TIMELINE', gate.review, copy, result, close)
    for name, change in [
        ('credential coverage', dict(validThrough=stamp(T+3059))), ('unknown credential', dict(status='UNKNOWN')),
        ('scope change', dict(scopeSha256='0'*64)), ('unreaped', dict(leaderReaped=False)),
        ('wrong credential', dict(operationId=prior['credential']['operationId'])),
        ('invalid status type', dict(exitCode=False)), ('live result', dict(execution='EXTERNAL'))]:
        reject(name, 'CREDENTIAL', gate.review, plan, dict(result, **change), close)
    for name, change in [
        ('residual root', dict(rootAbsent=False)), ('exit unknown', dict(workerExitConfirmed=False)),
        ('late purge', dict(completedAt=stamp(T+240))), ('retry', dict(retry=True)),
        ('cleanup count', dict(providerCleanupCalls=False))]:
        reject(name, 'CLEANUP', gate.review, plan, result, dict(close, **change))
    return slot


def one_use(inputs, decision, slot):
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        at = decision.recorded_at
        reject('late record', 'RECORD_TIME', gate.reserve, root, inputs, decision, at+1)
        late = replace(decision, recorded_at=T+540)
        reject('late before seal','NO_ENTRY_TIME',gate.reserve,root,inputs,late,T+540)
        assert not list(root.iterdir())
        def race(fn, reason, *args):
            def attempt(_):
                try:
                    return fn(*args)
                except c.Stop as e:
                    assert str(e) == reason, e
            with ThreadPoolExecutor(2) as pool:
                winners = [x for x in pool.map(attempt, range(2)) if x is not None]
            assert len(winners) == 1
            return winners[0]
        assert race(gate.reserve, 'ALREADY_RESERVED', root, inputs, decision, at) == slot
        reject('re-record', 'ALREADY_RESERVED', gate.reserve, root, inputs, replace(decision, recorded_at=at+1), at+1)
        for label, code, now, elapsed in [
            ('before entry','CLOCK',slot.first-1,119), ('clock jump','CLOCK',slot.first+3,120),
            ('monotonic late','ENTRY',slot.stop-1,180), ('exact stop','ENTRY',slot.stop,180)]:
            reject(label,code,gate.admit,root,inputs,decision,now,elapsed)
        reject('different decision','SEAL',gate.admit,root,inputs,replace(decision, approved_at=at),slot.first,120)
        now = slot.stop-1
        bounds = race(gate.admit,'ENTRY_CONSUMED',root,inputs,decision,now,now-at)
        reject('interrupted after admission','ENTRY_CONSUMED',gate.admit,root,inputs,decision,now,now-at)
        gate._seal(root, inputs).write_bytes(b'{')
        reject('partial seal','SEAL',gate.admit,root,inputs,decision,now,now-at)
        return now, bounds


def exchange(renewal, entered, bounds, mode):
    # No preflight, worker, cache or real clock access. The original exchange
    # retains its original time origin and every write and readback cutoff.
    ns = runpy.run_path(str(d.G / (d.R7 + 'OPERATOR_TEMPLATE' + d.DAY + '.py.txt')))
    assert ns['validate_schedule'](renewal) == T+300 and ns['SETTLE_SECONDS'] == gate.SETTLE
    assert ns['WRITES'] == ('POLICY_WRITE',) and ns['COMMIT'] == 'PENDING_IT1_R7_APPROVAL'
    assert bounds['execution'] == 'PROOF_ONLY' and bounds['externalActionAuthorized'] is False
    assert bounds['writeStop'] == T+900 and bounds['propagationStop'] == T+1500
    assert bounds['cleanupEnd'] == T+1560 and bounds['purgeEnd'] == T+1620
    class Clock:
        now = entered
        def time(self):
            return self.now
        monotonic = time
        def sleep(self, seconds):
            self.now += seconds
    clock = Clock()
    for seconds in (8, 30, 8, 30):
        clock.sleep(seconds)
        gate.preliminary(bounds, clock.now, clock.now-entered)
    uid = '123456789012345678901'
    role = dict(ns['planned_role'](ns['ROLE_CREATION_ID']), name=ns['ROLE'])
    before = dict(version=3, etag='synthetic', bindings=[
        ns['binding'](ns['PRIOR_GRANT_ID'], ns['PRIOR_EXPIRY'], 'IT1-R6-'),
        dict(role='roles/iam.serviceAccountUser',members=['user:other@example.test'])])
    after = deepcopy(before)
    after['bindings'][0] = ns['binding'](renewal['operationId'], renewal['expiry'], 'IT1-R7-')
    answers = [
        dict(name='projects/signmons/serviceAccounts/'+d.t.IDENTITY, projectId='signmons',
             email=d.t.IDENTITY, uniqueId=uid), role,
        dict(permissions=[p for p in ns['ACCOUNT_PERMISSIONS'] if p != 'iam.serviceAccounts.getAccessToken']),
        before, before, after, role, after, dict(permissions=list(d.t.PERMISSIONS['identity']))]
    if mode == 'role':
        answers[1] = dict(role,description='drift')
    if mode == 'etag':
        answers[4] = dict(before,etag='drift')
    calls = []
    def wire(method, url, data, headers, deadline, limit):
        i = len(calls)
        calls.append(clock.now)
        assert deadline == clock.now + 10
        if i == 5:
            assert clock.now < bounds['writeStop']
            assert c.strict_json(data) == dict(policy=after,updateMask='bindings,etag')
        clock.sleep(10)
        if i == 4 and mode == 'stall':
            clock.now = bounds['writeStop']
        return 200, {}, c.canonical(answers[i]).encode()
    result = dict(directHttps=0, writes=0, observation=ns['blank_observation']())
    with patch.dict(ns['observed_repair'].__globals__, time=clock), patch.object(d.t,'bounded_http',wire):
        driver = ns['Exchange'](renewal,'SYNTHETIC_ONLY_1234567890',lambda _:None,result)
        ns['observed_repair'](driver,renewal,result,c.digest(uid))
    obs = result['observation']
    assert obs['roleWrite'] == 'NOT_DISPATCHED'
    if mode != 'fit':
        assert obs['reason'] == dict(role='R2_ROLE_DRIFT',etag='R1_POLICY_DRIFT',stall='R1_DISPATCH_CUTOFF')[mode], obs
        assert result['writes'] == 0
        checks.append(mode+' before simulated write')
        return
    assert obs['outcome'] == 'REPAIR_VERIFIED' and obs['policyWrite'] == 'ACKNOWLEDGED', obs
    assert len(calls) == 9 and result['writes'] == 1 and calls[6]-calls[5] == 10+gate.SETTLE
    assert clock.now < bounds['propagationStop']
    return dict(simulatedPolicyWrites=1, simulatedRoleWrites=0, simulatedHttps=len(calls),
                propagationSeconds=gate.SETTLE, simulatedReadbackOffset=clock.now-T,
                secondsBeforeWriteCutoff=bounds['writeStop']-calls[5])


def main():
    inputs, decision = fixture()
    slot = limits(inputs, decision)
    entered, bounds = one_use(inputs, decision, slot)
    stop = bounds['preliminaryStop']
    gate.preliminary(bounds, stop-1, stop-1-entered)
    reject('preliminary cutoff','PRELIMINARY',gate.preliminary,bounds,stop,stop-entered)
    reject('preliminary clock drift','PRELIMINARY',gate.preliminary,bounds,entered+4,1)
    for fault in ('role','etag','stall'):
        exchange(inputs[0]['renewal'], entered, bounds, fault)
    result = exchange(inputs[0]['renewal'], entered, bounds, 'fit')
    print(json.dumps(dict(execution='PROOF_ONLY', providerCalls=0, externalActionAuthorized=False,
                          base=gate.BASE, source=d.SOURCE, plannerSha256=c.digest(c.local_bytes(gate.__file__)),
                          testsSha256=c.digest(c.local_bytes(__file__)), refused=checks, concurrentWinnersPerGate=1,
                          measuredReturnSeconds=382, sampleRecordingLagSeconds=20, recordingLeadSeconds=gate.LEAD,
                          firstOffset=slot.first-T, stopExclusiveOffset=slot.stop-T, testedEntryOffset=entered-T,
                          lastRecordOffset=539, lastEntryOffset=659, exchange=result),
                     sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
