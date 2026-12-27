"""Integration checks for the retained disabled staging worktree."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_review as stage


class StageReview(unittest.TestCase):
    def test_hold(self):
        result = stage.report()
        self.assertFalse(result['nativeAdmissionVerified'])
        self.assertFalse(result['operatorInvoked'])
        self.assertEqual(result['release'],'DISABLED')
        self.assertEqual(result['patch']['replacements'],14)
        self.assertEqual(result['nativeSources']['status'],'VERIFIED')
        self.assertEqual(result['sourceInputs']['BUILD']['toolCommit'],result['revision']['commit'])
        self.assertNotEqual(result['revision']['commit'],result['sourceInputs']['BUILD']['sourceCommit'])

    def test_reject_unreviewed_commit_and_extra_path(self):
        with patch.object(stage,'STAMP','0 +0000'),self.assertRaisesRegex(ValueError,'COMMIT_METADATA'):
            stage.revision(stage.inputs.TREE,stage.inputs.BASE)
        with patch.object(stage.native,'_git',return_value=b'M\0outside\0'),self.assertRaisesRegex(
                ValueError,'PATCH_SCOPE'):
            stage.check_patch(lambda name:(stage.HERE/name).read_bytes(),None)

    def test_no_launch_or_change(self):
        for args in ([],['--run'],['--install'],['--check','other']):
            with self.assertRaisesRegex(ValueError,'LOCAL_ONLY'):
                stage.main(args)
        with patch.object(stage.native,'verify',return_value=dict(status='REFUSED',firstRefusal='SOURCE_DRIFT')), \
                self.assertRaisesRegex(ValueError,'SOURCE_DRIFT'):
            stage.report()


if __name__=='__main__':
    unittest.main()
