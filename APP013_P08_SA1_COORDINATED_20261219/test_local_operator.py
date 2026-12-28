"""Only synthetic records, worker fixtures and disposable private directories."""
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import local_operator as op


class Boundaries(unittest.TestCase):
    def test_no_execution_or_arbitrary_input(self):
        for args in ([],['--live'],['--synthetic','--approve'],['--interactive','path']):
            with self.assertRaisesRegex(ValueError,'SYNTHETIC_ONLY'):
                op.main(args)
        with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
            op.s.require_dispatch()

    def test_new_empty_history_only(self):
        with op.tempfile.TemporaryDirectory(prefix='signmons-operator-',dir='/private/tmp') as folder:
            root = Path(folder)
            (root/'README').write_bytes(b'existing')
            with patch.object(op.History,'_git',side_effect=AssertionError),self.assertRaisesRegex(ValueError,'FRESH_HISTORY'):
                op.History(root)
            self.assertEqual((root/'README').read_bytes(),b'existing')
            self.assertFalse((root/'.git').exists())
        with self.assertRaisesRegex(ValueError,'FRESH_HISTORY'):
            op.History(op.HERE)

    def test_choice_requires_one_complete_line(self):
        line = b'simulate BUILD\n'
        self.assertEqual(op.choice_line('BUILD',line),'simulate BUILD')
        for raw in (line[:-1],line+line,b'yes\n',b'simulate renewal\n',b''):
            with self.assertRaisesRegex(ValueError,'CHOICE_LINE'):
                op.choice_line('BUILD',raw)

    def test_strict_single_fresh_line(self):
        line = ('abc '+op.ANSWER+'\n').encode()
        self.assertTrue(op.parse(line,'abc')['cleanupAuthorityReviewed'])
        for raw in (b'',line[:-1],line+line,line[1:],b'x'*257,line.replace(b'VERIFIED',b'UNKNOWN')):
            with self.assertRaises(ValueError):
                op.parse(raw,'abc')

    def test_both_clocks_and_reserve_are_exclusive(self):
        budget = op.Budget()
        for wall,mono,reserve,reason in ((55,55,5,'TIMEOUT'), (60,59,0,'TIMEOUT'),
                                       (59,60,0,'TIMEOUT'), (3,0,0,'CLOCK'), (0,-1,0,'CLOCK')):
            with patch.object(op.time,'time_ns',return_value=budget.wall+wall*op.NS), \
                 patch.object(op.time,'monotonic_ns',return_value=budget.mono+mono*op.NS), \
                 self.assertRaisesRegex(ValueError,reason):
                budget.remaining(reserve)

    def test_manual_rejects_buffered_or_late_input(self):
        for results,reason in (([([0],[],[])],'TERMINAL'),
                               ([([],[],[]),([],[],[])],'TIMEOUT')):
            with patch.object(op.os,'isatty',return_value=True), \
                 patch.object(op.select,'select',side_effect=results), \
                 patch.object(op.os,'read',side_effect=AssertionError), \
                 patch('builtins.print'),self.assertRaisesRegex(ValueError,reason):
                op.observation(op.Budget(),{},None)
        with self.assertRaisesRegex(ValueError,'TIMEOUT'):
            op.observation(op.Budget(),{},55)


class Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The real chain and all stage rechecks run in the complete-path test.
        cls.source = op.Sources()
        cls.inputs = op.a.load_inputs()

    def session(self,delay=0):
        # Avoid replaying 5 nested manifest checks for each failure injection.
        with patch.object(op,'Sources',return_value=self.source), \
             patch.object(op.a,'load_inputs',return_value=self.inputs):
            return self.enterContext(op.disposable(delay))

    def test_explicit_choice_overlap_and_repeat(self):
        runner = self.session()
        with op.h._directory(runner.local.base/'supervisor',True),self.assertRaises(BlockingIOError):
            runner.step('credential','simulate credential')
        self.assertFalse(runner.groups)
        runner.step('credential','simulate credential')
        with self.assertRaisesRegex(ValueError,'CHOICE'):
            runner.step('credential','simulate credential')
        with self.assertRaisesRegex(ValueError,'CLOSED'):
            runner.step('renewal','simulate renewal')
        self.assertEqual(len(runner.groups),1)

    def test_ambiguous_answer_is_not_authority(self):
        runner = self.session()
        with self.assertRaisesRegex(ValueError,'CHOICE'):
            runner.step('credential','yes')
        self.assertFalse(runner.groups)
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):
            runner.finish()

    def test_lost_key_and_stale_inputs(self):
        runner = self.session()
        runner.step('credential','simulate credential')
        runner.local.key = os.urandom(32)
        with self.assertRaisesRegex(ValueError,'GROUP_AUTH'):
            runner.replay()
        with patch.object(runner.sources,'_local',return_value=[]),self.assertRaisesRegex(ValueError,'SOURCE_CHANGED'):
            runner.step('renewal','simulate renewal')
        self.assertEqual(len(runner.groups),1)

    def test_interruption_burns_choice_without_advancing(self):
        runner = self.session()
        with patch.object(op.records,'publish',side_effect=InterruptedError),self.assertRaises(InterruptedError):
            runner.step('credential','simulate credential')
        self.assertTrue((runner.local.base/'supervisor'/'credential').is_file())
        self.assertFalse(runner.groups)
        with self.assertRaisesRegex(ValueError,'CLOSED'):
            runner.step('credential','simulate credential')

    def test_timeout_after_claim_no_build_or_retry(self):
        runner = self.session(delay=60)
        for name in op.a.ORDER[:3]:
            runner.step(name,'simulate '+name)
        with self.assertRaisesRegex(ValueError,'TIMEOUT'):
            runner.step('policy','simulate policy')
        folder = runner.local.base/('signmons-attended-'+runner.sid)/runner.setup['operations']['policy']
        self.assertTrue((folder/'FORWARD').is_file())
        self.assertNotIn('result',runner.packet['stages'][-1])
        self.assertEqual(len(runner.groups),3)
        for stage in ('policy','BUILD'):
            with self.assertRaisesRegex(ValueError,'CLOSED'):
                runner.step(stage,'simulate '+stage)

    def test_actual_commits_terminal_and_independent_readback(self):
        with op.disposable() as runner:
            roots = (runner.repo.root,runner.local.base,runner.local.access_base)
            for name in op.a.ORDER:
                runner.step(name,'simulate '+name)
            result = runner.finish()
            self.assertTrue(result['terminalReadback'])
            self.assertFalse(result['externalActionAuthorized'])
            self.assertEqual((result['records'],result['groups'],result['simulatedSubmissions']),(27,5,1))
            self.assertGreater(result['stages']['policy']['remainingMs'],0)
            self.assertEqual(result['authentication'],'AUTH_OUTCOME_UNKNOWN')
            self.assertEqual(runner.repo._git('remote'),b'')
            task,_ = runner.groups[-1]
            refs = runner.packet['stages'][-1]
            self.assertNotEqual(task['binding']['decisionCommit'],runner.local.tasks[-1]['binding']['decisionCommit'])
            rows = {k:runner._read(refs[k.lower()],'BUILD',k,refs['decision']['commit']) for k in op.FINAL['BUILD']}
            for change in ({'INDEPENDENT':dict(rows['INDEPENDENT'],status='UNKNOWN')},
                           {'RESULT':dict(rows['RESULT'],operationId=runner.sid)},
                           {'PURGE':dict(rows['PURGE'],rootAbsent=False)}):
                with self.assertRaises(ValueError):
                    runner._validate(task,dict(rows,**change))
            with self.assertRaisesRegex(ValueError,'PARTIAL'):
                runner._validate(task,{'RESULT':rows['RESULT']})
            (runner.repo.root/refs['independent']['path']).write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'FILE_DRIFT'):
                runner.finish()
        self.assertTrue(all(not os.path.lexists(root) for root in roots))
        self.assertIsNone(runner.local.key)
