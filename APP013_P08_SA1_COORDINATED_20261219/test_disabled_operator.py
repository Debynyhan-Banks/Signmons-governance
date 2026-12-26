"""Synthetic counters and evidence only. No execution, credential or storage."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from disabled_operator import Operator, rule

NAME = 'synthetic-unit'
PACKAGE = rule.digest('local review package')


class OperatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = rule.inputs()
        cls.events = rule.fixture_events(NAME)

    def new(self):
        return Operator(self.args, PACKAGE, NAME)

    def assert_stopped(self, op, reason):
        stopped = op.summary()
        self.assertEqual(stopped['reason'], reason)
        self.assertTrue(stopped['stopped'])
        self.assertTrue(stopped['cleanupStillRequired'])
        self.assertFalse(op.begin(rule.ORDER[0], 0, 0))
        self.assertFalse(op.tick(1, 1))
        self.assertFalse(op.finish(self.events[0], 120000, 120000))
        self.assertEqual(op.summary(), stopped)
        for key, value in rule.HOLD.items():
            self.assertEqual(stopped[key], value)

    def run_prefix(self, op, count):
        now = 0
        for n, row in enumerate(self.events[:count]):
            self.assertTrue(op.begin(rule.ORDER[n], now, now))
            now += row['elapsedMs']
            self.assertTrue(op.tick(now - 1, now - 1))
            self.assertTrue(op.finish(row, now, now))
        return now

    def test_complete_is_offline_only(self):
        op = self.new()
        self.assertEqual(op.summary()['reason'], 'SYNTHETIC_READY')
        now = self.run_prefix(op, 25)
        result = op.summary()
        self.assertEqual(result['reason'], 'SYNTHETIC_COMPLETE')
        self.assertEqual(result['completedFields'], 25)
        self.assertFalse(result['cleanupStillRequired'])
        self.assertTrue(result['stopForward'])
        for key, value in rule.HOLD.items():
            self.assertEqual(result[key], value)
        self.assertFalse(op.begin(rule.ORDER[0], now, now))
        self.assert_stopped(op, 'FIELD_ORDER')

    def test_timeout_while_pending_or_late(self):
        for finishing in (False, True):
            op = self.new()
            op.begin(rule.ORDER[0], 0, 0)
            self.assertTrue(op.tick(119999, 119999))
            if finishing:
                self.assertFalse(op.finish(self.events[0], 120000, 120001))
            else:
                self.assertFalse(op.tick(120000, 119999))
            self.assert_stopped(op, 'TIMEOUT')

    def test_late_cleanup_and_missing_readback(self):
        for index in (8, 15, 22, 23, 24):
            op = self.new()
            now = self.run_prefix(op, index)
            self.assertTrue(op.begin(rule.ORDER[index], now, now))
            now += self.events[index]['elapsedMs']
            invalid = dict(self.events[index], simulatedChecks={})
            self.assertFalse(op.finish(invalid, now, now))
            self.assert_stopped(op, 'PREFIX_REFUSED')
        op = self.new()
        now = self.run_prefix(op, 24)
        self.assertTrue(op.begin('buildPurge', now, now))
        self.assertFalse(op.tick(now + 60000, now + 60000))
        self.assert_stopped(op, 'TIMEOUT')

    def test_ownership_and_identity(self):
        for package, name in [(None, NAME), ('0', NAME), (PACKAGE, 'live'), (PACKAGE, 'synthetic-')]:
            with self.assertRaises(ValueError):
                Operator(self.args, package, name)
        changed = deepcopy(self.args)
        changed[1]['latestStart'] += 1
        with self.assertRaisesRegex(ValueError, 'REVIEW_DRIFT'):
            Operator(changed, PACKAGE, NAME)
        op = self.new()
        other = Operator(self.args, rule.digest('other'), NAME)
        self.assertNotEqual(op.summary()['transcriptSha256'], other.summary()['transcriptSha256'])
        self.assertFalse(op.begin(rule.ORDER[1], 0, 0))
        self.assert_stopped(op, 'FIELD_ORDER')

    def test_input_copy_and_internal_drift(self):
        args, event = deepcopy(self.args), deepcopy(self.events[0])
        op = Operator(args, PACKAGE, NAME)
        args[1].clear()
        self.assertTrue(op.begin(rule.ORDER[0], 0, 0))
        self.assertTrue(op.finish(event, 120000, 120000))
        event['simulatedChecks'].clear()
        self.assertTrue(op.begin(rule.ORDER[1], 120000, 120000))
        with patch.dict(rule.LIMITS, credentialPublish=120):
            self.assertFalse(op.tick(120001, 120001))
        self.assert_stopped(op, 'PREFIX_DRIFT')

    def test_wrong_evidence_and_replay(self):
        for change in (dict(fixture='synthetic-other'), dict(previous='0'*64),
                       dict(kind='EXTERNAL'), dict(extra=True), dict(simulatedChecks={'noOverlap':1})):
            op = self.new()
            op.begin(rule.ORDER[0], 0, 0)
            self.assertFalse(op.finish(dict(self.events[0], **change), 120000, 120000))
            self.assert_stopped(op, 'PREFIX_REFUSED')
        op = self.new()
        now = self.run_prefix(op, 1)
        self.assertFalse(op.finish(self.events[0], now, now))
        self.assert_stopped(op, 'NO_PENDING_FIELD')

    def test_clocks_and_hidden_time(self):
        for wall, mono, code in [(True, 0, 'INVALID_CLOCK'), (10, 12, 'CLOCK_BACKWARD'),
                                 (2012, 11, 'CLOCK_DRIFT')]:
            op = self.new()
            self.assertTrue(op.begin(rule.ORDER[0], 10, 10))
            self.assertTrue(op.tick(11, 11))
            self.assertFalse(op.tick(wall, mono))
            self.assert_stopped(op, code)
        op = self.new()
        now = self.run_prefix(op, 1)
        self.assertFalse(op.begin(rule.ORDER[1], now + 1, now + 1))
        self.assert_stopped(op, 'UNCHARGED_GAP')
        op = self.new()
        op.begin(rule.ORDER[0], 0, 0)
        self.assertFalse(op.finish(self.events[0], 119999, 119999))
        self.assert_stopped(op, 'ELAPSED_MISMATCH')

    def test_parallel_contenders(self):
        op = self.new()
        with ThreadPoolExecutor(2) as pool:
            accepted = list(pool.map(lambda _: op.begin(rule.ORDER[0], 0, 0), range(2)))
        self.assertEqual(sorted(accepted), [False, True])
        self.assert_stopped(op, 'OVERLAP')


if __name__ == '__main__':
    unittest.main()
