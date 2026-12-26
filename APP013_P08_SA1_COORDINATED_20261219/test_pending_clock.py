"""Exercise the proof timeline with synthetic offsets, never a live clock."""
import json
from pathlib import Path
import sys
import unittest

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from pending_clock import Timeline, proof


class PendingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = proof.rule.inputs()
        cls.windows = json.loads((proof.HERE/'disabled_package.json').read_bytes())[
            'simulations']['projectedBuild']['intervalsSeconds']
        cls.identity = proof.digest('synthetic clock')

    def timeline(self, target='qualificationWork'):
        op = Timeline(self.args, self.identity, self.windows)
        for field in proof.rule.ORDER[proof.FIRST:]:
            left, right = self.windows[field]
            op(field, 'begin', left)
            if field == target:
                return op
            op(field, 'end', right)
        self.fail('Missing field')

    def stopped(self, op, reason):
        self.assertEqual(op.failure, reason)
        self.assertTrue(op.cleanup_required)
        with self.assertRaisesRegex(ValueError, 'STOPPED'):
            op.sample(0, 0)
        with self.assertRaisesRegex(ValueError, 'STOPPED'):
            op('qualificationWork', 'end', 2677)
        with self.assertRaisesRegex(ValueError, 'STOPPED'):
            op.result()
        self.assertEqual(op.failure, reason)

    def test_last_pending_millisecond_then_exact_finish(self):
        class SampleAll(Timeline):
            def __call__(self, key, phase, offset):
                super().__call__(key, phase, offset)
                if phase == 'begin':
                    self.sample(offset*1000, offset*1000)
                    last = self.windows[key][1]*1000-1
                    self.sample(last, last)

        op = SampleAll(self.args, self.identity, self.windows)
        for key in proof.rule.ORDER[proof.FIRST:]:
            left, right = self.windows[key]
            op(key, 'begin', left)
            op(key, 'end', right)
        self.assertEqual(op.samples, 50)
        self.assertEqual(op.counts, dict.fromkeys(proof.rule.ORDER, 2))
        self.assertFalse(op.cleanup_required)
        self.assertEqual(op.result()['status']['reason'], 'SYNTHETIC_COMPLETE')

    def test_either_clock_reaches_pending_deadline(self):
        for key in ('qualificationWork', 'buildObservation', 'buildCleanup',
                    'independentCleanup', 'buildPurge'):
            end = self.windows[key][1]*1000
            for pair in ((end-1,end), (end,end-1), (end+1,end+1)):
                with self.subTest(key=key, pair=pair):
                    op = self.timeline(key)
                    with self.assertRaisesRegex(ValueError, 'TIMEOUT'):
                        op.sample(*pair)
                    self.stopped(op, 'TIMEOUT')

    def test_clock_rules_and_latch(self):
        start = self.windows['qualificationWork'][0]*1000
        for wall, mono, reason in ((-1,0,'CLOCK_BACKWARD'), (0,-1,'CLOCK_BACKWARD'),
                                   (0,2001,'CLOCK_DRIFT'), (2001,0,'CLOCK_DRIFT')):
            op = self.timeline()
            op.sample(start+1000, start+1000)
            with self.assertRaisesRegex(ValueError, reason):
                op.sample(start+1000+wall, start+1000+mono)
            self.stopped(op, reason)
        op = self.timeline()
        op.sample(start+2000, start)
        op.sample(start+2000, start+4000)
        op('qualificationWork','end',2677)

    def test_no_field_bad_type_and_late_finish(self):
        op = Timeline(self.args, self.identity, self.windows)
        with self.assertRaisesRegex(ValueError, 'NO_PENDING_FIELD'):
            op.sample(0, 0)
        self.stopped(op, 'NO_PENDING_FIELD')
        for value in (True, 1837000.0, None):
            op = self.timeline()
            with self.assertRaisesRegex(ValueError, 'INVALID_CLOCK'):
                op.sample(1837000, value)
            self.stopped(op, 'INVALID_CLOCK')
        op = self.timeline()
        with self.assertRaisesRegex(ValueError, 'END'):
            op('qualificationWork', 'end', 2678)
        self.stopped(op, 'END')


if __name__ == '__main__':
    unittest.main()
