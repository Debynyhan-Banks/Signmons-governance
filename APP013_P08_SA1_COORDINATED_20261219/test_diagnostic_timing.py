"""Boundary and input tests. No timers, provider calls or operational files."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import diagnostic_timing as check


class TimingTest(unittest.TestCase):
    def evaluate(self, **changes):
        result = check.report(dict(check.EXAMPLE, **changes))
        self.assertEqual(result['status'], 'HOLD')
        self.assertIs(result['externalActionAuthorized'], False)
        self.assertIs(result['observationsVerified'], False)
        self.assertEqual(result['release'], 'DISABLED')
        self.assertEqual(result['approvedSpendUsd'], 0)
        self.assertEqual(result['fullWindow'], result['reason'] == 'MODEL_FIT_ONLY')
        return result

    def test_missing_does_not_inherit_simulated_fit(self):
        result = check.report()
        self.assertEqual(result['reason'], 'MEASUREMENTS_MISSING')
        self.assertEqual(result['offsetsSeconds'], {})
        self.assertIs(result['fullWindow'], False)
        self.assertIs(result['measuredEvidenceRequired'], True)
        self.assertEqual([k for k, row in result['simulated'].items() if row['fullWindow']], ['complete'])
        row = result['simulated']['complete']['offsetsSeconds']
        prior = check.inputs()[-1]['credentialThroughCleanup'][0]
        for key in ('renewalFirst', 'renewalLast', 'verificationEnd', 'renewalPurge',
                    'qualificationPurgeDeadline', 'lastBuildEntry', 'submitReserveEnd'):
            self.assertEqual(row[key], prior[key])
        self.assertEqual(row['buildPurge'], 6899)

    def test_strict_data(self):
        for key in check.EXAMPLE:
            partial = check.EXAMPLE.copy()
            del partial[key]
            self.assertFalse(check.valid(partial))
        for value in (None, False, True, 0, -2, 4.0, '42', 7201, [], {}):
            self.assertEqual(self.evaluate(renewalPurge=value)['reason'], 'MEASUREMENTS_INVALID')
        self.assertEqual(self.evaluate(authorization=True)['reason'], 'MEASUREMENTS_INVALID')
        for value in [[], '', 42, {}]:
            self.assertFalse(check.report(value)['fullWindow'])

    def test_local_json(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'observations.json'
            good = json.dumps(check.EXAMPLE)
            path.write_text(good)
            self.assertEqual(check.load_measurements(path), check.EXAMPLE)
            alias = path.with_name('alias.json')
            alias.symlink_to(path)
            with self.assertRaises(ValueError):
                check.load_measurements(alias)
            for text in ['null', '[]', '{}', 'NaN', good + ' ' * 4096,
                         good.replace('239', 'NaN'), good.replace('239', 'true'),
                         good[:-1] + ', "credentialPurge":239}', good + '{}']:
                path.write_text(text)
                with self.assertRaises(ValueError):
                    check.load_measurements(path)

    def test_credential_cleanup_and_decision(self):
        self.assertTrue(self.evaluate(credentialRecord=480)['fullWindow'])
        for key, value in [('credentialRecord', 481), ('credentialPublish', 120),
                           ('credentialPurge', 130), ('credentialPurge', 240)]:
            self.assertFalse(self.evaluate(**{key:value})['fullWindow'])

    def test_renewal_window_and_cleanup(self):
        self.assertTrue(self.evaluate(renewalResponse=181)['fullWindow'])
        self.assertEqual(self.evaluate(renewalResponse=182)['reason'], 'RENEWAL_DECISION')
        self.assertEqual(self.evaluate(renewalPublish=120)['reason'], 'RENEWAL_DECISION')
        for key, value in [('renewalPrechecks', 181), ('renewalVerification', 382), ('renewalPurge', 382)]:
            self.assertEqual(self.evaluate(**{key:value})['reason'], 'RENEWAL_CLEANUP')
        self.assertEqual(self.evaluate(renewalPurge=381)['offsetsSeconds']['renewalPurge'], 1559)

    def test_qualification_gap_and_freshness(self):
        short = self.evaluate(qualificationResponse=1, qualificationRecord=1)
        offsets = short['offsetsSeconds']
        self.assertEqual(offsets['qualificationStart'] - offsets['renewalPurge'], 360)
        self.assertEqual(short['deadlinesSeconds']['buildAnchor'], 3420)
        last = self.evaluate(qualificationResponse=577)
        self.assertEqual(last['offsetsSeconds']['qualificationPurgeDeadline'], 3060)
        self.assertEqual(self.evaluate(qualificationResponse=578)['reason'], 'qualification decision timing')
        self.assertEqual(self.evaluate(qualificationResponse=1, qualificationRecord=422)['reason'],
                         'qualification decision stale during entry')
        self.assertEqual(self.evaluate(qualificationPublish=180)['reason'], 'QUALIFICATION_COVERAGE')
        for key in ['qualificationWork', 'qualificationCleanup', 'qualificationPurge']:
            self.assertEqual(self.evaluate(**{key:check.EXAMPLE[key]+1})['reason'], 'QUALIFICATION_CLEANUP')

    def test_early_and_late_policy_review(self):
        early = self.evaluate(qualificationWork=5, qualificationCleanup=1, qualificationPurge=1)
        self.assertEqual(early['offsetsSeconds']['buildPrompt'], 3000)
        late = self.evaluate(policyReview=598, buildObservation=1499)
        self.assertTrue(late['fullWindow'])
        self.assertEqual(late['offsetsSeconds']['buildPrompt'], late['offsetsSeconds']['policyReady'])
        self.assertEqual(late['offsetsSeconds']['buildRecorded'], 3440)
        self.assertEqual(self.evaluate(policyReview=599)['reason'], 'only a partial build entry window fits')
        self.assertFalse(self.evaluate(policyReview=658)['fullWindow'])
        self.assertFalse(self.evaluate(buildRecord=422)['fullWindow'])
        self.assertEqual(self.evaluate(buildPublish=240)['reason'], 'BUILD_ENTRY')

    def test_reserve_and_exclusive_deadlines(self):
        self.assertEqual(self.evaluate(buildSubmission=1)['offsetsSeconds']['submitReserveEnd'], 4479)
        for key, duration, limit in [('buildSubmission', 1141, 'cutoff'),
                                     ('buildObservation', 1641, 'workEnd'),
                                     ('buildCleanup', 361, 'normalEnd'),
                                     ('independentCleanup', 361, 'cleanupEnd'),
                                     ('buildPurge', 61, 'purgeEnd')]:
            self.assertEqual(self.evaluate(**{key:duration})['reason'], 'BUILD_DEADLINE_' + limit)

    def test_native_purge_opening_and_write_bound(self):
        early = self.evaluate(buildObservation=1, buildCleanup=1, independentCleanup=1, buildPurge=1)
        self.assertTrue(early['fullWindow'])
        self.assertEqual(early['offsetsSeconds']['buildPurgeStart'], 4621)
        self.assertEqual(early['offsetsSeconds']['buildPurgeWait'], 139)
        self.assertEqual(early['offsetsSeconds']['buildPurge'], 4622)
        self.assertTrue(self.evaluate(renewalWriteResponse=10)['fullWindow'])
        for delay in [11, 100]:
            self.assertEqual(self.evaluate(renewalWriteResponse=delay)['reason'], 'RENEWAL_WRITE_WINDOW')

    def test_entry_is_insufficient_without_duration_margins(self):
        record = self.evaluate(buildResponse=240)
        self.assertTrue(record['fullWindow'])
        self.assertEqual(record['offsetsSeconds']['latestBuildRecordByDurations'], 3300)
        self.assertEqual(record['offsetsSeconds']['buildRecordSlack'], 0)
        self.assertEqual(record['offsetsSeconds']['buildExtraWholeSeconds']['purgeEnd'], 0)
        for changes in [dict(buildResponse=241), dict(policyReview=459)]:
            late = self.evaluate(**changes)
            self.assertEqual(late['offsetsSeconds']['buildRecordSlack'], -1)
            self.assertFalse(late['fullWindow'])
        self.assertTrue(self.evaluate(policyReview=458)['fullWindow'])
        self.assertIsNone(self.evaluate(buildPurge=61)['offsetsSeconds']['latestBuildRecordByDurations'])
        self.assertEqual(self.evaluate(buildObservation=1)['offsetsSeconds']['latestBuildRecordByDurations'], 3440)

    def test_drift_and_repeat(self):
        with patch.dict(check.PINS, {'operational_proposal.json':'0'*64}):
            with self.assertRaisesRegex(ValueError, 'TIMING_SOURCE_DRIFT'):
                check.report()
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = list(pool.map(check.report, [None, None]))
        self.assertEqual(first, second)
        self.assertEqual(first, json.loads(json.dumps(check.report())))


if __name__ == '__main__':
    unittest.main()
