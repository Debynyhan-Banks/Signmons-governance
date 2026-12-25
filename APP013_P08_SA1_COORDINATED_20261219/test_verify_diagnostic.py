"""Offline checks of the paired review entry point, with no SDK or launcher imports."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import verify_diagnostic as review


class DiagnosticReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = Path(os.environ.get('SIGNMONS_BACKEND_REPO',
                                          review.HERE.parents[1] / 'backend')).resolve()

    def test_review_does_not_check_installed_sdk_or_grant_authority(self):
        with patch.object(review, 'installed_file', side_effect=AssertionError):
            result = review.verify(self.backend)
        self.assertEqual(result['release'], 'DISABLED')
        self.assertIs(result['externalActionAuthorized'], False)
        self.assertIs(result['installedMacFilesChecked'], False)

    def test_rewritten_results_or_missing_package_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.json'
            path.write_bytes(review.RESULTS.read_bytes().replace(b'DISABLED', b'PREPARED'))
            with patch.object(review, 'RESULTS', path), self.assertRaisesRegex(ValueError, 'EVIDENCE_DRIFT'):
                review.verify(self.backend)
        reader = review.controls._reader

        def missing(root, revision):
            original = reader(root, revision)
            def read(name):
                if name == review.PREFIX + 'review.json':
                    raise FileNotFoundError
                return original(name)
            return read

        with patch.object(review.controls, '_reader', missing), self.assertRaises(FileNotFoundError):
            review.verify(self.backend)

    def test_mac_mode_refuses_other_runtimes_before_access(self):
        with patch.object(review, 'installed_file', side_effect=AssertionError):
            for platform, version in [('linux', (3, 14, 2)), ('darwin', (3, 14, 1))]:
                with patch.object(sys, 'platform', platform), patch.object(sys, 'version_info', version), \
                        self.assertRaisesRegex(ValueError, 'MAC_PYTHON_REQUIRED'):
                    review.check_mac(self.backend, {})

    def test_installation_digest_and_path_containment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / 'install'
            root.mkdir()
            path = root / 'fixture'
            path.write_bytes(b'fixture')
            expected = review.digest(b'fixture')
            review.installed_file(path, root, expected)
            with self.assertRaisesRegex(ValueError, 'INSTALLED_FILE_DRIFT'):
                review.installed_file(path, root, '0' * 64)
            other = root.parent / 'foreign'
            other.write_bytes(b'fixture')
            link = root / 'link'
            link.symlink_to(other)
            with self.assertRaisesRegex(ValueError, 'INSTALL_PATH'):
                review.installed_file(link, root, expected)


if __name__ == '__main__':
    unittest.main()
