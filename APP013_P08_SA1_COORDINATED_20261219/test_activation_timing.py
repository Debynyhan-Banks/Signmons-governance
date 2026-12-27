"""Boundary arithmetic only. No worker, schedule or live clock."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import activation_timing as timing


class Timing(unittest.TestCase):
    def setUp(self):
        self.report = timing.review()
        self.s = self.report['stages']

    def test_static_review_is_not_authority(self):
        with (patch.object(timing.clock.time,'time_ns',side_effect=AssertionError),
              patch.object(timing.clock.time,'monotonic_ns',side_effect=AssertionError)):
            self.assertEqual(json.loads(json.dumps(timing.review(),allow_nan=False)),self.report)
        self.assertEqual(self.report['status'],'HOLD')
        self.assertTrue(self.report['arithmeticFit'])
        self.assertFalse(self.report['actualDurationsKnown'])
        self.assertFalse(self.report['externalActionAuthorized'])
        self.assertEqual(tuple(self.s),timing.clock.NAMES)

    def test_all_latest_edges_and_one_second_over(self):
        previous = None
        for stage,record,start,success in zip(self.s,(-120,480,1860,3240,3300),
                (0,600,1980,3240,3420),(179,1559,3059,3299,6899),strict=True):
            row = self.s[stage]
            self.assertEqual((row['latestRecord'],row['latestStart'],row['lastSuccess']),
                             (record,start,success))
            self.assertEqual(timing._window(stage,previous,record)['stop'],start+60)
            with self.assertRaises(ValueError):
                timing._window(stage,previous,record+1)
            previous = success

    def test_purge_permission_and_success_are_different(self):
        c,r = self.s['credential'],self.s['renewal']
        self.assertEqual(c['purgeEndExclusive'],240)
        self.assertEqual(c['lastSuccess'],179)
        self.assertEqual(c['extraWholeSecondsAfterLatestEntryAndWork'],49)
        self.assertEqual(r['purgeEndExclusive'],1620)
        self.assertEqual(r['writeReserveExtraAtLatestEntry'],0)
        self.assertEqual(r['minimumSettle'],420)
        for purge in (719,1560,1619):
            with self.assertRaisesRegex(ValueError,'RENEWAL_PURGE'):
                timing._window('BUILD_QUALIFY',purge,1860)
        self.assertEqual(timing._window('BUILD_QUALIFY',720,721)['start'],1080)

    def test_qualification_has_two_binding_deadlines(self):
        q = self.s['BUILD_QUALIFY']
        self.assertEqual(q['latestStartMinusMinimumStartAfterLastRenewal'],61)
        self.assertEqual(q['gapSlackAtLatestStart'],0)
        self.assertEqual(q['coverageSlackAtLatestStart'],0)
        self.assertEqual(q['purgeFirst'],2041)
        self.assertEqual(timing._window('BUILD_QUALIFY',1559,1560)['start'],1919)
        self.assertEqual(timing._window('BUILD_QUALIFY',1559,1860)['start'],1980)

    def test_policy_and_build_share_deadline(self):
        h = self.report['handoffs']
        self.assertEqual([r['secondsToLatestRecord'] for r in h.values()],[301,301,181,1])
        self.assertEqual(h['BUILD']['extraWholeSecondsAfterStrictOrder'],0)
        self.assertEqual(self.s['policy']['publicationAndVerificationSharedSeconds'],60)
        self.assertIsNone(self.s['policy']['purgeEndExclusive'])
        with self.assertRaises(ValueError):
            timing._window('BUILD',3299,3300,3299)
        with self.assertRaises(ValueError):
            timing._window('BUILD',2900,3100,2999)

    def test_independent_cleanup_and_expiry(self):
        b = self.s['BUILD']
        self.assertEqual((b['closeoutFirst'],b['closeoutStopExclusive']),(3480,6480))
        self.assertEqual(b['cleanupEndExclusive']-b['closeoutStopExclusive'],360)
        self.assertEqual(b['purgeEndExclusive']-b['cleanupEndExclusive'],60)
        self.assertEqual(b['handoffAfterLastPrimarySecond'],0)
        self.assertEqual(b['grantTail'],60)
        self.assertEqual(b['attendanceExtraBeyondRequiredTail'],0)
        self.assertEqual(b['extraWholeSecondsBeforeSubmissionCutoff'],140)

    def test_no_fit_or_boundary_drift_refuses_review(self):
        with self.assertRaisesRegex(ValueError,'TIMING_NO_FIT'):
            timing._remaining(3299,3300,2)
        with self.assertRaisesRegex(ValueError,'RECORD_BOUND_DRIFT'):
            timing._edge('policy',3059,3239)
        with patch.object(timing.clock,'NAMES',timing.clock.NAMES[:-1]), self.assertRaises(ValueError):
            timing.review()


if __name__=='__main__':
    unittest.main()
