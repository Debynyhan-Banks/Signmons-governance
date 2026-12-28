"""Synthetic Git histories only. No operational entry or source changes."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parent))
from operator_history import Snapshot, a
from integrated_records import FINAL, TRIPLE


class History(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='signmons-operator-',dir='/private/tmp')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sid = str(uuid4())
        self.git('init','--template=','-b','synthetic')
        self.review = self.add('README')
        self.setup = a.filename(self.sid,'SESSION','REVIEW')
        self.paths = []

    def git(self,*args):
        env = dict(a.prior.native.ENV,GIT_AUTHOR_NAME='Synthetic',GIT_COMMITTER_NAME='Synthetic',
                   GIT_AUTHOR_EMAIL='test@example.invalid',GIT_COMMITTER_EMAIL='test@example.invalid')
        return subprocess.run(['/usr/bin/git',*args],cwd=self.root,env=env,check=True,
                              capture_output=True,timeout=5).stdout.decode().strip()

    def commit(self):
        self.git('add','-A')
        self.git('commit','-qm','synthetic only')
        self.head = self.git('rev-parse','HEAD')
        return self.head

    def add(self,*names):
        for name in names:
            p = self.root/name
            p.write_bytes(b'{}')
            p.chmod(0o600)
            if name!='README':
                self.paths.append(name)
        return self.commit()

    def snapshot(self):
        return Snapshot(self.root,self.review,self.head,self.paths)

    def test_all_groups_constant_git_calls_and_terminal_read(self):
        first = self.snapshot()
        prior = self.add(self.setup)
        for stage in a.ORDER:
            decision = self.add(*(a.filename(self.sid,stage,k) for k in TRIPLE))
            prior = self.add(*(a.filename(self.sid,stage,k) for k in FINAL[stage]))
        s = self.snapshot()
        self.assertEqual(len(s.line),12)
        self.assertEqual(len(self.paths),27)
        self.assertEqual(s.git_calls,first.git_calls)
        for name in self.paths:
            ref = s.ref(name)
            self.assertEqual(s.read(ref,name,self.review),b'{}')
        self.assertEqual(s.git_calls,first.git_calls)
        last = self.paths[-1]
        self.assertEqual(s.ref(last)['commit'],prior)
        self.assertEqual(s.read(s.ref(last),last,decision),b'{}')
        with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
            s.current(self.sid,'BUILD')
        s.verify()
        self.assertEqual(s.git_calls,9)

    def test_references_and_order(self):
        self.add(self.setup)
        self.add(*(a.filename(self.sid,'renewal',k) for k in TRIPLE))
        s = self.snapshot()
        s.current(self.sid,'renewal')
        with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
            s.current(self.sid,'credential')
        with self.assertRaises(ValueError):
            s.ref('README')
        with self.assertRaises(ValueError):
            s.read(s.ref(self.setup),self.setup,self.head)
        for field,value in [('commit',self.head),('sha256','f'*64),('path',self.paths[1]),('extra',1)]:
            ref = s.ref(self.setup)
            ref[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'REFERENCE'):
                s.read(ref,self.setup,self.review)
        self.assertEqual(s.read(s.ref(self.setup),self.setup,self.review),b'{}')

    def test_bytes_permissions_and_links(self):
        self.add(self.setup)
        s = self.snapshot()
        path = self.root/self.setup
        path.write_bytes(b'[]')
        with self.assertRaises(ValueError):
            s.read(s.ref(self.setup),self.setup,self.review)
        with self.assertRaises(ValueError):
            s.verify()
        path.write_bytes(b'{}')
        path.chmod(0o644)
        with self.assertRaises(ValueError):
            s.verify()
        path.unlink()
        with self.assertRaises(ValueError):
            s.verify()
        path.symlink_to('README')
        with self.assertRaises(ValueError):
            s.verify()
        path.unlink()
        os.link(self.root/'README',path)
        with self.assertRaises(ValueError):
            s.verify()

    def test_replaced_deleted_and_reused(self):
        self.add(self.setup)
        path = self.root/self.setup
        path.write_bytes(b'[]')
        self.commit()
        with self.assertRaisesRegex(ValueError,'IMMUTABLE'):
            self.snapshot()
        path.unlink()
        self.commit()
        with self.assertRaisesRegex(ValueError,'IMMUTABLE'):
            self.snapshot()
        self.paths.clear()
        self.add(self.setup)
        with self.assertRaisesRegex(ValueError,'IMMUTABLE'):
            self.snapshot()

    def test_branch_and_head_drift(self):
        self.add(self.setup)
        s = self.snapshot()
        self.git('switch','-qc','other')
        with self.assertRaisesRegex(ValueError,'BRANCH_DRIFT'):
            s.verify()
        t = self.snapshot()
        self.git('commit','-qm','later','--allow-empty')
        with self.assertRaisesRegex(ValueError,'HEAD_DRIFT'):
            t.verify()
        with self.assertRaisesRegex(ValueError,'HEAD_DRIFT'):
            self.snapshot()

    def test_merge(self):
        self.git('switch','-qc','other')
        self.add(self.setup)
        self.git('switch','-q','synthetic')
        self.git('merge','-q','--no-ff','other','-m','merge')
        self.head = self.git('rev-parse','HEAD')
        (self.root/self.setup).chmod(0o600)
        with self.assertRaisesRegex(ValueError,'ANCESTRY'):
            self.snapshot()

    def test_verify_requires_stored_objects_between_steps(self):
        self.add(self.setup)
        s = self.snapshot()
        for spec in ('HEAD:'+self.setup,self.review+'^{tree}',self.review):
            oid = self.git('rev-parse',spec)
            stored = self.root/'.git'/'objects'/oid[:2]/oid[2:]
            missing = self.root/'.git'/'held-object'
            with self.subTest(spec=spec):
                stored.rename(missing)
                try:
                    with self.assertRaises(ValueError):
                        s.verify()
                finally:
                    missing.rename(stored)
                s.verify()

    def test_replacement_ref(self):
        self.add(self.setup)
        s = self.snapshot()
        self.git('replace',self.head,self.review)
        with self.assertRaisesRegex(ValueError,'REPLACEMENT'):
            s.verify()

    def test_unlisted_missing_dirty_and_wrong_review(self):
        self.add(self.setup)
        for paths in ([], [self.setup]*2, self.paths+['../other'],
                      self.paths+[a.filename(self.sid,'BUILD','RESULT')]):
            with self.subTest(paths=paths),self.assertRaises(ValueError):
                Snapshot(self.root,self.review,self.head,paths)
        with self.assertRaises(ValueError):
            Snapshot(self.root,self.head,self.head,self.paths)
        s = self.snapshot()
        (self.root/self.setup).write_bytes(b'[]')
        self.git('add',self.setup)
        (self.root/self.setup).write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'DIRTY'):
            s.verify()


if __name__=='__main__':
    unittest.main()
