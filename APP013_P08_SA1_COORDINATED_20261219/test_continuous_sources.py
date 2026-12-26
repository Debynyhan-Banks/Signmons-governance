"""Offline drift and source classification checks using the committed rehearsal."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import continuous_sources as audit
import disabled_package as pkg
from review_controls import HERE, SA1, digest


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary,cls.args,cls.windows = audit.audit()
        cls.record = json.loads((HERE/'disabled_package.json').read_bytes())
        cls.integrated = json.loads((HERE/'integrated_review.json').read_bytes())

    def test_detached_paths(self):
        result = self.summary
        self.assertEqual(result['renewalSources']['matched'],26)
        self.assertEqual(result['renewalSources']['mismatchedPaths'],[SA1+n for n in
            ('artifact.py','build-inputs.json','build.py','contract.py','source-manifest.json')])
        self.assertEqual(result['buildDependencies']['mismatched'],2)
        self.assertFalse(result['sourceManifest']['matches'])
        for name in ('launch.py','transport.py','qualification.py','build.py'):
            pair = result['runnerPaths'][SA1+name]
            self.assertEqual(pair['committedSha256']==pair['candidateSha256'],name!='build.py')
        self.assertNotIn(str(HERE.parent.parent),json.dumps(result))
        self.assertEqual(result['status'],'HOLD')
        self.assertFalse(result['externalActionAuthorized'])
        for key in ('operationalSourceCommit','toolCommit','operatorSha256'):
            self.assertIsNone(result[key])

    def test_original_schedule(self):
        self.assertEqual(digest(self.args),pkg.worker.INPUTS)
        self.assertEqual(self.windows,self.record['simulations']['projectedBuild']['intervalsSeconds'])
        self.assertEqual(len(self.windows),25)
        self.assertEqual(digest(self.windows),self.summary['intervalsSha256'])

    def test_changed_schedule_or_authority(self):
        for kind in ('interval','status','transcript','cleanup'):
            with self.subTest(kind=kind),self.assertRaisesRegex(ValueError,'SIMULATION|INPUTS'):
                copy = deepcopy(self.record)
                saved = copy['simulations']['projectedBuild']
                if kind=='interval':
                    saved['intervalsSeconds']['qualificationWork'][0] += 1
                elif kind=='status':
                    saved['result']['externalActionAuthorized'] = True
                elif kind=='transcript':
                    saved['result']['transcriptSha256'] = '0'*64
                else:
                    copy['providerCleanupVerified'] = True
                audit._timeline(pkg,copy,self.integrated['proof'],self.args)

    def test_changed_requested_inputs(self):
        args = deepcopy(self.args)
        args[1]['minimumGap'] += 1
        with self.assertRaisesRegex(ValueError,'INPUTS'):
            audit._timeline(pkg,self.record,self.integrated['proof'],args)

    def test_reject_drift_before_package_load(self):
        reader = audit._reader
        for changed,reason in [(audit.PREFIX+'disabled_package.json','RECORD'),
                               (audit.PREFIX+'disabled_operator.py','MODULE_DRIFT'),
                               (SA1+'build.py','PATH_DRIFT')]:
            def altered(root,revision):
                read = reader(root,revision)
                return lambda k: read(k)+(b' ' if k==changed else b'')
            with self.subTest(changed=changed),patch.object(audit,'_reader',altered), \
                    patch.object(pkg,'package',side_effect=AssertionError),self.assertRaisesRegex(ValueError,reason):
                audit.audit()

    def test_no_implicit_installation(self):
        review = deepcopy(self.integrated['review'])
        review['descriptors']['build']['toolCommit'] = audit.BACKEND
        with self.assertRaisesRegex(ValueError,'OPERATIONAL_BINDING'):
            audit._paths(self.record['package']['inputs'],review,audit._reader(audit.ROOT,audit.BACKEND))


if __name__=='__main__':
    unittest.main()
