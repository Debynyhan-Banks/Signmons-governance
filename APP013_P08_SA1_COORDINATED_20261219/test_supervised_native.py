"""Disposable proof ports only. No connection, real decision or external worker."""
from copy import deepcopy
from pathlib import Path
import secrets
import sys
import tempfile
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import supervised_native as native
from supervised_native import a, digest, h
from test_attended_operator import Fixture


class SupervisedNative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.plans = cls.inputs[0]
        cls.archive = a.prior.archive(cls.inputs[1])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='signmons-operation-',dir='/private/tmp')
        self.addCleanup(tmp.cleanup)
        self.base,self.key = Path(tmp.name),secrets.token_bytes(32)
        reader = Fixture(self.inputs)
        def stage(index):
            packet = reader.packet_at(index)
            b,w,mono,p = a.resolve(reader,packet,self.inputs)
            return dict(binding=b,window=w,recordedNs=mono,plan=p,packet=packet)
        self.q,self.b = stage(2),stage(4)

    def exercise(self,task,receipt=None):
        return native.run_local(self.base,task,self.key,self.plans,self.archive,receipt)

    def test_two_then_three_isolated_workers(self):
        q = self.exercise(self.q)
        self.assertEqual(q['qualification']['receipt']['execution'],'PROOF_ONLY')
        b = self.exercise(self.b,q['qualification'])
        self.assertTrue(b['sourceVerified'] and b['registryDigestVerified'] and b['grantsAbsent'])
        for task,output,count in [(self.q,q,2),(self.b,b,3)]:
            self.assertEqual(output['simulatedSubmissions'],count-2)
            self.assertEqual(len(output['phaseElapsedMs']),count)
            self.assertEqual(len(output['handoffElapsedMs']),count-1)
            self.assertEqual(output['workerCount'],count)
            self.assertFalse(output['externalActionAuthorized'])
            bound = native._binding(task,output['proofPlanSha256'])
            folder,root = native._paths(self.base,bound)
            self.assertFalse(root.exists())
            proof = native.supervisor._sealed(folder,bound,self.key,task['window'])
            self.assertEqual(digest(proof),output['handoffSha256'])
            file = 'result.json' if count==2 else 'independent-result.json'
            self.assertEqual(proof['PURGE']['files'][file],output['resultSha256'])
            with self.assertRaisesRegex(ValueError,'CONSUMED'):
                self.exercise(task,q['qualification'] if count==3 else None)

    def test_altered_qualification_and_wrong_key(self):
        q = self.exercise(self.q)['qualification']
        with self.assertRaisesRegex(ValueError,'QUALIFICATION_PROOF'):
            self.exercise(self.b,dict(q,finished=q['finished']+1))
        self.key = secrets.token_bytes(32)
        with self.assertRaisesRegex(ValueError,'QUALIFICATION_PROOF'):
            self.exercise(self.b,q)

    def test_rehashed_decision_drift(self):
        for original in (self.q,self.b):
            for revision in ('0'*40,'e'*40):
                task = deepcopy(original)
                b,p = task['binding'],task['plan']
                for ref in task['packet']['stages'][-1].values():
                    ref['commit'] = revision
                p['decision']['commit'] = revision
                b.update(decisionCommit=revision,planSha256=digest(p),packetSha256=digest(task['packet']))
                with self.assertRaisesRegex(ValueError,'FIXTURE_DECISION'):
                    native._check(task)

    def test_drift_before_reservation(self):
        for name,key,value in [('binding','decisionCommit','0'*40),('plan','operationId','unknown'),
                               ('window','workEnd',1),('binding','toolCommit','0'*40)]:
            task = deepcopy(self.q)
            task[name][key] = value
            with self.subTest(name=name,key=key),self.assertRaises(ValueError):
                self.exercise(task)
        self.assertEqual(list(self.base.iterdir()),[])

    def test_no_seal_without_verified_exit(self):
        with patch.object(native.supervisor,'_collect',side_effect=ValueError('EXIT_UNKNOWN')), \
                patch.object(native,'_elapsed',side_effect=AssertionError):
            # Exercise the same supervisor refusal without starting an orphan.
            with patch.object(native.subprocess,'Popen'):
                with self.assertRaisesRegex(ValueError,'EXIT_UNKNOWN'):
                    self.exercise(self.q)
        folder,_ = native._paths(self.base,self.q['binding'])
        self.assertEqual(list(folder.iterdir()),[])
        with self.assertRaisesRegex(ValueError,'CLAIM'):
            self.exercise(self.q)

    def test_drift_between_seal_and_purge_refuses(self):
        spawn = native._spawn
        folder,root = native._paths(self.base,self.q['binding'])
        def drift(*args):
            if args[7]=='purge':
                (root/'unexpected.json').write_bytes(b'{}')
            return spawn(*args)
        with patch.object(native,'_spawn',drift),self.assertRaises(ValueError):
            self.exercise(self.q)
        self.assertTrue((folder/'PURGE.ready').exists())
        self.assertFalse((folder/'PURGE').exists())
        self.assertTrue(root.is_dir())

    def test_external_guard_is_first(self):
        for mode in ('forward','closeout','purge','unknown'):
            with self.assertRaisesRegex(ValueError,'^DISPATCH_DISABLED$'):
                native.run_external(None,mode,None)


if __name__=='__main__':
    unittest.main()
