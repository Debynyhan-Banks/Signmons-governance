"""Run the pinned worker with disposable journals, synthetic ports and two fake clocks."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_observation as observation
import build_reserve
import attended_recovery as recovery
import integrated_dispatch
import test_build_reserve as baseline


class Observation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        baseline.Reserve.setUpClass()

    def setUp(self):
        proof = self.proof = baseline.Reserve('test_proof_build_and_independent_readback')
        self.addCleanup(proof.doCleanups)
        proof.setUp()
        self.ports = proof.ports
        self.op = proof.driver()
        build_reserve.after_setup(self.op, proof.task, 'forward')
        observation.bind(self.op)
        self.start = proof.offset
        self.events = []
        original = self.ports.call

        def tracked(name, variables, deadline, cleanup):
            if name == 'submit':
                self.start = proof.offset
            self.events.append((name, proof.offset - self.start))
            return original(name, variables, deadline, cleanup)

        self.ports.call = tracked
        self.ports.overrides.update(submit=self.submit, poll=self.status,
                                    reconcile=lambda: {'builds':[self.status()]})

    def response(self, state):
        raw = self.ports.build(state)
        raw['options']['pool'] = {}
        raw['artifacts'] = {'images':list(raw['images'])}
        return raw

    def status(self):
        return self.response('WORKING' if self.proof.offset - self.start < 251 else 'SUCCESS')

    def submit(self):
        return {'name':'projects/signmons/locations/global/operations/test',
                'metadata':{'@type':'type.googleapis.com/google.devtools.cloudbuild.v1.BuildOperationMetadata',
                            'build':self.status()}}

    def times(self, name):
        return [elapsed for kind,elapsed in self.events if kind == name]

    def run_primary(self):
        result = self.op.run()
        self.assertEqual(self.times('submit'), [0])
        self.assertTrue(result['grantsAbsent'])
        self.assertFalse(any(self.ports.members.values()))
        self.assertEqual(self.proof.plan, self.proof.snapshot)
        self.assertLess(self.proof.offset, 6390)
        return result

    def independent(self, row):
        proof = self.proof
        proof.ports = proof.fixture.Ports(proof.plan, b'')
        for name in baseline.s.native.proof.FIELDS:
            setattr(proof.ports, name, deepcopy(getattr(self.ports, name)))
        proof.ports.overrides['poll'] = row
        proof.offset = 6479
        closer = proof.driver(True)
        build_reserve.after_setup(closer, proof.task, 'closeout')
        self.assertEqual(closer.times, proof.times)
        observation.bind(closer)
        result = closer.closeout()
        self.assertTrue(all(cleanup for _,cleanup in proof.ports.calls))
        self.assertTrue(result['grantsAbsent'])
        return result

    def handed_off(self, terminal, *, changed=False):
        """Exercise the real handoff, independent readback and local purge on proof files."""
        proof = self.proof
        base = Path(self.enterContext(tempfile.TemporaryDirectory(dir='/private/tmp')))
        session = str(uuid4())
        op = proof.plan['operationId']
        folder = base / ('signmons-attended-' + session) / op
        folder.parent.mkdir(mode=0o700)
        folder.mkdir(mode=0o700)
        binding = dict(name='BUILD', session=session, operationId=op,
                       planSha256=recovery.digest(proof.plan),
                       expiresNs=(1000+6900)*baseline.NS)
        args = (folder, binding, b'synthetic-only!!' * 2)
        clock = self.enterContext(patch.object(recovery, 'time'))
        clock.time_ns.side_effect = lambda: int(proof.time_ns())
        clock.monotonic_ns.side_effect = lambda: int(proof.monotonic_ns())
        recovery.reserve(*args)
        first = self.run_primary()
        sealed = recovery.save(*args, proof.root, True, recovery.CLOSE)
        claimed = recovery.recover(*args, proof.root, recovery.CLOSE)
        self.assertEqual(sealed['ledgerSha256'], claimed['ledgerSha256'])
        journal = proof.root / 'journal.json'
        before = journal.read_bytes()
        last = self.independent(self.response(terminal))
        if changed:
            self.assertNotEqual(journal.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, 'PREFIX_DRIFT'):
                recovery.save(*args, proof.root, True, recovery.PURGE)
            self.assertTrue(journal.is_file())
            self.assertFalse((folder / 'PURGE.ready').exists())
            return first, last
        self.assertEqual(journal.read_bytes(), before)
        sealed = recovery.save(*args, proof.root, True, recovery.PURGE)
        claimed = recovery.recover(*args, proof.root, recovery.PURGE)
        self.assertEqual(sealed['ledgerSha256'], claimed['ledgerSha256'])
        launch = proof.fixture.launch
        with patch.object(launch, 'canonical_root', return_value=proof.root):
            launch.purge(proof.plan, proof.root, clock=lambda:proof.origin+proof.offset)
        self.assertFalse(proof.root.exists())
        ledgers = integrated_dispatch._sealed(*args, proof.w)
        files = ledgers[recovery.PURGE]['files']
        self.assertEqual(files['result.json'], recovery.digest(first))
        self.assertEqual(files['independent-result.json'], recovery.digest(last))
        return first, last

    def test_success_survives_handoff_and_purge(self):
        first, last = self.handed_off('SUCCESS')
        self.assertEqual(first['status'], 'BUILD_AWAITING_INDEPENDENT')
        self.assertEqual(last['status'], 'BUILT')

    def test_failed_push_purges_locally_without_success(self):
        self.ports.overrides['poll'] = lambda: self.response(
            'WORKING' if self.proof.offset - self.start < 251 else 'FAILURE')
        first, last = self.handed_off('FAILURE')
        self.assertEqual(first['terminalState'], 'FAILURE')
        self.assertEqual(last['status'], 'BUILD_UNCONFIRMED')

    def test_lost_submit_reply_purges_without_promotion(self):
        self.ports.fail = ('submit', False)
        first, last = self.handed_off('SUCCESS')
        self.assertEqual(first['failure'], 'BUILD_OUTCOME_UNKNOWN')
        self.assertEqual(last['status'], 'BUILD_UNCONFIRMED')

    def test_terminal_only_on_independent_read_preserves_changed_journal(self):
        def timeout():
            raise TimeoutError
        self.ports.overrides['poll'] = timeout
        first, last = self.handed_off('SUCCESS', changed=True)
        self.assertIsNone(first['terminalState'])
        self.assertEqual(last['terminalState'], 'SUCCESS')
        self.assertEqual(last['status'], 'BUILD_UNCONFIRMED')

    def test_reader_keeps_original_pins_and_input(self):
        self.op.j = {'generation':'123', 'buildId':None}
        for pool in (False, True):
            for artifacts in (False, True):
                raw = self.response('WORKING')
                if not pool:
                    del raw['options']['pool']
                if not artifacts:
                    del raw['artifacts']
                before = deepcopy(raw)
                self.assertEqual(self.op.owned(raw), 'WORKING')
                self.assertEqual(raw, before)
        with self.assertRaisesRegex(ValueError, 'BUILD_OBSERVATION_SCOPE'):
            observation.bind(self.op)

    def test_malformed_and_foreign_values_stay_rejected(self):
        raw = self.response('WORKING')
        self.op.j = {'generation':'123', 'buildId':raw['id']}
        changes = [{'options':dict(raw['options'], pool=v)} for v in
                   (None, False, [], '', {'name':'another'})]
        changes += [{'artifacts':v} for v in (None, False, {}, [], {'images':[]},
                    {'images':['foreign']}, {'images':raw['images'], 'objects':{}})]
        changes += [dict(images=['foreign'], artifacts={'images':['foreign']}),
                    dict(source={}), dict(options=dict(raw['options'],other=True)),
                    dict(serviceAccount='other'), dict(steps=[]), dict(tags=[]),
                    dict(projectId='other'), dict(status='UNKNOWN'), dict(timeout='1s'),
                    dict(id='aaaaaaaa-aaaa-4aaa-aaaa-aaaaaaaaaaaa')]
        for changed in changes:
            with self.subTest(changed=tuple(changed)), self.assertRaises((ValueError,self.proof.fixture.c.Stop)):
                self.op.owned(raw | changed)

    def test_active_until_terminal_then_independent_proof(self):
        first = self.run_primary()
        self.assertEqual(first['status'], 'BUILD_AWAITING_INDEPENDENT')
        self.assertEqual(self.times('cancel') + self.times('reconcile'), [])
        self.assertGreaterEqual(self.times('repository_remove')[0], 251)
        self.assertLess(self.times('repository_remove')[0], 260)
        last = self.independent(self.response('SUCCESS'))
        self.assertEqual(last['status'], 'BUILT')
        self.assertTrue(last['sourceVerified'] and last['registryDigestVerified'])

    def test_remote_failure_preserved(self):
        self.ports.overrides['poll'] = lambda: self.response(
            'WORKING' if self.proof.offset - self.start < 251 else 'FAILURE')
        result = self.run_primary()
        self.assertEqual((result['status'],result['terminalState']), ('BUILD_UNCONFIRMED','FAILURE'))
        self.assertGreaterEqual(self.times('repository_remove')[0], 251)
        self.assertFalse(self.times('cancel'))

    def test_missing_provenance_cannot_succeed(self):
        self.ports.overrides['poll'] = dict(self.response('SUCCESS'),sourceProvenance={})
        result = self.run_primary()
        self.assertEqual(result['status'], 'BUILD_UNCONFIRMED')
        self.assertFalse(result['sourceVerified'])

    def test_lost_reply_waits_only_on_verified_build_without_adoption(self):
        self.ports.fail = ('submit', False)
        first = self.run_primary()
        self.assertEqual(self.times('reconcile'), [0])
        self.assertEqual(self.times('poll'), [0,334])
        self.assertEqual(self.times('repository_remove'), [334])
        self.assertFalse(self.times('cancel'))
        self.assertEqual(first['terminalState'], 'SUCCESS')
        last = self.independent(self.response('SUCCESS'))
        for result in (first,last):
            self.assertEqual(result['status'], 'BUILD_UNCONFIRMED')
            self.assertEqual(result['failure'], 'BUILD_OUTCOME_UNKNOWN')
            self.assertIsNone(result['image'])

    def test_failed_poll_preserves_id_and_uses_no_lookup(self):
        self.ports.fail = ('poll', False)
        result = self.run_primary()
        self.assertEqual(self.times('reconcile') + self.times('cancel'), [])
        self.assertEqual(self.times('poll'), [0,0,334])
        self.assertEqual(result['status'], 'BUILD_UNCONFIRMED')
        self.assertEqual(result['terminalState'], 'SUCCESS')

    def test_unidentified_never_waits_or_cancels(self):
        self.ports.fail = ('submit', False)
        self.ports.overrides['reconcile'] = {'builds':[self.status(),self.status()]}
        result = self.run_primary()
        self.assertEqual(self.times('poll') + self.times('cancel'), [])
        self.assertEqual(self.times('repository_remove'), [0])
        self.assertIsNone(result['buildId'])
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', result['residuals'])

    def test_unknown_after_both_reads_keeps_the_failure_and_inverses(self):
        def unavailable():
            self.proof.advance(9)
            raise TimeoutError
        self.ports.overrides['poll'] = unavailable
        first = self.run_primary()
        self.assertEqual(self.times('poll'), [0,9])
        self.assertEqual(self.times('repository_remove'), [18])
        self.assertFalse(self.times('cancel') or self.times('reconcile'))
        self.assertIsNone(first['terminalState'])
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', first['residuals'])
        last = self.independent(self.response('SUCCESS'))
        self.assertEqual(last['status'], 'BUILD_UNCONFIRMED')
        self.assertEqual(last['failure'], 'BUILD_OUTCOME_UNKNOWN')

    def test_foreign_poll_does_not_authorize_a_wait_or_cancel(self):
        self.ports.overrides['poll'] = dict(self.status(), id='aaaaaaaa-aaaa-4aaa-aaaa-aaaaaaaaaaaa')
        result = self.run_primary()
        self.assertEqual(self.times('repository_remove'), [0])
        self.assertEqual(result['buildId'], self.status()['id'])
        self.assertFalse(self.times('cancel'))
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', result['residuals'])

    def test_interruption_does_not_start_a_new_observation_window(self):
        def interrupted():
            raise KeyboardInterrupt
        self.ports.overrides['submit'] = interrupted
        first = self.run_primary()
        self.assertEqual(first['failure'], 'INTERRUPTED')
        self.assertEqual(self.times('cancel'), [0])
        self.assertEqual(self.times('repository_remove'), [10])
        self.assertEqual(first['status'], 'BUILD_UNCONFIRMED')

    def test_no_match_on_partial_page(self):
        self.ports.fail = ('submit', False)
        self.ports.overrides['reconcile'] = {'builds':[self.status()], 'nextPageToken':'more'}
        result = self.run_primary()
        self.assertIsNone(result['buildId'])
        self.assertFalse(self.times('poll') or self.times('cancel'))
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', result['residuals'])

    def test_late_reply_and_persistent_work_use_original_limits(self):
        def lost():
            self.proof.advance(30)
            raise TimeoutError
        self.ports.overrides.update(submit=lost, poll=self.response('WORKING'))
        first = self.run_primary()
        self.assertEqual(self.times('poll'), [30,364,698,1032,1366,1368])
        self.assertEqual(self.times('cancel'), [1366])
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', first['residuals'])
        last = self.independent(self.response('WORKING'))
        self.assertEqual(self.proof.offset, 6489)
        self.assertNotIn(('cancel', True), self.proof.ports.calls)
        self.assertEqual(self.proof.ports.calls.count(('poll', True)), 6)
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', last['residuals'])

    def test_clock_at_work_end_still_allows_immediate_cleanup(self):
        def expired():
            self.proof.offset = 6030
            raise TimeoutError
        self.ports.overrides.update(submit=expired, poll=self.response('WORKING'))
        first = self.run_primary()
        self.assertEqual(self.times('cancel'), [6030-self.start])
        self.assertEqual(self.proof.offset, 6040)
        self.assertIn('PROVIDER_TERMINAL_UNKNOWN', first['residuals'])


if __name__ == '__main__':
    unittest.main()
