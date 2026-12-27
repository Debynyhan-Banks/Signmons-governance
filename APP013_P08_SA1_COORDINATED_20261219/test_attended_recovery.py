"""Private fixtures only. No operator, provider, credential or cleanup execution."""
import concurrent.futures
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import attended_recovery as h

CHILD = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import attended_recovery as h
key=sys.stdin.buffer.read(32)
binding=json.load(sys.stdin.buffer)
folder,root=map(Path,sys.argv[2:4])
try:
    if sys.argv[4]=='forward':
        status=h.reserve(folder,binding,key)['status']
    else:
        status=h.recover(folder,binding,key,root)['status']
except ValueError:
    status='REFUSED'
print(status)
"""


class Recovery(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(TemporaryDirectory())).resolve()
        session,op = str(uuid4()),str(uuid4())
        self.b = dict(name='BUILD',session=session,operationId=op,planSha256='a'*64,
                      expiresNs=time.monotonic_ns()+60_000_000_000)
        self.folder = base/('signmons-attended-'+session)/op
        self.folder.parent.mkdir(mode=0o700)
        self.folder.mkdir(mode=0o700)
        self.root = base/'work'
        self.root.mkdir(mode=0o700)
        self.key = os.urandom(32)
        self.proof = dict(operationId=op,planSha256=self.b['planSha256'])
        self.write('entry.lock',b'')
        self.write('attempt.json',self.proof)
        self.write('result.json',dict(operationId=op,calls=2,independent=False))
        self.write('journal.json',self.proof)
        for index in (1,2):
            self.write(f'call-{index:04d}.json',dict(self.proof,name='owner',cleanup=False))

    def write(self,name,row):
        path = self.root/name
        path.write_bytes(row if isinstance(row,bytes) else h.encode(row))
        path.chmod(0o600)

    def save(self,mode=None):
        return h.save(self.folder,self.b,self.key,self.root,True,mode)

    def recover(self,mode=None):
        return h.recover(self.folder,self.b,self.key,self.root,mode)

    def reserve(self):
        return h.reserve(self.folder,self.b,self.key)

    def append(self):
        self.write('independent-attempt.json',self.proof)
        self.write('independent-result.json',dict(operationId=self.b['operationId'],calls=3,independent=True))
        self.write('call-0003.json',dict(self.proof,name='owner',cleanup=True))

    def fresh(self,mode):
        return subprocess.run([sys.executable,'-IBS','-c',CHILD,str(HERE),str(self.folder),str(self.root),mode],
            input=self.key+h.encode(self.b),check=True,capture_output=True,timeout=15).stdout.decode().strip()

    def test_replacement_process_contenders_and_purge(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for action,expected in [('forward','RESERVED'),('recover','CLEANUP_ONLY')]:
                winners = list(pool.map(self.fresh,[action]*3))
                self.assertCountEqual(winners,[expected,'REFUSED','REFUSED'])
                if action=='forward':
                    self.save()
        for call in (self.reserve,self.save,self.recover):
            with self.assertRaises(ValueError):
                call()
        self.append()
        saved = self.save('PURGE')
        self.assertEqual(self.recover('PURGE')['ledgerSha256'],saved['ledgerSha256'])
        for call in (self.reserve,self.save,self.recover,lambda:self.recover('PURGE'),lambda:self.save('PURGE')):
            with self.assertRaises(ValueError):
                call()
        self.assertTrue((self.root/'result.json').exists())
        (self.folder/'PURGE').unlink()
        with self.assertRaises(ValueError):
            self.recover('PURGE')

    def test_wrong_worker_and_partial_attempt(self):
        self.reserve()
        for exited in (False,1,None):
            with self.assertRaises(ValueError):
                h.save(self.folder,self.b,self.key,self.root,exited)
        with (self.root/'entry.lock').open() as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            with self.assertRaises(ValueError):
                self.save()
        (self.root/'call-0002.json').unlink()
        for call in (self.save,self.recover,self.reserve):
            with self.assertRaises(ValueError):
                call()

    def test_auth_and_expiry(self):
        self.reserve()
        self.save()
        for b,key in ((self.b,bytes(32)),(self.b,os.urandom(32)),(dict(self.b,name='BUILD_QUALIFY'),self.key),
                      (dict(self.b,expiresNs=self.b['expiresNs']+1),self.key)):
            with self.assertRaises(ValueError):
                h.recover(self.folder,b,key,self.root)
        for now in (0,self.b['expiresNs'],self.b['expiresNs']+1):
            with patch.object(h.time,'monotonic_ns',return_value=now),self.assertRaises(ValueError):
                self.recover()
        with patch.object(h.time,'time_ns',return_value=time.time_ns()+4_000_000_000),self.assertRaises(ValueError):
            self.recover()
        target = self.folder/'BUILD_CLOSEOUT.ready'
        raw = target.read_bytes()
        self.assertNotIn(self.key,raw)
        target.write_bytes(raw[:-1]+b'x')
        with self.assertRaises(ValueError):
            self.recover()

    def test_deleted_tail_and_foreign_owner(self):
        self.reserve()
        self.save()
        old = self.root.with_name('previous')
        raw = (self.root/'call-0002.json').read_bytes()
        (self.root/'call-0002.json').unlink()
        with self.assertRaises(ValueError):
            self.recover()
        self.write('call-0002.json',raw)
        self.root.rename(old)
        self.root.mkdir(mode=0o700)
        for path in old.iterdir():
            self.write(path.name,path.read_bytes())
        with self.assertRaises(ValueError):
            self.recover()
        (self.root/'call-0002.json').unlink()
        with self.assertRaises(ValueError):
            self.recover()

    def test_changed_prefix_and_new_forward_call(self):
        self.reserve()
        self.save()
        self.recover()
        self.append()
        for name,cleanup in [('owner',False),('submit',True),('owner_refresh',True),('upload',True)]:
            self.write('call-0003.json',dict(self.proof,name=name,cleanup=cleanup))
            with self.assertRaises(ValueError):
                self.save('PURGE')
        self.append()
        self.write('call-0001.json',dict(self.proof,name='owner',cleanup=False,modified=True))
        with self.assertRaises(ValueError):
            self.save('PURGE')

    def test_recreated_directory_and_deleted_claim(self):
        self.reserve()
        self.folder.rename(self.folder.with_name('previous'))
        self.folder.mkdir(mode=0o700)
        with self.assertRaises(ValueError):
            self.reserve()

    def test_private_and_scope(self):
        self.reserve()
        (self.root/'result.json').chmod(0o644)
        with self.assertRaises(ValueError):
            self.save()
        (self.root/'result.json').chmod(0o600)
        self.write('attempt.json',dict(self.proof,planSha256='b'*64))
        with self.assertRaises(ValueError):
            self.save()
        (self.root/'attempt.json').unlink()
        (self.root/'attempt.json').symlink_to('journal.json')
        with self.assertRaises(ValueError):
            self.save()

    def test_qualification_no_independent_phase(self):
        self.b['name'] = 'BUILD_QUALIFY'
        self.reserve()
        with self.assertRaises(ValueError):
            self.save('BUILD_CLOSEOUT')
        self.save()
        self.assertEqual(self.recover()['mode'],'PURGE')
        with self.assertRaises(ValueError):
            self.recover()

    def test_renewal_attempt_and_result_require_exact_decision(self):
        self.b.update(name='renewal',scopeSha256=self.b.pop('planSha256'),decisionCommit='b'*40,
                      decisionSha256='d'*64,entry=dict(first='fixture'))
        for name in ('call-0001.json','call-0002.json','journal.json'):
            (self.root/name).unlink()
        proof = {k:self.b[k] for k in ('operationId','scopeSha256','decisionCommit','decisionSha256','entry')}
        self.reserve()
        for record in ('attempt.json','result.json'):
            for field in ('decisionCommit','scopeSha256','decisionSha256','entry'):
                self.write('attempt.json',proof)
                self.write('result.json',proof)
                self.write(record,proof|{field:None})
                reason = 'ATTEMPT_BINDING' if (record,field)==('attempt.json','scopeSha256') else 'ACCESS_DECISION'
                with self.assertRaisesRegex(ValueError,reason):
                    self.save()
        self.write('result.json',proof)
        self.save()
        self.assertEqual(self.recover()['mode'],'PURGE')

    def test_access_purge_and_missing_reservation(self):
        self.b.update(name='credential',scopeSha256=self.b.pop('planSha256'))
        for name in ('call-0001.json','call-0002.json','journal.json'):
            (self.root/name).unlink()
        proof = dict(operationId=self.b['operationId'],scopeSha256='a'*64)
        self.write('attempt.json',proof)
        self.write('result.json',dict(proof,cacheReserved=1))
        self.reserve()
        with self.assertRaises(ValueError):
            self.save()
        self.write('cache-reservation.json',proof)
        self.save()
        self.assertEqual(self.recover()['mode'],'PURGE')
