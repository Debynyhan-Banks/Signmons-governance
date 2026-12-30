"""Synthetic responses through the pinned transport. No provider or SDK calls."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_policy as policy
import attended_operator as a
from review_controls import digest

sys.path.insert(0, str(HERE.parent/policy.sources.POLICY_DIR))
from test_policy_explanation import good, wire

NUMBER = '123456789012'
OK = {'state':'MISSING_ALLOW_NO_DENY'}


def fixture(transport):
    """Use an inert transport without calling its operational constructor."""
    ports = object.__new__(transport.NativeTransport)
    ports.p = dict(stage='BUILD', execution='EXTERNAL', inventory=transport.vectors(dict(stage='BUILD')),
                   resources=dict(projectNumberSha256=digest(NUMBER)), limits={'https':220})
    ports.mode, ports.closed, ports.active = 'run', False, None
    ports.owner_token = 'fixture-only'
    ports.origin = ports.last = time.time()
    ports.mono = time.monotonic()
    ports.times = dict(start=ports.origin-1, workEnd=ports.origin+60)
    ports.counts = dict(https=0)
    ports.context = dict(number=NUMBER)
    ports.operation = SimpleNamespace(ports=ports, p=deepcopy(ports.p), mode='run', calls=17,
        named={policy.NAME:1}, dispatch_reservation=(17, policy.NAME, digest({}), False))
    return ports


def response(body):
    when = json.loads(body)['accessTuple']['conditionContext']['request']['receiveTime']
    doc = good(when)
    del doc['denyPolicyExplanation']['explainedResources']
    return doc


class BuildPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a.load_inputs()
        import transport
        cls.t = transport
        cls.reader, cls.source = policy.contract()

    def setUp(self):
        self.enterContext(patch.object(self.t, 'PROJECT_PIN', digest(NUMBER)))
        self.enterContext(patch.object(self.reader, 'PROJECT_PIN', digest(NUMBER)))
        self.http = self.enterContext(patch.object(self.t, 'bounded_http', side_effect=self.reply))
        self.enterContext(patch.object(self.t, 'owned_process', side_effect=AssertionError))
        self.ports = fixture(self.t)
        self.end = time.time()+6

    def reply(self, method, url, body, headers, end, *, limit):
        self.assertEqual((method, url, limit), ('POST', self.source.URL, 131072))
        self.assertEqual(headers, {'Authorization':'Bearer fixture-only', 'x-goog-user-project':'signmons',
             'Content-Type':'application/json', 'X-Goog-FieldMask':self.reader.FIELDS})
        self.assertLessEqual(end-time.monotonic(), 6.01)
        doc = response(body)
        target = deepcopy(doc['accessTuple'])
        del target['permissionFqdn']
        self.assertEqual(json.loads(body), dict(accessTuple=target))
        return 200, {}, wire(doc)

    def read(self):
        return self.ports.call(policy.NAME, {}, self.end)

    def test_isolated_child_needs_no_parent_imports(self):
        code = ('import sys;sys.path.insert(0,sys.argv[1]);import build_policy as p;'
                'assert "policy_explanation" not in sys.modules;'
                'paths=sys.path[:];p.contract();assert paths==sys.path')
        subprocess.run([sys.executable,'-IBS','-c',code,str(HERE)], cwd=a.prior.native.ROOT,
                       check=True, timeout=10)

    def test_first_read_shape_and_one_fresh_reservation(self):
        original = self.t.NativeTransport.quota_read
        plan = deepcopy(self.ports.p)
        policy.bind(self.ports, self.t)
        self.assertEqual(self.read(), OK)
        self.assertEqual(self.ports.counts['https'], 1)
        self.assertEqual(self.http.call_args.args[3], {})
        self.assertEqual(self.ports.p, plan)
        self.assertIs(self.t.NativeTransport.quota_read, original)
        with self.assertRaises(ValueError):
            self.read()
        with self.assertRaises(ValueError):
            policy.bind(self.ports, self.t)
        self.http.assert_called_once()

    def test_incomplete_and_conflicting_replies_stop_without_retry(self):
        for key in ('denyPolicyExplanation','allowPolicyExplanation','pabPolicyExplanation',
                    'accessTuple','overallAccessState','wrong_time','wrong_account',
                    'allowed','unknown','denied','boundary','duplicate','oversized'):
            def altered(method, url, body, headers, end, **kw):
                doc = response(body)
                if key in doc:
                    del doc[key]
                elif key == 'wrong_time':
                    doc['accessTuple']['conditionContext']['request']['receiveTime'] = '2001-01-01T00:00:00Z'
                elif key == 'wrong_account':
                    doc['accessTuple']['principal'] = 'someone@example.invalid'
                elif key == 'allowed':
                    doc['allowPolicyExplanation']['allowAccessState'] = 'ALLOW_ACCESS_STATE_GRANTED'
                elif key == 'unknown':
                    doc['overallAccessState'] = 'UNKNOWN_INFO'
                elif key == 'denied':
                    doc['denyPolicyExplanation']['denyAccessState'] = 'DENY_ACCESS_STATE_DENIED'
                elif key == 'boundary':
                    doc['pabPolicyExplanation']['principalAccessBoundaryAccessState'] = 'PAB_ACCESS_STATE_DENIED'
                elif key == 'duplicate':
                    return 200, {}, b'{"overallAccessState":"CANNOT_ACCESS",'+wire(doc)[1:]
                else:
                    return 200, {}, wire(doc).ljust(131073)
                return 200, {}, wire(doc)
            with self.subTest(key=key):
                self.http.side_effect = altered
                self.refuse()

    def refuse(self):
        self.http.reset_mock()
        self.ports = fixture(self.t)
        policy.bind(self.ports, self.t)
        with self.assertRaisesRegex(ValueError, '^QUOTA_ACCESS_UNKNOWN$') as error:
            self.read()
        self.assertIsNone(error.exception.__context__)
        self.assertEqual(self.http.call_args.args[3], {})
        with self.assertRaisesRegex(ValueError, 'RESERVATION'):
            self.read()
        self.http.assert_called_once()

    def test_failed_request_status_and_time_limits(self):
        for code in (200.0, 201, 204, 302, 400, 403, 500):
            with self.subTest(code=code):
                self.http.side_effect = lambda *args, **kw: (code, {}, wire(response(args[2])))
                self.refuse()
        self.http.side_effect = TimeoutError('fixture-only')
        self.refuse()
        def late(*args, **kw):
            self.enterContext(patch.object(policy.time,'monotonic',return_value=args[4]))
            return 200, {}, wire(response(args[2]))
        self.http.side_effect = late
        self.refuse()

    def test_wrong_project_or_call_context_refused_before_request(self):
        for reason in ('number','project','owner','action','cleanup','unreserved','wrong_op','count','expired'):
            with self.subTest(reason=reason):
                ports = fixture(self.t)
                policy.bind(ports, self.t)
                ports.active = (policy.NAME,{})
                op = ports.operation
                if reason=='number':
                    ports.context['number'] = '987654321098'
                elif reason=='project':
                    op.p['resources']['projectNumberSha256'] = ports.p['resources']['projectNumberSha256'] = '0'*64
                elif reason=='owner':
                    ports.owner_token = ''
                elif reason=='action':
                    ports.active = ('quota_service',{})
                elif reason=='cleanup':
                    op.dispatch_reservation = (17,policy.NAME,digest({}),True)
                elif reason=='unreserved':
                    op.dispatch_reservation = None
                elif reason=='wrong_op':
                    op.ports = None
                elif reason=='count':
                    op.named[policy.NAME] = 2
                with self.assertRaises(ValueError):
                    ports.quota_read(policy.NAME,time.monotonic()+(-1 if reason=='expired' else 5))
        self.http.assert_not_called()

    def test_other_stages_and_descriptors_refused(self):
        for stage,mode in (('BUILD_QUALIFY','run'),('BUILD','closeout'),('DEPLOY','run')):
            ports = fixture(self.t)
            ports.mode, ports.p['stage'] = mode, stage
            with self.assertRaisesRegex(ValueError, 'ROUTE'):
                policy.bind(ports,self.t)
        self.ports.p['inventory'][policy.NAME]['kind'] = 'cli'
        with self.assertRaisesRegex(ValueError, 'ROUTE'):
            policy.bind(self.ports,self.t)
        self.http.assert_not_called()

    def test_original_service_read_stays_on_verified_numeric_project(self):
        def service(method, url, body, headers, deadline):
            self.assertEqual(method, 'GET')
            service = 'projects/'+NUMBER+'/services/policytroubleshooter.googleapis.com'
            self.assertEqual(url, 'https://serviceusage.googleapis.com/v1/'+service+'?fields=name,state')
            self.assertIsNone(body)
            return 200, {}, wire(dict(name=service,state='ENABLED'))

        policy.bind(self.ports,self.t)
        op = self.ports.operation
        op.dispatch_reservation = (16,'quota_service',digest({}),False)
        op.calls = 16
        self.http.side_effect = service
        self.assertEqual(self.ports.call('quota_service',{},self.end), {'enabled':True})
        self.http.side_effect = self.reply
        op.dispatch_reservation = (17,policy.NAME,digest({}),False)
        op.calls = 17
        self.assertEqual(self.read(), OK)
        self.assertEqual(self.ports.counts['https'], 2)
        self.assertEqual(self.http.call_count, 2)


if __name__ == '__main__':
    unittest.main()
