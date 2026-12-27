"""Pure activation review. No clocks, real approvals, workers or private state."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import activation_package as pkg


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans,cls.summary = pkg.a.load_inputs()[:2]
        cls.clock = pkg.timing.review()
        cls.interrupt = pkg.recovery.review()

    def test_no_live_or_approval_options(self):
        for args in ([],['--run'],['--approve'],['--child'],['--review','BUILD'],
                     ['--check','--session'],['--recover'],['--activate']):
            with self.assertRaisesRegex(ValueError,'REVIEW_ONLY'):
                pkg.main(args)

    def test_one_decision_per_gate(self):
        gates = pkg.controls(self.plans,self.summary,self.clock,self.interrupt)
        self.assertEqual(len({g['action'] for g in gates}),5)
        self.assertEqual(len({g['requestSha256'] for g in gates}),5)
        self.assertEqual([g['priorStage'] for g in gates],[None,*pkg.ORDER[:-1]])
        self.assertEqual([g['proposedAllowanceUsd'] for g in gates],[0,0,0,0,1])
        self.assertEqual([len(g['completionGroup']) for g in gates],[2,2,3,1,3])
        for g in gates:
            self.assertEqual(g['decisionGroup'],['DECISION','APPROVAL','RESPONSE'])
            self.assertTrue(g['oneUse'])
            self.assertIsNone(g['decision'])
            self.assertIsNone(g['approval'])
            self.assertFalse(g['retry'] or g['dispatchAvailable'])

    def test_no_skipping_completion_or_reusing_claims(self):
        for name in pkg.ORDER:
            changed = deepcopy(self.interrupt)
            changed['stages'][name]['markers'].pop()
            with self.assertRaisesRegex(ValueError,'PHASE_ORDER'):
                pkg.controls(self.plans,self.summary,self.clock,changed)
        with patch.dict(pkg.supervisor.writer.FINAL,BUILD=('RESULT','PURGE')):
            with self.assertRaisesRegex(ValueError,'PHASE_ORDER'):
                pkg.controls(self.plans,self.summary,self.clock,self.interrupt)

    def test_drift_or_prior_authority_cannot_be_carried(self):
        for edit in [dict(decisionOrder=list(reversed(pkg.ORDER))),dict(session='STALE'),
                     dict(externalActionAuthorized=True),dict(approvedSpendUsd=1)]:
            with self.assertRaises(ValueError):
                pkg.controls(self.plans,dict(self.summary,**edit),self.clock,self.interrupt)
        for k in ('automaticRetry','automaticRollback','forwardReplay','cleanupReplay','automaticProgression'):
            with self.assertRaisesRegex(ValueError,'NO_AUTHORITY'):
                pkg.controls(self.plans,self.summary,self.clock,dict(self.interrupt,**{k:True}))

    def test_native_limits_bound_to_request(self):
        plans = deepcopy(self.plans)
        plans['BUILD']['forward']['limits']['sql'] = 1
        with self.assertRaisesRegex(ValueError,'LIMITS'):
            pkg.controls(plans,self.summary,self.clock,self.interrupt)

    def test_conflicting_published_files(self):
        entries = {k:{'/fixture':'a'*64} for k in pkg.ORDER if k!='policy'}
        self.assertEqual(pkg.inventories(entries,{'/fixture'})['distinctPaths'],1)
        entries['BUILD']['/fixture'] = 'b'*64
        with self.assertRaisesRegex(ValueError,'SDK_CONFLICT'):
            pkg.inventories(entries,{'/fixture'})
        entries['BUILD'].clear()
        with self.assertRaisesRegex(ValueError,'SDK_EXECUTABLE'):
            pkg.inventories(entries,{'/fixture'})

    def test_shared_cleanup_and_policy_deadlines(self):
        stages = self.clock['stages']
        edge = pkg.handoff_limits(stages,1,1)
        self.assertEqual((edge['lastPolicyFinish'],edge['lastPrimaryFinish']),(3299,6478))
        tight = pkg.handoff_limits(stages,120,60)
        self.assertEqual(tight['policySecondsFromLatestEntry'],-60)
        self.assertEqual(tight['lastPrimaryFinish'],6419)
        for bad in (0,-1,True,1.5):
            with self.assertRaisesRegex(ValueError,'DURATION'):
                pkg.handoff_limits(stages,1,bad)

    def test_policy_record_is_reference_only(self):
        read = pkg._reader(HERE.parent,pkg.BASE)
        build = self.plans['BUILD']['forward']
        transport = sys.modules['transport']
        review = pkg.policy_review(read,build,transport)
        self.assertFalse(review['priorObservationReusable'])
        with self.assertRaisesRegex(ValueError,'POLICY_TERMS'):
            pkg.policy_review(read,dict(build,ownerPermissions={}),transport)
        with self.assertRaisesRegex(ValueError,'POLICY_SOURCE'):
            pkg.policy_review(lambda n: b'old' if n.endswith('.md') else read(n),build,transport)

    def test_prior_evidence_and_output_drift(self):
        with patch.object(pkg,'PRIOR','0'*64):
            with self.assertRaisesRegex(ValueError,'ACCESS_REVIEW'):
                pkg.manifest()
        with patch.object(pkg,'manifest',return_value={'altered':True}):
            with self.assertRaisesRegex(ValueError,'PACKAGE_DRIFT'):
                pkg.main(['--check'])
