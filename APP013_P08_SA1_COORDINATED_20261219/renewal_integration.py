"""Proof-only SA1 successor. Integrate the reviewed gate into pinned worker and purge code."""
from dataclasses import asdict
from pathlib import Path
import sys

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Use python3 -I -B')

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tr74 as offline  # audit hook denies sockets, SDK, cache, SQL and non-Git children
import renewal_timing as gate

d, c = gate.d, gate.c
BASE = 'bce572529b83a709378b19770988f85d0d00d2bf'
ACTION = 'SIMULATE_ONE_RENEWAL'
IDENTITY = '123456789012345678901'
NUMBER = '123456789012'
PACKAGE = d.R7 + 'EXECUTION_PACKAGE' + d.DAY + '.json'


def pin(name):
    raw = c.local_bytes(d.HERE / name)
    c.need(raw == d.git(d.G, 'show', BASE + ':' + d.HERE.name + '/' + name), 'INTEGRATION_SOURCE')
    return c.digest(raw)


def _replace(source, old, new, count=1):
    c.need(source.count(old) == count, 'TEMPLATE_DRIFT')
    return source.replace(old, new)


def _template(name):
    return d.pinned(d.R7 + name + d.DAY + '.py.txt').decode()


def _operator():
    """Keep the original exchange, inventory, schedule, source validation and journal."""
    src = _template('OPERATOR_TEMPLATE')
    src = _replace(src, "COMMIT='PENDING_IT1_R7_APPROVAL'\nDECISION_SHA256='PENDING_IT1_R7_APPROVAL'",
                   "COMMIT=integration.commit\nDECISION_SHA256=integration.digest")
    src = _replace(src, "file=lambda name:G/(PREFIX+name+'_20261220.json')",
                   "file=lambda name:integration.folder/name")
    src = _replace(src, "raw=c.read_receipt({'commit':COMMIT,'path':PREFIX+'DECISION_20261220.json','sha256':DECISION_SHA256})",
                   "raw=c.local_bytes(file('decision'))")
    src = _replace(src, "'APPROVE_EXACT_IT1_R7_RENEWAL_ONCE'", "'SIMULATE_ONE_RENEWAL'")
    src = _replace(src, "d['externalActionAuthorized'] is True", "d['externalActionAuthorized'] is False")
    src = _replace(src, "approved<S<=approved+600 and c.timestamp(d['reachableFrom'])<=S",
                   "approved==integration.decision.approved_at and c.timestamp(d['reachableFrom'])<=approved")
    old = "c.need(S<=time.time()<S+TIMES['purgeEnd' if closeout else 'launchCutoff'],'R1_WINDOW')"
    src = _replace(src, old, 'integration.check(plan,d,closeout)', 2)
    src = _replace(src, "expected=template.replace(b'PENDING_IT1_R7_APPROVAL',COMMIT.encode(),1).replace(b'PENDING_IT1_R7_APPROVAL',DECISION_SHA256.encode(),1)",
                   "expected=integration.worker.encode()")
    src = _replace(src, "root=pathlib.Path('/private/tmp/signmons-it1-r7-'+plan['operationId']);os.umask(0o077)",
                   "root=integration.begin(plan,d)")
    # Avoid shadowing the worker's own journal dictionary called integration.
    src = src.replace('integration.', 'integration.')
    src = _replace(src, "c.need(S<=time.time()<S+TIMES['roleWriteDispatchCutoff'],'R1_WINDOW')",
                   "integration.preliminary()", 3)
    src = _replace(src, 'raw=t.owned_process(TOKEN_ARGV', 'integration.preliminary()\n        raw=t.owned_process(TOKEN_ARGV')
    src = _replace(src, 't.owned_process(', 'ports.cli(', 2)
    src = _replace(src, 't.bounded_http(', 'ports.http(')
    src = _replace(src, "t.load('p08-narrow-access-check-local-20261101/source/access_check.py','it1r1_config')",
                   'ports')
    src = _replace(src, "t.load('p08-restoration-local-20261028/source/restore.py','it1r1_environment')",
                   'ports')
    # Keep the actual resource pins in preflight. Only fake responses use fixture identities.
    src = _replace(src, "c.digest(project['projectNumber'])==package['projectNumberSha256']",
                   "c.digest(project['projectNumber'])==c.digest(fixture_number)")
    src = _replace(src, "observed_repair(exchange,plan,result,package['accountIdSha256'])",
                   "observed_repair(exchange,plan,result,c.digest(fixture_identity))")
    src = _replace(src, "datetime.datetime.now(datetime.timezone.utc)", "datetime.datetime.fromtimestamp(time.time(),datetime.timezone.utc)")
    return src


def _closeout():
    src = _template('CLOSEOUT')
    src = _replace(src, "'APPROVE_EXACT_IT1_R7_RENEWAL_ONCE'", "'SIMULATE_ONE_RENEWAL'")
    src = _replace(src, "decision['externalActionAuthorized'] is True", "decision['externalActionAuthorized'] is False")
    return _replace(src, "pathlib.Path('/private/tmp/signmons-it1-r7-'+plan['operationId'])",
                    "integration.attempt")


class Rehearsal:
    def __init__(self, folder, inputs, decision, clock):
        import session_review  # further restrict Git operations once credential preflight has finished
        self.folder = gate.disk.private_root(folder)
        self.inputs, self.decision, self.clock = inputs, decision, clock
        c.need(d.RECORD == folder/'session.json', 'PROOF_ROOT')
        d.pending(inputs[0])
        self.plan = inputs[0]['renewal']
        self.attempt = folder / ('worker-' + self.plan['operationId'])
        self.worker, self.purger = _operator(), _closeout()
        self.origin = clock.monotonic()
        self.slot = gate.reserve(folder, inputs, decision, clock.time())
        self.record = dict(owner=decision.owner, decision=decision.action, noOverlapConfirmed=decision.no_overlap,
                           approvedAt=d.stamp(decision.approved_at), reachableFrom=inputs[2]['completedAt'],
                           reachableUntil=d.stamp(decision.attend_until), externalActionAuthorized=False,
                           scopeSha256=c.digest(self.plan), operationId=self.plan['operationId'], expiry=self.plan['expiry'],
                           session=c.digest(c.local_bytes(d.RECORD)), inputs=c.digest(inputs),
                           seal=asdict(self.slot), implementation=c.digest(c.local_bytes(__file__)),
                           worker=c.digest(self.worker.encode()), purge=c.digest(self.purger.encode()),
                           planner=pin('on_demand_74.py'), timing=pin('renewal_timing.py'))
        self.digest = c.digest(self.record)
        self.commit = BASE  # proof provenance only
        gate.disk.reserve(folder/'decision', self.record)
        gate.disk.reserve(folder/'PLAN', self.plan)
        (folder/'EXECUTION_PACKAGE').write_bytes(d.pinned(PACKAGE))
        (folder/'worker.py').write_text(self.worker)
        self.bounds = None

    def _verify(self, plan, record):
        c.need(record['decision'] == ACTION and record['externalActionAuthorized'] is False
               and c.digest(record) == self.digest and c.digest(c.local_bytes(self.folder/'decision')) == self.digest
               and c.digest(plan) == record['scopeSha256'] == c.digest(c.local_bytes(self.folder/'PLAN'))
               and c.digest(c.local_bytes(self.folder/'EXECUTION_PACKAGE')) == plan['packageSha256']
               and d.RECORD == self.folder/'session.json' and record['session'] == c.digest(c.local_bytes(d.RECORD))
               and record['inputs'] == c.digest(self.inputs)
               and record['implementation'] == c.digest(c.local_bytes(__file__))
               and record['worker'] == c.digest(self.worker.encode()) == c.digest(c.local_bytes(self.folder/'worker.py'))
               and record['purge'] == c.digest(self.purger.encode()), 'PACKAGE')
        seal = gate._seal(self.folder, self.inputs)
        c.need(c.local_bytes(seal) == c.canonical(record['seal']).encode(), 'SEAL')
        return seal.with_suffix('.used')

    def check(self, plan, record, closeout):
        used = self._verify(plan, record)
        now = self.clock.time()
        elapsed = self.clock.monotonic() - self.origin
        c.need(abs(now - self.decision.recorded_at - elapsed) <= 2, 'CLOCK')
        if closeout:
            c.need(self.bounds is not None and self.slot.stop <= now < self.bounds['purgeEnd']
                   and c.strict_json(c.local_bytes(used)) == dict(seal=c.digest(record['seal']),
                                                               entered=self.bounds['entered']), 'CLOSEOUT')
        else:
            c.need(not used.exists(), 'ENTRY_CONSUMED')
            c.need(self.slot.first <= now < self.slot.stop, 'ENTRY')

    def begin(self, plan, record):
        self.check(plan, record, False)
        self.bounds = gate.admit(self.folder, self.inputs, self.decision, self.clock.time(),
                                 self.clock.monotonic()-self.origin)
        self.started = self.clock.monotonic()
        return self.attempt

    def preliminary(self):
        used = self._verify(self.plan, self.record)
        c.need(c.strict_json(c.local_bytes(used)) == dict(seal=c.digest(asdict(self.slot)),
                                                       entered=self.bounds['entered']), 'SEAL')
        gate.preliminary(self.bounds, self.clock.time(), self.clock.monotonic()-self.started)

    def operator(self, ports):
        self._verify(self.plan, self.record)
        path = self.folder/'worker.py'
        ns = dict(integration=self, ports=ports, fixture_number=NUMBER, fixture_identity=IDENTITY,
                  __file__=str(path), __name__='synthetic_worker')
        exec(compile(self.worker, str(path), 'exec'), ns)
        ns['time'] = self.clock
        return ns

    def close(self, exited):
        self.check(self.plan, self.record, True)
        ns = dict(integration=self)
        exec(compile(self.purger, '<local closeout>', 'exec'), ns)
        ns['time'] = self.clock
        package = c.strict_json(d.pinned(PACKAGE), 1048576)
        receipt = ns['purge'](c, package, self.plan, self.record, self.commit, exited)
        gate.disk.reserve(self.folder/'purged', dict(receipt=c.digest(receipt), decision=self.digest))
        return receipt

    def handoff(self, receipt):
        used = self._verify(self.plan, self.record)
        c.need(c.strict_json(c.local_bytes(used)) == dict(seal=c.digest(asdict(self.slot)),
                                                       entered=self.bounds['entered']), 'SEAL')
        c.need(c.strict_json(c.local_bytes(self.folder/'purged')) == dict(receipt=c.digest(receipt), decision=self.digest)
               and not self.attempt.exists(), 'PURGE_PROOF')
        result = receipt['result']
        c.need(result['decisionCommit'] == self.commit and result['category'] == 'OBSERVATION_COMPLETE'
               and result['normalProcessReturn'] is True and result['observation']['policyWrite'] == 'ACKNOWLEDGED'
               and gate._second(result['completedAt']) >= self.bounds['entered'] + gate.SETTLE, 'UNVERIFIED')
        c.need(gate._second(receipt['closeout']['completedAt']) <= self.clock.time()
               < gate._second(self.plan['qualificationStart']), 'HANDOFF_TIME')
        # Existing receipt and inventory checks must pass before projecting any summary.
        candidate = d.qualification_candidate(self.inputs[0], result, receipt['closeout'])
        c.need(candidate['decision'] is None and candidate['qualification'] is None, 'NO_AUTHORITY')
        return dict(stage=candidate['stage'], window=candidate['window'], execution='PROOF_ONLY',
                    externalActionAuthorized=False, decision=None)
