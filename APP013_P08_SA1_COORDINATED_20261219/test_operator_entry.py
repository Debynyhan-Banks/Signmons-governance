"""Operator integration against the checked inputs. No execution mode or live fixtures."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import operator_entry as op


class EntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = op.verified_inputs()
        cls.plans, cls.summary, _ = cls.inputs
        cls.record = json.loads(op.OUTPUT.read_bytes())

    def test_integrated_result(self):
        with patch.object(op,'verified_inputs',return_value=self.inputs):
            self.assertEqual(op.planner.encode(op._collect()), op.OUTPUT.read_bytes())
        self.assertEqual(self.record['decisionOrder'],
                         ['credential','renewal','BUILD_QUALIFY','policy','BUILD'])
        self.assertTrue(all(r['decision'] is None for r in self.summary['reviews'].values()))
        self.assertFalse(self.record['externalActionAuthorized'])
        self.assertFalse(self.record['cleanupPerformed'])

    def test_cleanup_cannot_start_forward_or_other_route(self):
        for name in op.HANDLER:
            with self.subTest(name=name), patch.object(op, 'verified_inputs',return_value=self.inputs), \
                 patch.object(op,'enter',wraps=op.enter) as enter:
                result = op.preflight(name,'cleanup')
                enter.assert_called_once_with(name,'cleanup',self.plans[name],self.summary)
                self.assertFalse(result['admitted'])
                self.assertEqual(result['status'],'HOLD')

    def test_invalid_route_or_authority_argument(self):
        with patch.object(op, 'verified_inputs') as read:
            for args in ([], ['--start'], ['--preflight','policy','forward'],
                         ['--preflight','BUILD','purge'], ['--preflight','BUILD','forward','yes'],
                         ['--preflight','credential','run'], ['--local-entry']):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    op.main(args)
            read.assert_not_called()

    def test_changed_pair_cannot_reach_child(self):
        with patch.object(op.subprocess,'run') as run:
            for name, original in self.plans.items():
                for mode in op.planner.MODES:
                    for key,value in [('decision',{}),('operationId','prior'),('toolCommit',op.native.PARENT),
                                      ('externalActionAuthorized',True),('approvedSpendUsd',False)]:
                        pair = deepcopy(original)
                        pair[mode][key] = value
                        pair['cleanup']['forwardSha256'] = op.digest(pair['forward'])
                        with self.subTest(name=name,mode=mode,key=key), self.assertRaisesRegex(ValueError,'PAIR'):
                            op.enter(name,mode,pair,self.summary)
            run.assert_not_called()

    def test_unexpected_child_result_never_counts_as_refusal(self):
        with patch.object(op.subprocess,'run') as run:
            for code,err,out in [(1,b'',b''),(0,b'error',b''),(0,b'',b'{}'),(0,b'',b'ADMITTED'),
                                 (0,b'',op.planner.encode(op.EXPECTED['BUILD']['forward']))]:
                run.return_value = op.subprocess.CompletedProcess([],code,out,err)
                with self.assertRaisesRegex(ValueError,'OPERATOR_STOP'):
                    op.enter('BUILD','cleanup',self.plans['BUILD'],self.summary)

    def test_review_drift_blocks_single_entry(self):
        with patch.object(op,'verified_inputs',return_value=self.inputs), patch.object(op,'OUTPUT') as out:
            out.read_bytes.return_value = op.planner.encode(self.record | {'externalActionAuthorized':True})
            with self.assertRaisesRegex(ValueError,'RESULT_DRIFT'):
                op.preflight('credential','forward')

    def test_guard_denies_state_changes(self):
        for event in ('os.mkdir','os.remove','os.rename','os.rmdir','fcntl.flock',
                      'socket.connect','subprocess.Popen','sqlite3.connect'):
            with self.subTest(event=event), self.assertRaises(RuntimeError):
                op.local_guard(event,())


if __name__=='__main__':
    unittest.main()
