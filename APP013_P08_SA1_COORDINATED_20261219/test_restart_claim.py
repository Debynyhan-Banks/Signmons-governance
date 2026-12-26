"""A local competing process can inspect but cannot restart an interrupted claim."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import restart_claim as rc

COMPETE = """import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import restart_claim as rc
try:
    rc.reserve(Path(sys.argv[2]),sys.argv[3])
except ValueError as error:
    assert str(error)=='CLAIM_CONSUMED'
    print('refused')
else:
    print('claimed')
"""


class RestartTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix='signmons-candidate-')
        self.addCleanup(tmp.cleanup)
        parent = Path(tmp.name).resolve()
        self.folder = parent/'restart-state'
        self.root = parent/'signmons-continuous-candidate'
        for path in (self.folder,self.root):
            path.mkdir(mode=0o700)
        data = json.loads((HERE/'bound_results.json').read_bytes())
        self.identity = data['simulationSha256']
        self.op,self.timing = data['operator'],data['run']['timing']

    def inspect(self):
        return rc.inspect_claim(self.folder,self.identity)

    def test_two_processes_one_admission_even_with_different_keys(self):
        processes = [subprocess.Popen([sys.executable,'-IB','-c',COMPETE,str(HERE),str(self.folder),key],
                                     text=True,stdout=subprocess.PIPE) for key in (self.identity,'a'*64)]
        results = [p.communicate(timeout=20)[0].strip() for p in processes]
        self.assertEqual([p.returncode for p in processes],[0,0])
        self.assertCountEqual(results,['claimed','refused'])
        winner = (self.identity,'a'*64)[results.index('claimed')]
        status = rc.inspect_claim(self.folder,winner)
        self.assertEqual(status['status'],'CLAIMED')
        self.assertTrue(status['cleanupStillRequired'])
        self.assertFalse(status['forwardRetryAllowed'])
        with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
            rc.reserve(self.folder,winner)

    def test_completed_claim_not_reusable(self):
        claim = rc.reserve(self.folder,self.identity)
        self.assertEqual(claim.finish(self.op,self.timing),self.inspect())
        self.assertEqual(self.inspect(),dict(status='COMPLETE',cleanupStillRequired=False,
                                             forwardRetryAllowed=False,externalActionAuthorized=False))
        for action in (lambda:claim.finish(self.op,self.timing),
                       lambda:rc.reserve(self.folder,self.identity),lambda:rc.reserve(self.folder,'a'*64)):
            with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
                action()

    def test_partial_or_foreign_result_cannot_finish(self):
        claim = rc.reserve(self.folder,self.identity)
        for op,timing in ((dict(self.op,cleanupStillRequired=True),self.timing),
                          (self.op,dict(self.timing,stageEnds={})),
                          (self.op,dict(self.timing,status=dict(self.timing['status'],packageSha256='b'*64)))):
            with self.assertRaisesRegex(ValueError,'INCOMPLETE'):
                claim.finish(op,timing)
        (self.root/'build').mkdir()
        with self.assertRaisesRegex(ValueError,'PURGE_PENDING'):
            claim.finish(self.op,self.timing)
        self.assertTrue(self.inspect()['cleanupStillRequired'])
        with self.assertRaisesRegex(ValueError,'CLAIM_SCOPE'):
            rc.inspect_claim(self.folder,'b'*64)

    def test_unrelated_completion_and_torn_claim(self):
        claim = rc.reserve(self.folder,self.identity)
        record = self.folder/rc.CLAIM
        stale = self.folder/rc.DONE
        stale.write_bytes(record.read_bytes())
        stale.chmod(0o600)
        with self.assertRaisesRegex(ValueError,'STALE_COMPLETION'):
            self.inspect()
        with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
            claim.finish(self.op,self.timing)
        record.write_bytes(b'partial')
        with self.assertRaisesRegex(ValueError,'CLAIM_FORMAT'):
            self.inspect()
        with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
            rc.reserve(self.folder,self.identity)

    def test_invalid_scope_mode_and_symlink(self):
        with self.assertRaisesRegex(ValueError,'IDENTITY'):
            rc.reserve(self.folder,'bad')
        self.folder.chmod(0o755)
        with self.assertRaisesRegex(ValueError,'PRIVATE_MODE'):
            rc.reserve(self.folder,self.identity)
        self.folder.chmod(0o700)
        (self.folder/rc.CLAIM).symlink_to(self.root)
        with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
            rc.reserve(self.folder,self.identity)
        with self.assertRaises(ValueError):
            self.inspect()


if __name__=='__main__':
    unittest.main()
