"""In-memory simulations only. No owner input, native workers or record publication."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_runner as runner
from session_runner import NS, a, digest
from test_attended_operator import Fixture, O
from test_connected_operator import Synthetic


class Clock:
    def __init__(self):
        self.wall = O-120
        self.shift = 0
        self.alone = True

    def sample(self):
        return self.wall*NS,(self.wall-O+1000+self.shift)*NS

    def advance_to(self, second):
        assert self.wall<=second
        self.wall = second

    def exclusive(self):
        return self.alone


class Scenario:
    def __init__(self, inputs):
        self.inputs = inputs
        self.source = Fixture(inputs)
        self.session = self.source.data[self.source.packet['setup']['path']]
        self.clock = Clock()
        self.engine = runner.Session(self.session,inputs,self.clock)
        self.choice = dict(choice='SIMULATE_ONCE', previewSha256=digest(self.engine.preview()),
                           exclusiveSeconds=7320, mode='PROOF_ONLY')
        self.calls = []
        self.changes = {}

    def observe(self, stage):
        name = stage['name']
        self.calls.append(name)
        if name=='policy':
            result = deepcopy(self.source.data[a.filename(self.source.session,name,'RESULT')])
            result.update({k:stage['binding'][k] for k in
                           ('scopeSha256','decisionSha256','decisionCommit')})
            result.update(completedAt=a.stamp(self.clock.wall+6),
                          qualificationSha256=self.qualification)
            rows = dict(RESULT=result)
        else:
            # Use only the earlier result fixture, never its prompt or worker.
            rows = Synthetic.fixture_rows(self,stage)
        if name=='BUILD_QUALIFY':
            receipt = rows['RESULT']['receipt']
            receipt['stageScopeSha256'] = stage['binding']['scopeSha256']
            rows['RECEIPT'] = deepcopy(receipt)
            rows['PURGE']['resultSha256'] = digest(rows['RESULT'])
            self.qualification = digest(receipt)
        finish = rows.get('PURGE',rows['RESULT'])['completedAt']
        self.clock.advance_to(int(self.inputs[3].c.timestamp(finish)))
        evidence = dict(mode='PROOF_ONLY',rows=rows,closeoutStart=O+6209 if name=='BUILD' else None)
        if name in self.changes:
            self.changes[name](evidence)
        return evidence

    def run(self):
        return self.engine.run(self.choice,self)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        self.demo = Scenario(self.inputs)
        self.engine = self.demo.engine
        for obj,name in ((runner.operator,'terminal'),(runner.operator,'_confirm'),
                         (runner.decision,'prepare'),(runner.operator.Operator,'_worker'),
                         (runner.operator.History,'publish')):
            self.enterContext(patch.object(obj,name,side_effect=AssertionError))

    def test_one_choice_then_five_evidence_gates(self):
        report = self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER))
        self.assertEqual(report['status'],'PROOF_COMPLETE')
        self.assertFalse(report['externalActionAuthorized'] or report['retry'])
        self.assertEqual(report['approvedSpendUsd'],0)
        self.assertEqual(report['providerCalls'],0)
        self.assertEqual(report['release'],'DISABLED')
        self.assertEqual([x['evaluated']-O for x in report['verified']],[-120,151,1419,2858,3000])
        self.assertEqual([x['entered']-O for x in report['verified']],[0,300,1778,2858,3420])
        self.assertEqual(report['verified'][-1]['completed'],O+6365)
        self.assertEqual(self.engine.anchor[0],(O-120)*NS)
        with self.assertRaisesRegex(ValueError,'CONSUMED'):
            self.demo.run()

    def test_refuse_every_live_entry_and_extra_args(self):
        with patch.object(runner.operator,'check_sources',side_effect=AssertionError):
            for args in ([],['--attend'],['--review','yes'],['--resume'],['--execute']):
                with self.assertRaisesRegex(ValueError,'REVIEW_ONLY'):
                    runner.main(args)

    def test_decline_consumes_even_before_first_check(self):
        self.demo.choice['choice'] = 'DECLINE'
        with self.assertRaisesRegex(ValueError,'SESSION_CHOICE'):
            self.demo.run()
        self.assertEqual(self.demo.calls,[])
        self.assertEqual(self.engine.report()['status'],'STOPPED')
        with self.assertRaisesRegex(ValueError,'CONSUMED'):
            self.demo.run()

    def test_no_choice_transfer_or_reduced_attendance(self):
        other = runner.Session(self.demo.session,self.inputs,self.demo.clock)
        with self.assertRaisesRegex(ValueError,'SESSION_CHOICE'):
            other.run(self.demo.choice,self.demo)
        self.demo.choice['exclusiveSeconds'] -= 1
        with self.assertRaisesRegex(ValueError,'SESSION_CHOICE'):
            self.demo.run()
        self.assertFalse(self.demo.calls)

    def test_last_second_is_exclusive(self):
        self.demo.clock.wall += 600
        with self.assertRaisesRegex(ValueError,'EXPIRED'):
            self.demo.run()
        self.assertFalse(self.demo.calls)

    def test_clock_jump_and_overlap_stop_before_next_stage(self):
        self.demo.changes['renewal'] = lambda _:setattr(self.demo.clock,'shift',3)
        with self.assertRaisesRegex(ValueError,'CLOCK_DRIFT'):
            self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER[:2]))
        other = Scenario(self.inputs)
        other.changes['BUILD_QUALIFY'] = lambda _:setattr(other.clock,'alone',False)
        with self.assertRaisesRegex(ValueError,'OVERLAP'):
            other.run()
        self.assertEqual(other.calls,list(a.ORDER[:3]))

    def test_interrupted_report_and_no_resume(self):
        def interrupt(_):
            raise KeyboardInterrupt
        self.demo.changes['renewal'] = interrupt
        with self.assertRaises(KeyboardInterrupt):
            self.demo.run()
        self.assertEqual(len(self.engine.report()['verified']),1)
        with self.assertRaisesRegex(ValueError,'CONSUMED'):
            self.demo.run()

    def test_each_incomplete_gate_stops_all_later_work(self):
        for i,name in enumerate(a.ORDER):
            demo = Scenario(self.inputs)
            demo.changes[name] = lambda evidence:evidence['rows'].pop('RESULT')
            with self.subTest(stage=name),self.assertRaisesRegex(ValueError,'INCOMPLETE'):
                demo.run()
            self.assertEqual(demo.calls,list(a.ORDER[:i+1]))
            self.assertEqual(len(demo.engine.report()['verified']),i)
            self.assertEqual(demo.engine.phase,'STOPPED')

    def test_lost_cleanup_permission_or_policy_link_blocks_build(self):
        for change in (dict(qualificationSha256='a'*64),dict(cleanupAuthorityReviewed=False),
                       dict(visibility='UNKNOWN'),dict(allow='GRANTED'),dict(deny='BLOCKS'),
                       dict(completedAt=a.stamp(O+2858+45))):
            demo = Scenario(self.inputs)
            demo.changes['policy'] = lambda evidence:evidence['rows']['RESULT'].update(change)
            with self.subTest(change=change),self.assertRaises(ValueError):
                demo.run()
            self.assertEqual(demo.calls,list(a.ORDER[:-1]))

    def test_failed_purge_never_advances(self):
        self.demo.changes['renewal'] = lambda evidence:evidence['rows']['PURGE'].update(rootAbsent=False)
        with self.assertRaisesRegex(ValueError,'CLOSEOUT'):
            self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER[:2]))

    def test_build_does_not_adopt_unknown_results(self):
        for change in (lambda e:e.update(closeoutStart=O+6480),
                       lambda e:e['rows']['RESULT'].update(sourceVerified=False),
                       lambda e:e['rows']['INDEPENDENT'].update(grantsAbsent=False),
                       lambda e:e['rows']['PURGE'].update(rootAbsent=False),
                       lambda e:e['rows']['RESULT'].update(status='BUILD_UNCONFIRMED')):
            demo = Scenario(self.inputs)
            demo.changes['BUILD'] = change
            with self.assertRaises(ValueError):
                demo.run()
            self.assertEqual(demo.engine.report()['status'],'STOPPED')
            with self.assertRaisesRegex(ValueError,'CONSUMED'):
                demo.run()

    def test_review_and_final_readback_drift(self):
        self.engine.contract['proposedAllowanceUsd'] = 2
        with self.assertRaisesRegex(ValueError,'REVIEW_CHANGED'):
            self.demo.run()
        other = Scenario(self.inputs)
        report = other.run()
        report['verified'].clear()
        self.assertEqual(len(other.engine.report()['verified']),5)
        other.engine.log[1]['completed'] += 1
        with self.assertRaisesRegex(ValueError,'HISTORY_DRIFT'):
            other.engine.report()
        self.assertEqual(other.engine.phase,'STOPPED')

    def test_changed_prior_evidence_stops_before_build(self):
        def drift(_):
            self.engine.log[0]['completed'] += 1
        self.demo.changes['policy'] = drift
        with self.assertRaisesRegex(ValueError,'HISTORY_DRIFT'):
            self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER[:-1]))
        self.assertEqual(self.engine.phase,'STOPPED')
        self.assertEqual(self.engine.stopped_at,'policy')
        with self.assertRaisesRegex(ValueError,'HISTORY_DRIFT'):
            self.engine.report()

    def test_no_unverified_history_in_stopped_report(self):
        self.demo.changes['policy'] = lambda e:e['rows']['RESULT'].update(deny='BLOCKS')
        with self.assertRaises(ValueError):
            self.demo.run()
        self.assertEqual(self.engine.report()['stoppedAt'],'policy')
        self.engine.log.pop()
        with self.assertRaisesRegex(ValueError,'HISTORY_DRIFT'):
            self.engine.report()

    def test_readback_after_deadline_cannot_progress(self):
        self.demo.changes['credential'] = lambda _:self.demo.clock.advance_to(O+180)
        with self.assertRaisesRegex(ValueError,'READBACK_TIME'):
            self.demo.run()
        self.assertEqual(self.engine.report()['verified'],[])

    def test_policy_readback_must_fit_reserved_window(self):
        self.demo.changes['policy'] = lambda _:self.demo.clock.advance_to(O+2858+60)
        with self.assertRaisesRegex(ValueError,'READBACK_TIME'):
            self.demo.run()
        self.assertNotIn('BUILD',self.demo.calls)

    def test_allowed_drift_does_not_reorder_report(self):
        def pause(_):
            self.demo.clock.wall = O+170
            self.demo.clock.shift = 2
        self.demo.changes['credential'] = pause
        # End the transient skew before qualification. Its fixture completes
        # only one second before expiry and must still reject a late clock.
        self.demo.changes['renewal'] = lambda _:setattr(self.demo.clock,'shift',0)
        report = self.demo.run()
        times = [t for record in report['verified'] for t in
                 (record['evaluated'],record['entered'],record['completed'],record['readBack'])]
        self.assertEqual(times,sorted(times))
        self.assertEqual(report['verified'][0]['readBack'],O+170)

    def test_skew_over_qualification_deadline_is_late(self):
        self.demo.changes['BUILD_QUALIFY'] = lambda _:setattr(self.demo.clock,'shift',2)
        with self.assertRaisesRegex(ValueError,'READBACK_TIME'):
            self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER[:3]))

    def test_missing_ownership_and_wrong_mode_are_refused(self):
        for change in (dict(exclusiveSeconds=7319),dict(mode='EXTERNAL'),dict(retry=True)):
            demo = Scenario(self.inputs)
            demo.choice.update(change)
            with self.assertRaisesRegex(ValueError, 'SESSION_CHOICE'):
                demo.run()
            self.assertFalse(demo.calls)
        self.demo.changes['credential'] = lambda e:e.update(mode='EXTERNAL')
        with self.assertRaisesRegex(ValueError,'PROOF_ONLY'):
            self.demo.run()
        self.assertEqual(self.engine.report()['verified'],[])

    def test_predecessor_and_qualification_are_not_interchangeable(self):
        self.demo.changes['BUILD_QUALIFY'] = lambda e:e['rows']['RECEIPT'].update(
            targetOperationId=self.demo.session['operations']['renewal'])
        with self.assertRaisesRegex(ValueError,'QUALIFICATION_RECEIPT'):
            self.demo.run()
        self.assertEqual(self.demo.calls,list(a.ORDER[:3]))


def demo():
    """A repeatable comparison, without time pressure or live commands."""
    inputs = a.load_inputs()
    for label,failure in [('Complete',False),('Policy unresolved',True)]:
        example = Scenario(inputs)
        if failure:
            example.changes['policy'] = lambda e:e['rows']['RESULT'].update(visibility='UNKNOWN')
        try:
            result = example.run()
        except ValueError as err:
            if not failure or str(err)!='POLICY':
                raise
            result = example.engine.report()
        a.need(result['status']==('STOPPED' if failure else 'PROOF_COMPLETE')
               and len(result['verified'])==(3 if failure else 5)
               and ('BUILD' in example.calls) is not failure, 'UNEXPECTED_SIMULATION')
        print(label, ' / ',result['status'],' / one simulated choice',sep='')
        for entry in result['verified']:
            print(f"  {entry['stage']:15} verified at +{entry['readBack']-O+120}s")
        if failure:
            print('  Stopped at policy. Build never entered.')
    print('Simulated data only. Zero provider calls, no spending, no release. HOLD.')


if __name__=='__main__':
    if sys.argv[1:]==['--demo']:
        a.need(sys.flags.isolated and sys.dont_write_bytecode and __debug__, 'ISOLATION')
        demo()
    else:
        unittest.main()
