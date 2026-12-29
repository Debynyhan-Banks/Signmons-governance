"""Offline same-session checks with synthetic records and a disposable operator."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'APP013_P08_SA1_COORDINATED_20261219')]
import policy_qualification as q
import test_connected_operator as connected
from operation_state import encode
from test_attended_operator import Fixture, O, TIMES


class Rows(Fixture):
    """Expose only the committed policy prefix of the in-memory fixture."""
    def __init__(self, inputs):
        super().__init__(inputs)
        self.sid = self.session
        self.prefix = self.packet_at(3)
        self.head = self.prefix['stages'][-1]['decision']['commit']
        del self.packet

    def packet_for_policy(self, name):
        assert name=='policy'
        return deepcopy(self.prefix)

    def read(self, ref, path, after):
        super().read(ref, path, after)
        return encode(self.data[path])


class Qualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = q.a.load_inputs()
        cls.source = Rows(cls.inputs)

    def setUp(self):
        self.history = deepcopy(self.source,{id(self.inputs):self.inputs})
        self.history.packet = self.history.packet_for_policy
        self.refs = self.history.prefix['stages'][-2]

    def row(self, kind):
        return self.history.data[self.refs[kind]['path']]

    def test_minimal_summary(self):
        receipt = self.row('receipt')
        self.assertEqual(q.summary(self.history,self.inputs),dict(
            qualificationSha256=q.digest(receipt),operationId=receipt['operationId'],
            completedAt=q.a.stamp(O+2017),cleanupAt=q.a.stamp(O+2857),
            counts=dict(project=7,bucket=5,repository=6,identity=3),total=21))

    def test_immutable_historical_prefix_without_operator_state(self):
        records = self.history
        expected = q.summary(records, self.inputs)
        del records.packet, records.sid, records.head
        self.assertEqual(q._verified(records,records.prefix,self.inputs),expected)
        with self.assertRaises(ValueError):
            q.summary(records,self.inputs)

    def test_wrong_session_or_newer_head(self):
        self.history.sid = self.row('receipt')['targetOperationId']
        with self.assertRaises(ValueError):
            q.summary(self.history,self.inputs)
        self.history.sid = self.history.session
        self.history.head = '1'*40
        with self.assertRaises(ValueError):
            q.summary(self.history,self.inputs)

    def test_missing_or_altered_links(self):
        for kind in ('receipt','result','purge'):
            ref = self.refs.pop(kind)
            with self.subTest(missing=kind),self.assertRaises(ValueError):
                q.summary(self.history,self.inputs)
            self.refs[kind] = dict(ref,sha256='0'*64)
            with self.subTest(drift=kind),self.assertRaises(ValueError):
                q.summary(self.history,self.inputs)
            self.refs[kind] = ref

    def test_unproven_owner_access_or_target(self):
        row = self.row('receipt')
        for key,value in (('checks',dict(row['checks'],ownerEffectiveAccess=False)),
                          ('targetOperationId',row['operationId'])):
            old = row[key]
            row[key] = value
            self.row('purge')['resultSha256'] = q.digest(self.row('result'))
            with self.subTest(key=key),self.assertRaises(ValueError):
                q.summary(self.history,self.inputs)
            row[key] = old

    def test_cleanup_failures(self):
        purge = self.row('purge')
        for key,value in (('workerExitConfirmed',False),('rootAbsent',False),('providerCleanupCalls',1),
                          ('completedAt',q.a.stamp(O+2858)),('resultSha256','0'*64)):
            old = purge[key]
            purge[key] = value
            with self.subTest(key=key),self.assertRaises(ValueError):
                q.summary(self.history,self.inputs)
            purge[key] = old

    def test_changed_permissions_even_at_same_count(self):
        for name in ('BUILD_QUALIFY','BUILD'):
            for same_size in (True,False):
                plans = deepcopy(self.inputs[0])
                group = plans[name]['forward']['ownerPermissions']['identity']
                if same_size:
                    group[0] = group[1]
                else:
                    group.pop()
                with self.subTest(name=name,same_size=same_size),self.assertRaises(ValueError):
                    q.summary(self.history,(plans,*self.inputs[1:]))

    def test_pending_policy_in_disposable_git_only(self):
        fixture = connected.Connection()
        fixture.inputs = self.inputs
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        runner = fixture.make()
        fixture.exercise(runner,3)
        with self.assertRaises(ValueError):
            q.summary(runner.history,self.inputs)
        def observe(request,challenge,remaining):
            verified = q.summary(runner.history,self.inputs)
            self.assertEqual(verified['operationId'],runner.session['operations']['BUILD_QUALIFY'])
            self.assertEqual(verified['qualificationSha256'],request['qualificationSha256'])
            self.assertEqual(verified['total'],21)
            return fixture.findings(request,challenge,remaining)
        fixture.clock.offset = TIMES[3][1]
        with patch.object(connected.decision,'_prompt',side_effect=observe) as prompt:
            runner.step('policy')
        prompt.assert_called_once()
        with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
            q.summary(runner.history,self.inputs)


if __name__=='__main__':
    unittest.main()
