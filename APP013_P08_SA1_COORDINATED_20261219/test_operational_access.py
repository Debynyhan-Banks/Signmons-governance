"""Refusal and source review only. Never enable a worker or inspect a private path."""
import ast
import inspect
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import operational_access as op
from test_attended_operator import Fixture,O

NS = op.a.clock.NS


class Source(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = op.a.load_inputs()
        cls.windows = (op.a.clock.window('credential',O,O-130,O-120,None),
                       op.a.clock.window('renewal',O,O+210,O+240,O+150))

    def test_no_dispatch_even_with_empty_arguments(self):
        self.assertIsInstance(ast.parse(inspect.getsource(op.require_dispatch)).body[0].body[-1],ast.Raise)
        for fn in (op.execute,op.recover,op._wait_for_purge,op._finish,op._capture,op._spawn,
                   op._child,op._purge,op._forward,op._prior):
            body = ast.parse(inspect.getsource(fn)).body[0].body
            self.assertEqual(ast.unparse(body[int(ast.get_docstring(ast.parse(
                inspect.getsource(fn)).body[0]) is not None)]),'require_dispatch()')
            with self.assertRaisesRegex(ValueError,'^DISPATCH_DISABLED$'):
                fn(*([None]*len(inspect.signature(fn).parameters)))

    def test_cli_refuses_private_modes(self):
        for args in ([],['--run'],['--check','--child'],['--purge'],['--child']):
            with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
                op.main(args)
        p = subprocess.run([sys.executable,'-IBS',op.__file__,'--child'],input=b'not a packet',
                           capture_output=True,timeout=10)
        self.assertNotEqual(p.returncode,0)
        self.assertEqual(p.stdout,b'')
        self.assertIn(b'DISPATCH_DISABLED',p.stderr)
        self.assertNotIn(b'not a packet',p.stderr)

    def test_inventory_scope_and_drift(self):
        for name in op.STAGES:
            plan = self.inputs[0][name]['forward']
            self.assertEqual(op.digest(op._inventory(name,plan)),plan['sdkInventorySha256'])
            for edits in [dict(sdkFiles=plan['sdkFiles']+1),dict(sdkInventorySha256='0'*64)]:
                with self.assertRaisesRegex(ValueError,'SDK_INVENTORY'):
                    op._inventory(name,dict(plan,**edits))
        with self.assertRaisesRegex(ValueError,'STAGE'):
            op._inventory('BUILD',None)

    def test_private_paths_derived_from_committed_identifiers(self):
        records = Fixture(self.inputs)
        for j,name in enumerate(op.STAGES):
            task = op.previous.prepare(records,records.packet_at(j),self.inputs)
            folder,root = op._paths(task)
            b = task['binding']
            self.assertEqual(folder,Path('/private/tmp')/('signmons-attended-'+b['session'])/b['operationId'])
            self.assertEqual(root,Path('/private/tmp')/(op.access.PREFIX[name]+b['operationId']))
            task['recordedNs'] += 1
            with self.assertRaisesRegex(ValueError,'ENTRY'):
                op._paths(task)

    def sample(self,w,phase,wall,delta=0,gate=None):
        gate = gate or op._clock(dict(window=w,recordedNs=1000*NS))
        mono = wall+(1000-w['recorded'])*NS+delta
        with patch.object(op.time,'time_ns',return_value=wall),patch.object(op.time,'monotonic_ns',return_value=mono):
            return gate(phase)

    def test_both_clocks_inside_each_window(self):
        for w in self.windows:
            for phase,end in [('entry','stop'),('work','workEnd'),('cleanup','cleanupEnd'),
                              ('purge','purgeEnd'),('preliminary','preliminaryStop'),('write','cutoff')]:
                if phase in ('preliminary','write') and w['name']=='credential':
                    with self.assertRaisesRegex(ValueError,'PHASE'):
                        op._bounds(w,phase)
                    continue
                first,last = w['stop' if phase=='purge' else 'start']*NS,w[end]*NS
                self.assertEqual(self.sample(w,phase,first),first//NS)
                self.sample(w,phase,last-1)
                for stamp,delta in [(first-1,1),(first,-1),(last,-1),(last-1,1),(first,2*NS+1)]:
                    with self.assertRaisesRegex(ValueError,'DEADLINE'):
                        self.sample(w,phase,stamp,delta)

    def test_clock_reversal(self):
        for w in self.windows:
            for delta in (-2,2):
                gate = op._clock(dict(window=w,recordedNs=1000*NS))
                start = (w['start']+1)*NS
                self.sample(w,'entry',start,gate=gate)
                with self.assertRaisesRegex(ValueError,'DEADLINE'):
                    self.sample(w,'entry',start-delta//2,delta,gate)

    def test_no_seal_on_unconfirmed_exit(self):
        ok = dict(leaderReaped=True,groupAbsent=True)
        op._check_exit('credential',op.encode(ok))
        for field in ok:
            for val in (False,1,None):
                with self.assertRaisesRegex(ValueError,'UNVERIFIED_EXIT'):
                    op._check_exit('credential',op.encode(dict(ok,**{field:val})))
        op._check_exit('renewal',op.encode(dict(independentGroupAbsence='NOT_MEASURED')))
        with self.assertRaisesRegex(ValueError,'EXIT_EVIDENCE'):
            op._check_exit('renewal',op.encode(dict(independentGroupAbsence=True)))

    def test_cleanup_only_after_capture_and_seal(self):
        for fn,parts in [(op.execute,['_spawn(','_capture(','a.exact(','_wait_for_purge(','h.save(','_finish(']),
                         (op._purge,['h.recover(','fcntl.flock(','h._ledger(','digest(h._read(','os.unlink(','root.rmdir()']),
                         (op._finish,['_spawn(','supervisor._sealed(','lexists(','supervisor.completion(','_prior(']),
                         (op._resolve,["records.line",'_reader(','manifest()','writer.packet(','previous.prepare(','HEAD_DRIFT'])]:
            source = inspect.getsource(fn)
            order = [source.index(part) for part in parts]
            self.assertEqual(order,sorted(order))
        for fn in (op._purge,op.recover):
            for word in ('_forward(','execute(','_inventory(','subprocess','worker.run','h.reserve('):
                self.assertNotIn(word,inspect.getsource(fn))

    def test_isolated_child_and_no_secret_arguments(self):
        call, = [n for n in ast.walk(ast.parse(inspect.getsource(op._spawn)))
                 if isinstance(n,ast.Call) and ast.unparse(n.func)=='subprocess.Popen']
        self.assertEqual(ast.unparse(call.args[0]),"[sys.executable, '-IBS', str(HERE / 'operational_access.py'), '--child']")
        self.assertEqual({k.arg:ast.unparse(k.value) for k in call.keywords},
            dict(env='env',cwd='NATIVE.ROOT',start_new_session='True',stdin='subprocess.PIPE',
                 stdout='subprocess.PIPE',stderr='subprocess.PIPE'))
