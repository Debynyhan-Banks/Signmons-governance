"""One-decision integration and interruption tests. No live adapter is enabled."""
import inspect
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import supervised_entry as s
from test_attended_operator import O


class Entry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = s.a.load_inputs()

    def setUp(self):
        def tmp(prefix):
            return Path(self.enterContext(tempfile.TemporaryDirectory(dir='/private/tmp',prefix=prefix)))
        self.local = s.Local(tmp('signmons-operation-'),tmp('signmons-corrected-'),self.inputs)
        self.packet = self.local.reader.packet_at

    def step(self,i):
        return self.local.run(s.a.ORDER[i],self.packet(i))

    def test_every_external_boundary_refuses_before_input(self):
        for fn in (s.attended,s._publication,s._native,s._resolve,s._child,s._spawn,s._wait,s._capture,
                   s.native.run_external,s.records.policy_attended):
            with self.subTest(fn=fn),self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
                fn(*([None]*len(inspect.signature(fn).parameters)))
        for args in ([],['--child'],['--local-proof','--execute'],['--attended'],['--review','--live']):
            with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED|LOCAL_ONLY'):
                s.main(args)

    def test_native_completion_and_non_replay(self):
        for i in range(5):
            self.step(i)
            self.assertEqual(len(self.local.history),i+1)
            with self.assertRaisesRegex(ValueError,'STAGE_OR_REPLAY'):
                self.step(i)
        results = self.local.replay()
        self.assertEqual(results['BUILD']['simulatedSubmissions'],1)
        self.assertTrue(results['BUILD']['registryDigestVerified'])
        self.assertEqual(results['BUILD_QUALIFY']['workerCount'],2)
        self.assertEqual(results['BUILD']['workerCount'],3)
        self.assertTrue(all(not v['externalActionAuthorized'] for v in results.values()))

    def test_missing_or_copied_decision(self):
        with self.assertRaisesRegex(ValueError,'STAGE_OR_REPLAY'):
            self.step(1)
        with self.assertRaisesRegex(ValueError,'DECISION'):
            self.local.run('credential',self.packet(1))
        self.step(0)
        self.local.reader.data[self.packet(1)['stages'][0]['purge']['path']]['rootAbsent'] = False
        with self.assertRaisesRegex(ValueError,'FIXTURE_DRIFT'):
            self.step(1)

    def test_overlap_cannot_consume(self):
        with s.h._directory(self.local.base/'supervisor',True):
            with self.assertRaises(BlockingIOError):
                self.step(0)
        self.assertFalse(self.local.history)
        self.step(0)

    def test_consumed_even_if_publication_interrupted(self):
        with patch.object(s.records,'publish',side_effect=ValueError('INTERRUPTION')):
            with self.assertRaisesRegex(ValueError,'INTERRUPTION'):
                self.step(0)
        with self.assertRaises(FileExistsError):
            self.step(0)
        self.assertFalse(self.local.history)

    def test_changed_prior_key(self):
        self.step(0)
        self.local.key = os.urandom(32)
        with self.assertRaisesRegex(ValueError,'GROUP_AUTH'):
            self.step(1)

    def test_lost_native_claim_invalidates_next_decision(self):
        for i in range(3):
            self.step(i)
        folder,_ = s.native._paths(self.local.base,self.local.tasks[2]['binding'])
        (folder/'PURGE').unlink()
        with self.assertRaisesRegex(ValueError,'MISSING_CLAIM'):
            self.step(3)
        self.assertFalse((self.local.base/'supervisor'/'policy').exists())

    def test_publication_missing_independent_or_wrong_stage(self):
        session = {'session':self.local.reader.session}
        names = [s.a.filename(session['session'],'BUILD',kind) for kind in s.supervisor.writer.FINAL['BUILD']]
        group = dict.fromkeys(names,b'{}')
        self.assertEqual(set(s._group(session,'BUILD',group)),set(names))
        with self.assertRaisesRegex(ValueError,'INCOMPLETE_GROUP'):
            s._group(session,'BUILD_QUALIFY',group)
        del group[names[1]]
        with self.assertRaisesRegex(ValueError,'INCOMPLETE_GROUP'):
            s._group(session,'BUILD',group)

    def test_last_second_cannot_cover_source_check(self):
        w = self.local.tasks[2]['window']
        end = w['purgeEnd']
        first = s.native._qualification_entry(w,2017)
        self.assertEqual(first,O+2018)
        self.assertLess(s._margin(end,end-1,5118,4,157),0)
        self.assertGreater(s._margin(end,first,5118,4,157),0)
        with self.assertRaisesRegex(ValueError,'NO_PURGE_WINDOW'):
            s.native._qualification_entry(w,2857)

    def test_boundaries_and_projection(self):
        qual,build = self.local.tasks[2],self.local.tasks[4]
        self.assertEqual(s._phase(qual,'purge'),(O+1839,O+2858))
        self.assertEqual(s._phase(build,'closeout'),(O+3480,O+6840))
        self.assertEqual(s._phase(build,'purge'),(O+4621,O+6900))
        with self.assertRaisesRegex(ValueError,'MODE'):
            s._phase(qual,'closeout')
        def proof(task,independent):
            raw = dict(operationId=task['binding']['operationId'],independent=independent,execution='EXTERNAL')
            if task is qual:
                raw['receipt'] = dict(checkedAt=s.a.stamp(O+2017))
                raw['status'] = 'BUILD_PREREQUISITES_QUALIFIED'
            return dict(raw=s.encode(raw),finished=s.a.stamp(O+(3000 if independent else 2100)))
        root = self.inputs[3].canonical_root(qual['plan'])
        rows = s._rows(qual,dict(RESULT=proof(qual,False)),root,s.a.stamp(O+2857))
        self.assertEqual(rows['RESULT']['completedAt'],rows['RECEIPT']['checkedAt'])
        self.assertEqual(rows['PURGE']['resultSha256'],s.digest(rows['RESULT']))
        with self.assertRaisesRegex(ValueError,'NATIVE_EVIDENCE'):
            s._rows(build,dict(RESULT=proof(build,False)),root,s.a.stamp(O+6300))
        raw = dict(RESULT=proof(build,False),INDEPENDENT=proof(build,True))
        rows = s._rows(build,raw,self.inputs[3].canonical_root(build['plan']),s.a.stamp(O+6300))
        self.assertEqual(rows['PURGE']['resultSha256'],s.digest(rows['INDEPENDENT']))
        raw['INDEPENDENT']['raw'] = raw['RESULT']['raw']
        with self.assertRaisesRegex(ValueError,'RESULT'):
            s._rows(build,raw,root,s.a.stamp(O+6300))


if __name__=='__main__':
    unittest.main()
