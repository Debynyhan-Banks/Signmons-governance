"""Disposable authenticated synthetic publication and policy checks."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

import supervised_records as s
from test_attended_operator import Fixture,a


class Groups(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = a.load_inputs()
        fixture = Fixture(inputs)
        cls.tasks = []
        for i in range(5):
            packet = fixture.packet_at(i)
            b,w,m,p = a.resolve(fixture,packet,inputs)
            cls.tasks.append(dict(binding=b,window=w,recordedNs=m,plan=p,packet=packet))
        cls.obs = fixture.data[a.filename(fixture.session,'policy','RESULT')]

    def setUp(self):
        folder = TemporaryDirectory(dir='/private/tmp',prefix='signmons-operation-')
        self.addCleanup(folder.cleanup)
        self.base,self.key = Path(folder.name),os.urandom(32)
        self.ev = dict(execution=s.LOCAL,externalActionAuthorized=False,status='TEST')
        self.first = self.tasks[0]

    def test_chain_and_deleted_ancestor(self):
        link = prior = None
        for task in self.tasks:
            evidence = self.ev
            if task['binding']['name']=='policy':
                evidence = s.policy_local(self.base,task,self.key,self.obs)
                self.assertEqual(evidence['resultSha256'],s.digest(self.obs))
            prior,link = link,s.publish(self.base,task,self.key,evidence,link)
            self.assertEqual((link,evidence),s.verify(self.base,task,self.key,prior))
            with self.assertRaises(ValueError):
                s.publish(self.base,task,self.key,evidence,prior)
        (self.base/'credential.group').unlink()
        with self.assertRaises(ValueError):
            s.verify(self.base,self.tasks[-1],self.key,prior)
        with self.assertRaises(ValueError):
            s.publish(self.base,self.first,self.key,self.ev,None)

    def test_decision_key_and_chain_drift(self):
        link = s.publish(self.base,self.first,self.key,self.ev,None)
        drift = deepcopy(self.tasks[1])
        drift['packet']['stages'][0]['response']['sha256'] = 'f'*64
        drift['binding']['packetSha256'] = s.digest(drift['packet'])
        for task,key,prior in ((drift,self.key,link),(self.tasks[1],self.key,None),
                               (self.tasks[1],os.urandom(32),link)):
            with self.assertRaises(ValueError):
                s.publish(self.base,task,key,self.ev,prior)
        (self.base/'credential.group').write_bytes(b'{}')
        with self.assertRaises(ValueError):
            s.verify(self.base,self.first,self.key,None)

    def test_competing_publishers(self):
        gate = Barrier(2)
        def attempt(index):
            gate.wait(timeout=5)
            try:
                return s.publish(self.base,self.first,self.key,dict(self.ev,index=index),None)
            except ValueError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt,(0,1)))
        sha,record = s.verify(self.base,self.first,self.key,None)
        self.assertEqual(results.count(None),1)
        self.assertEqual(results[record['index']],sha)

    def test_partial_and_wrong_mode(self):
        with self.assertRaises(ValueError):
            s.publish(self.base,self.first,self.key,dict(self.ev,execution='EXTERNAL'),None)
        with self.assertRaises(ValueError):
            s.publish(self.base.parent,self.first,self.key,self.ev,None)
        pending = self.base/'credential.pending'
        pending.write_bytes(b'partial')
        with self.assertRaises(ValueError):
            s.publish(self.base,self.first,self.key,self.ev,None)
        self.assertEqual(pending.read_bytes(),b'partial')
        self.assertFalse((self.base/'credential.group').exists())
        pending.unlink()
        with self.assertRaises(ValueError):
            s.publish(self.base,self.first,self.key,self.ev,None)

    def test_policy_claim_consumed_on_invalid_observation(self):
        task = self.tasks[3]
        for diff in (dict(deny='UNKNOWN'),dict(cleanupAuthorityReviewed=1),
                     dict(qualificationSha256='0'*64),dict(visibility='PARTIAL'),
                     dict(completedAt=a.stamp(task['window']['stop']))):
            with TemporaryDirectory(dir='/private/tmp',prefix='signmons-operation-') as folder:
                with self.assertRaises(ValueError):
                    s.policy_local(Path(folder),task,self.key,dict(self.obs,**diff))
                with self.assertRaises(ValueError):
                    s.policy_local(Path(folder),task,self.key,self.obs)

    def test_observation_predating_late_claim(self):
        task = self.tasks[3]
        b,w = task['binding'],task['window']
        folder = self.base/('signmons-attended-'+b['session'])/b['operationId']
        folder.parent.mkdir(mode=0o700)
        folder.mkdir(mode=0o700)
        s._clocked_recovery(s._ticks(task,'forward',w['stop']-1)).reserve(folder,b,self.key)
        with self.assertRaisesRegex(ValueError,'OBSERVATION_BEFORE_CLAIM'):
            s._inspect(folder,task,self.key,self.obs)

    def test_attended_disabled_before_input(self):
        with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            s.policy_attended(None,self.fail,None)
