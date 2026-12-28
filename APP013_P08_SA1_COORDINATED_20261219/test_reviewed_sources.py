"""Source and lineage regressions against disposable, offline Git histories."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reviewed_sources as r
from focused_history import GROUPS
from operation_state import encode


class Sources(unittest.TestCase):
    def git(self,*args):
        return subprocess.run(['/usr/bin/git','-c','user.name=Synthetic','-c','user.email=test@example.invalid',
            *args],cwd=self.root,env=r.a.prior.native.ENV,capture_output=True,timeout=5,check=True).stdout.decode().strip()

    def commit(self):
        self.git('add','-A')
        self.git('commit','-qm','Synthetic only')
        return self.git('rev-parse','HEAD')

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(dir='/private/tmp')))
        self.here = self.root/r.HERE.name
        self.here.mkdir()
        self.git('init','--template=','-b',r.a.BRANCH)
        self.tracking = 'refs/remotes/origin/'+r.a.BRANCH
        self.changed = 'supervised_entry.py'
        original = (r.DELTA-r.NEW-r.ADDED) | {'operational_access.py','untouched.py','prior.json'}
        for name in original:
            (self.here/name).write_bytes(b'{}')
        self.original = self.commit()
        self.activation = self.here/r.ACTIVATION
        self.old = self.manifest(self.activation,self.original,
                                 r.NEW|{self.changed,'operational_access.py'})
        self.base = self.commit()
        self.path = self.here/r.OUTPUT.name
        self.data = self.manifest(self.path,self.base,r.DELTA)
        self.review = self.commit()
        self.git('update-ref',self.tracking,self.review)
        self.sid = str(uuid4())

        # Isolate the synthetic ancestry and pins from the operational module.
        spec = importlib.util.spec_from_file_location('isolated_sources',r.__file__)
        self.reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.reader)
        self.reader.HERE,self.reader.BASE,self.reader.ORIGINAL = self.here,self.base,self.original
        self.reader.ACTIVATION_SHA = r.digest(self.activation.read_bytes())

    def manifest(self,path,parent,names):
        data = dict(base=parent,modules={})
        for name in names:
            raw = ('# '+path.name+' '+name+'\n').encode()
            (self.here/name).write_bytes(raw)
            data['modules'][name] = r.digest(raw)
        path.write_bytes(encode(data))
        return data

    def expected(self):
        return dict(base=self.base,modules=self.old['modules']|self.data['modules'])

    def verify(self,initial=False):
        return self.reader._verify(self.here,self.base,self.review,initial)

    def add(self,i,sid=None,subset=None):
        name,kinds = GROUPS[i]
        for kind in kinds[:subset]:
            (self.root/r.a.filename(sid or self.sid,name,kind)).write_bytes(b'{"synthetic":true}')
        self.commit()

    def test_exact_sources_and_complete_line(self):
        self.assertEqual(self.verify(True),self.expected())
        for i in range(len(GROUPS)):
            self.add(i)
            self.assertEqual(self.verify(),self.expected())
        with self.assertRaises(ValueError):
            self.verify(True)
        path = self.root/r.a.filename(self.sid,'BUILD','RESULT')
        path.write_bytes(b'{}')
        self.commit()
        with self.assertRaises(ValueError):
            self.verify()

    def test_historical_and_candidate_must_both_match(self):
        fixture = self.reader
        self.assertEqual(fixture.candidate(),self.expected())
        for name in ('supervised_entry.py','supervised_native.py','operational_access.py'):
            self.assertEqual(fixture.historical(name),b'{}')
            self.assertEqual(fixture.compare(name),(self.here/name).read_bytes())
            raw = (self.here/name).read_bytes()
            (self.here/name).write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'ACTIVATION_HASH'):
                fixture.historical(name)
            (self.here/name).write_bytes(raw)
        with self.assertRaises(ValueError):
            fixture.historical('prior.json')

    def test_original_manifest_is_byte_pinned(self):
        self.activation.write_bytes(encode(self.old)+b'\n')
        for check in (self.reader.candidate,lambda:self.reader.historical(self.changed)):
            with self.assertRaisesRegex(ValueError,'ACTIVATION_PIN'):
                check()

    def test_replaced_prior_source_must_match_prior_manifest(self):
        # The second manifest and working bytes match even when the first version did not.
        self.git('switch','-qc','prior-drift',self.base)
        (self.here/self.changed).write_bytes(b'# altered before correction')
        other = self.commit()
        self.git('switch','-q',r.a.BRANCH)
        self.path.write_bytes(encode(dict(self.data,base=other)))
        with self.assertRaisesRegex(ValueError,'PRIOR_HASH'):
            self.reader._candidate(self.here,other)

    def test_prior_unlisted_change(self):
        self.git('switch','-qc','prior-extra',self.base)
        (self.here/'untouched.py').write_bytes(b'# hidden extra change')
        other = self.commit()
        with self.assertRaisesRegex(ValueError,'PRIOR_DELTA'):
            self.reader._prior(self.here,other,self.old['modules'])

    def test_skipped_review_extra_parent_and_wrong_ancestor(self):
        tree = self.git('rev-parse','HEAD^{tree}')
        self.reader.ORIGINAL = self.base
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.verify()
        self.reader.ORIGINAL = self.original
        for parents in (('-p',self.original),('-p',self.base,'-p',self.original),('-p',self.review)):
            other = self.git('commit-tree',tree,*parents,'-m','Different ancestry')
            self.git('update-ref',self.tracking,other)
            self.git('update-ref','HEAD',other)
            with self.subTest(parents=parents),self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
                self.reader._verify(self.here,self.base,other,True)

    def test_invalid_record_mode(self):
        path = self.root/r.a.filename(self.sid,'SESSION','REVIEW')
        path.write_bytes(b'{}')
        path.chmod(0o755)
        self.commit()
        with self.assertRaisesRegex(ValueError,'RECORD_ADDITION'):
            self.verify()

    def test_bad_groups(self):
        self.add(0)
        self.add(1,subset=2)
        with self.assertRaisesRegex(ValueError,'RECORD_GROUP'):
            self.verify()

    def test_cross_session_and_extra_files(self):
        self.add(0)
        self.add(1,str(uuid4()))
        with self.assertRaises(ValueError):
            self.verify()
        (self.root/'other.md').write_bytes(b'added')
        self.commit()
        with self.assertRaises(ValueError):
            self.verify()

    def test_dirt_branch_and_tracking(self):
        dirty = self.root/'other.md'
        dirty.touch()
        with self.assertRaises(ValueError):
            self.verify()
        dirty.unlink()
        self.git('switch','-qc','other')
        with self.assertRaises(ValueError):
            self.verify()
        self.git('switch','-q',r.a.BRANCH)
        self.git('update-ref',self.tracking,self.base)
        with self.assertRaises(ValueError):
            self.verify()
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.reader._verify(self.here,self.base,self.base,False)

    def test_unmanifested_and_historical_changes(self):
        for name in ('prior.json','untouched.py',self.changed,'reviewed_sources.py',
                     'operational_access.py','build_reserve.py','extra.json','extra.py'):
            path = self.here/name
            old = path.read_bytes() if path.exists() else None
            path.write_bytes(b'{"altered":true}')
            with self.subTest(name=name),self.assertRaises(ValueError):
                self.reader.candidate()
            if old is None:
                path.unlink()
            else:
                path.write_bytes(old)
        (self.here/'prior.json').unlink()
        with self.assertRaises(ValueError):
            self.reader.candidate()

    def test_incomplete_extra_duplicate_and_wrong_digest(self):
        pins = self.data['modules']
        for key in pins:
            self.path.write_bytes(encode(dict(self.data,modules={k:v for k,v in pins.items() if k!=key})))
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.reader.candidate()
        for raw in (encode(dict(self.data,modules=pins|{'untouched.py':r.digest(b'{}')})),
                    encode(dict(self.data,modules=pins|{self.changed:'0'*64})),
                    encode(dict(self.data,base=self.review)),
                    b'{"modules":{},'+encode(self.data)[1:]):
            self.path.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.reader.candidate()

    def test_local_candidate_cannot_substitute_for_review(self):
        path = self.here/self.changed
        path.write_bytes(b'# changed again')
        self.data['modules'][self.changed] = r.digest(path.read_bytes())
        self.path.write_bytes(encode(self.data))
        self.assertEqual(self.reader.candidate(),self.expected())
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            self.reader._candidate(self.here,self.base,self.review)


if __name__=='__main__':
    unittest.main()
