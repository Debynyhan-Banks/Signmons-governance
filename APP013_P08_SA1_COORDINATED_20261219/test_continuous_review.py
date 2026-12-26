"""Regressions for the single-clock proof. Never request an operational run."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import continuous_review as review
import continuous_sources as sources


class Rehearsal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary,cls.args,cls.windows = sources.audit()
        saved = json.loads(review.OUT.read_bytes())
        cls.identity = review.digest(dict(sourceAudit=cls.summary,modules=review.code_hashes()))
        cls.data = {k:saved[k] for k in ('result','timing')}
        cls.saved = saved

    def timeline(self):
        return review.Timeline(self.args,self.identity,deepcopy(self.windows))

    def test_pinned_record(self):
        self.assertEqual(self.identity,self.saved['simulationSha256'])
        self.assertEqual(self.summary,self.saved['sourceAudit'])
        self.assertTrue(self.saved['sameQualificationTimeline'])
        self.assertFalse(self.saved['providerCleanupVerified'])
        self.assertIsNone(self.saved['operationalSourceCommit'])
        self.assertFalse(self.saved['liveOperatorInstalled'])
        for k,v in review.rule.HOLD.items():
            self.assertEqual(self.saved[k],v)
        review.validate(self.data,self.identity,self.windows)

    def test_all_transitions(self):
        op = self.timeline()
        for k in review.rule.ORDER[review.FIRST:]:
            left,right = self.windows[k]
            op(k,'begin',left)
            op(k,'end',right)
        self.assertEqual(op.result(),self.data['timing'])
        with self.assertRaisesRegex(ValueError,'ORDER'):
            op('buildPurge','end',right)

    def test_no_skipped_or_duplicate_stage(self):
        op = self.timeline()
        k = 'qualificationWork'
        with self.assertRaisesRegex(ValueError,'ORDER'):
            op('qualificationCleanup','begin',self.windows[k][1])
        op(k,'begin',self.windows[k][0])
        with self.assertRaisesRegex(ValueError,'START'):
            op(k,'begin',self.windows[k][0])
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):
            op.result()

    def test_schedule_snapshot(self):
        mutable = deepcopy(self.windows)
        op = review.Timeline(self.args,self.identity,mutable)
        k = 'qualificationWork'
        mutable[k][0] -= 1
        with self.assertRaisesRegex(ValueError,'START'):
            op(k,'begin',mutable[k][0])
        with self.assertRaises(TypeError):
            op.windows[k] = tuple(mutable[k])
        op(k,'begin',self.windows[k][0])
        op(k,'end',self.windows[k][1])

    def test_changed_cadence(self):
        altered = deepcopy(self.windows)
        altered['buildObservation'][0] += 1
        altered['buildObservation'][1] += 1
        with self.assertRaisesRegex(ValueError,'SCHEDULE'):
            review.Timeline(self.args,self.identity,altered)

    def test_late_cleanup_and_missing_purge(self):
        op = self.timeline()
        for k in review.rule.ORDER[review.FIRST:]:
            left,right = self.windows[k]
            op(k,'begin',left)
            if k=='independentCleanup':
                with self.assertRaisesRegex(ValueError,'END'):
                    op(k,'end',right+1)
                break
            op(k,'end',right)
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):
            op.result()

    def test_clock_reversal_and_fraction(self):
        op = self.timeline()
        k = 'qualificationWork'
        for time in (op.last-1,float(self.windows[k][0]),True):
            with self.assertRaisesRegex(ValueError,'CLOCK'):
                op(k,'begin',time)

    def test_missing_policy_evidence(self):
        op = self.timeline()
        for k in review.rule.ORDER[review.FIRST:]:
            left,right = self.windows[k]
            op(k,'begin',left)
            if k=='policyReview':
                op.rows[op.cursor]['simulatedChecks'].clear()
                with self.assertRaisesRegex(ValueError,'COMPLETE'):
                    op(k,'end',right)
                self.assertTrue(op.op.summary()['stopForward'])
                return
            op(k,'end',right)
        self.fail('No policy transition')

    def test_altered_proof_or_status(self):
        for key,value in (('sourceVerified',False),('proofRootsAbsent',False),('sameTarget',False),
                          ('grantsAbsent',False),('mode','EXTERNAL'),('forwardPolls',134),
                          ('simulatedSubmissions',2),('refusals',[]),('legacyGapRejected',False)):
            copy = deepcopy(self.data)
            copy['result'][key] = value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'PROOF'):
                review.validate(copy,self.identity,self.windows)
        for key,value in (('externalActionAuthorized',True),('stopForward',False),
                          ('transcriptSha256','0'*64),('approvedSpendUsd',1)):
            copy = deepcopy(self.data)
            copy['timing']['status'][key] = value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'TRANSCRIPT'):
                review.validate(copy,self.identity,self.windows)

    def test_timeout_removes_disposable_tree(self):
        observed = []
        original = subprocess.run
        def expire(command,*args,**kwargs):
            if review.CHILD in command:
                observed.append(kwargs['cwd'].parent)
                raise subprocess.TimeoutExpired('proof',100)
            return original(command,*args,**kwargs)
        with patch.object(subprocess,'run',expire),self.assertRaises(subprocess.TimeoutExpired):
            review.simulate(self.args,self.identity,self.windows)
        self.assertEqual(len(observed),1)
        self.assertFalse(observed[0].exists())

    def test_no_operational_cli(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--live'],['--check','--retry'],['--review','--session']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)


if __name__=='__main__':
    unittest.main()
