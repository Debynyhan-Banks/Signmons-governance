"""Checks use the retained local staging checkout without writing to it."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_inputs as inputs


class SourceInputs(unittest.TestCase):
    def test_exact_native_fields(self):
        result = inputs.verify(inputs.STAGE,inputs.REVISION)
        rows = result['sourceInputs']
        self.assertEqual(len(rows['renewal']['sourceFiles']),31)
        self.assertEqual(rows['renewal']['sourceCommit'],inputs.REVISION)
        for stage in ('BUILD_QUALIFY','BUILD'):
            self.assertEqual(rows[stage]['toolCommit'],inputs.REVISION)
            self.assertEqual(rows[stage]['sourceCommit'],'572bb3bc1f813c4428f68cda0534e260ca8eb3ef')
            self.assertEqual(len(rows[stage]['dependencyManifests']),2)
        self.assertEqual(result['sourceInputsSha256'],inputs.digest(rows))
        self.assertEqual(result['historical']['toolCommit'],inputs.PRIOR)
        self.assertEqual(len(result['historical']['renewalDifferences']),5)
        self.assertFalse(result['historical']['reusable'])
        self.assertFalse(result['externalActionAuthorized'])
        self.assertFalse(result['liveOperatorInstalled'])
        self.assertEqual(result['release'],'DISABLED')

    def test_wrong_revision_or_root(self):
        for root,revision in ((inputs.STAGE,inputs.PRIOR),(inputs.STAGE.parent/inputs.OLD,inputs.REVISION)):
            with self.assertRaisesRegex(ValueError,'STAGE_PATH'):
                inputs.verify(root,revision)

    def test_reject_mixed_pins(self):
        reader = inputs._reader
        for path,reason in ((inputs.SA1+'build.py','RENEWAL'),
                            (inputs.APP+'p08-native-entry-local-20261101/source/source-manifest.json','DEPENDENCIES'),
                            (inputs.R11+'OPERATOR_TEMPLATE_20261221.py.txt','HISTORY'),
                            (inputs.HERE.name+'/local_package_results.json','REVIEW')):
            def altered(root,revision):
                read = reader(root,revision)
                return lambda name:read(name)+(b' ' if name==path else b'')
            with self.subTest(path=path),patch.object(inputs,'_reader',altered), \
                    self.assertRaisesRegex(ValueError,reason):
                inputs.verify(inputs.STAGE,inputs.REVISION)


if __name__=='__main__':
    unittest.main()
