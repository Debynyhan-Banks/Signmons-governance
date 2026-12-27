"""Only disposable Git, local process supervision and synthetic records."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import integrated_dispatch as d
from integrated_dispatch import a, encode, digest
from test_attended_operator import Fixture, O
import test_attended_recovery as recovery_tests


class Dispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.f = Fixture(cls.inputs)

    def task(self,name,mode):
        packet = self.f.packet_at(a.ORDER.index(name))
        b,w,_,p = a.resolve(self.f,packet,self.inputs)
        return dict(binding=b,window=w,plan=p,packet=packet,mode=mode)

    def test_all_routes_separate_processes(self):
        observed = []
        for name in a.ORDER:
            for mode in d.worker.MODES[name]:
                with self.subTest(name=name,mode=mode):
                    task = self.task(name,mode)
                    result = d._supervise(task,12)
                    self.assertIs(result['externalActionAuthorized'],False)
                    self.assertEqual(result['providerCalls'],0)
                    self.assertEqual(result['taskSha256'],digest(task))
                    observed.append(result['action'])
        self.assertEqual(observed,['credential','purge','renewal','purge','launch.execute:BUILD_QUALIFY',
            'launch.purge:BUILD_QUALIFY','policy','launch.execute:BUILD',
            'launch.execute:BUILD_CLOSEOUT','launch.purge:BUILD'])

    def test_mismatched_worker_or_cleanup_inputs(self):
        task = self.task('BUILD','closeout')
        for path,val in [(('plan','operationId'),'unknown'),(('plan','stage'),'DEPLOY'),
                         (('binding','planSha256'),'a'*64),(('packet','session'),'wrong'),
                         (('window','stop'),O+4000)]:
            bad = deepcopy(task)
            bad[path[0]][path[1]] = val
            with self.assertRaises(ValueError):
                d.worker.inspect_task(bad)
        for name,mode in [('policy','purge'),('credential','closeout'),('BUILD','retry')]:
            with self.assertRaises(ValueError):
                d.worker.inspect_task(self.task(name,mode))
        with self.assertRaises(ValueError):
            d.main(['--run'])

    def test_timeout_failure_and_uncertain_exit(self):
        for program,limit in [('import time;time.sleep(5)',.05),('exit(1)',3),
                              ('print("malformed")',3),('print("{}")',3)]:
            with subprocess.Popen([sys.executable,'-IBS','-c',program],start_new_session=True,
                 stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
                with patch.object(d,'_absent',return_value=False if program=='print("{}")' else True):
                    with self.assertRaises(ValueError):
                        d._collect(child,b'',limit)
                self.assertIsNotNone(child.returncode)
        with patch.object(d,'_collect',return_value={'status':'BUILT'}),patch.object(d.subprocess,'Popen'),self.assertRaises(ValueError):
            d._supervise(self.task('credential','forward'),10)

    def test_consumed_closeout_and_purge_claims(self):
        case = recovery_tests.Recovery()
        self.addCleanup(case.doCleanups)
        case.setUp()
        # Exercise the independent chain verifier with the original recovery fixture.
        # This fixture has no real UTC session. A separate test checks the sealed clocks.
        self.enterContext(patch.object(a.clock,'evaluate'))
        bounds = {'purgeEnd':6900,'recorded':0}
        def read():
            return d._sealed(case.folder,case.b,case.key,bounds)
        case.reserve()
        with self.assertRaises(ValueError):
            read()
        case.save()
        case.recover()
        case.append()
        case.save('PURGE')
        with self.assertRaises(ValueError):
            read()
        final = case.recover('PURGE')
        ledger = read()
        self.assertEqual(digest(ledger['PURGE']),final['ledgerSha256'])
        with self.assertRaises(ValueError):
            d._sealed(case.folder,case.b,os.urandom(32),bounds)
        (case.folder/'BUILD_CLOSEOUT').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            read()

    def test_signed_policy_claim_required_for_completion(self):
        task = self.task('policy','forward')
        b,w = task['binding'],task['window']
        f = self.f
        rows = {'RESULT':f.data[a.filename(f.session,'policy','RESULT')]}
        session = f.data[f.packet['setup']['path']]
        key = os.urandom(32)
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        folder = root/('signmons-attended-'+f.session)/b['operationId']
        folder.parent.mkdir(mode=0o700)
        folder.mkdir(mode=0o700)
        def finish():
            return d.completion(session,'policy',rows,rows['RESULT'],key=key)
        sealed = d._sealed
        with (patch.object(a,'Records',return_value=f),patch.object(f,'head','f'*40,create=True),
              patch.object(a,'load_inputs',return_value=self.inputs),
              patch.object(d.writer,'packet',return_value=task['packet']),
              patch.object(d,'_sealed',side_effect=lambda _,*args:sealed(folder,*args)),
              patch.object(a,'git',side_effect=lambda *args:f.head.encode() if args[0]=='rev-parse' else b''),
              patch.object(time,'time_ns',return_value=(w['start']+1)*a.clock.NS),
              patch.object(time,'monotonic_ns',return_value=(w['start']-O+1001)*a.clock.NS)):
            with self.assertRaisesRegex(ValueError,'MISSING_CLAIM'):
                finish()
            a.recovery.reserve(folder,b,key)
            with self.assertRaisesRegex(ValueError,'FUTURE_EVIDENCE'):
                finish()
            with patch.object(time,'time_ns',return_value=(w['start']+55)*a.clock.NS):
                self.assertEqual(list(finish().values()),[encode(rows['RESULT'])])
                with self.assertRaises(ValueError):
                    d.completion(session,'policy',rows,rows['RESULT'],key=os.urandom(32))
            with self.assertRaises(ValueError):
                sealed(folder,b,key,dict(w,stop=w['stop']+1))

    def test_native_result_projection(self):
        task = self.task('BUILD_QUALIFY','forward')
        binding = task['binding']
        result = self.f.data[a.filename(self.f.session,'BUILD_QUALIFY','RESULT')]
        raw = {k:v for k,v in result.items() if k not in
               ('completedAt','decisionCommit','decisionSha256','scopeSha256')}
        self.assertEqual(d._native_result(binding,encode(raw),a.stamp(O+2018),False),result)
        for bad in (dict(raw,independent=True),dict(raw,operationId='unknown'),dict(raw,decisionCommit='old')):
            with self.assertRaises(ValueError):
                d._native_result(binding,encode(bad),a.stamp(O+2018),False)

    def test_real_git_writer_to_supervisor(self):
        with tempfile.TemporaryDirectory(prefix='signmons-inspection-') as temp:
            root = Path(temp).resolve()
            folder = root/HERE.name
            folder.mkdir()
            def git(*args):
                return subprocess.run(['/usr/bin/git','--no-replace-objects',*args],cwd=root,
                    env=dict(d.native.ENV,HOME=str(root),GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',
                        GIT_AUTHOR_EMAIL='test@example.invalid',GIT_COMMITTER_EMAIL='test@example.invalid'),
                    capture_output=True,check=True).stdout
            git('init','--quiet','--template=','.')
            def commit(message,files):
                for path,raw in files.items():
                    (root/path).write_bytes(raw)
                git('add','.')
                git('commit','--allow-empty','-qm',message)
                return git('rev-parse','HEAD').decode().strip()
            base = commit('fixture base',{})
            review = commit('fixture review',{HERE.name+'/'+name:(HERE/name).read_bytes()
                for name in (*a.modules(),a.OUTPUT.name,*d.FILES,d.OUTPUT.name)})
            f = Fixture(self.inputs)
            session = f.data[f.packet['setup']['path']]
            session['review'] = review
            rows = {k:f.data[a.filename(f.session,'credential',k)] for k in d.writer.TRIPLE}
            rows['APPROVAL'].update(review=review,sessionSha256=digest(session))
            branch = git('branch','--show-current').decode().strip()
            with (patch.multiple(a,HERE=folder,git=git,BASE=base,BRANCH=branch),
                  patch.multiple(d,BASE=base),
                  patch.object(d,'_reader',side_effect=lambda _root,rev:a._reader(root,rev)),
                  patch.object(a,'manifest',return_value=json.loads(a.OUTPUT.read_bytes())),
                  patch.object(d,'manifest',return_value=json.loads(d.OUTPUT.read_bytes())),
                  patch.object(a,'load_inputs',return_value=self.inputs)):
                commit('synthetic setup',d.writer.bundle(session,'SESSION',{'REVIEW':session}))
                with (patch.object(time,'time_ns',return_value=(O-119)*a.clock.NS),
                      patch.object(time,'monotonic_ns',return_value=881*a.clock.NS)):
                    commit('synthetic triple',d.writer.bundle(session,'credential',rows))
                with (patch.object(time,'time_ns',return_value=(O+1)*a.clock.NS),
                      patch.object(time,'monotonic_ns',return_value=1001*a.clock.NS),
                      patch.object(time,'time',return_value=O+1),
                      patch.object(d,'time',wraps=time) as clock):
                    clock.monotonic.return_value = 1001
                    self.assertEqual(d.inspect_stage(session,'credential','forward')['action'],'credential')
                    commit('supersede',{a.filename(f.session,'credential','RESULT'):b'{}'})
                    with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
                        d.inspect_stage(session,'credential','forward')


if __name__=='__main__':
    unittest.main()
