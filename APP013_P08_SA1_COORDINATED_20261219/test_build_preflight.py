"""Exercise both sides of the staged Build preflight with synthetic ports only."""
from copy import deepcopy
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_policy as policy
import build_reserve
import test_build_reserve as baseline
from test_build_policy import NUMBER, fixture, response, wire


class Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        baseline.Reserve.setUpClass()

    def setUp(self):
        self.proof = baseline.Reserve('test_proof_build_and_independent_readback')
        self.addCleanup(self.proof.doCleanups)
        self.proof.setUp()
        self.t = self.proof.fixture.t
        reader, _ = policy.contract()
        self.enterContext(patch.object(reader, 'PROJECT_PIN', policy.digest(NUMBER)))
        self.http = self.enterContext(patch.object(self.t, 'bounded_http', side_effect=self.reply))
        self.enterContext(patch.object(self.t, 'owned_process', side_effect=AssertionError))
        self.native = fixture(self.t)
        self.action = self.proof.driver()
        build_reserve.after_setup(self.action,self.proof.task,'forward')
        self.ports = self.proof.ports
        self.ports.overrides[policy.NAME] = self.explain
        self.decline = False

    def reply(self, method, url, body, headers, deadline, **kw):
        doc = response(body)
        if self.decline:
            doc['denyPolicyExplanation']['denyAccessState'] = 'DENY_ACCESS_STATE_DENIED'
        return 200, {}, wire(doc)

    def explain(self):
        # Native dispatch has no SDK and only the fake HTTP port above.
        self.native.operation.calls = self.action.calls
        self.native.operation.dispatch_reservation = self.action.dispatch_reservation
        return self.native.call(policy.NAME, {}, time.time()+10)

    def verify_stop(self):
        result = self.action.run()
        self.assertEqual(result['status'], 'BUILD_UNCONFIRMED')
        self.assertEqual(self.ports.calls[-1], (policy.NAME,False))
        self.assertEqual(len(self.ports.calls),17)
        self.assertEqual(self.action.j['intents'], [])
        self.assertFalse(self.action.j['submitted'] or self.action.j['uploaded'])
        self.assertFalse(any(self.ports.members.values()))
        self.http.assert_called_once()

    def test_staged_exact_v3_comparison_cannot_consume_richer_response(self):
        # A controlled format contrast. The stopped session did not retain an HTTP body.
        self.verify_stop()
        self.assertIn('/v3/iam:troubleshoot',self.http.call_args.args[1])

    def test_changed_policy_at_build_still_stops_at_call_seventeen(self):
        policy.bind(self.native, self.t)
        self.decline = True
        self.verify_stop()
        self.assertIn('/v3beta/iam:troubleshoot',self.http.call_args.args[1])

    def test_valid_response_reaches_all_owner_checks_and_cleanup(self):
        policy.bind(self.native, self.t)
        first = self.action.run()
        self.assertEqual(first['status'],'BUILD_AWAITING_INDEPENDENT')
        names = [name for name,_ in self.ports.calls]
        self.assertEqual(names[16:22], [policy.NAME]+['owner_permissions']*4+['bucket_policy'])
        self.assertEqual(names[22],'bucket_add')
        self.assertEqual(names.count('submit'),1)
        self.assertTrue(first['grantsAbsent'])
        self.proof.ports = self.proof.fixture.Ports(self.proof.plan,b'')
        for name in baseline.s.native.proof.FIELDS:
            setattr(self.proof.ports,name,deepcopy(getattr(self.ports,name)))
        self.proof.offset = 6479
        closer = self.proof.driver(True)
        build_reserve.after_setup(closer,self.proof.task,'closeout')
        last = closer.closeout()
        self.assertEqual(last['status'],'BUILT')
        self.assertTrue(last['grantsAbsent'] and last['registryDigestVerified'] and last['sourceVerified'])
        self.assertTrue(all(cleanup for _,cleanup in self.proof.ports.calls))
        self.assertEqual(self.proof.plan,self.proof.snapshot)
        self.http.assert_called_once()


if __name__ == '__main__':
    unittest.main()
