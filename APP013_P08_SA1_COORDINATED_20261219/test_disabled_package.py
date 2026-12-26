"""Offline package integration, original barriers and cross-package refusal."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import disabled_package as pkg


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec,cls.args = pkg.package()
        cls.identity = pkg.digest(cls.spec)
        cls.name = 'synthetic-'+cls.identity+'-test'
        cls.rows = pkg.rule.fixture_events(cls.name)
        cls.windows = pkg.schedule(cls.args,cls.rows)

    def test_committed_review(self):
        saved = json.loads(pkg.OUT.read_bytes())
        self.assertEqual(saved['packageSha256'],self.identity)
        self.assertEqual(self.spec,saved['package'])
        self.assertIs(saved['package']['liveOperatorInstalled'],False)
        self.assertEqual(saved['package']['measurementGate'],'MEASUREMENTS_MISSING')
        self.assertEqual(saved['nativeFixtureTests'],6)
        for case in saved['simulations'].values():
            self.assertEqual(case['result']['completedFields'],25)
            self.assertEqual(case['result']['packageSha256'],self.identity)
            self.assertIs(case['result']['externalActionAuthorized'],False)
        self.assertFalse(saved['providerCleanupVerified'])

    def test_absolute_barriers(self):
        w = self.windows
        self.assertEqual(w['credentialRecord'][1],-120)
        self.assertEqual(w['credentialPublish'][1],-1)
        self.assertEqual(w['renewalPrechecks'][0],479+120+59)
        self.assertEqual(w['renewalVerification'][0]-w['renewalWriteResponse'][1],420)
        self.assertEqual(w['qualificationWork'][0],max(1358+360,1658+120)+59)
        self.assertEqual(w['policyReview'][0],w['qualificationPurge'][1])
        self.assertGreaterEqual(w['buildResponse'][0],3000)
        self.assertEqual(w['buildSubmission'][0],3420+59)
        self.assertEqual(w['buildRecord'][1],3277)
        self.assertEqual(w['buildPurge'][1],6859)

    def test_injected_gaps_and_early_entry(self):
        for field in ('renewalVerification','qualificationWork','buildResponse','buildSubmission','buildPurge'):
            start,end = self.windows[field]
            for delta in (-1,1):
                altered = dict(self.windows,**{field:(start+delta,end+delta)})
                with self.subTest(field=field,delta=delta),self.assertRaisesRegex(ValueError,'UNACCOUNTED'):
                    pkg.drive(self.args,self.identity,self.name,self.rows,altered)

    def test_early_review_waits(self):
        rows = pkg.rule.fixture_events(self.name,dict(qualificationWork=1000,qualificationCleanup=1000))
        w = pkg.schedule(self.args,rows)
        self.assertGreater(w['qualificationPurge'][0],w['qualificationWork'][0]+1)
        self.assertLess(w['policyReview'][1],3000)
        self.assertEqual(w['buildResponse'][0],3000)
        self.assertEqual(w['buildSubmission'][0],3479)

    def test_package_scope(self):
        with self.assertRaisesRegex(ValueError,'FIXTURE_PACKAGE'):
            pkg.drive(self.args,pkg.digest('other'),self.name,self.rows,self.windows)
        same_prefix = self.identity[:20]+('1' if self.identity[20]=='0' else '0')+self.identity[21:]
        with self.assertRaisesRegex(ValueError,'FIXTURE_PACKAGE'):
            pkg.drive(self.args,same_prefix,self.name,self.rows,self.windows)
        with self.assertRaisesRegex(ValueError,'UNKNOWN_PENDING_FIELD'):
            pkg.drive(self.args,self.identity,self.name,self.rows,self.windows,pending='buildPurges')
        for key,value in (('operationalSourceCommit','old'),('toolCommit','old'),
                          ('externalActionAuthorized',True),('budgetsSha256','stale')):
            fake = dict(self.spec['inputs'],**{key:value})
            with patch.object(pkg.sources,'bind',return_value=(fake,self.args)):
                with self.assertRaisesRegex(ValueError,'DISABLED'):
                    pkg.package()

    def test_selected_duration_source(self):
        saved = json.loads(pkg.OUT.read_bytes())
        projected = saved['simulations']['projectedBuild']['intervalsSeconds']
        times = json.loads(pkg.prior.OUT.read_bytes())['proof']['syntheticBuild'][-1]['virtualSeconds']
        for field,source in [('buildSubmission','throughSubmission'),('buildObservation','observation'),
                             ('buildCleanup','normalCleanup'),('independentCleanup','independentCleanup')]:
            start,end = projected[field]
            self.assertEqual(end-start,times[source])
        self.assertEqual(projected['buildPurge'][1],6209)
        self.assertEqual(projected['buildPurge'][1]-projected['buildPurge'][0],60)

    def test_no_external_mode(self):
        with patch.object(pkg,'report',side_effect=AssertionError):
            for args in ([],['--live'],['--check','--run'],['--review','--approval']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    pkg.main(args)
        with patch.object(pkg,'report',return_value={'release':'ENABLED'}):
            with self.assertRaisesRegex(ValueError,'RESULT_DRIFT'):
                pkg.main(['--check'])


if __name__=='__main__':
    unittest.main()
