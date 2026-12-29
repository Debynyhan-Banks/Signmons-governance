"""Contract integration. No guard changes, private user state or provider actions."""
from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import Mock, patch
import unittest
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parent))
import connected_operator as op
from connected_operator import a, h, encode, digest, decision, NS
from test_attended_operator import Fixture, TIMES, O


sys.path.insert(0,str(op.HERE.parent/op.sources.POLICY_DIR))
from test_policy_explanation import good, wire


def simulated(query):
    reply = good(query.when)
    del reply['denyPolicyExplanation']['explainedResources']
    return 200,wire(reply)


def staged_build():
    native = a.prior.native
    base = native.ROOT/native.SA1
    sys.path.insert(0,str(base))
    try:
        import build
    finally:
        sys.path.pop(0)
    assert Path(build.__file__)==base/'build.py'
    return build


def renewal_projection(task):
    import operational_renewal as renewal
    ctx = op.s.previous.route(task,'forward')
    raw = encode(ctx)
    w,effective = renewal._effective(ctx)
    assert encode(ctx)==raw and w==task['window']
    return ctx,effective


def proposal(task):
    # Only the pure row comparison. No SDK, worker execution or policy access.
    import operational_renewal as renewal
    ctx,f = renewal_projection(task)
    b = ctx['binding']
    prior = f['expectedPredecessor']
    assert prior!=ctx['forward']['expectedPredecessor']
    before = dict(version=3,etag='fixture-only',bindings=[prior])
    return renewal._replace(before,f,b['operationId'],staged_build())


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
            if name=='renewal':
                self.renewed = proposal(task)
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
        self.prompt = self.enterContext(patch.object(decision,'_prompt',side_effect=AssertionError))
        self.enterContext(patch.object(decision,'observer',side_effect=AssertionError))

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
        runner.policy_source = Mock(side_effect=simulated)
        return runner

    def test_only_exact_verified_binding_can_be_replaced(self):
        import operational_renewal as renewal
        source = Fixture(self.inputs)
        packet = source.packet_at(1)
        task = op.s._task(source,packet,self.inputs)
        ctx,f = renewal_projection(task)
        template = ctx['forward']
        op_id = task['binding']['operationId']
        prior = f['expectedPredecessor']
        old = template['expectedPredecessor']
        self.assertEqual(f,dict(template,expectedPredecessor=prior))
        self.assertEqual(prior,decision.predecessor(self.inputs[0],O-120,()))
        other = dict(role='roles/example',members=['user:other@example.invalid'])
        policy = dict(version=3,etag='disposable',bindings=[other,prior])
        original = deepcopy(policy)
        build = staged_build()
        # The old worker fails on the last verified row. The correction replaces only it.
        with self.assertRaisesRegex(ValueError,'R11_POLICY_TARGET'):
            renewal._replace(policy,template,op_id,build)
        updated = renewal._replace(policy,f,op_id,build)
        self.assertEqual(policy,original)
        changed = dict(prior,condition=dict(title='IT1-R11-'+op_id,
                       expression="request.time < timestamp('"+a.stamp(O+6960)+"')"))
        self.assertEqual(updated,dict(policy,bindings=[other,changed]))
        for rows in ([],[old],[prior,prior],[prior,old],[changed],
                     [dict(prior,role='roles/wrong')],[dict(prior,members=other['members'])],
                     [dict(prior,condition=dict(prior['condition'],expression='expired'))],
                     [dict(prior,condition=dict(prior['condition'],title='other'))]):
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                renewal._replace(dict(policy,bindings=rows),f,op_id,build)
        for field,value in (('expectedPredecessor',prior),('permissions',[]),('role','other'),
                            ('expiry',a.stamp(O+6961)),('target','other@example.invalid')):
            tampered = deepcopy(ctx)
            tampered['forward'][field] = value
            with self.subTest(field=field),self.assertRaises(ValueError):
                renewal._effective(tampered)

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
        grant = runner.renewed['bindings'][0]
        self.assertEqual(grant['condition']['title'],'IT1-R11-'+runner.session['operations']['renewal'])
        self.assertIn(a.stamp(O+6960),grant['condition']['expression'])
        self.assertEqual(runner.completed[3][0]['window']['start'],O+2900)
        self.assertEqual(runner.completed[4][0]['window']['prior'],O+2900)
        self.assertIs(type(runner)._policy,op.Operator._policy)
        runner.policy_source.assert_called_once()
        self.prompt.assert_not_called()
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
        # Exercise a slow local decision publication and the observed response shape.
        publish = runner.history.publish
        def delayed(name,bundle):
            refs = publish(name,bundle)
            if a.filename(runner.history.sid,'policy','APPROVAL') in bundle:
                time.sleep(29)
            return refs
        def read(query):
            time.sleep(0.818)
            return simulated(query)
        runner.policy_source.side_effect = read
        with patch.object(runner.history,'publish',side_effect=delayed):
            runner.step('policy')
        runner.policy_source.assert_called_once()
        self.prompt.assert_not_called()
        self.assertEqual(len(runner.history._refs),21)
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
