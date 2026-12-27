"""Negative cases against actual local planning inputs. No external adapters."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import execution_planner as p


class ExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stage,cls.d,cls.plans,cls.chain = p.assemble()

    def test_order_and_pending_decisions(self):
        self.assertEqual(list(self.chain),['credential','renewal','BUILD_QUALIFY','policy','BUILD'])
        prefix = {}
        for name,step in self.chain.items():
            self.assertEqual(step['previousReviewSha256'],p.digest(prefix) if prefix else None)
            self.assertIsNone(step['decision'])
            self.assertTrue(step['requiredEvidence'])
            prefix[name] = step
        self.assertEqual(self.chain['credential']['sources']['checkout'],p.native.ROOT.name)
        self.assertEqual(self.chain['credential']['sources']['qualifiedFiles'],12)
        self.assertIn('qualificationPurge',self.chain['policy']['requiredEvidence'])
        self.assertIn('costDecision',self.chain['BUILD']['requiredEvidence'])

    def test_cross_stage_and_cleanup(self):
        for field,value in [('decision',{}),('operationId','retired'),('approvedSpendUsd',False),
                            ('externalActionAuthorized',True),('sourceCommit',p.native.PARENT),
                            ('toolCommit',p.native.PARENT),('forwardSha256','0'*64)]:
            for name in p.ROUTES:
                changed = deepcopy(self.plans)
                changed[name]['cleanup'][field] = value
                with self.subTest(field=field,name=name),self.assertRaises(ValueError):
                    p.validate(changed,self.stage,self.d)
        swapped = deepcopy(self.plans)
        swapped['BUILD']['cleanup'] = swapped['BUILD_QUALIFY']['cleanup']
        with self.assertRaisesRegex(ValueError,'CLEANUP_LINK'):
            p.validate(swapped,self.stage,self.d)

    def test_drift_and_cli_boundaries(self):
        for args in ([],['--launch'],['--plan','policy','forward'],['--plan','BUILD','run'],
                     ['--plan','credential','forward','extra']):
            with self.subTest(args=args),self.assertRaises(ValueError):
                p.main(args)
        with patch.object(p.native,'_git',side_effect=ValueError('GIT_DRIFT')),self.assertRaisesRegex(
                ValueError,'GIT_DRIFT'):
            p.credential_tree()
        with patch.object(p.planner_build,'admit',return_value=True),self.assertRaisesRegex(
                ValueError,'UNAUTHORIZED'):
            p.refuse(self.stage,self.d,'BUILD','forward',self.plans['BUILD']['forward'])

    def test_checked_output(self):
        row = p.checked_plan('renewal','cleanup')
        self.assertEqual(row['plan'],self.plans['renewal']['cleanup'])
        with patch.object(p,'OUTPUT') as output:
            output.read_bytes.return_value = p.encode(dict(p.summary(self.stage,self.d,self.plans,self.chain),
                                                           externalActionAuthorized=True))
            with self.assertRaisesRegex(ValueError,'RESULT_DRIFT'):
                p.checked_plan('credential','forward')
        with patch.object(p,'modules',return_value={}),self.assertRaisesRegex(ValueError,'RESULT_DRIFT'):
            p.checked_plan('BUILD','forward')


if __name__=='__main__':
    unittest.main()
