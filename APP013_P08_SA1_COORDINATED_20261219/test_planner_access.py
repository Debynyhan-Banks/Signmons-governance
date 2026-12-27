"""Staged access planners use only local pinned public planning material."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import planner_access as access


class AccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stage = json.loads((HERE/'stage_results.json').read_bytes())
        cls.descriptors = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.rows = access.plan(cls.stage,cls.descriptors)

    def test_sources_limits_and_closeout(self):
        c,r = self.rows['credential'],self.rows['renewal']
        self.assertEqual(r['forward']['credentialPlanSha256'],access.digest(c))
        self.assertEqual(c['forward']['limits'],self.descriptors['credential']['limits'])
        self.assertFalse(c['forward']['historicalPreflight']['reusable'])
        self.assertEqual(c['forward']['relativeSeconds']['validThrough'],3060)
        self.assertEqual(r['forward']['steps'].count('POLICY_WRITE'),1)
        self.assertEqual(r['forward']['roleWrites'],0)
        self.assertEqual(r['forward']['settleSeconds'],420)
        self.assertIsNone(r['forward']['predecessorVerified'])
        self.assertEqual(r['forward']['sourceFiles'],self.stage['sourceInputs']['renewal']['sourceFiles'])
        for row in (c,r):
            self.assertEqual(access.digest(row['forward']),row['cleanup']['forwardSha256'])
            self.assertEqual(row['cleanup']['providerCleanupCalls'],0)
            for item in row.values():
                self.assertEqual(item['sourceCommit'],self.stage['revision']['commit'])
                self.assertEqual(item['toolCommit'],item['sourceCommit'])
                self.assertEqual(item['applicationSource'],self.stage['sourceInputs']['BUILD']['sourceCommit'])
                self.assertIsNone(item['operationId'])
                self.assertIsNone(item['decision'])
                self.assertFalse(item['externalActionAuthorized'])

    def test_all_routes_require_separate_authority(self):
        for name,pair in self.rows.items():
            for mode,request in pair.items():
                with self.subTest(name=name,mode=mode):
                    with self.assertRaisesRegex(ValueError,'MISSING_AUTHORITY'):
                        access.admit(self.stage,self.descriptors,name,mode,request)
                    for change in (dict(decision=True,externalActionAuthorized=True),dict(approvedSpendUsd=False),
                                   dict(sourceCommit=self.stage['historical']['toolCommit'])):
                        with self.assertRaisesRegex(ValueError,'PLAN_DRIFT'):
                            access.admit(self.stage,self.descriptors,name,mode,request|change)

    def test_mutation_isolation_and_wrong_scope(self):
        before = access.digest([self.stage,self.descriptors])
        changed = access.plan(self.stage,self.descriptors)
        changed['credential']['forward']['sourceFiles'].clear()
        self.assertEqual(before,access.digest([self.stage,self.descriptors]))
        with self.assertRaisesRegex(ValueError,'ROUTE'):
            access.admit(self.stage,self.descriptors,'policy','forward',{})
        with self.assertRaisesRegex(ValueError,'ACCESS_INPUTS'):
            access.plan(self.stage|{'externalActionAuthorized':True},self.descriptors)
        injected = deepcopy(self.descriptors)
        injected['renewal']['policyWrites'] = True
        with self.assertRaisesRegex(ValueError,'ACCESS_INPUTS'):
            access.plan(self.stage,injected)


if __name__=='__main__':
    unittest.main()
