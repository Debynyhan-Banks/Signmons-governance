"""Cleanup admission tests using isolated local proof ledgers."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
import recovery_claim as rc
import restart_claim as prior

COMPETE = """import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import recovery_claim as rc
try:
    rc.reserve(Path(sys.argv[2]),sys.argv[3],sys.argv[4])
except ValueError as exc:
    assert str(exc)=='RECOVERY_CONSUMED'
    print('refused')
else:
    print('claimed')
"""


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix='signmons-candidate-')
        self.addCleanup(tmp.cleanup)
        parent = Path(tmp.name).resolve()
        self.state = parent/'restart-state'
        self.folder = parent/rc.STATE
        self.root = parent/'signmons-continuous-candidate'
        self.build = self.root/'build'
        for path in (self.root,self.state,self.build):
            path.mkdir(mode=0o700)
        self.identity = rc.digest('synthetic')
        prior.reserve(self.state,self.identity)
        for name in ('attempt.json','entry.lock','call-0001.json','journal.json'):
            (self.build/name).touch(mode=0o600)
        self.seal = rc.digest(rc.snapshot(parent))
        self.args = self.root,self.identity,self.seal
        self.summary = dict(mode='PROOF_ONLY',attemptSha256=self.seal,independent=True,grantsAbsent=True,
                            residuals=[],purged=True,forwardRetryAllowed=False,externalActionAuthorized=False)

    def purge(self):
        for path in self.build.iterdir():
            path.unlink()
        self.build.rmdir()

    def test_purge_required_and_no_replay(self):
        claim = rc.reserve(*self.args)
        with self.assertRaisesRegex(ValueError,'PURGE_PENDING'):
            claim.finish(self.summary)
        self.assertTrue(rc.inspect(*self.args)['cleanupStillRequired'])
        self.purge()
        verified = claim.finish(self.summary)
        self.assertEqual(verified,dict(status='RECOVERED',cleanupStillRequired=False,
                                      forwardRetryAllowed=False,externalActionAuthorized=False))
        self.assertEqual(rc.inspect(*self.args),verified)
        self.assertEqual(prior.inspect_claim(self.state,self.identity)['status'],'CLAIMED')
        for retry in (lambda:rc.reserve(*self.args),lambda:claim.finish(self.summary)):
            with self.assertRaisesRegex(ValueError,'RECOVERY_CONSUMED'):
                retry()
        with self.assertRaisesRegex(ValueError,'CLAIM_CONSUMED'):
            prior.reserve(self.state,self.identity)
        self.build.symlink_to(self.root/'missing')
        with self.assertRaisesRegex(ValueError,'PURGE_PENDING'):
            rc.inspect(*self.args)

    def test_competing_processes_and_lost_reservation(self):
        command = [sys.executable,'-IB','-c',COMPETE,str(HERE),*map(str,self.args)]
        processes = [subprocess.Popen(command,text=True,stdout=subprocess.PIPE) for _ in range(2)]
        results = [p.communicate(timeout=20)[0].strip() for p in processes]
        self.assertEqual([p.returncode for p in processes],[0,0])
        self.assertCountEqual(results,['claimed','refused'])
        self.assertTrue(rc.inspect(*self.args)['cleanupStillRequired'])
        (self.folder/prior.CLAIM).unlink()
        with self.assertRaisesRegex(ValueError,'RECOVERY_CONSUMED'):
            rc.reserve(*self.args)
        with self.assertRaisesRegex(ValueError,'RECOVERY_INVENTORY'):
            rc.inspect(*self.args)

    def test_incomplete_or_mixed_summary(self):
        claim = rc.reserve(*self.args)
        self.purge()
        for field in self.summary:
            partial = self.summary.copy()
            partial.pop(field)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'INCOMPLETE'):
                claim.finish(partial)
        for changes in (dict(forwardRetryAllowed=True),dict(independent=1),dict(residuals=['unknown']),
                        dict(attemptSha256='f'*64),dict(extra=True),dict(externalActionAuthorized=True)):
            with self.assertRaisesRegex(ValueError,'INCOMPLETE'):
                claim.finish(self.summary|changes)
        self.assertTrue(rc.inspect(*self.args)['cleanupStillRequired'])

    def test_snapshot_and_forward_claim_drift(self):
        with self.assertRaises(ValueError):
            rc.reserve(self.root,'d'*64,self.seal)
        with self.assertRaisesRegex(ValueError,'ATTEMPT'):
            rc.reserve(self.root,self.identity,'f'*64)
        (self.build/'journal.json').unlink()
        with self.assertRaisesRegex(ValueError,'ATTEMPT'):
            rc.reserve(self.root,self.identity,rc.digest(rc.snapshot(self.root.parent)))
        self.assertFalse(self.folder.exists())
        (self.build/'journal.json').touch(mode=0o600)
        claim = rc.reserve(*self.args)
        self.purge()
        (self.state/prior.CLAIM).write_bytes(b'torn')
        with self.assertRaisesRegex(ValueError,'CLAIM_FORMAT'):
            claim.finish(self.summary)

    def test_mixed_seal_and_torn_completion(self):
        claim = rc.reserve(*self.args)
        with self.assertRaisesRegex(ValueError,'RECOVERY_SCOPE'):
            rc.inspect(self.root,self.identity,'a'*64)
        self.purge()
        claim.finish(self.summary)
        (self.folder/prior.DONE).write_bytes(b'partial')
        with self.assertRaisesRegex(ValueError,'CLAIM_FORMAT'):
            rc.inspect(*self.args)


if __name__=='__main__':
    unittest.main()
