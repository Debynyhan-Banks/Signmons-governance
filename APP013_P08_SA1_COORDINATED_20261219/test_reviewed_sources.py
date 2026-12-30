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
        original = (r.DELTA-r.NEW-r.ADDED) | {
            'operational_access.py','operational_renewal.py','activation_package.py','untouched.py','prior.json'}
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

    def legacy_candidate(self):
        return self.reader._candidate(self.here,self.base)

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
        self.assertEqual(self.legacy_candidate(),self.expected())
        for name in ('supervised_entry.py','supervised_native.py','operational_access.py'):
            self.assertEqual(fixture._historical(name,False),b'{}')
            self.assertEqual(fixture._compare(name,False),(self.here/name).read_bytes())
            raw = (self.here/name).read_bytes()
            (self.here/name).write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'ACTIVATION_HASH'):
                fixture._historical(name,False)
            (self.here/name).write_bytes(raw)
        with self.assertRaises(ValueError):
            fixture.historical('prior.json')

    def test_original_manifest_is_byte_pinned(self):
        self.activation.write_bytes(encode(self.old)+b'\n')
        for check in (self.legacy_candidate,lambda:self.reader.historical(self.changed)):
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
                self.legacy_candidate()
            if old is None:
                path.unlink()
            else:
                path.write_bytes(old)
        (self.here/'prior.json').unlink()
        with self.assertRaises(ValueError):
            self.legacy_candidate()

    def test_incomplete_extra_duplicate_and_wrong_digest(self):
        pins = self.data['modules']
        for key in pins:
            self.path.write_bytes(encode(dict(self.data,modules={k:v for k,v in pins.items() if k!=key})))
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.legacy_candidate()
        for raw in (encode(dict(self.data,modules=pins|{'untouched.py':r.digest(b'{}')})),
                    encode(dict(self.data,modules=pins|{self.changed:'0'*64})),
                    encode(dict(self.data,base=self.review)),
                    b'{"modules":{},'+encode(self.data)[1:]):
            self.path.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.legacy_candidate()

    def test_local_candidate_cannot_substitute_for_review(self):
        path = self.here/self.changed
        path.write_bytes(b'# changed again')
        self.data['modules'][self.changed] = r.digest(path.read_bytes())
        self.path.write_bytes(encode(self.data))
        self.assertEqual(self.legacy_candidate(),self.expected())
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            self.reader._candidate(self.here,self.base,self.review)

    def policy(self):
        reader = self.reader
        reader.HANDOFF = self.review
        reader.HANDOFF_SHA = r.digest(self.path.read_bytes())
        for i in range(8):
            self.add(i)
        reader.STOPPED = self.git('rev-parse','HEAD')
        external = self.root/r.POLICY_DIR
        external.mkdir()
        for name in (r.IMPORTED-{'policy_source.py','test_policy_source.py'})|{'evidence.json',r.QUALIFICATION_TEST}:
            (external/name).write_bytes(b'{}')
        reader.POLICY_BASE = self.commit()
        updated = b'# qualified without a prompt'
        (external/r.QUALIFICATION_TEST).write_bytes(updated)
        reader.QUALIFICATION_TEST_SHA = r.digest(updated)
        reader.POLICY_OUTPUT = self.here/r.POLICY_OUTPUT.name
        pins = {}
        for name in r.POLICY_FILES:
            path = (self.root if '/' in name else self.here)/name
            if not path.exists() or name in r.LOCAL:
                path.write_bytes(('# synthetic '+name).encode())
            pins[name] = r.digest(path.read_bytes())
        self.policy_data = dict(base=reader.POLICY_BASE,modules=pins)
        reader.POLICY_OUTPUT.write_bytes(encode(self.policy_data))
        self.successor = self.commit()
        self.git('update-ref',self.tracking,self.successor)
        return external

    def test_policy_review_and_new_session_are_distinct(self):
        self.policy()
        expected = dict(base=self.reader.POLICY_BASE,
                        modules=self.expected()['modules']|self.policy_data['modules'])
        self.assertEqual(len(self.policy_data['modules']),13)
        self.assertEqual(self.reader._policy_candidate(),expected)
        self.assertEqual(self.reader._policy_verify(self.successor,True),expected)
        for name in r.LOCAL:
            self.assertEqual(r.digest(self.reader._compare(name,False)),expected['modules'][name])
        self.assertEqual(self.reader._historical('connected_operator.py',False),b'{}')
        self.add(0,str(uuid4()))
        self.assertEqual(self.reader._policy_verify(self.successor,False),expected)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.reader._policy_verify(self.successor,True)

    def test_policy_rejects_extra_parent_and_changed_closed_receipts(self):
        self.policy()
        path = self.root/r.a.filename(self.sid,'BUILD_QUALIFY','RECEIPT')
        path.write_bytes(b'{}')
        extra = self.commit()
        self.git('update-ref',self.tracking,extra)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.reader._policy_verify(extra,True)
        revised = self.git('commit-tree','HEAD^{tree}','-p',self.reader.POLICY_BASE,'-m','Altered history')
        self.git('update-ref','HEAD',revised)
        self.git('update-ref',self.tracking,revised)
        with self.assertRaisesRegex(ValueError,'CLOSED_HISTORY'):
            self.reader._policy_verify(revised,True)

    def test_policy_rejects_shadow_imports_and_manifest_drift(self):
        external = self.policy()
        for name in ('json.py','policy_source.so','policy_review'):
            path = external/name
            path.mkdir() if not path.suffix else path.touch()
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'POLICY_SET'):
                self.reader._policy_candidate()
            path.rmdir() if path.is_dir() else path.unlink()
        for path in (self.path,self.activation,external/'policy_source.py',external/'evidence.json'):
            raw = path.read_bytes()
            path.write_bytes(raw+b'\n')
            with self.subTest(path=path.name),self.assertRaises(ValueError):
                self.reader._policy_candidate()
            path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError,'QUALIFICATION_TEST'):
            (external/r.QUALIFICATION_TEST).write_bytes(b'# unrelated test change')
            self.reader._policy_candidate()
        pins = self.policy_data['modules'].copy()
        pins.pop(r.POLICY_DIR+'/policy_source.py')
        self.reader.POLICY_OUTPUT.write_bytes(encode(dict(self.policy_data,modules=pins)))
        with self.assertRaisesRegex(ValueError,'ACTIVATION_MANIFEST'):
            self.reader._policy_candidate()

    def test_policy_rehashed_import_does_not_replace_review(self):
        external = self.policy()
        for name,reason in (('policy_source.py','REVIEW_BYTES'),('policy_explanation.py','IMPORT_DRIFT')):
            path = external/name
            raw = path.read_bytes()
            path.write_bytes(b'# changed')
            key = r.POLICY_DIR+'/'+name
            pins = self.policy_data['modules']|{key:r.digest(path.read_bytes())}
            self.reader.POLICY_OUTPUT.write_bytes(encode(dict(self.policy_data,modules=pins)))
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,reason):
                if name=='policy_source.py':
                    self.reader._policy_candidate(self.successor)
                else:
                    self.reader._policy_candidate()
            path.write_bytes(raw)

    def renewal(self):
        external = self.policy()
        reader = self.reader
        reader.RENEWAL_BASE = self.successor
        reader.POLICY_SHA = r.digest(reader.POLICY_OUTPUT.read_bytes())
        reader.RENEWAL_OUTPUT = self.here/r.RENEWAL_OUTPUT.name
        self.renewal_data = self.manifest(reader.RENEWAL_OUTPUT,self.successor,r.RENEWAL_FILES)
        self.latest = self.commit()
        self.git('update-ref',self.tracking,self.latest)
        return external

    def test_renewal_sources_and_first_new_session(self):
        self.renewal()
        reader = self.reader
        pins = self.expected()['modules']|self.policy_data['modules']|self.renewal_data['modules']
        expected = dict(base=self.successor,modules=pins)
        self.assertEqual(len(r.RENEWAL_FILES),12)
        self.assertEqual(reader._policy_candidate(renewal=True),expected)
        self.assertEqual(reader._policy_verify(self.latest,True,renewal=True),expected)
        for name in r.RENEWAL_FILES:
            self.assertEqual(r.digest(reader._compare(name,True)),pins[name])
        for name in ('operational_renewal.py','operational_access.py','activation_package.py',
                     'local_operator.py','supervised_native.py','connected_decision.py'):
            self.assertEqual(reader._historical(name,True),b'{}')
        self.add(0,str(uuid4()))
        self.assertEqual(reader._policy_verify(self.latest,False,renewal=True),expected)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            reader._policy_verify(self.latest,True,renewal=True)

    def test_renewal_strict_ancestry_and_no_embedded_records(self):
        self.renewal()
        for parents in (('-p',self.reader.POLICY_BASE),('-p',self.successor,'-p',self.review),('-p',self.latest)):
            other = self.git('commit-tree',self.latest+'^{tree}',*parents,'-m','Incorrect parents')
            self.git('update-ref','HEAD',other)
            self.git('update-ref',self.tracking,other)
            with self.subTest(parents=parents),self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
                self.reader._policy_verify(other,True,renewal=True)
        for path in (r.a.filename(self.sid,'RENEWAL','RESULT'),r.a.filename(str(uuid4()),'SESSION','REVIEW')):
            self.git('read-tree',self.latest)
            (self.root/path).write_bytes(b'{}')
            self.git('add',path)
            other = self.git('commit-tree',self.git('write-tree'),'-p',self.successor,'-m','Injected evidence')
            self.git('update-ref','HEAD',other)
            self.git('update-ref',self.tracking,other)
            with self.subTest(path=path),self.assertRaisesRegex(ValueError,'RENEWAL_SCOPE'):
                self.reader._policy_verify(other,True,renewal=True)
            self.git('restore','--source='+self.latest,'--staged','--worktree',path)

    def test_renewal_preserves_frozen_policy_and_sibling(self):
        external = self.renewal()
        reader = self.reader
        for path in (reader.POLICY_OUTPUT,external/r.QUALIFICATION_TEST,external/'policy_source.py',
                     external/'evidence.json',self.here/'operational_renewal.py',self.here/'supervised_entry.py'):
            before = path.read_bytes()
            path.write_bytes(before+b'\n')
            with self.subTest(path=path.name),self.assertRaises(ValueError):
                reader._policy_candidate(renewal=True)
            if path.name=='operational_renewal.py':
                with self.assertRaisesRegex(ValueError,'ACTIVATION_HASH'):
                    reader._historical(path.name,True)
            path.write_bytes(before)
        (external/'shadow.py').touch()
        with self.assertRaisesRegex(ValueError,'POLICY_SET'):
            reader._policy_candidate(renewal=True)

    def test_renewal_missing_pin_or_substituted_bytes(self):
        self.renewal()
        reader = self.reader
        data = self.renewal_data
        pins = data['modules'].copy()
        name = 'operational_renewal.py'
        del pins[name]
        reader.RENEWAL_OUTPUT.write_bytes(encode(dict(data,modules=pins)))
        with self.assertRaisesRegex(ValueError,'ACTIVATION_MANIFEST'):
            reader._policy_candidate(renewal=True)
        raw = b'# substituted'
        (self.here/name).write_bytes(raw)
        pins[name] = r.digest(raw)
        reader.RENEWAL_OUTPUT.write_bytes(encode(dict(data,modules=pins)))
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            reader._policy_candidate(self.latest,renewal=True)

    def test_real_frozen_policy_commit(self):
        prior,_,_ = r._handoff()
        frozen = r._frozen_policy(prior,r._policy_pins())
        self.assertIn('operational_renewal.py',frozen)
        self.assertEqual(frozen['operational_renewal.py'],r._tree(r.HERE,r.ORIGINAL)['operational_renewal.py'])

    def build_review(self):
        external = self.renewal()
        reader = self.reader
        reader.RENEWAL_REVIEW = self.latest
        reader.RENEWAL_SHA = r.digest(reader.RENEWAL_OUTPUT.read_bytes())
        self.closed = str(uuid4())
        for i in range(10):
            self.add(i,self.closed)
        reader.BUILD_BASE = self.git('rev-parse','HEAD')
        reader.BUILD_OUTPUT = self.here/r.BUILD_OUTPUT.name
        self.build_data = self.manifest(reader.BUILD_OUTPUT,reader.BUILD_BASE,r.BUILD_FILES)
        self.build = self.commit()
        self.git('update-ref',self.tracking,self.build)
        return external

    def verify_build(self,initial=True):
        return self.reader._policy_verify(self.build,initial,renewal=True,build=True)

    def test_build_direct_review_and_only_new_session_suffix(self):
        self.build_review()
        pins = (self.expected()['modules']|self.policy_data['modules']|
                self.renewal_data['modules']|self.build_data['modules'])
        expected = dict(base=self.reader.BUILD_BASE,modules=pins)
        self.assertEqual(len(r.BUILD_FILES),11)
        self.assertEqual(self.reader._policy_candidate(renewal=True,build=True),expected)
        self.assertEqual(self.verify_build(),expected)
        for name in r.BUILD_FILES:
            self.assertEqual(r.digest(self.reader._compare(name,True,build=True)),pins[name])
        for name in ('operational_renewal.py','connected_operator.py','supervised_native.py'):
            self.assertEqual(self.reader._historical(name,True,build=True),b'{}')
        sid = str(uuid4())
        self.add(0,sid)
        self.add(1,sid)
        self.assertEqual(self.verify_build(False),expected)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.verify_build()
        self.add(2,sid,subset=1)
        with self.assertRaisesRegex(ValueError,'RECORD_GROUP'):
            self.verify_build(False)

    def test_build_frozen_history_count_and_parent(self):
        self.build_review()
        reader = self.reader
        base = reader.BUILD_BASE
        for parents in (('-p',self.latest),('-p',base,'-p',self.latest),('-p',self.build)):
            other = self.git('commit-tree',self.build+'^{tree}',*parents,'-m','Incorrect parents')
            self.git('update-ref','HEAD',other)
            self.git('update-ref',self.tracking,other)
            with self.subTest(parents=parents),self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
                reader._policy_verify(other,True,renewal=True,build=True)
        reader.BUILD_BASE = self.git('rev-parse',base+'^')
        reader.BUILD_OUTPUT.write_bytes(encode(dict(self.build_data,base=reader.BUILD_BASE)))
        with self.assertRaisesRegex(ValueError,'RECORD_COUNT'):
            reader._policy_candidate(renewal=True,build=True)

    def test_build_scope_excludes_closed_receipts_and_other_files(self):
        self.build_review()
        for path in (r.a.filename(self.closed,'RENEWAL','RESULT'),
                     r.a.filename(self.closed,'BUILD','RESULT'),
                     r.a.filename(str(uuid4()),'SESSION','REVIEW'),'unreviewed.py'):
            (self.root/path).write_bytes(b'{}')
            self.git('add',path)
            other = self.git('commit-tree',self.git('write-tree'),'-p',self.reader.BUILD_BASE,
                             '-m','Unexpected review content')
            self.git('update-ref','HEAD',other)
            self.git('update-ref',self.tracking,other)
            with self.subTest(path=path),self.assertRaisesRegex(ValueError,'BUILD_SCOPE'):
                self.reader._policy_verify(other,True,renewal=True,build=True)
            self.git('restore','--source='+self.build,'--staged','--worktree',path)

    def test_build_preserves_renewal_bytes_and_policy_sibling(self):
        external = self.build_review()
        reader = self.reader
        for path in (reader.RENEWAL_OUTPUT,self.here/'operational_renewal.py',external/'policy_source.py',
                     external/r.QUALIFICATION_TEST,self.here/'supervised_native.py',self.here/'build_policy.py'):
            original = path.read_bytes()
            path.write_bytes(original+b'\n')
            with self.subTest(path=path.name),self.assertRaises(ValueError):
                reader._policy_candidate(renewal=True,build=True)
            path.write_bytes(original)
        (self.here/'build_policy.so').touch()
        with self.assertRaisesRegex(ValueError,'POLICY_SET'):
            reader._policy_candidate(renewal=True,build=True)

    def test_build_rejects_incomplete_or_rehashed_replacements(self):
        self.build_review()
        reader = self.reader
        data = self.build_data
        pins = data['modules'].copy()
        name = 'build_policy.py'
        del pins[name]
        for changed in (pins,data['modules']|{'untouched.py':r.digest(b'{}')}):
            reader.BUILD_OUTPUT.write_bytes(encode(dict(data,modules=changed)))
            with self.assertRaisesRegex(ValueError,'ACTIVATION_MANIFEST'):
                reader._policy_candidate(renewal=True,build=True)
        raw = b'# substituted'
        (self.here/name).write_bytes(raw)
        pins[name] = r.digest(raw)
        reader.BUILD_OUTPUT.write_bytes(encode(dict(data,modules=pins)))
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            reader._policy_candidate(self.build,renewal=True,build=True)

    def test_real_build_decision_ends_frozen_suffix(self):
        self.assertEqual(r._suffix(r.HERE.parent,r.RENEWAL_REVIEW,r.BUILD_BASE,count=10),
                         'A0E3F8686C12447A82EF05D249466C79')
        self.assertEqual(sum(len(kinds) for _,kinds in GROUPS[:10]),24)
        self.assertEqual(GROUPS[9][0],'BUILD')
        self.assertNotIn('RESULT',GROUPS[9][1])

    def observation_review(self):
        external = self.build_review()
        reader = self.reader
        reader.BUILD_REVIEW = self.build
        reader.BUILD_SHA = r.digest(reader.BUILD_OUTPUT.read_bytes())
        self.incident = str(uuid4())
        for i in range(10):
            self.add(i,self.incident)
        reader.BUILD_STOPPED = self.git('rev-parse','HEAD')
        for key in ('BUILD_INSPECTION','OBSERVATION_BASE'):
            for name in r.HANDOFF_DOCS:
                doc = self.root/name
                doc.parent.mkdir(exist_ok=True)
                doc.write_text(key)
            setattr(reader,key,self.commit())
        reader.OBSERVATION_OUTPUT = self.here/r.OBSERVATION_OUTPUT.name
        self.observation_data = self.manifest(reader.OBSERVATION_OUTPUT,
                                              reader.OBSERVATION_BASE,r.OBSERVATION_FILES)
        (self.root/'SESSION_HANDOFF.md').write_text('Review')
        self.observation = self.commit()
        self.git('update-ref',self.tracking,self.observation)
        return external

    def verify_observation(self,initial=True):
        return self.reader._policy_verify(self.observation,initial,renewal=True,build=True,observation=True)

    def test_observation_direct_review_and_new_history(self):
        self.observation_review()
        reader = self.reader
        pins = (self.expected()['modules']|self.policy_data['modules']|self.renewal_data['modules']|
                self.build_data['modules']|self.observation_data['modules'])
        expected = dict(base=reader.OBSERVATION_BASE,modules=pins)
        self.assertEqual(len(r.OBSERVATION_FILES),8)
        self.assertEqual(reader._policy_candidate(renewal=True,build=True,observation=True),expected)
        self.assertEqual(self.verify_observation(),expected)
        for name in r.OBSERVATION_FILES|r.BUILD_FILES:
            self.assertEqual(r.digest(reader._compare(name,True,build=True,observation=True)),pins[name])
        self.assertEqual(reader._historical('supervised_native.py',True,build=True,observation=True),b'{}')
        self.add(0,str(uuid4()))
        self.assertEqual(self.verify_observation(False),expected)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.verify_observation()

    def test_observation_parent_and_scope(self):
        self.observation_review()
        reader = self.reader
        base = reader.OBSERVATION_BASE
        tree = self.observation+'^{tree}'
        for args in (('-p',reader.BUILD_STOPPED),('-p',base,'-p',reader.BUILD_INSPECTION),
                     ('-p',self.observation)):
            other = self.git('commit-tree',tree,*args,'-m','Incorrect parents')
            with self.subTest(args=args),self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
                reader._scope(base,other,r.OBSERVATION_FILES,reader.OBSERVATION_OUTPUT,'OBSERVATION_SCOPE')
        for name in (r.a.filename(self.incident,'BUILD','RESULT'),'other.md'):
            (self.root/name).write_text('extra')
            self.git('add',name)
            self.observation = self.git('commit-tree',self.git('write-tree'),'-p',base,'-m','Extra')
            self.git('update-ref','HEAD',self.observation)
            self.git('update-ref',self.tracking,self.observation)
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'OBSERVATION_SCOPE'):
                self.verify_observation()
            self.git('restore','--source='+base,'--staged','--worktree',name)

    def test_observation_docs_are_exact_and_receipts_complete(self):
        self.observation_review()
        reader = self.reader
        original = reader.BUILD_STOPPED
        reader.BUILD_STOPPED = self.git('rev-parse',original+'^')
        with self.assertRaisesRegex(ValueError,'RECORD_COUNT'):
            reader._policy_candidate(renewal=True,build=True,observation=True)
        reader.BUILD_STOPPED = original
        inspection = reader.BUILD_INSPECTION
        reader.BUILD_INSPECTION = reader.OBSERVATION_BASE
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            reader._policy_candidate(renewal=True,build=True,observation=True)
        reader.BUILD_INSPECTION = inspection
        self.git('read-tree',reader.OBSERVATION_BASE)
        (self.root/'extra.md').touch()
        self.git('add','extra.md')
        reader.OBSERVATION_BASE = self.git('commit-tree',self.git('write-tree'),'-p',inspection,
                                           '-m','Unreviewed file in documentation')
        with self.assertRaisesRegex(ValueError,'INSPECTION_SCOPE'):
            reader._policy_candidate(renewal=True,build=True,observation=True)

    def test_observation_drift_and_rehashed_candidate(self):
        external = self.observation_review()
        reader = self.reader
        for path in (reader.BUILD_OUTPUT,self.here/'build_policy.py',external/'policy_source.py',
                     self.here/'supervised_native.py',self.here/'build_observation.py'):
            original = path.read_bytes()
            path.write_bytes(original+b'\n')
            with self.subTest(path=path.name),self.assertRaises(ValueError):
                reader._policy_candidate(renewal=True,build=True,observation=True)
            path.write_bytes(original)
        data = self.observation_data
        pins = data['modules'].copy()
        name = 'build_observation.py'
        del pins[name]
        for bad in (pins,data['modules']|{'untouched.py':r.digest(b'{}')}):
            reader.OBSERVATION_OUTPUT.write_bytes(encode(dict(data,modules=bad)))
            with self.assertRaisesRegex(ValueError,'ACTIVATION_MANIFEST'):
                reader._policy_candidate(renewal=True,build=True,observation=True)
        raw = b'# different import'
        (self.here/name).write_bytes(raw)
        pins[name] = r.digest(raw)
        reader.OBSERVATION_OUTPUT.write_bytes(encode(dict(data,modules=pins)))
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            reader._policy_candidate(self.observation,renewal=True,build=True,observation=True)

    def test_real_build_history_and_documentation_only(self):
        prior,_,_ = r._handoff()
        prior = r._frozen_policy(prior,r._policy_pins())
        prior = r._frozen_renewal(prior,r._renewal_pins())
        self.assertEqual(r._frozen_build(prior,r._build_pins()),r._tree(r.HERE,r.OBSERVATION_BASE))
        self.assertEqual(r._suffix(r.HERE.parent,r.BUILD_REVIEW,r.BUILD_STOPPED,count=10),
                         '5E6CE842DD154E54B89D0D06F014F36D')

    def session_review(self):
        self.observation_review()
        reader = self.reader
        reader.SESSION_BASE = self.observation
        reader.OBSERVATION_SHA = r.digest(reader.OBSERVATION_OUTPUT.read_bytes())
        reader.SESSION_OUTPUT = self.here/r.SESSION_OUTPUT.name
        self.session_data = self.manifest(reader.SESSION_OUTPUT,reader.SESSION_BASE,r.SESSION_FILES)
        self.session = self.commit()
        self.git('update-ref',self.tracking,self.session)

    def verify_session(self,initial=True):
        return self.reader._policy_verify(self.session,initial,renewal=True,build=True,
                                          observation=True,session=True)

    def test_session_exact_successor_and_new_history(self):
        self.session_review()
        reader = self.reader
        pins = (self.expected()['modules']|self.policy_data['modules']|self.renewal_data['modules']|
                self.build_data['modules']|self.observation_data['modules']|self.session_data['modules'])
        expected = dict(base=self.observation,modules=pins)
        self.assertEqual(r.SESSION_FILES,{'session_contract.py','test_session_contract.py',
            'session_runner.py','test_session_runner.py','reviewed_sources.py','test_reviewed_sources.py'})
        self.assertEqual(reader.candidate(),expected)
        self.assertEqual(self.verify_session(),expected)
        for name in r.SESSION_FILES|r.OBSERVATION_FILES:
            self.assertEqual(r.digest(reader.compare(name)),pins[name])
        self.assertEqual(reader.historical('supervised_native.py'),b'{}')
        self.add(0,str(uuid4()))
        self.assertEqual(self.verify_session(False),expected)
        with self.assertRaisesRegex(ValueError,'REVIEW_PARENT'):
            self.verify_session()

    def test_session_rejects_intervening_records_and_extra_paths(self):
        self.session_review()
        base = self.observation
        self.git('read-tree',base)
        path = r.a.filename(str(uuid4()),'SESSION','REVIEW')
        (self.root/path).write_text('{}')
        self.git('add',path)
        intervening = self.git('commit-tree',self.git('write-tree'),'-p',base,'-m','Intervening')
        self.git('read-tree',self.session)
        self.git('add',path)
        tree = self.git('write-tree')
        for parent,reason in ((intervening,'REVIEW_PARENT'),(base,'SESSION_SCOPE')):
            self.session = self.git('commit-tree',tree,'-p',parent,'-m','Unexpected history')
            self.git('update-ref','HEAD',self.session)
            self.git('update-ref',self.tracking,self.session)
            with self.subTest(parent=parent),self.assertRaisesRegex(ValueError,reason):
                self.verify_session()

    def test_session_preserves_prior_sources_and_manifest(self):
        self.session_review()
        reader = self.reader
        for path,reason in ((reader.OBSERVATION_OUTPUT,'OBSERVATION_PIN'),
                            (self.here/'supervised_native.py','POLICY_HASH'),
                            (self.here/'session_runner.py','POLICY_HASH'),
                            (self.here/'reviewed_sources.py','POLICY_HASH')):
            old = path.read_bytes()
            path.write_bytes(old+b'\n')
            with self.subTest(name=path.name),self.assertRaisesRegex(ValueError,reason):
                reader.candidate()
            path.write_bytes(old)
        (self.here/'session_contract.so').touch()
        with self.assertRaisesRegex(ValueError,'POLICY_SET'):
            reader.candidate()

    def test_session_rejects_rehashed_replacement_and_bad_pins(self):
        self.session_review()
        reader = self.reader
        data = self.session_data
        pins = data['modules'].copy()
        name = 'session_contract.py'
        del pins[name]
        for bad in (dict(data,modules=pins),dict(data,modules=data['modules']|{'untouched.py':r.digest(b'{}')}),
                    dict(data,base=reader.OBSERVATION_BASE)):
            reader.SESSION_OUTPUT.write_bytes(encode(bad))
            with self.assertRaisesRegex(ValueError,'ACTIVATION_MANIFEST'):
                reader.candidate()
        raw = b'# substituted contract'
        (self.here/name).write_bytes(raw)
        reader.SESSION_OUTPUT.write_bytes(encode(dict(data,modules=pins|{name:r.digest(raw)})))
        with self.assertRaisesRegex(ValueError,'REVIEW_BYTES'):
            reader._policy_candidate(self.session,renewal=True,build=True,observation=True,session=True)

    def test_real_observation_repair_direct_parent(self):
        prior,_,_ = r._handoff()
        prior = r._frozen_policy(prior,r._policy_pins())
        prior = r._frozen_renewal(prior,r._renewal_pins())
        prior = r._frozen_build(prior,r._build_pins())
        self.assertEqual(r._frozen_observation(prior,r._observation_pins()),r._tree(r.HERE,r.SESSION_BASE))


if __name__=='__main__':
    unittest.main()
