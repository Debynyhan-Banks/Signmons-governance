"""Read-only staging checks. Negative cases never edit the retained checkout."""
from pathlib import Path
import sys
import os
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_native as native
from review_controls import _reader


class NativeTests(unittest.TestCase):
    def test_unmodified_sources(self):
        result = native.verify(native.ROOT,native.COMMIT)
        self.assertEqual(result['status'],'VERIFIED', result['firstRefusal'])
        self.assertIsNone(result['firstRefusal'])
        self.assertEqual(result['validators'],['contract.verify_local','authority.verify_sources',
            'qualification.model.verify_local_manifest','qualification.model.verify_locked_sources'])
        self.assertEqual(result['committedFiles'],52)
        self.assertEqual(result['sourcePinsSha256'],'c5392ecadcb2174f38e579ec3db09e39288a99b7ccfaf82f8375e9e211ab95b0')
        self.assertEqual(result['restorationFiles'],20)
        self.assertEqual(result['release'],'DISABLED')
        self.assertIs(result['externalActionAuthorized'],False)

    def test_checkout_identity(self):
        with self.assertRaisesRegex(ValueError,'STAGE_PATH'):
            native.verify(native.BACKEND,native.COMMIT)
        with self.assertRaisesRegex(ValueError,'STAGE_COMMIT'):
            native.verify(native.ROOT,native.PARENT)
        with patch.object(native,'TREE','0'*40), self.assertRaisesRegex(ValueError,'STAGE_TREE'):
            native.verify(native.ROOT,native.COMMIT)
        with patch.object(native,'_git',side_effect=[
                f'{native.COMMIT} {native.PARENT} {native.TREE}'.encode(),b'',b'drift'
                ]), self.assertRaisesRegex(ValueError,'STAGE_DRIFT'):
            native.verify(native.ROOT,native.COMMIT)

    def test_drift(self):
        read = _reader(native.ROOT,native.COMMIT)
        for target in (native.SA1+'build.py',native.SA1+'release-binding.json',
                       native.APP+native.NATIVE+native.MANIFEST,native.APP+native.QUAL+native.MANIFEST):
            def altered(name):
                return read(name)+(b' ' if name==target else b'')
            with self.subTest(target=target), self.assertRaisesRegex(ValueError,'BUILD_COMMITTED_SOURCE'):
                native._sources(altered)

    def test_offline_guard(self):
        for event in ('socket.connect','subprocess.Popen','sqlite3.connect','os.system'):
            with self.assertRaisesRegex(RuntimeError,'OFFLINE'):
                native._offline(event,())
        with self.assertRaisesRegex(RuntimeError,'SOURCE_ONLY'):
            native._offline('open',(str(native.BACKEND/'outside-lock'),'r',os.O_RDONLY))
        with self.assertRaisesRegex(RuntimeError,'SOURCE_ONLY'):
            native._offline('open',(str(native.ROOT/native.APP/'../../../outside'),'r',os.O_RDONLY))
        for path in (native.ROOT/native.SA1/'contract.py',next(iter(native._locks()))):
            native._offline('open',(str(path),'r',os.O_RDONLY))
            for flag in (os.O_WRONLY,os.O_RDWR,os.O_CREAT,os.O_TRUNC,os.O_APPEND):
                with self.subTest(flag=flag),self.assertRaisesRegex(RuntimeError,'SOURCE_ONLY'):
                    native._offline('open',(str(path),None,flag))


if __name__=='__main__':
    unittest.main()
