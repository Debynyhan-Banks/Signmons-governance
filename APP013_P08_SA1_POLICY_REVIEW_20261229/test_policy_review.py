"""Automatic policy assessment in a disposable five-stage operator. No live entry."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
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
    def test_focused_path_never_accepts_a_disposable_observation(self):
        self.assertIs(review.DisposableOperator._policy, op.Operator._policy)
        fake = Mock(base=op.TMP)
        fake.history.root = op.FOCUSED
        with patch.object(review.policy_source, 'read', side_effect=AssertionError) as live:
            with self.assertRaisesRegex(ValueError, 'OPERATIONAL_ROOT'):
                review.observe(fake, None)
            with self.assertRaisesRegex(ValueError, 'DISPOSABLE_ONLY'):
                review.assess(fake, None, fake.policy_source)
            with self.assertRaisesRegex(ValueError, 'DISPATCH_DISABLED'):
                op.Operator._policy(fake, None)
            live.assert_not_called()
        fake.policy_source.assert_not_called()

    def test_records_are_historical_and_sanitized(self):
        out = StringIO()
        with redirect_stdout(out), patch('builtins.input', side_effect=AssertionError), \
             patch.object(decision, '_prompt', side_effect=AssertionError), \
             patch.object(op, '_confirm', side_effect=AssertionError), \
             patch.object(review.DisposableOperator, 'policy_source', side_effect=AssertionError), \
             patch.object(op.History, 'publish', side_effect=AssertionError), \
             patch.object(op, 'attended', side_effect=AssertionError):
            self.assertEqual(review.main(['--status']), 0)
        text = out.getvalue()
        latest = 'Latest compatibility check at 9:30:32 a.m. Eastern'
        current = text.partition('Stopped session')[0]
        for fragment in (latest, 'HTTP 200', '818 ms', 'omitted', 'no allow grant', 'serviceusage.services.use',
                         'SignmonsBuildQuotaUse', 'separate Build decision', 'Do not repeat this standalone check',
                         'Current access is unknown'):
            self.assertIn(fragment, current)
        for fragment in ('Historical evidence only', 'Stopped session', '21 permissions', 'cannot be resumed',
                         'No Build decision', 'Separate compatibility check at 9:02:43 a.m. Eastern',
                         'deny details', 'No input needed'):
            self.assertIn(fragment, text)
        self.assertLess(text.index(latest), text.index('Stopped session'))
        self.assertLess(text.index(latest), text.index('Separate compatibility check'))
        for fragment in ('APPROVE', 'POLICY_VERIFIED', 'BUILD_AUTHORIZED', 'AUTHENTICATED',
                         'Bearer ', 'access_token', 'refresh_token', review.SESSION, '@', 'https://'):
            self.assertNotIn(fragment, text)

    def test_unverified_compatibility_suppresses_the_report(self):
        out = StringIO()
        with redirect_stdout(out), patch.object(review.compatibility, 'verify',
                side_effect=ValueError('untrusted detail')) as verify, \
             patch.object(review, 'report', side_effect=AssertionError):
            self.assertEqual(review.main(['--status']), 1)
        verify.assert_called_once()
        for fragment in ('untrusted detail', 'no allow grant', 'SignmonsBuildQuotaUse', 'omitted'):
            self.assertNotIn(fragment, out.getvalue())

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


class Compatibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.raw = review.EVIDENCE.read_bytes()

    def test_one_historical_read_records_a_missing_grant_without_authority(self):
        record = review.compatibility.verify(self.raw, self.inputs)
        self.assertEqual(record, json.loads(self.raw))
        self.assertEqual((record['kind'], record['requests'], record['httpStatus']),
                         ('COMPATIBILITY_ONLY', 1, 200))
        self.assertEqual((record['startedAt'], record['closedAt'], record['elapsedMs']),
                         ('2026-12-29T14:30:32Z', '2026-12-29T14:30:33Z', 818))
        self.assertEqual((record['allow'], record['deny'], record['boundary'], record['denyResources']),
                         ('MISSING', 'PERMITS', 'PERMITS', 'omitted'))
        self.assertEqual(record['visibility'], 'COMPLETE_ALLOW_DENY_NO_CONFLICT')
        self.assertIs(record['externalActionAuthorized'], False)

    def test_corrupted_or_repurposed_record_is_rejected(self):
        for raw in (self.raw[:-1], self.raw+b' ', b'{'):
            with self.assertRaises(ValueError):
                review.compatibility.verify(raw, self.inputs)
        for field, value in (('externalActionAuthorized', True), ('allow', 'GRANTED'),
                             ('denyResources', 'empty'), ('requests', 2),
                             ('readerSha256', '0'*64), ('permission', 'other.permission'),
                             ('principal', 'other@example.invalid'), ('approvedSpendUsd', 1)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                modified = dict(json.loads(self.raw), **{field:value})
                raw = (json.dumps(modified, sort_keys=True, indent=2)+'\n').encode()
                review.compatibility.verify(raw, self.inputs)

    def test_reader_projection_and_target_must_match(self):
        reader = review.compatibility.reader
        with patch.object(reader, 'FIELDS', reader.FIELDS+',extra'), self.assertRaises(ValueError):
            review.compatibility.verify(self.raw, self.inputs)
        with patch.dict(reader.TARGET, permission='other.permission'), self.assertRaises(ValueError):
            review.compatibility.verify(self.raw, self.inputs)

    def test_changed_target_cleanup_permissions_or_authority_stop_review(self):
        for field in ('principal', 'conditionalProject', 'ownerPermissions', 'externalActionAuthorized'):
            with self.subTest(field=field):
                plans = deepcopy(self.inputs[0])
                forward = plans['BUILD']['forward']
                if field == 'principal':
                    forward[field] = 'serviceAccount:other@example.invalid'
                elif field == 'conditionalProject':
                    forward['roles'][field] = 'projects/signmons/roles/Other'
                elif field == 'ownerPermissions':
                    forward[field]['project'][0] = 'other.permission'
                else:
                    forward[field] = True
                with self.assertRaises(ValueError):
                    review.compatibility.verify(self.raw, (plans, *self.inputs[1:]))


class IntegratedPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        case = fixture.Connection()
        case.inputs = self.inputs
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
