"""Refusal, static source contracts and pure outcome checks only."""
import ast
import itertools
import json
from pathlib import Path
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import operational_credential as procedure
import stage_native as staged
from review_controls import digest


class Credential(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = ast.parse(Path(procedure.__file__).read_bytes())
        cls.run_body = next(n for n in cls.tree.body if isinstance(n,ast.FunctionDef) and n.name=='run')
        cls.calls = [n for n in ast.walk(cls.run_body) if isinstance(n,ast.Call)]

    def test_unconditional_hold_before_input(self):
        def fail(*_):
            self.fail('Callback reached')
        with self.assertRaisesRegex(ValueError,'^DISPATCH_DISABLED$'):
            procedure.run(None,fail,fail)
        first,second = self.run_body.body[:2]
        self.assertEqual(ast.unparse(first),'from operational_access import require_dispatch')
        self.assertEqual(ast.unparse(second),'require_dispatch()')
        self.assertEqual([f.name for f in self.tree.body if isinstance(f,ast.FunctionDef)],['_outcome','run'])
        self.assertFalse(any(isinstance(n,ast.Call) for n in self.tree.body))

    def test_no_unknown_or_incomplete_success(self):
        for flags in itertools.product((False,True), repeat=5):
            valid, refreshed, covered, interrupted, reserved = flags
            status = procedure._outcome(valid,refreshed,covered,interrupted,int(reserved))
            self.assertEqual(status=='VALID_THROUGH_CUTOFF',flags==(True,True,True,False,True))
            if not reserved:
                self.assertEqual(status,'RENEWAL_UNCONFIRMED')
        for index in range(5):
            args = [True,True,True,False,1]
            args[index] = None
            self.assertNotEqual(procedure._outcome(*args),'VALID_THROUGH_CUTOFF')

    def test_staged_public_source_signatures(self):
        app = staged.ROOT/staged.APP
        folder = app/staged.QUAL
        raw = (folder/'source-manifest.json').read_bytes()
        self.assertEqual(digest(raw),procedure.MANIFEST)
        manifest = json.loads(raw)
        # Read only public helper source, never paths from the SDK inventory.
        def signatures(path,pin):
            src = path.read_bytes()
            self.assertEqual(digest(src),pin)
            return {node.name:tuple(arg.arg for arg in node.args.args)
                    for node in ast.walk(ast.parse(src)) if isinstance(node,ast.FunctionDef)}
        file = 'qualification_launch.py'
        q = signatures(folder/file,manifest['files'][file])
        self.assertEqual(q['sdk_environment'],('environment',))
        self.assertEqual(q['current_module'],('name',))
        tree = ast.parse((folder/file).read_bytes())
        native = next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='NativeIO')
        methods = {n.name:ast.unparse(n.args) for n in native.body if isinstance(n,ast.FunctionDef)}
        self.assertEqual(methods['__init__'],'self, clock, operation_id')
        self.assertEqual(methods['close'],'self, deadline')
        file = 'p08-narrow-access-check-local-20261101/source/access_check.py'
        acl = signatures(app/file,manifest['producerDependencies'][file])
        self.assertEqual(acl['config_snapshot'],('root','env'))
        self.assertEqual(acl['read_cached_token'],('root','purge_end','env'))
        self.assertEqual(acl['http_deadline'],('seconds',))

    def test_one_refresh_and_one_reserved_conditional_check(self):
        def one(name):
            result = [c for c in self.calls if ast.unparse(c.func)==name]
            self.assertEqual(len(result),1,name)
            return result[0]
        popen = one('subprocess.Popen')
        self.assertEqual(ast.unparse(popen.args[0]),'argv')
        self.assertEqual({k.arg:ast.unparse(k.value) for k in popen.keywords},dict(
            cwd='staged.ROOT',env='env',start_new_session='True',stdin='subprocess.DEVNULL',
            stdout='subprocess.DEVNULL',stderr='subprocess.DEVNULL'))
        reserve = one('reserve')
        self.assertEqual(ast.literal_eval(reserve.args[0]),'cache-reservation.json')
        read = one('acl.read_cached_token')
        self.assertEqual(ast.unparse(read.args[1]),"w['coverageThrough']")
        self.assertTrue(one('_bind').lineno<popen.lineno<one('io.close').lineno<reserve.lineno
                        <one('acl.http_deadline').lineno<read.lineno)
        self.assertTrue(any(isinstance(n,ast.Expr) and n.value is read for n in ast.walk(self.run_body)))
        self.assertEqual({ast.literal_eval(c.args[0]) for c in self.calls if ast.unparse(c.func)=='gate'},
                         {'entry','work','cleanup'})
        self.assertFalse({'print','exec','eval','subprocess.run','os.system'} &
                         {ast.unparse(c.func) for c in self.calls})


if __name__=='__main__':
    unittest.main()
