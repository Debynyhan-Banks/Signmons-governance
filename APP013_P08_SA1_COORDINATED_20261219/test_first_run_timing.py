"""Tests use fabricated intervals only. Never run an operator."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import first_run_timing as rule

NAME = 'synthetic-unit'


class FirstRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = rule.inputs()

    def replay(self,rows,through=None):
        result = rule.replay(self.args,rows,len(rows) if through is None else through,NAME)
        self.assertEqual(result['status'],'HOLD')
        self.assertIs(result['externalActionAuthorized'],False)
        self.assertIsNone(result['liveMeasurements'])
        self.assertIs(result['stopForward'],True)
        if result['reason']!='SYNTHETIC_FIT_ONLY':
            self.assertTrue(result['cleanupStillRequired'])
        return result

    def model(self,**updates):
        return rule.forecast(dict(rule.LIMITS,**updates),self.args)

    def test_source_and_measurements(self):
        with patch.object(rule,'REVIEW','0'*64),self.assertRaisesRegex(ValueError,'REVIEW'):
            rule.inputs()
        self.assertEqual(rule.fixed.assess(None,*self.args)['reason'],'MEASUREMENTS_MISSING')
        self.assertEqual(len(rule.HANDOFF),12)
        self.assertEqual(len(rule.limits()),25)
        with patch.dict(rule.LIMITS,renewalPrechecks=90),self.assertRaisesRegex(ValueError,'UNDER_RESERVED'):
            rule.limits()

    def test_all_caps(self):
        result = self.replay(rule.fixture_events(NAME))
        self.assertEqual(result['remainingFields'],[])
        projection = result['projection']
        self.assertEqual(projection['offsets']['renewalRecorded'],479)
        self.assertEqual(projection['offsets']['qualificationPurge'],2857)
        self.assertEqual(projection['offsets']['buildRecorded'],3277)
        self.assertEqual(projection['recordSlack'],23)
        self.assertEqual(projection['purgeOffset'],6859)
        self.assertEqual(list(projection['remainingWholeSeconds'].values()),[40]*5)

    def test_partial_and_rounding(self):
        rows = rule.fixture_events(NAME,{'credentialPurge':60000,'renewalRecord':57001})
        part = self.replay(rows[:5])
        self.assertEqual(part['syntheticElapsedMs']['credentialPurge'],60000)
        self.assertEqual(part['projection']['offsets']['credentialPurge'],131)
        self.assertEqual(part['projection']['offsets']['renewalRecorded'],131+120+58)
        self.assertEqual(part['remainingFields'],list(rule.ORDER[5:]))
        early = rule.fixture_events(NAME,{'credentialPurge':59999})
        self.assertEqual(self.replay(early[:3])['reason'],'EARLY_PURGE')

    def test_bad_budgets(self):
        for key in rule.ORDER:
            with patch.dict(rule.LIMITS):
                del rule.LIMITS[key]
                self.assertEqual(self.replay([])['reason'],'INVALID_BUDGET')

    def test_untrusted_intervals(self):
        for value in (True,False,0,-1,0.99,'1',None):
            self.assertEqual(self.replay([rule.seal(0,value,rule.REVIEW,NAME)])['reason'],'INVALID_INTERVAL')
        rows = rule.fixture_events(NAME)
        for key,value in [('kind','LIVE'),('review','old'),('outcome','UNKNOWN'),('fixture','synthetic-other'),
                          ('previous','retired'),('approval',True)]:
            self.assertEqual(self.replay([dict(rows[0],**{key:value})])['reason'],'UNVERIFIED_EVENT')

    def test_out_of_order(self):
        r = rule.fixture_events(NAME)
        for seq in ([r[1]],r[:3]+r[2:4],r[:3]+r[4:5],[dict(r[0],elapsedMs=1),r[1]]):
            self.assertEqual(self.replay(seq)['reason'],'UNVERIFIED_EVENT')
        self.assertEqual(self.replay(r[:1],2)['reason'],'INCOMPLETE_PREFIX')
        self.assertEqual(self.replay(r,0)['reason'],'INCOMPLETE_PREFIX')

    def test_independent_evidence(self):
        rows = rule.fixture_events(NAME)
        for i,row in enumerate(rows):
            for key in row['simulatedChecks']:
                for state in (None,1,False):
                    altered = dict(row,simulatedChecks=dict(row['simulatedChecks'],**{key:state}))
                    self.assertEqual(self.replay(rows[:i]+[altered])['reason'],'UNVERIFIED_EVENT')

    def test_combined_deadlines(self):
        self.assertTrue(self.model(buildSubmission=1120,buildObservation=1520)['fullWindow'])
        self.assertFalse(self.model(buildSubmission=1120,buildObservation=1521)['fullWindow'])
        self.assertTrue(self.model(buildObservation=1540)['fullWindow'])
        self.assertFalse(self.model(buildObservation=1541)['fullWindow'])
        for key in ('buildCleanup','independentCleanup','buildPurge'):
            self.assertTrue(self.model(**{key:rule.LIMITS[key]+40})['fullWindow'])
            self.assertFalse(self.model(**{key:rule.LIMITS[key]+41})['fullWindow'])

    def test_record_and_publish(self):
        self.assertEqual(self.model(policyReview=203)['recordSlack'],0)
        self.assertEqual(self.model(policyReview=204)['reason'],'FIXED_ENTRY_TRUNCATED')
        self.assertEqual(self.model(policyReview=203,buildPublish=120)['reason'],'BUILD_ENTRY')
        self.assertTrue(self.model(renewalResponse=121)['fullWindow'])
        self.assertFalse(self.model(renewalResponse=122)['fullWindow'])
        for key in ('credentialPublish','renewalPublish','qualificationPublish'):
            self.assertFalse(self.model(**{key:120})['fullWindow'])

    def test_cleanup_and_horizon(self):
        for key in ('credentialPurge','qualificationWork','qualificationCleanup','qualificationPurge',
                    'renewalWriteResponse'):
            self.assertFalse(self.model(**{key:rule.LIMITS[key]+1})['fullWindow'])
        self.assertFalse(self.model(qualificationResponse=707)['fullWindow'])
        self.assertFalse(self.model(qualificationResponse=1887)['fullWindow'])

    def test_concurrent_fixtures(self):
        rows = rule.fixture_events(NAME)
        other = rule.fixture_events('synthetic-other')
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(self.replay,[rows[:6],other[:6]]))
        self.assertEqual([x['reason'] for x in outcomes],['SYNTHETIC_FIT_ONLY','UNVERIFIED_EVENT'])

    def test_no_execution_mode(self):
        with patch.object(rule,'report',side_effect=AssertionError):
            for args in ([],['--run'],['--review','--live'],['--check','--start']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    rule.main(args)
        with patch.object(rule,'report',return_value={'status':'altered'}):
            with self.assertRaisesRegex(ValueError,'RESULT_DRIFT'):
                rule.main(['--check'])


if __name__=='__main__':
    unittest.main()
