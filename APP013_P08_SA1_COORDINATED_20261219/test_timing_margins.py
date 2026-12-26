"""Historical deltas stay separate from the current preflight."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import timing_margins as m


class TimingHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.read = staticmethod(m._reader(m.HERE.parent, m.HISTORY))
        cls.limits = m.timing.report()['deadlinesSeconds']

    def test_intervals(self):
        report = m.report()
        a,b = report['historicalSeconds'].values()
        self.assertEqual([a['renewalFirstToResult'],b['renewalFirstToResult']], [426,425])
        self.assertEqual([a['renewalRecord'],b['renewalRecord']], [112,57])
        self.assertEqual([a['startToRenewalPurge'],b['startToRenewalPurge']], [793,769])
        self.assertEqual(a['qualificationStartToPurge'],61)
        self.assertEqual(a['qualificationPurgeToBuildRecord'],1238)
        self.assertEqual(a['buildRecord'],28)
        self.assertEqual(b['qualificationObservedAfterCutoff'],616)
        self.assertEqual(b['remainingToRevisedQualificationRecord'],-796)
        self.assertNotIn('buildRecord', b)
        self.assertFalse(a['buildDispatched'] or b['buildDispatched'] or b['qualificationDispatched'])
        self.assertEqual(report['sensitivityOnlySeconds'], dict(
            entryOnlyRecordThrough=3440, sampleRecordThrough=3300, sampleMaximumAfterPrompt=300,
            samplePurgeExtraSeconds=0, observedRecordMinusSampleLimit=-21,
            observedPurgeToRecordMinusSampleBudget=600, sampleQualificationRecordBudget=637,
            historicalConsentDelayBeyondSampleBudget={'TR76':70, 'TR77':1250}))

    def test_no_inferred_approval_or_measurements(self):
        result = m.report()
        self.assertEqual(result['status'],'HOLD')
        self.assertIs(result['externalActionAuthorized'],False)
        self.assertIsNone(result['measurements'])
        self.assertIsNone(result['session'])
        self.assertEqual(len(result['missingBuildDurations']),5)
        self.assertNotRegex(json.dumps(result), r'@|operationId|targetOperationId|ownerResponse|/private|\d\d:\d\d:')

    def test_unrelated_and_contradictory_records(self):
        for label,change,number in [
                ('TR76_LOCAL_CLOSEOUT',dict(rootAbsent=False),76),
                ('IT1_R9_RESULT_',dict(decisionSha256='drift'),76),
                ('IT1_R10_LOCAL_CLOSEOUT',dict(operationId='foreign'),77),
                ('BQ22_APPROVAL_RECEIPT',dict(approvedAt='2026-12-21T12:00:00Z'),76),
                ('BQ22_QUALIFICATION_RECEIPT',dict(targetOperationId='foreign'),76),
                ('BQ22_BUILD_APPROVAL_RECEIPT',dict(operationId='foreign'),76),
                ('BQ23_EXPIRED',dict(qualificationCallsDispatchedByThisOperator=1),77)]:
            def read(path):
                raw = self.read(path)
                return json.dumps(dict(json.loads(raw), **change)).encode() if label in path else raw
            with self.subTest(label=label), self.assertRaises(ValueError):
                m.chain(read,number,self.limits)

    def test_parallel_readers_leave_no_shared_state(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(m.chain,self.read,n,self.limits) for n in (76,77)]
            self.assertEqual([f.result()['credentialRecord'] for f in futures],[68,61])
        with patch.object(m,'report') as compute:
            with self.assertRaises(ValueError):
                m.main(['--run'])
            compute.assert_not_called()

    def test_missing_or_drifted_evidence_stops(self):
        with self.assertRaises(KeyError):
            m.chain(lambda name:b'{}',76,self.limits)
        with patch.object(m,'report',return_value={'status':'READY'}):
            with self.assertRaisesRegex(ValueError,'DRIFT'):
                m.main(['--check'])


if __name__ == '__main__':
    unittest.main()
