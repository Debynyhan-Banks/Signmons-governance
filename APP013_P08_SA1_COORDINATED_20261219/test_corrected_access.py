"""End-to-end access contract checks in disposable private directories."""
from copy import deepcopy
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import corrected_access as c
from test_attended_operator import Fixture,O
import test_corrected_credential as tr
import test_corrected_renewal as it


class Pair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = c.a.load_inputs()

    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory(
            dir='/private/tmp',prefix='signmons-corrected-')))
        self.records = Fixture(self.inputs)
        self.tasks = [c.prepare(self.records,self.records.packet_at(j),self.inputs) for j in (0,1)]
        self.key = os.urandom(32)

    def call(self,j,prior=None,purge=None):
        task = self.tasks[j]
        obs = (tr,it)[j].sample(c.route(task,'forward'))
        times = [O+v for v in ([1,61,64,64,72] if j==0 else [361])]
        return c.verify_pair_stage(self.base,task,self.key,obs,times,purge or O+(150,1418)[j],prior,
                                   records=self.records,packet=self.records.packet_at(j),inputs=self.inputs)

    def root(self,j):
        return self.base/Path(c.route(self.tasks[j],'forward')['root']).name

    def test_credential_through_renewal_and_both_purges(self):
        prior = None
        for j in (0,1):
            result = self.call(j,prior)
            refs = self.records.packet_at(2)['stages'][j]
            self.assertEqual(result,dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,
                resultSha256=refs['result']['sha256'],purgeSha256=refs['purge']['sha256'],files=(4,13)[j]))
            self.assertFalse(os.path.lexists(self.root(j)))
            with self.assertRaises(FileExistsError):
                self.call(j,prior)
            prior = result
        self.assertEqual(c.a.resolve(self.records,self.records.packet_at(2),self.inputs)[0]['name'],'BUILD_QUALIFY')

    def test_prior_credential_and_cleanup_both_required(self):
        first = self.call(0)
        for bad in (None,dict(first,resultSha256='a'*64),dict(first,purgeSha256='b'*64),
                    dict(first,externalActionAuthorized=True)):
            with self.assertRaisesRegex(ValueError,'CREDENTIAL_PAIR'):
                self.call(1,bad)
        self.assertFalse(self.root(1).exists())
        packet = self.records.packet_at(1)
        self.records.data[packet['stages'][0]['purge']['path']]['workerExitConfirmed'] = False
        with self.assertRaises(ValueError):
            c.prepare(self.records,packet,self.inputs)

    def test_public_hashes_alone_do_not_prove_the_credential_ran(self):
        refs = self.records.packet_at(1)['stages'][0]
        forged = dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,files=4,
                      resultSha256=refs['result']['sha256'],purgeSha256=refs['purge']['sha256'])
        with self.assertRaises((OSError,ValueError)):
            self.call(1,forged)
        real = self.call(0)
        self.assertEqual(forged,real)
        key,self.key = self.key,os.urandom(32)
        with self.assertRaisesRegex(ValueError,'CLAIM_AUTH'):
            self.call(1,real)
        self.key = key
        b = self.tasks[0]['binding']
        tag = self.base/('signmons-attended-'+b['session'])/('completed-'+b['operationId'])
        tag.write_bytes(bytes(32))
        with self.assertRaisesRegex(ValueError,'PRIOR_COMPLETION'):
            self.call(1,real)
        self.assertFalse(self.root(1).exists())

    def test_modified_decision_after_preparation(self):
        original = self.tasks[0]
        for commit in ('0'*40,'b'*40):
            task = self.tasks[0] = deepcopy(original)
            for ref in task['packet']['stages'][0].values():
                ref['commit'] = commit
            task['binding']['decisionCommit'] = commit
            task['binding']['packetSha256'] = c.digest(task['packet'])
            if commit!='0'*40:
                with self.assertRaisesRegex(ValueError,'ATTENDED_REPLAY'):
                    self.call(0)
            else:
                with self.assertRaisesRegex(ValueError,'EMPTY_REVISION'):
                    self.call(0)

    def test_stale_and_cross_session_rejected(self):
        for field in ('recordedNs','packet','binding','window'):
            task = deepcopy(self.tasks[0])
            task[field] = self.tasks[1][field]
            with self.subTest(field=field),self.assertRaises(ValueError):
                c.route(task,'forward')
        with self.assertRaisesRegex(ValueError,'ACCESS_ONLY'):
            c.prepare(self.records,self.records.packet_at(2),self.inputs)
        with self.assertRaisesRegex(ValueError,'NO_LIVE_MODE'):
            c.main(['--execute'])

    def test_late_cleanup_still_removes_files_and_denies_progression(self):
        with self.assertRaisesRegex(ValueError,'LATE_OR_UNKNOWN'):
            self.call(0,purge=O+180)
        self.assertFalse(self.root(0).exists())

    def test_failed_worker_cannot_seal_or_repeat(self):
        failed = tr.sample(c.route(self.tasks[0],'forward'))
        failed['refresh']['exitCode'] = 1
        with patch.object(tr,'sample',return_value=failed):
            with self.assertRaisesRegex(ValueError,'WORKER_EXIT_UNKNOWN'):
                self.call(0)
        self.assertFalse((self.root(0)/'result.json').exists())
        with self.assertRaises(FileExistsError):
            self.call(0)

    def test_mutated_reservation_between_workers_preserved(self):
        run = c._worker
        def tamper(base,task,mode,*args):
            if mode=='purge':
                reservation = self.root(0)/'cache-reservation.json'
                proof = c.route(task,'forward')['attempt']
                self.assertEqual(reservation.read_bytes(),c.encode(proof))
                reservation.write_bytes(c.encode(proof)+b' ')
            return run(base,task,mode,*args)
        with patch.object(c,'_worker',side_effect=tamper),self.assertRaisesRegex(ValueError,'WORKER_EXIT_UNKNOWN'):
            self.call(0)
        self.assertTrue((self.root(0)/'result.json').exists())

    def test_late_renewal_and_expired_purge(self):
        first = self.call(0)
        with self.assertRaisesRegex(ValueError,'LATE_OR_UNKNOWN'):
            self.call(1,first,O+1560)
        self.assertFalse(self.root(1).exists())
        for j,seconds in ((0,240),(1,1620)):
            with self.assertRaisesRegex(ValueError,'WINDOW'):
                c._ticks(self.tasks[j],'purge',O+seconds)


if __name__=='__main__':
    unittest.main()
