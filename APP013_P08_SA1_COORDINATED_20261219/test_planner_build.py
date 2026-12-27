"""Source and missing-authority checks only. No sessions or operator calls."""
import json
from pathlib import Path
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import planner_build as planner


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stage = json.loads((planner.HERE/'stage_results.json').read_bytes())
        cls.d = json.loads((planner.HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.result = planner.plan(cls.stage,cls.d)

    def test_inventory_permissions_and_source(self):
        for name,pair in self.result.items():
            request = pair['forward']
            inputs = request['nativeInputs']
            self.assertEqual(planner.digest(inputs['inventory']),request['inventorySha256'])
            self.assertEqual(request['ownerPermissions'],self.d['build']['ownerPermissions'])
            self.assertEqual(inputs['limits'],self.d['build']['stages'][name]['limits'])
            self.assertIsNone(inputs['execution'])
            self.assertIsNone(inputs['operationId'])
            self.assertIsNone(inputs['sdkReview'])
            self.assertTrue(all(x is None for x in inputs['window'].values()))
            for route in pair.values():
                self.assertEqual(route['toolCommit'],planner.native.COMMIT)
                self.assertEqual(route['sourceCommit'],self.d['build']['application'])
                self.assertFalse(route['sdkVerified'])
                self.assertIsNone(route['decision'])
                self.assertIs(route['externalActionAuthorized'],False)
                self.assertEqual(route['approvedSpendUsd'],0)

    def test_handoff_and_cleanup(self):
        qual,build = self.result['BUILD_QUALIFY'],self.result['BUILD']
        self.assertEqual(build['forward']['qualificationPlanSha256'],planner.digest(qual))
        for pair in (qual,build):
            self.assertEqual(pair['cleanup']['forwardSha256'],planner.digest(pair['forward']))
            self.assertIs(pair['cleanup']['forwardRetryAllowed'],False)
        self.assertIsNone(qual['cleanup']['closeoutStage'])
        self.assertEqual(qual['cleanup']['providerReserve'],{})
        self.assertEqual(build['cleanup']['closeoutStage'],'BUILD_CLOSEOUT')
        self.assertEqual(build['cleanup']['providerReserve'],dict(cli=12,https=28,cache=1))
        self.assertNotIn('submit',build['cleanup']['callSeconds'])
        self.assertEqual(build['cleanup']['purgeBeforeExclusive'],3480)
        self.assertEqual(qual['cleanup']['purgeBeforeExclusive'],1080)

    def test_admission(self):
        for name,pair in self.result.items():
            for mode,request in pair.items():
                self.assertEqual(request['authorityCheck'],'RECEIPT_REFERENCE')
                with self.assertRaisesRegex(ValueError,'^MISSING_AUTHORITY$'):
                    planner.admit(self.stage,self.d,name,mode,request)
                with self.assertRaisesRegex(ValueError,'PLAN_DRIFT'):
                    planner.admit(self.stage,self.d,name,mode,dict(request,decision={'approved':True}))
        with self.assertRaisesRegex(ValueError,'ROUTE'):
            planner.admit(self.stage,self.d,'DEPLOY','forward',{})

    def test_input_and_request_drift(self):
        for stage,descriptors in ((dict(self.stage,externalActionAuthorized=0),self.d),
                                  (self.stage,dict(self.d,build=dict(self.d['build'],toolCommit='0'*40)))):
            with self.assertRaisesRegex(ValueError,'REVIEW_DRIFT'):
                planner.plan(stage,descriptors)
        request = self.result['BUILD']['forward']
        with self.assertRaisesRegex(ValueError,'PLAN_DRIFT'):
            planner.admit(self.stage,self.d,'BUILD','forward',dict(request,approvedSpendUsd=False))


if __name__=='__main__':
    unittest.main()
