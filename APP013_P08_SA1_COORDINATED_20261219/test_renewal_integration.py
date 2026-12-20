"""One disposable session per case. Every external boundary uses a synthetic port."""
from contextlib import nullcontext, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import fcntl
import json
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tr74 as credential
import renewal_integration as integration

gate, d, c = integration.gate, integration.d, integration.c
T = credential.S
checks = []


def refuse(label, reason, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == reason, (label, exc)
    else:
        raise AssertionError(label)
    checks.append(label)


def session(folder, full):
    review = d.review()
    plan = d._timeline(review, credential.approval(review, credential.R), credential.R)
    gate.disk.reserve(d.RECORD, dict(sessionId=review['sessionId'], recordedAt=plan['recordedAt'],
                                     planSha256=c.digest(plan)))
    if full:
        with patch.object(time, 'time', return_value=credential.R):
            files = d.credential_files(plan)
        result, close = credential.credential(folder, plan, files)
        assert gate._second(close['completedAt']) == T+61
    else:
        def fixture(kind, offset):
            raw = d.git(d.G,'show',integration.BASE + ':' + d.TR + kind + d.DAY + '.json')
            return dict(c.strict_json(raw), operationId=plan['credential']['operationId'], completedAt=d.stamp(T+offset))
        result = dict(fixture('RESULT',1), scopeSha256=c.digest(plan['credential']),
                      validThrough=plan['BUILD_QUALIFY']['purgeEnd'], decisionCommit='b'*40)
        close = fixture('LOCAL_CLOSEOUT',60)
    inputs = plan, dict(result, execution='PROOF_ONLY'), dict(close, execution='PROOF_ONLY')
    scope, done, _, _ = gate.review(*inputs)
    decision = gate.Decision(scope, done+382, done+402, d.OWNER, True, T+7200, integration.ACTION)
    return inputs, decision


class Clock:
    def __init__(self, start):
        self.now = start
        self.elapsed = 0

    def time(self):
        return self.now

    def monotonic(self):
        return self.elapsed

    def sleep(self, seconds):
        self.now += seconds
        self.elapsed += seconds


class Ports:
    CONFIG_ROOT = 'synthetic-only'
    token = 'INERT_REHEARSAL_TOKEN_012345'

    def __init__(self, run, mode):
        self.run, self.clock, self.mode = run, run.clock, mode
        self.cli_count, self.calls, self.configs = 0, [], 0
        self.ns = run.operator(self)
        ns = self.ns
        uid = integration.IDENTITY
        role = dict(ns['planned_role'](ns['ROLE_CREATION_ID']), name=ns['ROLE'])
        policy = dict(version=3, etag='fixture', bindings=[
            ns['binding'](ns['PRIOR_GRANT_ID'], ns['PRIOR_EXPIRY'], 'IT1-R6-'),
            dict(role='roles/iam.serviceAccountUser', members=['user:other@example.test'])])
        self.expected = deepcopy(policy)
        self.expected['bindings'][0] = ns['binding'](run.plan['operationId'],run.plan['expiry'],'IT1-R7-')
        self.responses = [
            dict(name='projects/signmons/serviceAccounts/'+d.t.IDENTITY, projectId='signmons',
                 email=d.t.IDENTITY, uniqueId=uid), role,
            dict(permissions=[p for p in ns['ACCOUNT_PERMISSIONS'] if p != 'iam.serviceAccounts.getAccessToken']),
            policy, policy, self.expected, role, dict(self.expected,etag='readback'),
            dict(permissions=list(d.t.PERMISSIONS['identity']))]
        if mode == 'role':
            self.responses[1] = dict(role, description='changed')
        if mode == 'null':
            self.responses[4] = None
        if mode == 'drift':
            self.responses[4] = dict(policy, etag='changed')

    def http_deadline(self, seconds):
        assert seconds == 8
        return nullcontext()

    def config_snapshot(self, root, env):
        assert root == self.CONFIG_ROOT
        self.configs += 1
        self.clock.sleep(8)
        return 'synthetic'

    def local_environment_gate(self):
        self.clock.sleep(8)
        if self.mode == 'preliminary':
            self.clock.sleep(self.run.bounds['preliminaryStop'] - self.clock.time())

    def cli(self, argv, deadline, env, limit):
        assert deadline == self.clock.monotonic()+30 and limit == 65536
        assert env['CLOUDSDK_CORE_DISABLE_PROMPTS'] == 'true'
        self.cli_count += 1
        self.clock.sleep(30)
        if self.cli_count == 1:
            assert argv == self.ns['PROJECT_ARGV']
            if self.mode == 'missing':
                return b'{"projectId":"signmons"}'
            return c.canonical(dict(projectId='signmons', projectNumber=integration.NUMBER,
                                    lifecycleState='ACTIVE')).encode()
        assert self.cli_count == 2 and argv == self.ns['TOKEN_ARGV']
        return self.token.encode()

    def http(self, method, url, data, headers, deadline, limit):
        index = len(self.calls)
        self.calls.append(self.clock.time()-T)
        assert deadline == self.clock.monotonic()+10 and limit == 65536
        assert headers['Authorization'] == 'Bearer '+self.token and headers['x-goog-user-project'] == 'signmons'
        self.clock.sleep(10)
        if index == 4 and self.mode == 'deadline':
            self.clock.sleep(self.run.bounds['writeStop']-self.clock.time())
        if index == 5:
            assert method == 'POST' and url.endswith('/'+integration.IDENTITY+':setIamPolicy')
            assert c.strict_json(data) == dict(policy=self.expected,updateMask='bindings,etag')
            if self.mode == 'interrupt':
                raise KeyboardInterrupt()
            if self.mode == 'lost_ack':
                return 200, {}, b'{'
        else:
            assert ':setIamPolicy' not in url and ':create' not in url
        return 200, {}, c.canonical(self.responses[index]).encode()


def verify_cleanup(run, ports, mode):
    clock, ns = run.clock, ports.ns
    if clock.now < run.slot.stop:
        refuse('early purge '+mode,'CLOSEOUT',run.close,True)
        clock.sleep(run.slot.stop-clock.now)
    ns['preflight'](closeout=True)
    if mode == 'full':
        try:
            run.close(False)
        except AssertionError:
            assert run.attempt.exists()
            checks.append('exit unconfirmed')
        else:
            raise AssertionError('exit proof')
        with (run.attempt/'entry.lock').open('r+') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                run.close(True)
            except BlockingIOError:
                assert run.attempt.exists()
                checks.append('worker still locked')
            else:
                raise AssertionError('lock')
    receipt = run.close(True)
    assert receipt['closeout']['rootAbsent'] and receipt['closeout']['beforePurgeEnd']
    assert not run.attempt.exists() and receipt['closeout']['providerCleanupCalls'] == 0
    return receipt


def exercise(folder, mode):
    inputs, decision = session(folder, mode == 'full')
    clock = Clock(decision.recorded_at)
    run = integration.Rehearsal(folder, inputs, decision, clock)
    ports = Ports(run, mode)
    ns = ports.ns
    assert run.slot.stop-run.slot.first == 60
    with patch.object(sys,'argv',['proof']), patch.object(time,'time',side_effect=clock.time):
        if mode == 'full':
            refuse('early launch','ENTRY',ns['main'])
            seal = gate._seal(folder,inputs)
            raw = seal.read_bytes()
            seal.write_bytes(b'{}')
            refuse('damaged admission seal','SEAL',ns['main'])
            seal.write_bytes(raw)
            raw = d.RECORD.read_bytes()
            d.RECORD.write_bytes(b'{}')
            refuse('changed session','PACKAGE',ns['main'])
            d.RECORD.write_bytes(raw)
            path = folder/'decision'
            raw = path.read_bytes()
            path.write_bytes(c.canonical(dict(run.record,externalActionAuthorized=True)).encode())
            refuse('authority substitution','R1_AUTHORITY',ns['main'])
            path.write_bytes(raw)
            assert not run.attempt.exists() and not ports.cli_count and not ports.calls
        clock.sleep(179 if mode == 'full' else 120)
        if mode == 'late':
            clock.sleep(60)
            refuse('exclusive stop','ENTRY',ns['main'])
            assert not run.attempt.exists() and not ports.cli_count and not ports.calls
            return
        if mode == 'drift_clock':
            clock.now += 3
            refuse('clock drift','CLOCK',ns['main'])
            assert not run.attempt.exists() and not ports.cli_count and not ports.calls
            return
        if mode == 'preflight':
            verify = c.verify_local
            def slow_check():
                clock.sleep(60)
                return verify()
            with patch.object(c,'verify_local',side_effect=slow_check):
                refuse('expired during preflight','ENTRY',ns['main'])
            assert not run.attempt.exists() and not ports.cli_count and not ports.calls
            return
        output = StringIO()
        with redirect_stdout(output):
            ns['main']()
        assert ports.token not in output.getvalue() and ports.configs == 2
        assert run.attempt.is_dir()
        receipt = verify_cleanup(run,ports,mode)
        result = receipt['result']
        assert c.strict_json(output.getvalue()) == result
        assert result['directHttps'] == len(ports.calls) and result['directCacheReads'] == result['sql'] == 0
        assert result['configurationUnchanged'] and result['onTime']
        refuse('replay after purge '+mode,'ENTRY_CONSUMED',ns['main'])
        assert not run.attempt.exists()
        if mode == 'full':
            candidate = run.handoff(receipt)
            assert candidate == dict(stage='BUILD_QUALIFY', window=inputs[0]['BUILD_QUALIFY'],
                                     execution='PROOF_ONLY',externalActionAuthorized=False,decision=None)
            assert result['observation']['outcome'] == 'REPAIR_VERIFIED'
            assert result['observation']['roleWrite'] == 'NOT_DISPATCHED'
            assert result['writes'] == 1 and ports.cli_count == 2 and len(ports.calls) == 9
            assert ports.calls[6]-ports.calls[5] == gate.SETTLE+10
            refuse('substituted closeout','PURGE_PROOF',run.handoff,dict(receipt,closeout={}))
            used = gate._seal(folder, inputs).with_suffix('.used')
            raw = used.read_bytes()
            used.write_bytes(b'{}')
            refuse('damaged consumed seal','SEAL',run.handoff,receipt)
            used.write_bytes(raw)
            clock.sleep(run.bounds['purgeEnd']-clock.now)
            refuse('purge at cutoff','CLOSEOUT',run.check,run.plan,run.record,True)
            clock.sleep(T+1980-clock.now)
            refuse('stale handoff','HANDOFF_TIME',run.handoff,receipt)
            return dict(entry=run.bounds['entered']-T, write=ports.calls[5], firstReadback=ports.calls[6],
                        completed=gate._second(result['completedAt'])-T,
                        purged=gate._second(receipt['closeout']['completedAt'])-T,
                        cli=ports.cli_count, https=len(ports.calls), policyWrites=result['writes'],
                        roleWrites=0, stage=candidate['stage'], decision=None)
        if mode in ('missing','preliminary'):
            assert ports.cli_count == 1 and not ports.calls and result['writes'] == 0
            assert result['category'] == ('PROJECT_UNCONFIRMED' if mode=='missing' else 'CHECK_UNCONFIRMED')
        else:
            obs = result['observation']
            if mode in ('interrupt','lost_ack'):
                assert result['writes'] == 1 and obs['policyWrite'] == 'UNKNOWN'
                assert len(ports.calls) == (6 if mode=='interrupt' else 9)
            else:
                assert result['writes'] == 0 and obs['reason'] == {
                    'role':'R2_ROLE_DRIFT', 'drift':'R1_POLICY_DRIFT',
                    'null':'R1_READ_UNCONFIRMED', 'deadline':'R1_DISPATCH_CUTOFF'}[mode], obs
        refuse('blocked handoff '+mode,'UNVERIFIED',
               run.handoff,receipt)


def main():
    integration.pin('test_tr74.py')
    modes = ['full','late','drift_clock','preflight','preliminary','missing','role','null','drift',
             'deadline','interrupt','lost_ack']
    for mode in modes:
        with TemporaryDirectory(dir='/private/tmp') as tmp:
            folder = Path(tmp)
            with patch.object(d,'RECORD',folder/'session.json'):
                outcome = exercise(folder,mode)
                if mode == 'full':
                    success = outcome
    pkg = c.strict_json(d.pinned(integration.PACKAGE),1048576)
    assert len(checks) == len(set(checks))
    print(json.dumps(dict(execution='PROOF_ONLY', release='DISABLED', actualCredentialReads=0, providerCalls=0,
                          iamWrites=0, externalActionAuthorized=False, actualStart=None, approvedSpendUsd=0,
                          backend=d.SOURCE, governance=integration.BASE, scenarios=modes, refused=checks,
                          credentialCases=credential.cases, secondsFromSyntheticStart=success,
                          workerSha256=c.digest(integration._operator().encode()),
                          closeoutSha256=c.digest(integration._closeout().encode()),
                          moduleSha256=c.digest(c.local_bytes(integration.__file__)),
                          testsSha256=c.digest(c.local_bytes(__file__)), sourcePins=len(pkg['sourceFiles']),
                          sdkPins=len(pkg['sdkFiles'])),sort_keys=True,indent=2))


if __name__ == '__main__':
    main()
