"""Regressions for the offline stress evidence and admission boundary."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import poll_rehearsal as review
import poll_worker


class PollingReview(unittest.TestCase):
    def setUp(self):
        self.saved = json.loads(review.OUT.read_bytes())

    def test_offline_only(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--execute'],['--check','--start'],['--review','--live']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)

    def test_denied_ports(self):
        for event in ('socket.connect','subprocess.Popen','sqlite3.connect','os.exec'):
            with self.assertRaisesRegex(RuntimeError,'OFFLINE'):
                poll_worker.deny(event,())
        with self.assertRaisesRegex(RuntimeError,'PRIVATE'):
            poll_worker.deny('open',('credentials.json',))

    def test_no_authority_or_budget_changes(self):
        old,packet,proj = review.inputs()
        changed = {k for k in packet if packet[k]!=old[k]}
        self.assertEqual(changed,{'backendReview','projectionSha256','proposedSourceManifest',
                                  'renewalSources','buildDependencies'})
        self.assertEqual(set(packet['renewalSources']['replacements']),
                         set(old['renewalSources']['replacements'])|{proj.BUILD})
        self.assertEqual(len(packet['buildDependencies']['replacements']),2)
        self.assertEqual(packet['release'],'DISABLED')
        self.assertIs(packet['externalActionAuthorized'],False)
        self.assertIsNone(packet['measurements'])
        self.assertEqual(packet['approvedSpendUsd'],0)
        self.assertTrue(all(v['decision'] is None for v in packet['forms'].values()))

    def test_false_proof(self):
        rows = self.saved['cases']
        review.verify_cases(rows)
        for i,key,value in ((2,'proofStatus','BUILT'),(3,'residuals',1),
                            (4,'forwardPolls',164),(5,'entryOffset',60),
                            (5,'proofRootsAbsent',False),(0,'simulatedSubmissions',2)):
            with self.subTest(field=key),patch.dict(rows[i],{key:value}):
                with self.assertRaisesRegex(ValueError,'OUTCOME'):
                    review.verify_cases(rows)

    def test_worker_drift(self):
        old,packet,proj = review.inputs()
        with patch.object(review,'WORKER','0'*64),patch.object(review.subprocess,'run') as run, \
             patch.object(review.prior,'prepare_archive',return_value=b''), \
             patch.object(proj,'stage',return_value=packet):
            with self.assertRaisesRegex(ValueError,'WORKER'):
                review.single(old,packet,proj)
            run.assert_not_called()

    def test_result_drift(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'copy.json'
            path.write_bytes(review.prior.encoded(dict(self.saved,externalActionAuthorized=True)))
            with patch.object(review,'OUT',path),patch.object(review,'report',return_value=self.saved):
                with self.assertRaisesRegex(ValueError,'EVIDENCE'):
                    review.main(['--check'])

    def test_boundary(self):
        obs = self.saved['mixedLatencyObservationSeconds']
        for delta,expected in [(244,'MODEL_FIT_ONLY'),(245,'BUILD_DEADLINE_workEnd')]:
            model = review.timing.report(dict(review.timing.EXAMPLE,buildObservation=obs+delta,
                                               buildCleanup=184,independentCleanup=96))
            self.assertEqual(model['reason'],expected)
            self.assertIs(model['externalActionAuthorized'],False)


if __name__=='__main__':
    unittest.main()
