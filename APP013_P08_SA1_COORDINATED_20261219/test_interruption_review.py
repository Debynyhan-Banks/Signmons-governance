"""Fault injection uses only the disposable synthetic interruption evidence."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import interruption_review as review
import interruption_worker as worker


class Integration(unittest.TestCase):
    def test_lost_claim_does_not_reopen(self):
        with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
            folder = Path(tmp).resolve()/'restart-state'
            key = 'a'*64
            worker.admit(folder,key)
            with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
                worker.admit(folder,key)
            with self.assertRaisesRegex(ValueError,'CLAIM_SCOPE'):
                worker.admit(folder,'b'*64)
            (folder/'claim').unlink()
            with self.assertRaisesRegex(ValueError,'CLAIM_INVENTORY'):
                worker.admit(folder,key)
            self.assertEqual(list(folder.iterdir()),[])

    def test_real_interruption_evidence(self):
        original = review.interrupted
        cases = []
        def inspect(root,case,result):
            original(root,case,result)
            cases.append(case)
            build = root/'build'
            def reject(name,change,reason):
                path = build/name
                before = path.read_bytes()
                try:
                    row = change(json.loads(before))
                    path.write_bytes(json.dumps(row,sort_keys=True,separators=(',',':')).encode())
                    with self.assertRaisesRegex(ValueError,reason):
                        original(root,case,result)
                finally:
                    path.write_bytes(before)
            reject('attempt.json',lambda row:{},'JOURNAL')
            reject('journal.json',lambda row:dict(row,planSha256='0'*64),'JOURNAL')
            reject('call-0001.json',lambda row:dict(row,operationId='foreign'),'LAST_CALL')
            source = build/'call-0002.json'
            moved = build/'call-9999.json'
            source.rename(moved)
            try:
                with self.assertRaisesRegex(ValueError,'CALL_SEQUENCE'):
                    original(root,case,result)
            finally:
                moved.rename(source)
            if case.startswith('cleanup'):
                reject('result.json',lambda row:dict(row,residuals=['unknown']),'CLEANUP')
                reject('independent-attempt.json',lambda row:dict(row,planSha256='f'*64),'CLEANUP')
                reject('call-0195.json',lambda row:dict(row,cleanup=False),'LAST_CALL')
            else:
                reject('call-0044.json',lambda row:dict(row,cleanup=True),'LAST_CALL')
            original(root,case,result)
        with patch.object(review,'interrupted',inspect):
            saved = review.report()
        self.assertEqual(set(cases),set(worker.CASES)-{'complete'})
        self.assertEqual(saved,json.loads(review.OUT.read_bytes()))

    def test_outcomes(self):
        saved = json.loads(review.OUT.read_bytes())
        self.assertEqual(saved['modules'],review.modules())
        self.assertEqual(saved['status'],'HOLD')
        self.assertEqual(saved['release'],'DISABLED')
        self.assertFalse(saved['providerCleanupVerified'])
        self.assertIsNone(saved['liveMeasurements'])
        self.assertEqual(saved['providerCalls'],0)
        self.assertEqual(set(saved['cases']),set(worker.CASES))
        for key,row in saved['cases'].items():
            self.assertTrue(row['privateFixtureRemoved'])
            self.assertEqual(row['restart'],'CLAIM_CONSUMED')
            self.assertIs(row['state']['cleanupStillRequired'],key!='complete')
            self.assertFalse(row['state']['forwardRetryAllowed'])
        counts = saved['cases']['complete']['result']['samples']
        self.assertEqual((len(counts),sum(counts.values())),(25,249))
        self.assertEqual((counts['buildObservation'],counts['independentCleanup']),(137,9))

    def test_unexpected_exit_is_not_evidence(self):
        with patch.object(review.subprocess,'run') as run:
            run.return_value.returncode = 1
            with self.assertRaisesRegex(ValueError,'CHILD'):
                review.invoke(Path.cwd(),b'',71)

    def test_offline_only(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--retry'],['--resume'],['--live'],['--check','--install']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)


if __name__=='__main__':
    unittest.main()
