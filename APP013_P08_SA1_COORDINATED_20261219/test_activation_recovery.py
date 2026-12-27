"""No worker imports or state creation. All inputs are synthetic flags."""
import json
from pathlib import Path
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import activation_recovery as r


class RecoveryReview(unittest.TestCase):
    def setUp(self):
        self.report = r.review()
        self.flags = self.report['caseDefaults']

    def test_exact_prefixes_and_no_reentry(self):
        for name in r.ACCESS:
            self.assertEqual(self.report['stages'][name]['interruptedAfter'],{
                'FORWARD':'UNSEALED_NO_RESTART','PURGE.ready':'LOCAL_PURGE_ONLY',
                'PURGE':'PURGE_CONSUMED_RECONCILE'})
        for name,chain in r.PHASES.items():
            for i,phase in enumerate(chain):
                markers = [*chain[:i+1],phase]
                self.assertEqual(r.disposition(name,markers,self.flags),'PARTIAL_OR_FOREIGN_CLAIM')
                if i:
                    self.assertEqual(r.disposition(name,[phase],self.flags),'PARTIAL_OR_FOREIGN_CLAIM')

    def test_every_access_recovery_prerequisite(self):
        # A single missing prerequisite or contradictory purge proof blocks a sealed handoff.
        for stage in r.ACCESS:
            for field in set(r.FLAGS)-{'writeUncertain'}:
                with self.subTest(stage=stage,field=field):
                    facts = dict(self.flags,**{field:not self.flags[field]})
                    self.assertNotEqual(r.disposition(stage,['FORWARD','PURGE.ready'],facts),'LOCAL_PURGE_ONLY')

    def test_uncertain_write_never_cleared_by_local_cleanup(self):
        facts = dict(self.flags,writeUncertain=True)
        for i,expected in enumerate(('UNSEALED_NO_RESTART','LOCAL_PURGE_ONLY','PURGE_CONSUMED_RECONCILE'),1):
            self.assertEqual(r.disposition('renewal',list(r.LOCAL[:i]),facts),expected)
        self.assertEqual(r.disposition('renewal',list(r.LOCAL),dict(facts,purgeVerified=True)),
                         'LOCAL_PURGE_CONFIRMED_PROVIDER_UNKNOWN')

    def test_native_and_policy_limits(self):
        for stage in ('BUILD_QUALIFY','policy','BUILD'):
            row = self.report['stages'][stage]
            self.assertIsNone(row['supervisedRecoverySource'])
            self.assertNotIn('LOCAL_PURGE_ONLY',row['interruptedAfter'].values())
        self.assertEqual(self.report['stages']['policy']['markers'],['FORWARD'])
        build = self.report['stages']['BUILD']
        self.assertEqual(build['markers'],['FORWARD','BUILD_CLOSEOUT.ready','BUILD_CLOSEOUT','PURGE.ready','PURGE'])
        self.assertEqual(build['interruptedAfter']['BUILD_CLOSEOUT'],'CLOSEOUT_CONSUMED_NO_PURGE_HANDOFF')
        self.assertEqual(r.disposition('BUILD',list(r.LOCAL),self.flags),'PARTIAL_OR_FOREIGN_CLAIM')

    def test_no_coercion_and_no_authority(self):
        for field in r.FLAGS:
            with self.assertRaises(ValueError):
                r.disposition('credential',['FORWARD'],dict(self.flags,**{field:1}))
        for bad in ({},dict(self.flags,override=True),dict(self.flags,writeUncertain=True)):
            with self.assertRaises(ValueError):
                r.disposition('credential',['FORWARD'],bad)
        for key in ('externalActionAuthorized','automaticRetry','forwardReplay','cleanupReplay',
                    'automaticRollback','automaticProgression'):
            self.assertIs(self.report[key],False)
        self.assertEqual(json.loads(json.dumps(self.report)),r.review())
        self.flags['authenticated'] = False
        self.assertTrue(r.review()['caseDefaults']['authenticated'])
