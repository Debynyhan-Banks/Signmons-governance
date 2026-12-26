"""Reject commit drift and substitution before dispatching any proof worker."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import candidate_review as review
from review_controls import digest, _reader, SA1


class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(review.OUT.read_bytes())
        cls.pins = cls.record['candidateFiles']
        cls.read = staticmethod(_reader(review.ROOT,review.COMMIT))
        cls.files = {name:cls.read(review.TREE+name) for name in cls.pins}
        cls.history = json.loads((review.HERE/'integrated_review.json').read_bytes())['review']

    def test_exact_commit(self):
        files,counts,tools = review.committed(self.read,self.pins)
        self.assertEqual(files,self.files)
        self.assertEqual(counts,self.record['links'])
        self.assertEqual(tools,self.record['tools'])
        self.assertEqual(digest(self.pins),self.history['projectionSha256'])
        self.assertEqual(review.check_sources(self.read,files,self.history,self.record),
                         self.record['sourceLocations'])
        self.assertEqual(sum(k!=v for k,v in self.record['sourceLocations'].items()),7)

    def test_git_inventory(self):
        paths = [review.PREFIX+k for k in review.TOOLS]+[review.TREE+k for k in self.pins]
        rows = [b'100644 blob '+b'0'*40+b'\t'+k.encode()+b'\0' for k in paths]
        original = b''.join(rows)
        review.inventory(original,self.pins)
        for altered in (original+rows[0],b''.join(rows[1:]),original.replace(b'100644',b'100755',1),
                        original.replace(b'100644',b'120000',1),original+b'160000 commit a\textra\0'):
            with self.assertRaisesRegex(ValueError,'GIT_ENTRY|GIT_INCOMPLETE'):
                review.inventory(altered,self.pins)

    def test_historical_commit_refused(self):
        with patch.object(review,'COMMIT','b127e25ae42586da33ac0c5600edb32e1e34499c'), \
                self.assertRaisesRegex(ValueError,'GIT_INCOMPLETE'):
            review.committed(self.read,self.pins)

    def test_historical_substitution(self):
        for name,location in self.record['sourceLocations'].items():
            if name==location:
                continue
            def stale(key):
                return self.read(name if key==location else key)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError,'SOURCE_LINK'):
                review.check_sources(stale,self.files,self.history,self.record)

    def test_unchanged_binding_and_application(self):
        for target,reason in ((SA1+'release-binding.json','SOURCE_LINK'),('Dockerfile','APP_SOURCE')):
            def changed(name):
                return self.read(name)+(b'x' if name==target else b'')
            with self.assertRaisesRegex(ValueError,reason):
                review.check_sources(changed,self.files,self.history,self.record)

    def test_reject_checkout_before_copy(self):
        with patch.object(Path,'write_bytes',side_effect=AssertionError):
            for root in (review.ROOT,review.HERE,review.HERE.parent):
                with self.assertRaisesRegex(ValueError,'PRIVATE_ROOT'):
                    review.stage(root,self.files,self.record['sourceLocations'],self.read)

    def test_mirror_substitution(self):
        with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
            root = Path(tmp).resolve()/'signmons-continuous-candidate'
            root.mkdir(mode=0o700)
            locations = self.record['sourceLocations']
            with self.assertRaisesRegex(ValueError,'STAGE_INPUT'):
                review.stage(root,self.files,dict(locations,extra='wrong'),self.read)
            for name,raw in self.files.items():
                dest = root/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(raw)
            outside = root/'control'
            outside.write_bytes(b'unchanged')
            target = root/SA1/'build.py'
            target.unlink()
            target.symlink_to(outside)
            with self.assertRaisesRegex(ValueError,'DESTINATION'):
                review.stage(root,self.files,locations,self.read)
            self.assertEqual(outside.read_bytes(),b'unchanged')
            with self.assertRaisesRegex(ValueError,'PARSER'):
                review.snapshot(root,self.read,self.files)

    def test_hold_and_nonreuse(self):
        for key in ('session','decision','toolCommit','operationalSourceCommit','liveMeasurements'):
            self.assertIsNone(self.record[key])
        for key in ('externalActionAuthorized','liveOperatorInstalled','historicalApprovalReusable',
                    'automaticRetryAllowed','providerCleanupVerified'):
            self.assertIs(self.record[key],False)
        self.assertEqual(self.record['release'],'DISABLED')
        self.assertEqual(self.record['authentication'],'AUTH_OUTCOME_UNKNOWN')
        self.assertFalse(self.record['syntheticNative']['openingVerified'])
        self.assertEqual(self.record['providerCalls'],0)
        self.assertEqual(self.record['approvedSpendUsd'],0)

    def test_cli(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--install'],['--live'],['--check','--retry']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)


if __name__=='__main__':
    unittest.main()
