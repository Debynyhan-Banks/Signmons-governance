"""Verify the patch against real committed inputs, without moving any ref."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import local_package as package


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        record = json.loads((package.HERE/'candidate_results.json').read_bytes())
        read = package._reader(package.candidate.ROOT,package.candidate.COMMIT)
        cls.files = {name:read(package.candidate.TREE+name) for name in record['candidateFiles']}
        cls.patch = package.render(read,cls.files)

    def test_exact_tree(self):
        self.assertEqual(self.patch.count(b'diff --git '),14)
        self.assertEqual(package.projected_tree(self.patch,self.files),
                         '5d1b04d950771a3c78ced98f30dd4de8d0fd5d54')

    def test_missing_path_or_changed_bytes(self):
        other = self.files.copy()
        name = next(iter(other))
        other[name] += b'\n'
        with self.assertRaisesRegex(ValueError,'PATCH_BYTES'):
            package.projected_tree(self.patch,other)
        del other[name]
        with self.assertRaisesRegex(ValueError,'PATCH_SCOPE'):
            package.projected_tree(self.patch,other)
        with self.assertRaises(subprocess.CalledProcessError):
            package.projected_tree(self.patch[:80],self.files)

    def test_no_launch_or_install_mode(self):
        for opt in ([],['--install'],['--launch'],['--patch','../bad']):
            with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                package.main(opt)


if __name__=='__main__':
    unittest.main()
