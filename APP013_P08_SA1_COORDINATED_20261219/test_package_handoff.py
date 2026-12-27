"""Private synthetic envelope and replacement-process tests. No connected calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import package_handoff as handoff

# Exercise storage independently of the real stopped-attempt validator. The
# package entry also uses the exact captured input and its unmodified validator.
CHILD = """import sys,time
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import package_handoff as h
h._check=lambda *args:None
root=Path(sys.argv[2])
key=sys.stdin.buffer.read(32)
if sys.argv[3]=='save':
    h.save(root,'1'*64,b'fixture',key,time.monotonic_ns()+30_000_000_000)
else:
    try:
        assert h.load(root,'1'*64,key)==b'fixture'
    except ValueError:
        print('refused')
    else:
        print('consumed')
"""


class Envelope(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix='signmons-candidate-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()/'signmons-continuous-candidate'
        self.root.mkdir(mode=0o700)
        self.folder = self.root.parent/handoff.FOLDER
        self.file = self.folder/'envelope'
        self.identity,self.key = '1'*64,os.urandom(32)
        self.payload = b'fixture'
        self.expires = time.monotonic_ns()+30_000_000_000

    def save(self):
        handoff.save(self.root,self.identity,self.payload,self.key,self.expires)

    def load(self):
        return handoff.load(self.root,self.identity,self.key)

    def test_wrong_input_and_missing_attempt(self):
        for raw in (b'bad',b'[]',b'{}',json.dumps([{}, {}, '2'*64, {}, {}, '0'*64]).encode()):
            with self.assertRaisesRegex(ValueError,'HANDOFF_INPUT'):
                handoff._check(self.root,self.identity,raw)
        for key in (b'',b'1'*31,bytes(32),bytearray(self.key)):
            with self.assertRaisesRegex(ValueError,'HANDOFF_KEY'):
                handoff.save(self.root,self.identity,self.payload,key,self.expires)
        self.assertFalse(self.folder.exists())
        with self.assertRaisesRegex(ValueError,'HANDOFF_INPUT'):
            self.save()
        with self.assertRaisesRegex(ValueError,'HANDOFF_CONSUMED'):
            self.save()

    @patch.object(handoff,'_check',return_value=None)
    def test_attempt_binding_tamper_and_consumption(self,_):
        self.save()
        original = self.file.read_bytes()
        self.assertNotIn(self.key,original)
        for index in (0,35,46,-1):
            changed = bytearray(original)
            changed[index] ^= 1
            self.file.write_bytes(changed)
            with self.assertRaisesRegex(ValueError,'HANDOFF_AUTH'):
                self.load()
        self.file.write_bytes(original)
        for identity,key in ((self.identity,os.urandom(32)),('2'*64,self.key)):
            with self.assertRaisesRegex(ValueError,'HANDOFF_AUTH'):
                handoff.load(self.root,identity,key)
        self.assertEqual(self.load(),self.payload)
        self.assertEqual(list(self.folder.iterdir()),[self.folder/'consumed'])
        for action in (self.save,self.load):
            with self.assertRaisesRegex(ValueError,'HANDOFF_CONSUMED'):
                action()

    @patch.object(handoff,'_check',return_value=None)
    def test_bad_deadlines_and_reversed_clock(self,_):
        for expiry in (True,-1,0,1.1,2**63):
            with self.assertRaisesRegex(ValueError,'HANDOFF_EXPIRED'):
                handoff.save(self.root,self.identity,self.payload,self.key,expiry)
        self.save()
        for now in (0,self.expires,self.expires+1):
            with patch.object(handoff.time,'monotonic_ns',return_value=now),self.assertRaisesRegex(
                    ValueError,'HANDOFF_EXPIRED'):
                self.load()

    @patch.object(handoff,'_check',return_value=None)
    def test_private_path_and_drift(self,_):
        self.save()
        self.file.chmod(0o644)
        with self.assertRaisesRegex(ValueError,'HANDOFF_FILE'):
            self.load()
        self.file.chmod(0o600)
        link = self.folder/'duplicate'
        link.hardlink_to(self.file)
        with self.assertRaisesRegex(ValueError,'HANDOFF_FILE'):
            self.load()
        self.file.unlink()
        self.file.symlink_to(link)
        with self.assertRaisesRegex(ValueError,'HANDOFF_IO'):
            self.load()

    def test_replacement_process_single_winner(self):
        command = [sys.executable,'-IB','-c',CHILD,str(HERE),str(self.root)]
        subprocess.run(command+['save'],input=self.key,check=True,timeout=20)
        workers = [subprocess.Popen(command+['load'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
                   for _ in range(2)]
        for worker in workers:
            worker.stdin.write(self.key)
            worker.stdin.flush()
        outputs = [w.communicate(timeout=20)[0].strip() for w in workers]
        self.assertEqual([w.returncode for w in workers],[0,0])
        self.assertCountEqual(outputs,[b'consumed',b'refused'])


if __name__=='__main__':
    unittest.main()
