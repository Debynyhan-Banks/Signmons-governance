"""Only test setup uses the historical local Git fixture. Dispatch checks use the mirror."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import advance_review
import bound_sources as source
import candidate_review as review
from review_controls import _reader, SA1


class SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory(prefix='signmons-candidate-')
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()/'signmons-continuous-candidate'
        cls.root.mkdir(mode=0o700)
        cls.record = json.loads(review.OUT.read_bytes())
        read = _reader(review.ROOT, review.COMMIT)
        files = {key:read(review.TREE+key) for key in cls.record['candidateFiles']}
        advance_review.prepare_archive(cls.root, json.loads(advance_review.PACKET.read_bytes()))
        review.stage(cls.root, files, cls.record['sourceLocations'], read)
        cls.pins = review.snapshot(cls.root, read, files)

    def verify(self):
        return source.verify(self.root, self.record, self.pins)

    def test_repeated_local_checks(self):
        with patch('subprocess.Popen', side_effect=AssertionError), TemporaryDirectory(dir=self.root):
            self.assertEqual(self.verify(), '19488eb3916c0e6415f15cc1292788b2e984025fa5270d1e4a7391e7f93f6815')
            self.assertEqual(self.verify(), source.verify(self.root, self.record, dict(reversed(self.pins.items()))))

    def test_record(self):
        for key, value in dict(candidateCommit='0'*40, toolCommit=source.COMMIT, session={},
                               externalActionAuthorized=True, release='ENABLED', decision=True,
                               approvedSpendUsd=False, unknown=None, continuous={}).items():
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'CANDIDATE_RECORD'):
                source.verify(self.root, self.record | {key:value}, self.pins)
        for group in ('candidateFiles','sourceLocations'):
            for key in self.record[group]:
                changed = self.record[group] | {key:'../outside'}
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'CANDIDATE_RECORD'):
                    source.verify(self.root, self.record | {group:changed}, self.pins)

    def test_untrusted_inventory(self):
        missing = self.pins.copy()
        del missing[source.RELEASE]
        for pins in (missing, dict(self.pins,extra='x'), self.pins | {source.RELEASE:'0'*64}):
            with self.assertRaisesRegex(ValueError, 'MIRROR'):
                source.verify(self.root, self.record, pins)

    def test_drift_between_dispatches(self):
        for name in (source.RELEASE, SA1+'build.py', SA1+'launch.py',
                     'dist/tenants/organization-profile.js'):
            path = self.root/name
            original = path.read_bytes()
            try:
                path.write_bytes(original+b' ')
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'SOURCE_PIN'):
                    self.verify()
            finally:
                path.write_bytes(original)
        self.verify()

    def test_substitution(self):
        path = self.root/SA1/'build.py'
        for target in (path, path.parent):
            moved = self.root/'duplicate'
            target.rename(moved)
            try:
                target.symlink_to(moved)
                with self.assertRaisesRegex(ValueError, 'SOURCE_TYPE'):
                    self.verify()
            finally:
                target.unlink()
                moved.rename(target)
        extra = self.root/'extra'
        os.link(path, extra)
        try:
            with self.assertRaisesRegex(ValueError, 'SOURCE_TYPE'):
                self.verify()
        finally:
            extra.unlink()
        with TemporaryDirectory(dir=path.parent), self.assertRaisesRegex(ValueError, 'SOURCE_INVENTORY'):
            self.verify()
        for target in (path, self.root):
            mode = target.stat().st_mode & 0o777
            try:
                target.chmod(0o755)
                with self.assertRaises(ValueError):
                    self.verify()
            finally:
                target.chmod(mode)
        self.verify()


if __name__ == '__main__':
    unittest.main()
