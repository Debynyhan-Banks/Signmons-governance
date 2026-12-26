"""Regression and boundary checks for the detached timing comparison."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_timing as comparison


class DecisionTimingTests(unittest.TestCase):
    def test_archive_reproduced(self):
        stored = json.loads((comparison.HERE / 'diagnostic_results.json').read_bytes())
        historical = comparison.report()['historical']
        self.assertEqual([historical['fast'], historical['slow']],
                         [row['result'] for row in stored['timingEstimates']])
        self.assertEqual(historical['slow']['fullBuildEntryMarginSeconds'], -901)

    def test_matrix_requires_full_entry(self):
        data = comparison.report()
        self.assertEqual(data['deadlinesSeconds']['buildRecordThroughForFullEntry'], 3440)
        self.assertEqual(data['deadlinesSeconds']['buildEntryEndExclusive'], 3620)
        fast, slower, slowest = data['profiles']
        self.assertEqual([(p['fullWindows'], p['blocked']) for p in data['profiles']],
                         [(6, 0), (5, 1), (3, 3)])
        self.assertEqual(fast['cases'][-1]['result']['qualificationRecordingMarginSeconds'], 121)
        for case, seconds in [(slower['cases'][-1], 22), (slowest['cases'][3], 46)]:
            self.assertEqual(case['result']['buildEntrySeconds'], seconds)
            self.assertFalse(case['fullWindow'])
            self.assertIsNotNone(case['result']['stop'])
        for case in slowest['cases'][-2:]:
            self.assertEqual(case['result']['qualificationRecordingMarginSeconds'], -59)
            self.assertIsNone(case['buildPrompt'])
            self.assertFalse(case['fullWindow'])

    def test_early_response_would_expire_and_late_policy_wins(self):
        early = comparison.timing.assess(909, 120, 61, 120, 120, 60, 60)
        self.assertEqual(early['buildEntrySeconds'], 0)
        self.assertIsNotNone(early['stop'])
        profile = comparison.report()['profiles'][0]
        self.assertEqual(profile['cases'][0]['buildPrompt'], 3000)
        self.assertEqual(profile['cases'][-1]['buildPrompt'], 3118)
        for case in profile['cases']:
            self.assertTrue(case['fullWindow'])
            self.assertGreaterEqual(case['buildPrompt'], case['result']['policyReady'])

    def test_recording_cutoff_and_stale_decision(self):
        # Latest Build recording for full entry is second 3440.
        for delay, seconds in [(262, 60), (263, 59)]:
            case = comparison._case(1559, 1079, 120, delay, 60)
            self.assertEqual(case['result']['buildEntrySeconds'], seconds)
            self.assertEqual(case['fullWindow'], seconds == 60)
        with patch.object(comparison, 'RECORDING', 540):
            stale = comparison._case(909, 61, 120, 120, 60)
        self.assertFalse(stale['fullWindow'])
        self.assertEqual(stale['result']['stop'], 'qualification decision stale during entry')
        self.assertIsNone(stale['buildPrompt'])

    def test_drift_rejected(self):
        with patch.object(comparison, 'ASSESSOR', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'Unexpected handoff estimator'):
                comparison.report()
        with patch.object(comparison.timing, 'REVIEW', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'Reviewed timing source changed'):
                comparison.report()

    def test_parallel_repeat_never_grants_authority(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = [job.result() for job in [pool.submit(comparison.report) for _ in range(2)]]
        self.assertEqual(first, second)
        self.assertEqual(first['release'], 'DISABLED')
        self.assertIs(first['externalActionAuthorized'], False)
        self.assertIs(first['measuredEvidenceRequired'], True)
        for profile in first['profiles']:
            for case in profile['cases']:
                self.assertIs(case['result']['externalActionAuthorized'], False)


if __name__ == '__main__':
    unittest.main()
