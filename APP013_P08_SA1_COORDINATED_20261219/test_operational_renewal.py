"""Refusal, static source inspection and pure policy checks only. Never enable dispatch."""
import ast
from copy import deepcopy
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import operational_renewal as r
from review_controls import digest
import stage_native

OP = '14d36cde-e3cc-4e1b-a07b-eefdd2a20f4c'
ROLE = 'projects/example/roles/fixture'
MEMBER = 'user:example@example.invalid'


class Renewal(unittest.TestCase):
    def test_refusal_precedes_args_clock_and_imports(self):
        def unexpected(*args):
            self.fail('touched a gated callback')
        with self.assertRaisesRegex(ValueError,'^DISPATCH_DISABLED$'):
            r.run(None,unexpected,unexpected)

    def test_single_guarded_entry(self):
        source = (HERE/'operational_renewal.py').read_bytes()
        module = ast.parse(source)
        funcs = [node for node in module.body if isinstance(node,ast.FunctionDef)]
        self.assertEqual([f.name for f in funcs if not f.name.startswith('_')],['run'])
        run = next(f for f in funcs if f.name=='run')
        self.assertEqual([ast.unparse(s) for s in run.body[:2]],[
            'from operational_access import require_dispatch','require_dispatch()'])
        self.assertFalse(run.decorator_list)
        calls = [ast.unparse(n.func) for n in ast.walk(run) if isinstance(n,ast.Call)]
        self.assertEqual(calls.count('t.owned_process'),2)
        self.assertEqual(calls.count('t.bounded_http'),1)
        self.assertEqual(calls.count('reserve'),2)
        self.assertNotIn('exec',calls)
        self.assertEqual(source.count(b':setIamPolicy'),1)
        self.assertNotIn(b'generateAccessToken',source)
        for f in funcs:
            if f is not run:
                self.assertFalse(any(x in ast.unparse(f) for x in ('owned_process','bounded_http','os.environ')))

    def test_staged_signatures_and_exact_order(self):
        base = stage_native.ROOT/stage_native.SA1
        stage = ast.parse((base/'transport.py').read_bytes())
        signatures = {f.name:[arg.arg for arg in f.args.args] for f in stage.body if isinstance(f,ast.FunctionDef)}
        self.assertEqual(signatures['owned_process'][:4],['argv','deadline','env','limit'])
        self.assertEqual(signatures['bounded_http'],['method','url','body','headers','deadline','limit'])
        tree = ast.parse((HERE/'operational_renewal.py').read_bytes())
        calls = sorted((node.lineno,node.args[0].value) for node in ast.walk(tree)
                       if isinstance(node,ast.Call) and ast.unparse(node.func)=='request')
        self.assertEqual([step for _,step in calls],['SERVICE_ACCOUNT','ROLE','ACCOUNT_PERMISSIONS',
            'ACCOUNT_POLICY','POLICY_FRESH','POLICY_WRITE','FINAL_ROLE','FINAL_POLICY','FINAL_PERMISSIONS'])

    def test_account_and_permission_checks(self):
        number = '123456789012'
        target = 'fixture@example.invalid'
        account = dict(projectId='signmons',email=target,uniqueId=number,
                       name='projects/signmons/serviceAccounts/'+number)
        f = dict(target=target,accountIdSha256=digest(number))
        self.assertEqual(r._account(account,f),number)
        for delta in (dict(email='other'),dict(disabled=0),dict(uniqueId='123456789011'),dict(projectId='other')):
            with self.assertRaises(ValueError):
                r._account(dict(account,**delta),f)
        self.assertEqual(r._permissions(dict(permissions=['a']),['a','b']),dict(a=True,b=False))
        for bad in (['a','a'],['c'],None):
            with self.assertRaises(ValueError):
                r._permissions(dict(permissions=bad),['a','b'])

    def test_exact_role(self):
        f = dict(role=ROLE,permissions=['fixture.permission'])
        role = dict(name=ROLE,stage='GA',title='Signmons Build Access Token',
                    description='Signmons IT1-R1 operation '+OP,includedPermissions=f['permissions'])
        self.assertTrue(r._role(role,f,OP))
        for delta in (dict(includedPermissions=['extra']),dict(description='changed'),dict(deleted=0),dict(extra=0)):
            self.assertFalse(r._role(dict(role,**delta),f,OP))

    def test_readback_alone_cannot_confirm_write(self):
        steps = ['POLICY_WRITE','FINAL_ROLE','FINAL_POLICY','FINAL_PERMISSIONS']
        obs = dict(policyWrite='ACKNOWLEDGED',roleWrite='NOT_DISPATCHED',reason=None,
                   accountIdVerified=True,roleReadbackMatches=True,finalRoleMatches=True,
                   policyDeltaVerified=True,finalPermissions={'x':True},
                   ledger=[dict(step=s,httpStatus=200,category='HTTP_RESPONSE') for s in steps])
        self.assertTrue(r._confirmed(obs,steps))
        for change in (dict(policyWrite='UNKNOWN'),dict(policyWrite='REJECTED'),dict(reason='UNCONFIRMED'),
                       dict(roleWrite='ACKNOWLEDGED'),dict(policyDeltaVerified=1),dict(finalPermissions={'x':1}),
                       dict(finalRoleMatches=False),dict(ledger=obs['ledger'][:-1])):
            self.assertFalse(r._confirmed(dict(obs,**change),steps))

    def test_only_one_expired_binding_changes(self):
        # Import only the staged pure policy validator. No native launch or SDK constructor.
        base = stage_native.ROOT/stage_native.SA1
        sys.path.insert(0,str(base))
        try:
            import build
        finally:
            sys.path.pop(0)
        self.assertEqual(Path(build.__file__),base/'build.py')
        prior = dict(role=ROLE,members=[MEMBER],condition=dict(title='prior',expression='expired'))
        other = dict(role='roles/example',members=['user:another@example.invalid'])
        f = dict(role=ROLE,expectedPredecessor=prior,expiry='2020-01-01T00:00:00Z')
        raw = dict(version=3,etag='old',bindings=[other,prior],auditConfigs=[dict(service='example')])
        saved = deepcopy(raw)
        changed = r._replace(raw,f,OP,build)
        self.assertEqual(raw,saved)
        self.assertEqual(changed['etag'],'old')
        self.assertEqual(changed['bindings'][0],other)
        self.assertEqual(changed['bindings'][1],dict(prior,condition=dict(title='IT1-R11-'+OP,
                         expression="request.time < timestamp('2020-01-01T00:00:00Z')")))
        self.assertEqual(changed['auditConfigs'],raw['auditConfigs'])
        self.assertNotEqual(r._stamp(changed,build),r._stamp(dict(changed,etag='new'),build))
        self.assertEqual(r._stamp(changed,build,True),r._stamp(dict(changed,etag='new'),build,True))
        self.assertNotEqual(r._stamp(raw,build,True),r._stamp(changed,build,True))
        for delta in (dict(etag=''),dict(version=1),dict(bindings=[other]),dict(bindings=[prior,prior]),
                      dict(bindings=[prior,dict(other,condition=prior['condition'])]),
                      dict(bindings=[prior,dict(other,condition=dict(title='another',expression='x'),members=[MEMBER])])):
            with self.assertRaises(ValueError):
                r._replace(dict(raw,**delta),f,OP,build)
