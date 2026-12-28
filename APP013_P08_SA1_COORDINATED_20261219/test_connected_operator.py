"""Contract integration. No guard changes, private user state or provider actions."""
from copy import deepcopy
import os
import io
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
import unittest
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parent))
import connected_operator as op
from connected_operator import a, h, encode, digest, decision, NS
from test_attended_operator import Fixture, TIMES, O


# Keep the real question rendering, line framing and observer in the elapsed test.
REAL_PROMPT = decision._prompt


class Clock:
    offset = -120

    def time_ns(self):
        return (O+self.offset)*NS

    def monotonic_ns(self):
        return (1000+self.offset)*NS

    def sleep(self,seconds):
        assert seconds==1
        self.offset += 1


class Synthetic(op.Operator):
    """Return canonical worker fixtures. Use the real claim and evidence formats."""
    def _worker(self,task):
        b,w = task['binding'],task['window']
        name,sid = b['name'],b['session']
        assert self.history.root.parent==op.TMP and self.history.root!=op.FOCUSED
        if name=='policy':
            bundle = self._policy(task)
        else:
            self.folder.mkdir(mode=0o700,exist_ok=True)
            folder = self.folder/b['operationId']
            folder.mkdir(mode=0o700)
            h.reserve(folder,b,self.key)
            rows = self.fixture_rows(task)
            self.ledger(task,rows,folder)
            bundle = {a.filename(sid,name,k):encode(v) for k,v in rows.items()}
        group = op.s._group(self.session,name,bundle)
        body = encode(dict(session=digest(self.session),previous=self.link,stage=name,
                           decision=task['packet']['stages'][-1]['decision'],rows=group))
        raw = h.hmac.digest(self.key,body,'sha256')+body
        with h._directory(self.folder,True) as fd:
            h._write(fd,'evidence-'+b['operationId'],raw)
        self.link = digest(raw)
        return bundle

    def fixture_rows(self,task):
        b,p = task['binding'],task['plan']
        name,sid = b['name'],b['session']
        if name=='BUILD':
            c = self.inputs[3].c
            u = p['resources']['upload']
            primary = dict(operationId=b['operationId'],version=2,execution='EXTERNAL',
                decisionCommit=b['decisionCommit'],scopeSha256=b['scopeSha256'],decisionSha256=b['decisionSha256'],
                sourceCommit=c.APPLICATION_SOURCE,archiveSha256=c.APPLICATION_ARCHIVE,
                sourceVerified=True,registryDigestVerified=True,grantsAbsent=True,independent=False,
                cleanup=dict.fromkeys(('project','bucket','repository'),'VERIFIED_ABSENT'),
                residuals=[],failure=None,terminalState='SUCCESS',uploadedArchiveSha256=u['sha256'],
                uploadedArchiveBytes=u['bytes'],effectiveDockerfileSha256=u['dockerfileSha256'],
                resolvedInputs=p['resources']['resolvedInputs'],completedAt=a.stamp(O+4655),
                image=c.IMAGE_PREFIX+'@sha256:'+'1'*64,buildId=str(uuid4()),requestSha256='2'*64,
                status='BUILD_AWAITING_INDEPENDENT',calls=3,counts=dict(cli=1,https=1,cache=1,sql=0))
            independent = dict(primary,status='BUILT',independent=True,completedAt=a.stamp(O+6305),
                               calls=6,counts=dict(cli=2,https=2,cache=2,sql=0))
            purge = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',operationId=b['operationId'],
                decisionCommit=b['decisionCommit'],resultSha256=digest(independent),rootAbsent=True,
                workerExitConfirmed=True,retry=False,providerCleanupCalls=0,beforePurgeEnd=True,
                credentialCachePurged=False,globalReleaseLockPreserved=True,completedAt=a.stamp(O+6365),
                canonicalRoot='/private/tmp/signmons-sa1-build-'+b['operationId'])
            return dict(RESULT=primary,INDEPENDENT=independent,PURGE=purge)
        rows = {k:deepcopy(self.source.data[a.filename(sid,name,k)]) for k in op.FINAL[name]}
        rows['RESULT'].update({k:b[k] for k in ('decisionCommit','decisionSha256','scopeSha256')})
        rows['PURGE'].update(decisionCommit=b['decisionCommit'],resultSha256=digest(rows['RESULT']))
        return rows

    def ledger(self,task,rows,folder):
        b = task['binding']
        name = b['name']
        prefix = {'BUILD_QUALIFY':'signmons-sa1-build-qualify-','BUILD':'signmons-sa1-build-',
                  **op.supervisor.worker.access.PREFIX}[name]
        root = self.base/(prefix+b['operationId'])
        root.mkdir(mode=0o700)
        with h._directory(root) as fd:
            def write(path,row):
                h._write(fd,path,encode(row))
            h._write(fd,'entry.lock',b'')
            if name in a.NATIVE:
                attempt = dict(operationId=b['operationId'],planSha256=b['planSha256'])
                write('journal.json',attempt)
                for i in range(rows['RESULT']['calls']):
                    write(f'call-{i+1:04d}.json',dict(attempt,name='owner',cleanup=False))
            else:
                attempt = op.s.previous.route(task,'forward')['attempt']
                if name=='credential':
                    write('cache-reservation.json',attempt)
                else:
                    write('cli-reservation.json',attempt)
                    for i in range(9):
                        write(f'http-{i}.json',attempt)
            write('attempt.json',attempt)
            write('result.json',dict(rows['RESULT'],**attempt))
            if name=='BUILD':
                self.clock.offset = 6209
                h.save(folder,b,self.key,root,True,h.CLOSE)
                h.recover(folder,b,self.key,root,h.CLOSE)
                write('independent-attempt.json',attempt)
                write('independent-result.json',rows['INDEPENDENT'])
                for i in range(rows['RESULT']['calls'],rows['INDEPENDENT']['calls']):
                    write(f'call-{i+1:04d}.json',dict(attempt,name='owner',cleanup=True))
        self.clock.offset = op.s.records.access._timestamp(rows['PURGE']['completedAt'])-O
        h.save(folder,b,self.key,root,True,h.PURGE)
        h.recover(folder,b,self.key,root,h.PURGE)
        for path in root.iterdir():
            path.unlink()
        root.rmdir()


class Connection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        self.clock = Clock()
        self.enterContext(patch.object(a.clock,'time',self.clock))
        self.enterContext(patch.object(h,'time',self.clock))
        self.enterContext(patch.object(decision,'time',self.clock))
        self.enterContext(patch.object(op,'time',self.clock))
        self.enterContext(patch.object(op,'_confirm',side_effect=decision.reply))
        self.enterContext(patch.object(decision,'_prompt',side_effect=self.findings))

    def findings(self,request,challenge,remaining):
        self.clock.offset += 29
        self.assertGreater(remaining(),0)
        return (challenge+' 21111\n').encode()

    def make(self):
        def tmp(prefix):
            return Path(self.enterContext(tempfile.TemporaryDirectory(prefix=prefix,dir=op.TMP)))
        root,base = tmp('signmons-connected-'),tmp('signmons-connection-test-')
        def git(*args):
            return subprocess.run(['/usr/bin/git','-c','user.name=Synthetic','-c',
                'user.email=fixture@example.invalid',*args],cwd=root,env=a.prior.native.ENV,
                capture_output=True,timeout=5,check=True).stdout.decode().strip()
        git('init','--template=','-b',a.BRANCH)
        git('commit','--allow-empty','-qm','Synthetic only')
        review = git('rev-parse','HEAD')
        source = Fixture(self.inputs)
        session = dict(source.data[source.packet['setup']['path']],review=review)
        history = op.History(root,review,source.session)
        runner = Synthetic(history,session,self.inputs,base)
        runner.source,runner.link,runner.clock = source,None,self.clock
        return runner

    def test_guard_precedes_all_effects(self):
        with patch.object(op,'check_sources',side_effect=AssertionError), \
             patch.object(op,'session_record',side_effect=AssertionError), \
             self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            op.attended(None)
        with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            op.Operator._worker(None,None)
        with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            op.s.attended(None,None,None)

    def exercise(self,runner,count):
        for i,name in enumerate(a.ORDER[:count]):
            self.clock.offset = TIMES[i][1]
            runner.step(name)

    def test_five_groups_and_terminal_tampering(self):
        runner = self.make()
        start = time.monotonic()
        self.exercise(runner,5)
        self.assertEqual(runner.finish(),runner.history.head)
        self.assertEqual(len(runner.history.line),12)
        self.assertEqual(len(runner.history._refs),27)
        self.assertEqual(len(runner.completed),5)
        self.assertEqual(runner.completed[3][0]['window']['start'],O+2900)
        self.assertEqual(runner.completed[4][0]['window']['prior'],O+2929)
        print('Fixture connection through final readback, ms',round((time.monotonic()-start)*1000),
              'Git calls',runner.history.git_calls,flush=True)
        with self.assertRaisesRegex(ValueError,'STOPPED'):
            runner.step('BUILD')
        plan = runner.completed[-1][0]['plan']
        original = plan['toolCommit']
        plan['toolCommit'] = '0'*40
        with self.assertRaisesRegex(ValueError,'HISTORY_DRIFT'):
            runner.finish()
        plan['toolCommit'] = original
        path = runner.history.root/runner.completed[-1][1]['independent']['path']
        path.write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'DIRTY|FILE_DRIFT'):
            runner.finish()

    def test_policy_elapsed_through_readback(self):
        # Offset both running clocks into the valid fixture interval. Measure
        # real Git, source replay, policy claim, observation and publication.
        runner = self.make()
        self.exercise(runner,3)
        start,wall = time.monotonic_ns(),time.time_ns()
        class Elapsed:
            def monotonic_ns(self):
                return 3900*NS+time.monotonic_ns()-start
            def time_ns(self):
                return (O+2900)*NS+time.time_ns()-wall
            def sleep(self,seconds):
                time.sleep(seconds)
        clock = Elapsed()
        for module in (a.clock,h,decision,op):
            self.enterContext(patch.object(module,'time',clock))
        def delayed(request,challenge,remaining):
            # No real TTY. The fake reader sees only the displayed challenge,
            # and cannot reply until the operator has shown all five questions.
            class Output(io.StringIO):
                def fileno(self):
                    return 8
            output = Output()
            def read(fd,size):
                self.assertEqual((fd,size),(7,257))
                message = output.getvalue()
                self.assertIn('All 21 owner permissions',message)
                code = re.search(r'^Challenge  ([a-f0-9]{16})$',message,re.MULTILINE)
                self.assertIsNotNone(code)
                self.assertGreater(remaining(),29)
                time.sleep(29)
                return (code.group(1)+' 21111\n').encode()
            with patch.object(decision.sys,'stdin') as stdin, patch.object(decision.sys,'stdout',output), \
                 patch.object(decision.os,'isatty',return_value=True), patch.object(decision.os,'get_blocking',return_value=True), \
                 patch.object(decision.os,'set_blocking'), patch.object(decision.os,'read',side_effect=read) as read_once, \
                 patch.object(decision.select,'select',side_effect=[([],[],[]),([7],[],[]),([],[],[])]):
                stdin.fileno.return_value = 7
                raw = REAL_PROMPT(request,challenge,remaining)
                read_once.assert_called_once()
                return raw
        with patch.object(decision,'_prompt',side_effect=delayed):
            runner.step('policy')
        elapsed = (time.monotonic_ns()-start)/NS
        self.assertGreaterEqual(elapsed,29)
        self.assertLess(elapsed,60)
        self.assertEqual(len(runner.completed),4)
        self.assertFalse(runner.verified)
        print('Disposable policy elapsed including 29s wait',round(elapsed,3),flush=True)

    def test_one_decision_at_a_time(self):
        runner = self.make()
        with patch.object(op,'_confirm',return_value='yes'),self.assertRaisesRegex(ValueError,'DECLINED'):
            runner.step('credential')
        self.assertEqual(len(runner.history.line),2)
        with self.assertRaisesRegex(ValueError,'STOPPED'):
            runner.step('credential')

    def test_changed_prompt_and_order(self):
        runner = self.make()
        def change(shown):
            shown['owner'] = 'other'
            return decision.reply(shown)
        with patch.object(op,'_confirm',side_effect=change),self.assertRaisesRegex(ValueError,'DECLINED'):
            runner.step('credential')
        with self.assertRaisesRegex(ValueError,'ORDER'):
            self.make().step('policy')

    def test_interruption_preserves_claim(self):
        runner = self.make()
        def interrupt(task):
            folder = runner.folder/task['binding']['operationId']
            folder.parent.mkdir(mode=0o700)
            folder.mkdir(mode=0o700)
            h.reserve(folder,task['binding'],runner.key)
            raise InterruptedError
        with patch.object(runner,'_worker',side_effect=interrupt),self.assertRaises(InterruptedError):
            runner.step('credential')
        self.assertTrue((runner.folder/runner.session['operations']['credential']/'FORWARD').exists())
        self.assertEqual(len(runner.history.line),3)
        with self.assertRaisesRegex(ValueError,'STOPPED'):
            runner.step('credential')

    def test_wrong_key_and_edited_outbox(self):
        runner = self.make()
        runner.step('credential')
        original = runner.key
        runner.key = os.urandom(32)
        with self.assertRaisesRegex(ValueError,'OUTBOX_AUTH'):
            runner._replay()
        runner.key = original
        path = runner.folder/('evidence-'+runner.session['operations']['credential'])
        path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError,'OUTBOX_AUTH'):
            runner._replay()

    def test_unknown_or_missing_group_stops_before_commit(self):
        runner = self.make()
        with patch.object(runner,'_worker',return_value=dict(status='UNKNOWN')), \
             self.assertRaisesRegex(ValueError,'INCOMPLETE_GROUP'):
            runner.step('credential')
        self.assertEqual(len(runner.history.line),3)

    def test_late_publication_cannot_advance(self):
        runner = self.make()
        publish = runner.history.publish
        def late(name,bundle):
            refs = publish(name,bundle)
            if 'result' in refs:
                self.clock.offset = 180
            return refs
        with patch.object(runner.history,'publish',side_effect=late),self.assertRaisesRegex(ValueError,'LATE'):
            runner.step('credential')
        with self.assertRaisesRegex(ValueError,'STOPPED'):
            runner.step('renewal')

    def test_lock_and_clocks(self):
        runner = self.make()
        with op.exclusive(runner.base),self.assertRaises(BlockingIOError),op.exclusive(runner.base):
            self.fail('overlap')
        anchor = (self.clock.time_ns(),self.clock.monotonic_ns())
        with patch.object(decision,'_sample',return_value=(anchor[0]+3*NS,anchor[1])), \
             self.assertRaisesRegex(ValueError,'CLOCK'):
            op._limits(anchor,anchor)
        with self.assertRaisesRegex(ValueError,'EXPIRED'):
            op._wait(anchor,O-180,O-120)
