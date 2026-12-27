"""Cross-stage proof checks using fresh private commits, claims and worker processes."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import operation_entry as op
from operation_state import ORDER, TIMES, check_time


class OperationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans,cls.summary = op.inputs()
        cls.archive = op.archive(cls.summary)

    def new(self):
        tmp = tempfile.TemporaryDirectory(prefix='signmons-operation-')
        self.addCleanup(tmp.cleanup)
        return op.Operation(Path(tmp.name).resolve(),deepcopy(self.plans),deepcopy(self.summary),self.archive)

    def begin(self,session,name):
        row = session.expected(name)
        ref = session.commit(row)
        entry,cleanup = TIMES[name][-2:]
        first = (name,ref,'forward',entry,entry-row['recorded'])
        last = (name,ref,'cleanup',cleanup,cleanup-row['recorded']) if cleanup is not None else None
        return first,last

    def test_success_and_no_replay_after_cleanup(self):
        s = self.new()
        for name in ORDER:
            first,last = self.begin(s,name)
            result = s.enter(*first)
            if name=='BUILD':
                self.assertEqual(result['simulatedSubmissions'],1)
                root = s.folder/('work-'+s.ids[name])
                tail = sorted(root.glob('call-*.json'))[-1]
                # Move out the final call without introducing a gap in the remaining ledger.
                displaced = s.folder/'displaced'
                tail.rename(displaced)
                with self.assertRaisesRegex(ValueError,'HANDOFF'):
                    s.enter(*last)
                displaced.rename(tail)
            if last:
                result = s.enter(*last)
                self.assertTrue(result['rootAbsent'])
                with self.assertRaisesRegex(ValueError,'CONSUMED'):
                    s.enter(*last)
            with self.assertRaisesRegex(ValueError,'CONSUMED'):
                s.enter(*first)
        self.assertEqual(result['status'],'BUILT')
        self.assertTrue(all(result[k] for k in ('sourceVerified','registryDigestVerified','grantsAbsent')))
        self.assertEqual(len(s.seals),9)
        self.assertFalse(list(s.folder.glob('work-*')))

    def test_concurrent_entry_and_fresh_cleanup(self):
        s = self.new()
        first,last = self.begin(s,'credential')
        def submit(_):
            try:
                return s.enter(*first)['status']
            except ValueError as exc:
                return str(exc)
        with ThreadPoolExecutor(max_workers=4) as pool:
            statuses = list(pool.map(submit,range(4)))
        self.assertEqual(statuses.count('VALID_THROUGH_CUTOFF'),1)
        self.assertEqual(sum(code in ('BUSY','CONSUMED') for code in statuses),3)
        s.enter(*last)
        self.assertEqual(len(s.log),1)

    def test_separate_decisions_and_foreign_session(self):
        s,other = self.new(),self.new()
        with self.assertRaisesRegex(ValueError,'ORDER'):
            s.expected('BUILD')
        for change in (dict(externalActionAuthorized=True),dict(approvedSpendUsd=False),
                       dict(retry=True),dict(noOverlap=False),dict(role='owner'),
                       dict(recorded=-700),dict(targetOperationId=other.ids['BUILD'])):
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,'DECISION'):
                s.commit(s.expected('credential')|change)
        first,last = self.begin(s,'credential')
        foreign,_ = self.begin(other,'credential')
        with self.assertRaisesRegex(ValueError,'REFERENCE'):
            s.enter(*foreign)
        with self.assertRaisesRegex(ValueError,'HANDOFF'):
            s.enter(*last)
        s.enter(*first)
        with self.assertRaisesRegex(ValueError,'ORDER'):
            s.expected('renewal')
        s.enter(*last)
        with self.assertRaisesRegex(ValueError,'DECISION'):
            s.commit(s.expected('renewal')|dict(previousSha256='0'*64))

    def test_interruption_consumes_attempt_without_success(self):
        s = self.new()
        first,last = self.begin(s,'credential')
        original = op.subprocess.run
        def stop(args,**kwargs):
            if '-IBS' in args:
                return op.subprocess.CompletedProcess(args,1,b'',b'')
            return original(args,**kwargs)
        with patch.object(op.subprocess,'run',side_effect=stop),self.assertRaisesRegex(ValueError,'WORKER'):
            s.enter(*first)
        with self.assertRaisesRegex(ValueError,'CONSUMED'):
            s.enter(*first)
        with self.assertRaisesRegex(ValueError,'HANDOFF'):
            s.enter(*last)
        self.assertFalse(s.log)

    def test_session_and_target_immutable_across_decisions(self):
        s = self.new()
        for stage in ('credential','renewal'):
            first,last = self.begin(s,stage)
            s.enter(*first)
            s.enter(*last)
        row = s.expected('BUILD_QUALIFY')
        for key in ('session','BUILD','BUILD_QUALIFY','credential'):
            old = s.ids[key]
            s.ids[key] = str(op.state.uuid.uuid4())
            with self.assertRaisesRegex(ValueError,'SESSION_DRIFT'):
                s.commit(row)
            s.ids[key] = old
        ref = s.commit(row)
        s.ids['BUILD'] = str(op.state.uuid.uuid4())
        with self.assertRaisesRegex(ValueError,'SESSION_DRIFT'):
            s.enter('BUILD_QUALIFY',ref,'forward',1779,121)

    def test_review_pinned_at_open_and_commit(self):
        s = self.new()
        row = s.expected('credential')
        s.summary['reviewSha256'] = '0'*64
        with self.assertRaisesRegex(ValueError,'SESSION_DRIFT'):
            s.commit(row)
        with tempfile.TemporaryDirectory(prefix='signmons-operation-') as name:
            with self.assertRaisesRegex(ValueError,'PLANNER_RESULT'):
                op.Operation(Path(name).resolve(),self.plans,s.summary,self.archive)

    def test_clock_and_decision_expiry(self):
        for name,(approved,recorded,start,entry,cleanup) in TIMES.items():
            prior = dict(credential=-600,renewal=150,BUILD_QUALIFY=1418,policy=2857,BUILD=2951)[name]
            row = dict(name=name,approved=approved,recorded=recorded,start=start)
            check_time(row,prior,entry,entry-recorded)
            for now,elapsed in ((entry,entry-recorded+3),(start-1,start-1-recorded),
                                (start+60,start+60-recorded),(entry,False)):
                with self.subTest(name=name,now=now),self.assertRaises(ValueError):
                    check_time(row,prior,now,elapsed)
            if cleanup:
                end = op.state.PURGE[name]
                with self.assertRaisesRegex(ValueError,'WINDOW'):
                    check_time(row,prior,end,end-recorded,True)

    def test_claim_and_attempt_tampering(self):
        s = self.new()
        first,last = self.begin(s,'credential')
        s.enter(*first)
        s.active['primary']['session'] = self.new().ids['session']
        with self.assertRaisesRegex(ValueError,'HANDOFF'):
            s.enter(*last)
        (s.folder/'claims'/'credential-forward.used').write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'CLAIM_DRIFT'):
            s.enter(*last)
        self.assertFalse(s.log)

    def test_no_live_cli(self):
        for args in ([],['--execute'],['--review','--approve'],['--start','credential']):
            with self.assertRaisesRegex(ValueError,'LOCAL_ONLY'):
                op.main(args)


if __name__=='__main__':
    unittest.main()
