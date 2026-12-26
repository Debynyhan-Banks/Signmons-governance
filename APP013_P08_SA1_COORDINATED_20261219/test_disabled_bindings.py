"""All inputs are published review data. No operational calls or decisions."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import disabled_bindings as bindings
import first_run_timing as rule
from review_controls import SA1, digest


class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binding, cls.args = bindings.bind()
        cls.receipts = [json.loads((bindings.HERE/n).read_bytes()) for n in bindings.RECEIPTS]

    def test_repeatable_and_unbound(self):
        result, _ = bindings.bind()
        self.assertEqual(result,json.loads(json.dumps(self.binding)))
        self.assertEqual(result['status'],'HOLD')
        self.assertEqual(result['release'],'DISABLED')
        self.assertFalse(result['externalActionAuthorized'])
        self.assertEqual(result['approvedSpendUsd'],0)
        for field in ('operationalSourceCommit','toolCommit','decision','session','liveMeasurements'):
            self.assertIsNone(result[field])
        self.assertEqual(result['budgetsSha256'],digest(rule.limits()))
        self.assertEqual(result['projectionSha256'],digest(result['projectedPins']))
        self.assertNotEqual(result['backendPins'][SA1+'build.py'],result['projectedPins'][SA1+'build.py'])

    def test_modified_review_or_budget_rejected(self):
        for i,key,value,reason in ((0,'measurementGate','VERIFIED','TIMING_RULE'),
                                   (0,'adopted',True,'TIMING_RULE'), (0,'budgets',{},'TIMING_RULE'),
                                   (1,'reviewSha256','0'*64,'REVIEW_LINK'),
                                   (2,'projectionSha256','1'*64,'REVIEW_LINK'),
                                   (2,'cases',[],'PROOF_LINK')):
            rows = copy.deepcopy(self.receipts)
            rows[i][key] = value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,reason):
                bindings.verify_evidence(rule,self.args,*rows)

    def test_wrong_input_descriptor(self):
        session,q,build = self.args
        with self.assertRaisesRegex(ValueError,'ARGUMENTS'):
            bindings.verify_evidence(rule,(session,q,dict(build,toolCommit=bindings.BACKEND)),*self.receipts)

    def test_changed_backend_or_governance_bytes(self):
        original = bindings._reader
        import poll_projection
        candidate,_ = poll_projection.project(poll_projection.verify.project())
        # Reject altered rule bytes and a detached build passed as installed source.
        for name,data,reason in (
                (bindings.HERE.name+'/first_run_timing.py', b'changed', 'REVIEWERS'),
                (SA1+'build.py', candidate[SA1+'build.py'], 'SOURCE_MAP')):
            def wrapped(root, revision):
                read = original(root,revision)
                return lambda path:data if path==name else read(path)
            with self.subTest(name=name),patch.object(bindings,'_reader',wrapped), \
                 self.assertRaisesRegex(ValueError,reason):
                bindings.bind()


if __name__=='__main__':
    unittest.main()
