"""Isolated tests of the binding and handoff. Never open an operator or worker."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import attended_activation as gate
import connected_operator as op
import operational_credential
import operational_renewal
from connected_operator import s,a,h,digest,encode
from test_attended_operator import Fixture,O


class Admission(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = a.load_inputs()
        source = Fixture(inputs)
        cls.session = source.data[source.packet['setup']['path']]
        cls.key = b'x'*32
        cls.tasks = [s._task(source,source.packet_at(i),inputs) for i in range(5)]

    def action(self,index):
        task = self.tasks[index]
        return gate._Action(self.session,task,self.key,task['binding']['decisionCommit'],index)

    def payload(self,i,mode):
        task = self.tasks[i]
        b = task['binding']
        data = dict(name=b['name'],session=self.session,mode=mode,key=self.key.hex(),head=b['decisionCommit'])
        if i in (0,1):
            return dict(data,bindingSha256=digest(task),ledgerSha256=None if mode=='forward' else '1'*64)
        return dict(data,taskSha256=digest(task))

    def test_nine_bound_phases_no_policy_child_no_reuse(self):
        count = 0
        for i,modes in enumerate((('forward','purge'),)*3+((),('forward','closeout','purge'))):
            action = self.action(i)
            for mode in modes:
                row = self.payload(i,mode)
                self.assertEqual(action.take(encode(row),self.tasks[i]),row)
                with self.assertRaisesRegex(ValueError,'CHILD_ORDER'):
                    action.take(encode(row),self.tasks[i])
                count += 1
            self.assertFalse(action.modes)
            with self.assertRaisesRegex(ValueError,'CHILD_ORDER'):
                action.take(encode(self.payload(i,'forward')),self.tasks[i])
        self.assertEqual(count,9)
        self.assertFalse(gate.allowed(op.Operator._worker.__code__))

    def test_wrong_order_head_session_and_stage(self):
        task = self.tasks[4]
        b = task['binding']
        head = b['decisionCommit']
        for session,rev,index in ((self.session,'0'*40,4),(self.session,head,3),
                                  (dict(self.session,owner='Other'),head,4)):
            with self.assertRaisesRegex(ValueError,'ACTION_BINDING'):
                gate._Action(session,task,self.key,rev,index)
        action = self.action(4)
        for change in (dict(mode='closeout'),dict(mode='purge'),dict(head='0'*40),dict(name='policy'),
                       dict(key='11'*32),dict(taskSha256='2'*64),dict(session={})):
            with self.assertRaisesRegex(ValueError,'CHILD_ORDER|ACTION_DRIFT'):
                action.take(encode(dict(self.payload(4,'forward'),**change)),task)
        altered = deepcopy(task)
        altered['window']['stop'] += 1
        with self.assertRaisesRegex(ValueError,'ACTION_DRIFT'):
            action.match(self.session,altered,self.key)

    def test_private_tag_binds_both_processes_and_exact_packet(self):
        data = self.payload(0,'forward')
        raw = encode(data)
        folder,label,tag = gate._marker(data,raw,111,222)
        self.assertEqual(folder.name,'signmons-attended-'+self.session['session'])
        with tempfile.TemporaryDirectory(dir='/private/tmp',prefix='signmons-connection-test-') as tmp:
            root = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                gate._consume(root,label,tag)
            with h._directory(root,True) as fd:
                h._write(fd,label,tag)
            for row,pid,cid in ((data,110,222),(data,111,223),(dict(data,head='a'*40),111,222),
                                (dict(data,key='11'*32),111,222)):
                other = gate._marker(row,encode(row),pid,cid)[2]
                with self.assertRaisesRegex(ValueError,'CHILD_AUTH'):
                    gate._consume(root,label,other)
            gate._consume(root,label,tag)
            with self.assertRaises(FileExistsError):
                gate._consume(root,label,tag)
            self.assertEqual([p.read_bytes() for p in root.iterdir()],[tag,tag])
            self.assertEqual(len(tag),32)

    def test_malformed_handshake(self):
        data = self.payload(0,'forward')
        for row in (dict(data,mode='closeout'),dict(data,key='00'*32),dict(data,name='policy'),
                    dict(data,session=dict(self.session,session='../bad'))):
            with self.assertRaises(ValueError):
                gate._marker(row,encode(row),111,222)
        with self.assertRaisesRegex(ValueError,'HANDOFF_PACKET'):
            gate._marker(data,encode(data)+b' ',111,222)

    def test_role_table_with_inert_objects(self):
        state = SimpleNamespace(parent=None,stage=None)
        def permits(fn):
            return gate._route(state,fn.__code__,111)
        self.assertTrue(permits(op.History.publish))
        self.assertTrue(permits(op.Operator._worker))
        for fn in (s.attended,s.access.execute,s.access.recover,s.records.policy_attended,
                   s.native.run_external,operational_credential.run,operational_renewal.run):
            self.assertFalse(permits(fn))
        state.stage = self.action(3)
        self.assertTrue(permits(op.Operator._policy))
        self.assertTrue(permits(s._publication))
        self.assertFalse(permits(s.attended))
        self.assertFalse(permits(s.records.policy_attended))
        for i in (0,1,2,4):
            state.stage = self.action(i)
            self.assertTrue(permits(s.attended))
            self.assertFalse(permits(s.access.recover))
            self.assertFalse(permits(s.native.run_external))
            self.assertFalse(permits(op.History.publish))
            self.assertEqual(permits(s.access.execute),i<2)
        for i in (0,1,2,4):
            for mode in self.action(i).modes:
                state = SimpleNamespace(parent=111,data=self.payload(i,mode),checked=False)
                worker = (operational_credential.run,operational_renewal.run,s.native.run_external,
                          None,s.native.run_external)[i]
                entry = s.access._child if i<2 else s._child
                self.assertFalse(gate._route(state,entry.__code__,110))
                self.assertTrue(permits(entry))
                self.assertFalse(permits(worker))
                state.checked = True
                self.assertFalse(permits(entry))
                self.assertEqual(permits(worker),i>=2 or mode=='forward')
                self.assertFalse(permits(s.access.execute))
        self.assertFalse(gate.allowed(op.History.publish.__code__))

    def test_no_permission_for_imported_entry_or_packet(self):
        with patch.object(gate.sources,'verify',side_effect=AssertionError), \
             patch.object(op,'terminal',side_effect=AssertionError):
            for fn,args in ((gate.entry,('f'*40,)),(gate.packet,()),(gate.check_child,(None,)),
                            (gate.match,(None,None,None)),(gate.issue,(None,None,None)),
                            (op._session,(None,None,None)),(s.access.recover,(None,None,None))):
                with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
                    fn(*args)
            for context in (gate.operator(self.session),gate.stage(self.session,self.tasks[0],self.key,'a'*40),
                            gate.child('supervised_entry.py'),gate.child('operational_access.py')):
                with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'), context:
                    self.fail('imported entry')
        self.assertFalse(vars(gate._active))

    def test_closeout_entry_earlier_than_cleanup_end(self):
        task = self.tasks[4]
        w = task['window']
        def at(offset):
            t = O+offset
            return a.clock.evaluate('BUILD',w,w['recorded'],task['recordedNs'],'closeout',
                                    t*a.clock.NS,task['recordedNs']+(t-w['recorded'])*a.clock.NS)
        self.assertEqual(at(6479),O+6479)
        for second in (6480,6839,6840):
            with self.assertRaisesRegex(ValueError,'WINDOW'):
                at(second)

    def test_current_pins_and_historical_supervisor(self):
        pins = gate.sources.candidate()['modules']
        for name in (*gate.sources.NEW,'connected_operator.py','connected_decision.py',
                     'supervised_entry.py','operational_access.py','activation_package.py'):
            self.assertEqual(pins[name],digest(gate.sources.compare(name)))
        self.assertEqual(s.OUTPUT.read_bytes(),a.prior.op.planner.encode(s.manifest()))
