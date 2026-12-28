"""Offline acceptance checks for the detached proposal and delegation agreement."""
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import operational_proposal as op

BACKEND = HERE.parent.parent / 'signmons-backend-r08-recovery'
PROGRESS_RULES = (
    'Before work and at handoff', 'next observable result', 'first unproven step',
    'evidence that would change the decision', 'last two engineering checkpoints',
    'across sessions and branches', 'local fixes from connected evidence and owner acceptance',
    'blocker and evidence are unchanged', 'skip repeat work',
    'no authorized action that can change the result', 'report once and stop',
    'without another packet, commit or approval prompt', 'without connected progress',
    'exact resolution', 'resume only that scope',
)


def agreement(docs):
    blocks = []
    for text in docs:
        block = [line for line in text.splitlines() if line.startswith('- One lead resolves')]
        op.need(len(block) == 1, 'LEAD')
        rules = text[text.index(block[0]):].split('\n\n', 1)[0]
        for term in (*PROGRESS_RULES,
                     'every approved local change within the sole Now ticket', 'one card',
                     'two parallel implementers and one independent tester',
                     'exclusive file ownership', 'implementation work concurrently',
                     'tester who did not implement the change', 'combined result',
                     'any fallback reason',
                     'Multiagent development is mandatory',
                     'report the blocker and hold completion',
                     'without repeated approval prompts',
                     'No moving finish lines',
                     'without evidence of an acceptance blocker',
                     'demonstrated failure of existing controls',
                     'After two consecutive checkpoints',
                     'stop further engineering and escalate',
                     'cannot reset the count',
                     'Keep every required live decision separate', 'disposable', 'origin/<branch>',
                     'stripe-best-practices', 'stripe-docs', 'required gates',
                     'Only the lead updates handoffs', 'No concurrent live workers'):
            op.need(term in rules, 'RULE')
        blocks.append(rules)
    op.need(len(set(blocks)) == 1, 'DRIFT')


class TestProposal(unittest.TestCase):
    def test_worker_boundaries(self):
        docs = [path.read_text() for path in
                (BACKEND/'AGENTS.md', HERE.parent/'AGENTS.md', HERE.parent/'AI_WORKFLOW_RULES.md',
                 BACKEND/'AI_WORKFLOW_RULES.md', HERE.parent/'UNIVERSAL_AGENT_EXECUTION_GUIDE.md')]
        agreement(docs)
        with self.assertRaisesRegex(ValueError, 'RULE'):
            agreement([*docs[:-1], docs[-1].replace('No concurrent live workers', '')])
        with self.assertRaisesRegex(ValueError, 'DRIFT'):
            agreement([*docs[:-1], docs[-1].replace('exclusive file ownership',
                                                    'exclusive file ownership or shared writes')])
        for term in (*PROGRESS_RULES,
                     'exclusive file ownership', 'two parallel implementers',
                     'tester who did not implement the change', 'any fallback reason',
                     'Multiagent development is mandatory',
                     'report the blocker and hold completion',
                     'without repeated approval prompts',
                     'No moving finish lines',
                     'without evidence of an acceptance blocker',
                     'demonstrated failure of existing controls',
                     'After two consecutive checkpoints',
                     'stop further engineering and escalate',
                     'cannot reset the count',
                     'Keep every required live decision separate'):
            with self.subTest(term=term), self.assertRaisesRegex(ValueError, 'RULE'):
                agreement([doc.replace(term, '') for doc in docs])

    def test_detached_inputs(self):
        p = json.loads(op.OUT.read_bytes())
        self.assertEqual((p['status'], p['release'], p['approvedSpendUsd']), ('LOCAL_PROPOSAL_ONLY','DISABLED',0))
        self.assertEqual(p['candidateSource'], op.controls.BACKEND)
        self.assertEqual(p['projectionSha256'], op.controls.PROJECTION)
        self.assertEqual(p['sourceArchive']['fileCount'], 417)
        self.assertEqual(len(p['renewalSources']['replacements']), 4)
        self.assertEqual(len(p['buildDependencies']['replacements']), 2)
        self.assertEqual(p['installation']['macSdkFiles'], 1330)
        self.assertEqual(p['installation']['macRuntimeFiles'], 20)
        self.assertEqual(len(p['reviewedControls']['pending']), 11)
        self.assertTrue(all(x is None for x in p['reviewedControls']['pending'].values()))
        self.assertEqual({k:v for k,v in p['timing'].items() if k != 'credentialThroughCleanup'},
                         op.decision_timing.report())
        op.compare(p, op.OUT.read_bytes())
        for field in ('session','image','upload','decision','measuredDurations','start'):
            self.assertIsNone(p[field])
        for field in ('externalActionAuthorized','historicalApprovalReusable','automaticRetryAllowed',
                      'cleanupAuthorityVerified'):
            self.assertIs(p[field], False)
            with self.assertRaisesRegex(ValueError, 'PROPOSAL_DRIFT'):
                op.compare(dict(p, **{field:True}), op.OUT.read_bytes())

    def test_end_to_end_margins_and_holds(self):
        session = json.loads((HERE/'qualification_session.json').read_bytes())
        build = json.loads((HERE/'build_package.json').read_bytes())
        run = lambda **changes: op.walkthrough(session, build, **dict(dict(response=120,policy=120), **changes))
        case = run()
        self.assertIsNone(case['stop'])
        self.assertLess(case['submitReserveEnd'], 4620)
        self.assertEqual(case['buildPurgeDeadline'], 6900)
        self.assertEqual(run(credential_purge=240)['stop'], 'credential cleanup')
        self.assertEqual(run(response=182)['stop'], 'renewal decision')
        self.assertIsNone(run(response=181)['stop'])
        self.assertIsNotNone(run(policy=1200)['stop'])
        with self.assertRaisesRegex(ValueError, 'ASSUMPTIONS'):
            run(response=True)
        build['timing']['attendanceEnd'] = 6900
        self.assertEqual(run()['stop'], 'insufficient coverage or cleanup')

    def test_incomplete_and_unchanged_replacement(self):
        with self.assertRaisesRegex(ValueError, 'PIN_SET'):
            op.replacement({'a':1, 'b':2}, {'a':3, 'b':4}, ['a'])
        with self.assertRaisesRegex(ValueError, 'STALE'):
            op.replacement({'a':1}, {'a':1}, ['a'])

    def test_unverified_installation_blocks_proposal(self):
        with patch.object(op.diagnostic, 'verify', return_value={'installedMacFilesChecked':False}):
            with self.assertRaisesRegex(ValueError, 'INSTALLATION'):
                op.proposal(BACKEND)

    def test_previous_reservation_blocks_review(self):
        with patch.object(op.controls.os.path, 'lexists', return_value=True):
            with self.assertRaisesRegex(ValueError, 'PRIOR_RESERVATION'):
                op.controls._unreserved()


if __name__ == '__main__':
    unittest.main()
