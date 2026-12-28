"""Check the earlier Build budget with virtual clocks and the pinned proof ports."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))

import build_reserve as budget
import connected_operator as op
from connected_operator import a,s,digest
from test_attended_operator import Fixture

NS = a.clock.NS


class Reserve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = a.load_inputs()
        base = s.N.ROOT/s.N.SA1
        s.N._checkout(s.N.ROOT,s.N.COMMIT)
        sys.path.insert(0,str(base))
        try:
            import test_release as fixture
        finally:
            sys.path.pop(0)
        for m in (fixture,fixture.t,fixture.b,fixture.launch,fixture.c):
            if Path(m.__file__)!=base/(m.__name__+'.py'):
                raise AssertionError('STAGED_SOURCE')
        cls.fixture = fixture
        cls.inputs = inputs
        cls.origin = fixture.NOW-3420
        cls.archive = fixture.artifact.prepared_upload(fixture.OP,fixture.INPUTS,a.prior.archive(inputs[1]))
        reader = Fixture(inputs)
        cls.decision = s._task(reader,reader.packet_at(4),inputs)

    def setUp(self):
        f,O = self.fixture,self.origin
        self.w = a.clock.window('BUILD',O,O+3200,O+3260,O+2951)
        with patch.object(f,'upload_fixture',return_value=self.archive):
            self.plan = f.plan()
        self.plan['allowanceUsd'] = 0
        self.assertEqual(self.plan['execution'],'PROOF_ONLY')
        self.assertIsNone(self.plan['sdkReview'])
        self.assertIsNone(self.plan['decision'])
        self.snapshot = deepcopy(self.plan)
        self.task = dict(window=self.w,recordedNs=4260*NS,plan=self.plan)
        self.times = f.t.validate_plan(self.plan)
        self.offset = 3421
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(
            dir='/private/tmp',prefix='signmons-operation-')))
        self.ports = f.Ports(self.plan,self.archive[0])
        self.enterContext(patch.object(f.t,'PROJECT_PIN',digest('123456789012')))
        self.enterContext(patch.object(f.t,'ACCOUNT_PIN',digest('123456789123')))
        self.enterContext(patch.object(a.clock,'time',self))

    def time_ns(self):
        return (self.origin+self.offset)*NS

    def monotonic_ns(self):
        return (1000+self.offset)*NS

    def advance(self,delta):
        self.offset += delta

    def driver(self,closing=False):
        f = self.fixture
        obj = f.b.Build(self.plan,self.ports,self.root,clock=lambda:self.origin+self.offset,
                        monotonic=lambda:self.offset,pause=self.advance,mode='closeout' if closing else 'run')
        self.addCleanup(obj.close)
        return obj

    def test_bounds_fit_and_original_plan_survives(self):
        w = self.w
        d = budget.limits(self.origin)
        self.assertEqual([d[k]-self.origin for k in ('cutoff','workEnd','normalEnd','closeoutStartBy',
                                                   'cleanupEnd','purgeEnd')],[4530,6030,6390,6480,6840,6900])
        self.assertEqual(d['cutoff']-w['stop']-1000,50)
        self.assertEqual(d['workEnd']-d['cutoff']-1396,104)
        self.assertEqual(d['normalEnd']-d['workEnd'],360)
        self.assertEqual(d['closeoutStartBy']-d['normalEnd'],90)
        self.assertEqual(d['cleanupEnd']-d['closeoutStartBy'],360)
        self.assertEqual(d['purgeEnd']-d['cleanupEnd'],60)
        original = self.times.copy()
        primary = budget.runtime_times(w,self.times,'forward')
        self.assertEqual(primary,{k:d.get(k,v) for k,v in original.items()})
        self.assertEqual(self.times,original)
        self.assertEqual(budget.runtime_times(w,self.times,'closeout'),original)
        self.assertEqual(self.plan,self.snapshot)
        # Collection must not prematurely kill cleanup to enforce acceptance.
        self.assertEqual(s._phase(self.task,'forward')[1],w['normalEnd'])

    def test_unreviewed_offsets_and_wrong_modes(self):
        for field in self.times:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'BUILD_RUNTIME'):
                budget.runtime_times(self.w,dict(self.times,**{field:self.times[field]+1}),'forward')
            with self.assertRaisesRegex(ValueError,'BUILD_WINDOW'):
                budget.runtime_times(dict(self.w,**{field:self.w[field]+1}),self.times,'forward')
        for mode in ('purge','retry','run'):
            with self.assertRaises(ValueError):
                budget.runtime_times(self.w,self.times,mode)
        for origin in (None,True,0,1.5):
            with self.assertRaises(ValueError):
                budget.limits(origin)
        with self.assertRaisesRegex(ValueError,'BUILD_OPERATION'):
            budget.after_setup(self.driver(),self.task,'closeout')

    def test_after_constructor_admission_on_both_clocks(self):
        for mode,last in [('forward',3479),('closeout',6479)]:
            self.offset = last
            obj = self.driver(mode=='closeout')
            budget.after_setup(obj,self.task,mode)
            self.offset = last+1
            with self.assertRaisesRegex(ValueError,'WINDOW'):
                budget.after_setup(self.driver(mode=='closeout'),self.task,mode)
            self.offset = last
            with patch.object(self,'monotonic_ns',return_value=self.monotonic_ns()+NS), \
                 self.assertRaisesRegex(ValueError,'WINDOW'):
                budget.after_setup(self.driver(mode=='closeout'),self.task,mode)
        self.assertEqual(self.ports.calls,[])

    def test_primary_gate_stops_work_and_keeps_cleanup(self):
        obj = self.driver()
        budget.after_setup(obj,self.task,'forward')
        self.offset = 6029
        self.assertEqual(obj.gate(),self.origin+6030)
        self.offset += 1
        with self.assertRaisesRegex(self.fixture.c.Stop,'BUILD_DEADLINE'):
            obj.gate()
        self.offset = 6389
        self.assertEqual(obj.gate(True),self.origin+6390)
        self.offset += 1
        with self.assertRaisesRegex(self.fixture.c.Stop,'BUILD_DEADLINE'):
            obj.gate(True)
        self.assertEqual(self.plan,self.snapshot)

    def test_submission_stops_at_reduced_cutoff(self):
        obj = self.driver()
        budget.after_setup(obj,self.task,'forward')
        self.offset = 4530
        with self.assertRaisesRegex(self.fixture.c.Stop,'BUILD_START_CUTOFF'):
            obj.observe()
        self.assertEqual(self.ports.calls,[])

    def test_primary_exit_rechecked_after_cleanup_and_at_readback(self):
        w = self.decision['window']
        budget.primary_exit(w,w['origin']+6389)
        from test_connected_operator import Synthetic
        from types import SimpleNamespace
        from integrated_records import _build
        task = self.decision
        runner = SimpleNamespace(inputs=self.inputs)
        rows = Synthetic.fixture_rows(runner,task)
        rows['INDEPENDENT']['completedAt'] = a.stamp(w['origin']+6600)
        rows['PURGE'].update(completedAt=a.stamp(w['origin']+6750),
                             resultSha256=digest(rows['INDEPENDENT']))
        rows['RESULT']['completedAt'] = a.stamp(w['origin']+6389)
        self.assertEqual(op._validate(task,rows,None,self.inputs),w['origin']+6750)
        for second in (6390,6479):
            rows['RESULT']['completedAt'] = a.stamp(w['origin']+second)
            self.assertEqual(_build(task['plan'],task['binding'],w,rows,self.inputs[3].c),w['origin']+6750)
            with self.assertRaisesRegex(ValueError,'PRIMARY_HANDOFF_LATE'):
                op._validate(task,rows,None,self.inputs)
        with self.assertRaisesRegex(ValueError,'PRIMARY_HANDOFF_LATE'):
            budget.primary_exit(w,w['start']-1)

    def test_proof_build_and_independent_readback(self):
        f = self.fixture
        obj = self.driver()
        budget.after_setup(obj,self.task,'forward')
        self.assertEqual(obj.p,self.snapshot)
        result = obj.run()
        self.assertEqual(result['status'],'BUILD_AWAITING_INDEPENDENT')
        self.assertEqual(self.ports.calls.count(('submit',False)),1)
        self.assertTrue(result['grantsAbsent'])
        budget.primary_exit(self.w,self.origin+self.offset)
        prior = self.ports
        self.ports = f.Ports(self.plan,b'')
        for name in s.native.proof.FIELDS:
            setattr(self.ports,name,deepcopy(getattr(prior,name)))
        self.offset = 6479
        closer = self.driver(True)
        budget.after_setup(closer,self.task,'closeout')
        self.assertEqual(closer.times,self.times)
        done = closer.closeout()
        self.assertTrue(done['grantsAbsent'] and done['registryDigestVerified'] and done['sourceVerified'])
        self.assertEqual(done['status'],'BUILT')
        self.assertTrue(all(cleanup for _,cleanup in self.ports.calls))
        self.assertEqual(self.plan,self.snapshot)

    def test_forward_expiry_still_removes_synthetic_grants(self):
        obj = self.driver()
        budget.after_setup(obj,self.task,'forward')
        original = self.ports.call
        deadlines = []
        def expire(name,variables,end,cleanup):
            deadlines.append((name,end,cleanup))
            if name=='poll' and not cleanup:
                self.offset = 6030
            return original(name,variables,end,cleanup)
        self.ports.call = expire
        result = obj.run()
        self.assertEqual(result['status'],'BUILD_UNCONFIRMED')
        self.assertTrue(result['grantsAbsent'])
        self.assertFalse(any(self.ports.members.values()))
        self.assertEqual(self.ports.calls.count(('submit',False)),1)
        self.assertIn(('submit',self.origin+4530,False),deadlines)
        self.assertIn(('poll',self.origin+6030,False),deadlines)
        self.assertIn(('poll',self.origin+6390,True),deadlines)
        self.assertEqual(self.plan,self.snapshot)


if __name__=='__main__':
    unittest.main()
