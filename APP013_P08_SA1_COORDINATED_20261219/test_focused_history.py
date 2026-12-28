"""Complete-group Git tests. Every mutation uses a fresh disposable synthetic repo."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parent))
from focused_history import History, a, FINAL, TRIPLE
from operation_state import encode


class Publication(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(
            dir='/private/tmp',prefix='signmons-connected-')))
        self.sid = str(uuid4())
        self.git('init','--template=','-b',a.BRANCH)
        (self.root/'README').write_text('Synthetic only.')
        self.git('add','README')
        self.git('commit','-qm','Synthetic')
        self.review = self.git('rev-parse','HEAD')

    def git(self,*args):
        return subprocess.run(['/usr/bin/git','-c','user.name=Synthetic','-c',
            'user.email=fixture@example.invalid',*args],cwd=self.root,env=a.prior.native.ENV,
            capture_output=True,timeout=5,check=True).stdout.decode().strip()

    def history(self):
        return History(self.root,self.review,self.sid)

    def files(self,name,kinds):
        return {a.filename(self.sid,name,k):encode(dict(synthetic=True,stage=name,kind=k)) for k in kinds}

    def start(self):
        h = self.history()
        h.publish('SESSION',self.files('SESSION',['REVIEW']))
        return h

    def test_full_history_and_last_readback(self):
        h = self.start()
        for n,name in enumerate(a.ORDER):
            decision = h.publish(name,self.files(name,TRIPLE))
            packet = h.packet(name)
            self.assertEqual(packet['stages'][-1],decision)
            self.assertEqual(len(packet['stages']),n+1)
            self.assertEqual(decision['decision']['commit'],h.head)
            before = h.head
            rows = self.files(name,FINAL[name])
            refs = h.publish(name,rows)
            for r in refs.values():
                self.assertEqual(r['commit'],h.head)
                self.assertEqual(h.read(r,r['path'],before),rows[r['path']])
            with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
                h.packet(name)
        self.assertEqual(len(h.line),12)
        self.assertEqual(h.line,self.git('rev-list','--first-parent','HEAD').splitlines())
        h.verify()
        with self.assertRaises(ValueError):
            h.publish(name,rows)
        with self.assertRaises(ValueError):
            History(self.root,h.head,self.sid)
        path = self.root/refs['independent']['path']
        path.write_bytes(b'{}')
        with self.assertRaises(ValueError):
            h.verify()

    def test_groups_and_encoding(self):
        h = self.start()
        name = 'credential'
        rows = self.files(name,TRIPLE)
        path = next(iter(rows))
        for bad in ({}, self.files(name,FINAL[name]), self.files('renewal',TRIPLE),
                    dict(rows,unrelated=b'{}'), rows|{path:b'{}\n'},rows|{path:b'[]'},
                    rows|{path:b'{"a":1,"a":2}'},rows|{path:b'{'},rows|{path:None}):
            with self.subTest(keys=list(bad)),self.assertRaises(ValueError):
                h.publish(name,bad)
        self.assertEqual(h.head,self.git('rev-parse','HEAD'))
        with self.assertRaises(ValueError):
            h.publish('renewal',self.files('renewal',TRIPLE))
        h.publish(name,rows)
        with self.assertRaises(ValueError):
            h.publish(name,rows)

    def test_no_second_writer_and_no_restart(self):
        first,second = self.history(),self.history()
        group = self.files('SESSION',['REVIEW'])
        first.publish('SESSION',group)
        with self.assertRaisesRegex(ValueError,'HEAD_DRIFT'):
            second.publish('SESSION',group)
        with self.assertRaises(ValueError):
            History(self.root,first.head,self.sid)
        with self.assertRaises(ValueError):
            first.current(str(uuid4()),'credential')

    def test_dirty_branch_remote(self):
        h = self.history()
        self.git('switch','-qc','other')
        with self.assertRaisesRegex(ValueError,'HEAD_DRIFT'):
            h.verify()
        self.git('switch','-q',a.BRANCH)
        self.git('remote','add','fixture','/nonexistent')
        with self.assertRaises(ValueError):
            h.verify()
        self.git('remote','remove','fixture')
        (self.root/'extra').write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'DIRTY'):
            h.verify()

    def test_reuse_after_removal(self):
        path = a.filename(self.sid,'BUILD','RESULT')
        (self.root/path).write_bytes(b'{}')
        self.git('add',path)
        self.git('commit','-qm','Synthetic')
        (self.root/path).unlink()
        self.git('add',path)
        self.git('commit','-qm','Synthetic removal')
        with self.assertRaisesRegex(ValueError,'REUSED_SESSION'):
            History(self.root,self.git('rev-parse','HEAD'),self.sid)

    def test_gate_and_mismatch(self):
        with self.assertRaisesRegex(ValueError,'ROOT'):
            History(self.root.parent,self.review,self.sid)
        child = self.root/'signmons-connected-child'
        child.mkdir(mode=0o700)
        with self.assertRaisesRegex(ValueError,'ROOT'):
            History(child,self.review,self.sid)
        child.rmdir()
        with self.assertRaises(ValueError):
            History(self.root,'a'*40,self.sid)
        h = self.start()
        path = a.filename(self.sid,'SESSION','REVIEW')
        ref = h.ref(path)
        with self.assertRaises(ValueError):
            h.read(dict(ref,sha256='a'*64),path,self.review)
        with self.assertRaises(ValueError):
            h.read(ref,path,h.head)
        with self.assertRaises(ValueError):
            h.ref('../README')
        os.chmod(self.root/path,0o644)
        with self.assertRaises(ValueError):
            h.verify()

    def test_committed_blob_required_after_publication(self):
        h = self.start()
        path = a.filename(self.sid,'SESSION','REVIEW')
        oid = self.git('rev-parse','HEAD:'+path)
        obj = self.root/'.git'/'objects'/oid[:2]/oid[2:]
        obj.rename(self.root/'.git'/'held-object')
        with self.assertRaisesRegex(ValueError,'MISSING_OBJECT'):
            h.verify()

    def test_guard_precedes_focused_write(self):
        # A constructor-free stub cannot reach Git or any actual focused file.
        from focused_history import FOCUSED
        stub = History.__new__(History)
        stub.root = FOCUSED
        with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            stub.publish('SESSION',{})

    def test_broken_publication_stops(self):
        h = self.history()
        lock = self.root/'.git'/'index.lock'
        lock.touch()
        with self.assertRaises(ValueError):
            h.publish('SESSION',self.files('SESSION',['REVIEW']))
        lock.unlink()
        with self.assertRaisesRegex(ValueError,'STOPPED'):
            h.verify()


if __name__=='__main__':
    unittest.main()
