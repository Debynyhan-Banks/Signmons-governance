"""Automatic policy assessment in a disposable five-stage operator. No live entry."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy_review as review
from policy_review import a, decision, digest, h, NS, op
from test_policy_explanation import good, wire
import test_connected_operator as fixture


def simulated(query):
    return 200, wire(good(query.when))


class Automatic(review.DisposableOperator, fixture.Synthetic):
    """Keep the other four stages synthetic and observe the real policy task."""
    def _worker(self, task):
        if task['binding']['name'] == 'policy':
            self.policy_task = task
        return super()._worker(task)


class Status(unittest.TestCase):
    def test_records_are_historical_and_sanitized(self):
        out = StringIO()
        with redirect_stdout(out), patch('builtins.input', side_effect=AssertionError), \
             patch.object(op.History, 'publish', side_effect=AssertionError), \
             patch.object(op, 'attended', side_effect=AssertionError):
            self.assertEqual(review.main(['--status']), 0)
        text = out.getvalue()
        for fragment in ('Historical evidence only', 'Stopped session', '21 permissions', 'cannot be resumed',
                         'No Build decision', 'Separate compatibility check at 9:02:43 a.m. Eastern',
                         'no allow grant', 'deny details', 'Current access is unknown', 'No input needed'):
            self.assertIn(fragment, text)
        for fragment in ('APPROVE', 'POLICY_VERIFIED', 'BUILD_AUTHORIZED', 'AUTHENTICATED',
                         'Bearer ', 'access_token', 'refresh_token', review.SESSION, '@', 'https://'):
            self.assertNotIn(fragment, text)

    def test_no_external_input_or_session_mode(self):
        out = StringIO()
        with redirect_stdout(out), patch.object(review, 'historical', side_effect=AssertionError):
            for args in ([], ['--start'], ['--status','file'], ['--response'], ['--live']):
                self.assertEqual(review.main(args), 2)
        with redirect_stdout(out), patch.object(review, 'historical', side_effect=ValueError('private')):
            self.assertEqual(review.main(['--status']), 1)
        self.assertNotIn('private', out.getvalue())

    def test_no_operational_paths(self):
        simulate = Mock(side_effect=AssertionError)
        with self.assertRaisesRegex(ValueError, 'DISPOSABLE_ONLY'):
            review.assess(Mock(history=Mock(root=op.FOCUSED), base=op.TMP), None, simulate)
        simulate.assert_not_called()
        with patch.object(op.History, 'publish', side_effect=AssertionError), \
             self.assertRaisesRegex(ValueError, 'DISPOSABLE_ONLY'):
            Automatic(Mock(root=op.FOCUSED), None, None, op.TMP)


class IntegratedPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        case = fixture.Connection()
        case.inputs = self.inputs
        case.findings = Mock(side_effect=AssertionError)
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.prompt = decision._prompt
        with patch.object(fixture, 'Synthetic', Automatic):
            self.runner, self.clock = case.make(), case.clock
        self.runner.policy_source = self.source = Mock(side_effect=simulated)
        case.exercise(self.runner, 3)
        self.clock.offset = fixture.TIMES[3][1]
        self.start = self.runner.history.head

    def stopped(self, expected):
        with self.assertRaisesRegex(ValueError, expected):
            self.runner.step('policy')
        self.prompt.assert_not_called()
        self.assertTrue(self.runner.stopped)
        self.assertEqual(len(self.runner.completed), 3)
        self.assertNotEqual(self.start, self.runner.history.head)
        self.assertEqual(self.runner.history.head, self.runner.policy_task['binding']['decisionCommit'])
        with self.assertRaisesRegex(ValueError, 'STOPPED'):
            self.runner.step('BUILD')

    def test_automatic_policy_through_separate_synthetic_build_and_readback(self):
        runner = self.runner
        runner.step('policy')
        self.assertEqual([call.args[0]['stage'] for call in op._confirm.call_args_list], list(a.ORDER[:4]))
        self.assertEqual(len(runner.history._refs), 21)
        self.assertFalse(runner.verified)
        self.clock.offset = fixture.TIMES[4][1]
        runner.step('BUILD')
        self.assertEqual([call.args[0]['stage'] for call in op._confirm.call_args_list], list(a.ORDER))
        self.assertEqual(len({refs['decision']['commit'] for _,refs,_ in runner.completed}), 5)
        self.assertEqual(runner.completed[4][0]['window']['prior'], fixture.O+fixture.TIMES[3][1])
        self.assertEqual(runner.finish(), runner.history.head)
        self.assertEqual(len(runner.history._refs), 27)
        self.assertEqual(len(runner.history.line), 12)
        self.assertTrue(runner.verified)
        with self.assertRaisesRegex(ValueError, 'STOPPED'):
            runner.step('policy')
        self.source.assert_called_once()
        self.prompt.assert_not_called()

    def test_disabled_default_source_spends_claim_without_fallback(self):
        del self.runner.policy_source
        self.stopped('^OBSERVATION_UNAVAILABLE$')
        self.assertEqual(self.runner.diagnostics, {})
        self.runner.policy_source = self.source
        with self.assertRaises(FileExistsError):
            self.runner._policy(self.runner.policy_task)
        self.source.assert_not_called()
        self.prompt.assert_not_called()

    def test_automatic_observation_uses_claim_and_preserves_separate_build_decision(self):
        runner = self.runner
        def read(query):
            b = self.runner.policy_task['binding']
            self.assertEqual(query.binding, digest(b))
            self.assertEqual(query.qualification, runner.completed[2][1]['receipt']['sha256'])
            self.assertEqual(query.body(), dict(accessTuple=dict(review.explanation.TARGET,
                             conditionContext=dict(request=dict(receiveTime=query.when)))))
            self.assertEqual(query.timeout_seconds, 8)
            self.assertIn('pabPolicyExplanation', query.fields)
            self.assertNotIn('memberships', query.fields)
            self.assertEqual(op.supervisor._sealed(runner.folder/b['operationId'], b, runner.key,
                                                   self.runner.policy_task['window']), {'FORWARD':None})
            self.clock.offset += 2
            return simulated(query)
        self.source.side_effect = read
        runner.step('policy')
        self.source.assert_called_once()
        self.prompt.assert_not_called()
        self.assertEqual(self.runner.diagnostics, {'denyResources':'single'})
        self.assertEqual(len(runner.completed), 4)
        self.assertFalse(runner.verified)
        self.assertEqual(len(runner.history._refs), 21)
        self.assertNotIn(b'allowPolicyExplanation', b''.join(runner.history._data.values()))
        with self.assertRaises(ValueError):
            runner._policy(runner.policy_task)
        with patch.object(op, '_confirm', return_value='') as confirm:
            self.clock.offset = fixture.TIMES[4][1]
            with self.assertRaisesRegex(ValueError, 'DECLINED'):
                runner.step('BUILD')
        confirm.assert_called_once()
        self.assertEqual(len(runner.history._refs), 21)
        self.source.assert_called_once()

    def absent_deny_rows(self, shape):
        def read(query):
            response = good(query.when)
            response['denyPolicyExplanation'] = dict(
                denyAccessState='DENY_ACCESS_STATE_NOT_DENIED', permissionDeniable=True)
            if shape == 'empty':
                response['denyPolicyExplanation']['explainedResources'] = []
            response['pabPolicyExplanation'] = dict(
                principalAccessBoundaryAccessState='PAB_ACCESS_STATE_NOT_ENFORCED')
            return 200, wire(response)
        self.source.side_effect = read
        self.runner.step('policy')
        self.source.assert_called_once()
        self.prompt.assert_not_called()
        self.assertEqual(self.runner.diagnostics, {'denyResources':shape})
        refs = self.runner.completed[3][1]
        path = a.filename(self.runner.history.sid, 'policy', 'RESULT')
        saved = h._object(self.runner.history.read(refs['result'], path, refs['decision']['commit']))
        self.assertEqual(saved['status'], 'POLICY_VERIFIED')
        self.assertEqual(saved['qualificationSha256'], self.runner.completed[2][1]['receipt']['sha256'])
        self.assertEqual((saved['allow'], saved['deny'], saved['boundary'], saved['visibility']),
                         ('MISSING', 'PERMITS', 'PERMITS', 'COMPLETE_ALLOW_DENY_NO_CONFLICT'))
        self.assertIs(saved['cleanupAuthorityReviewed'], True)
        self.assertEqual(len(self.runner.completed), 4)
        self.assertFalse(self.runner.verified)
        self.assertEqual(len(self.runner.history._refs), 21)
        saved = b''.join(self.runner.history._data.values())
        for field in (b'denyResources', b'denyPolicyExplanation', b'permissionDeniable'):
            self.assertNotIn(field, saved)

    def test_omitted_deny_rows_complete_only_policy(self):
        self.absent_deny_rows('omitted')

    def test_empty_deny_rows_complete_only_policy(self):
        self.absent_deny_rows('empty')

    def test_duplicate_deny_rows_stop_without_fallback(self):
        def read(query):
            response = good(query.when)
            response['denyPolicyExplanation']['explainedResources'] *= 2
            return 200, wire(response)
        self.source.side_effect = read
        self.stopped('^POLICY_EXPLANATION_UNCONFIRMED$')
        self.source.assert_called_once()
        self.assertEqual(self.runner.diagnostics, {'denyResources':'multiple'})

    def test_malformed_deny_rows_stop_without_retaining_details(self):
        def read(query):
            response = good(query.when)
            response['denyPolicyExplanation']['explainedResources'] = {'detail':'private-sentinel'}
            return 200, wire(response)
        self.source.side_effect = read
        self.stopped('^POLICY_EXPLANATION_UNCONFIRMED$')
        self.source.assert_called_once()
        self.assertEqual(self.runner.diagnostics, {'denyResources':'malformed'})
        self.assertNotIn(b'private-sentinel', b''.join(self.runner.history._data.values()))

    def test_unknown_visibility_still_stops_with_omitted_deny_rows(self):
        def read(query):
            response = good(query.when)
            del response['denyPolicyExplanation']['explainedResources']
            response['pabPolicyExplanation'] = dict(
                principalAccessBoundaryAccessState='PAB_ACCESS_STATE_UNKNOWN_INFO')
            return 200, wire(response)
        self.source.side_effect = read
        self.stopped('^POLICY_EXPLANATION_UNCONFIRMED$')
        self.source.assert_called_once()
        self.assertEqual(self.runner.diagnostics, {})

    def test_incomplete_boundary_burns_claim_without_fallback(self):
        def partial(query):
            response = good(query.when)
            del response['pabPolicyExplanation']
            return 200, wire(response)
        self.source.side_effect = partial
        self.stopped('UNCONFIRMED')
        with self.assertRaises(FileExistsError):
            self.runner._policy(self.runner.policy_task)
        self.source.assert_called_once()

    def test_read_cannot_precede_authenticated_claim(self):
        ahead = fixture.Clock()
        ahead.offset = self.clock.offset + 1
        with patch.object(h, 'time', ahead):
            self.stopped('CLOCK_REVERSED')
        self.source.assert_not_called()

    def test_stale_response_is_not_current(self):
        self.source.side_effect = lambda query:(200,wire(good(a.stamp(fixture.O))))
        self.stopped('UNCONFIRMED')

    def test_source_unavailable_never_retries(self):
        self.source.side_effect = OSError('untrusted detail')
        self.stopped('^OBSERVATION_UNAVAILABLE$')
        self.source.assert_called_once()

    def test_provider_error_never_uses_body(self):
        self.source.side_effect = lambda query:(403, simulated(query)[1])
        self.stopped('READ_FAILED')

    def test_expired_read_stops_before_publication(self):
        def late(query):
            self.clock.offset += query.timeout_seconds
            return simulated(query)
        self.source.side_effect = late
        self.stopped('READ_TIMEOUT')

    def test_declined_policy_never_claims_or_reads(self):
        with patch.object(op, '_confirm', return_value=''):
            with self.assertRaisesRegex(ValueError, 'DECLINED'):
                self.runner.step('policy')
        self.assertEqual(self.runner.history.head, self.start)
        self.source.assert_not_called()

    def test_changed_task_after_read(self):
        def drift(query):
            self.runner.policy_task['binding']['decisionSha256'] = '0'*64
            return simulated(query)
        self.source.side_effect = drift
        self.stopped('TASK_DRIFT')

    def test_clock_bounds_before_read_and_publication(self):
        evidence = review._evidence
        def limits(operator, task):
            proof = evidence(operator, task)
            start = (task['window']['recorded']*NS, task['recordedNs'])
            for delta,reason in ((-1,'CLOCK'), (45,'PUBLICATION_RESERVE'), (60,'WINDOW')):
                now = tuple(value + delta*NS for value in start)
                with patch.object(decision, '_sample', return_value=now), self.assertRaisesRegex(ValueError, reason):
                    review._sample(task,start)
            with patch.object(decision, '_sample', return_value=(start[0]+3*NS,start[1])), \
                 self.assertRaisesRegex(ValueError,'CLOCK'):
                review._sample(task,start)
            self.clock.offset += 37
            return proof
        with patch.object(review, '_evidence', side_effect=limits):
            self.stopped('READ_BUDGET')
        self.source.assert_not_called()

    def test_elapsed_through_disposable_readback(self):
        wall, mono = time.time_ns(), time.monotonic_ns()
        class Elapsed:
            def time_ns(self):
                return (fixture.O+2900)*NS + time.time_ns()-wall
            def monotonic_ns(self):
                return 3900*NS + time.monotonic_ns()-mono
            def sleep(self, seconds):
                time.sleep(seconds)
        for module in (a.clock,h,decision,op):
            self.enterContext(patch.object(module,'time',Elapsed()))
        self.runner.step('policy')
        self.assertEqual(len(self.runner.completed), 4)
        self.prompt.assert_not_called()
        print('Synthetic policy through Git readback, seconds', round((time.monotonic_ns()-mono)/NS,3))


if __name__ == '__main__':
    unittest.main()
