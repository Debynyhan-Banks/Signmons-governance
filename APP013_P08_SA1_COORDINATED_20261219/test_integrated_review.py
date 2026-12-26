"""Offline regression checks. No session, installed operators or provider adapters."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import integrated_review as review
import integrated_timing as timing


class Integrated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(review.OUT.read_bytes())
        cls.base,cls.old,cls.packet,cls.proj,cls.pins,cls.original,cls.saved = review.assemble()
        cls.args = (json.loads((review.HERE/'qualification_session.json').read_bytes()),
                    cls.base['descriptors']['qualification'],cls.base['descriptors']['build'])
        cls.example = cls.base['timingEvidence']['assumptionsOnlySeconds']

    def reject(self,path,value,reason):
        changed = copy.deepcopy(self.base)
        node = changed
        for k in path[:-1]:
            node = node[k]
        node[path[-1]] = value
        with self.assertRaisesRegex(ValueError,reason):
            review.verify_review(changed,self.packet,self.pins,self.proj)

    def test_rebuild(self):
        self.assertEqual(self.result['reviewSha256'],review.digest(self.base))
        self.assertEqual(self.result['review'],self.base)
        proof = self.result['proof']
        self.assertEqual(proof['syntheticBuild'],self.saved['cases'])
        self.assertEqual(proof['syntheticNative']['manifestSha256'],self.pins[self.proj.native.RUNTIME])
        self.assertTrue(proof['privateRootPurged'])
        self.assertEqual(proof['providerCalls'],0)

    def test_no_live_mode(self):
        with patch.object(review,'rehearse',side_effect=AssertionError):
            for args in ([],['--run'],['--check','--now'],['--review','--session']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)

    def test_bound_inputs(self):
        for path in (['session'],['operations','BUILD'],['descriptors','renewal','operationId'],
                     ['operationalSourceCommit'],['descriptors','build','toolCommit'],
                     ['descriptors','qualification','target'],['descriptors','credential','decision']):
            self.reject(path,'old','BOUND')
        for stage in self.base['forms']:
            self.reject(['forms',stage,'decision'],'yes','DECISION')
        self.reject(['descriptors','build','pending','target'],'old','DECISION')
        self.reject(['externalActionAuthorized'],True,'BOUND')

    def test_stale_native(self):
        for pin in (self.original['syntheticNative']['manifestSha256'],self.pins[self.proj.MANIFEST]):
            self.reject(['descriptors','authentication','runtimeSha256'],pin,'BINDING')

    def test_stale_maps(self):
        for name,delta in [('renewalSources',self.old['renewalSources']),
                           ('buildDependencies',self.old['buildDependencies'])]:
            if name=='renewalSources':
                source = json.loads((review.HERE.parent/(review.R11+'EXECUTION_PACKAGE_20261221.json')).read_bytes())
                mapping,prefix = source['sourceFiles'],''
            else:
                mapping = json.loads((review.HERE/'build_package.json').read_bytes())['dependencies']
                prefix = review.APP
            with self.assertRaisesRegex(ValueError,'MAP_DELTA'):
                review.apply_map(mapping,delta,self.pins,prefix)
            with self.assertRaisesRegex(ValueError,'MAP_BASE'):
                review.apply_map(dict(mapping,other='extra'),delta,self.pins,prefix)

    def test_paired_changes(self):
        self.reject(['descriptors','renewal','sourceFiles',self.proj.BUILD],self.proj.BEFORE,'CHAIN')
        self.reject(['descriptors','build','sourceManifest'],self.old['proposedSourceManifest'],'CHAIN')
        self.reject(['descriptors','qualification','buildPackageSha256'],'stale','CHAIN')

    def test_partial_timing(self):
        rows = self.base['timingEvidence']['observations']
        self.assertEqual(len(rows),25)
        for name in rows:
            self.reject(['timingEvidence','observations',name,'measuredSeconds'],self.example[name],'TIMING')
            partial = self.example.copy()
            del partial[name]
            self.assertEqual(timing.assess(partial,*self.args)['reason'],'MEASUREMENTS_INVALID')
        self.assertEqual(timing.assess(None,*self.args)['reason'],'MEASUREMENTS_MISSING')

    def test_fixed_entry(self):
        for delay,seconds in ((240,60),(241,59),(299,1),(300,0),(380,0)):
            value = dict(self.example,buildResponse=delay)
            outcome = timing.assess(value,*self.args)
            self.assertEqual(outcome['operatorEntrySeconds'],seconds)
            self.assertEqual(outcome['fullWindow'],seconds==60)
            self.assertEqual(outcome['latestFullMinuteRecord'],3300)
            self.assertEqual('purgeOffset' in outcome,seconds==60)

    def test_submission_work_and_purge_deadlines(self):
        for field,extra in [('buildSubmission',140),('buildObservation',244),('buildPurge',684)]:
            with self.subTest(field=field):
                edge = self.example[field]+extra
                self.assertTrue(timing.assess(dict(self.example,**{field:edge}),*self.args)['fullWindow'])
                self.assertFalse(timing.assess(dict(self.example,**{field:edge+1}),*self.args)['fullWindow'])

    def test_mixed_history(self):
        self.assertEqual(self.base['timingEvidence']['priorExcessAgainstExample'],600)
        for value in (707,1887):
            self.assertFalse(timing.assess(dict(self.example,qualificationResponse=value),*self.args)['fullWindow'])

    def test_evidence_drift(self):
        with patch.object(review,'rehearse',return_value=dict(self.result,providerCalls=1)):
            with self.assertRaisesRegex(ValueError,'REVIEW_DRIFT'):
                review.main(['--check'])


if __name__=='__main__':
    unittest.main()
