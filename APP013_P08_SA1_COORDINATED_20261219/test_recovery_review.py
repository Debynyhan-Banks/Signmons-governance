"""Exercise disposable recoveries and challenge the same intercepted attempts."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import recovery_review as review
import recovery_worker as worker
from review_controls import digest


class Rehearsal(unittest.TestCase):
    def test_interrupted_handoffs(self):
        # Attack only temporary fixture data. A rejected transfer must stop
        # before reservation. Apply the unchanged packet afterwards.
        invoke = review.invoke
        tested = set()
        def intercept(root,program,data,code=0):
            if program!=review.RECOVER or (root.parent/'recovery-state').exists():
                return invoke(root,program,data,code)
            record,pins,identity,transfer,result,seal = json.loads(data)
            case = transfer['case']
            original = review.prior.snapshot(root.parent)
            mutations = [dict(seal='0'*64),dict(ownerVerified=not transfer['ownerVerified']),
                         dict(at=transfer['at']-1),dict(timingSha256='f'*64)]
            changed = deepcopy(transfer['plan'])
            changed['execution'] = 'EXTERNAL'
            mutations.append(dict(plan=changed))
            for delta in mutations:
                message = [record,pins,identity,transfer|delta,result,seal]
                with self.subTest(case=case,field=list(delta)),self.assertRaisesRegex(ValueError,'WORKER'):
                    invoke(root,program,json.dumps(message).encode())
                self.assertFalse((root.parent/'recovery-state').exists())
                self.assertEqual(review.prior.snapshot(root.parent),original)
            tested.add(case)
            return invoke(root,program,data,code)
        with patch.object(review,'invoke',intercept):
            result = review.report()
        self.assertEqual(tested,set(worker.OFFSETS))
        self.assertEqual(digest(result),digest(json.loads(review.OUT.read_bytes())))

    def test_summary(self):
        saved = json.loads(review.OUT.read_bytes())
        self.assertEqual(saved['modules'],review.modules())
        self.assertEqual(saved['status'],'HOLD')
        self.assertFalse(saved['providerCleanupVerified'])
        self.assertFalse(saved['externalActionAuthorized'])
        self.assertEqual(saved['providerCalls'],0)
        self.assertEqual(saved['release'],'DISABLED')
        self.assertEqual(set(saved['cases']),set(worker.OFFSETS))
        for case,row in saved['cases'].items():
            primary = case.startswith('cleanup')
            proof = row['evidence']
            self.assertEqual(row['originalStop'],'TIMEOUT' if case.endswith('Expiry') else 'INTERRUPTED')
            self.assertIs(row['buildAdopted'],False)
            self.assertEqual(row['start'],worker.OFFSETS[case])
            self.assertLess(row['purgedAt'],6900)
            self.assertEqual(row['purgedAt']-row['start'],150 if primary else 288)
            self.assertEqual(row['state']['status'],'RECOVERED')
            self.assertFalse(row['state']['cleanupStillRequired'])
            self.assertFalse(row['state']['forwardRetryAllowed'])
            self.assertEqual(row['forwardRestart'],'CLAIM_CONSUMED')
            self.assertEqual(row['cleanupReplay'],'RECOVERY_CONSUMED')
            self.assertEqual(proof['newForwardCalls'],0)
            self.assertEqual(proof['newRemovals'],0 if primary else 3)
            self.assertEqual(proof['appendedCalls'],8 if primary else 17)
            self.assertIs(proof['sourceVerified'],primary)
            self.assertIs(proof['grantsAbsent'],True)
            self.assertEqual(proof['status'],'BUILT' if primary else 'BUILD_UNCONFIRMED')

    def test_clock_and_budget(self):
        for case,start in worker.OFFSETS.items():
            at = 6059 if case.startswith('cleanup') else 4489
            self.assertEqual(worker.limits(case,at)[0],start)
            for invalid in (at-1,at+1,0,float(at),True):
                with self.assertRaisesRegex(ValueError,'CLOCK'):
                    worker.limits(case,invalid)
            with patch.dict(worker.OFFSETS,{case:6840}),self.assertRaisesRegex(ValueError,'BUDGET'):
                worker.limits(case,at)

    def test_fixture_types(self):
        fixture = dict(policy={},members=dict.fromkeys(worker.audit.KINDS,True),
                       bucket_revision=1,repository_revision=1)
        from types import SimpleNamespace
        ports = SimpleNamespace(Ports=lambda *args:SimpleNamespace())
        for change in (dict(bucket_revision=True),dict(repository_revision=1.0),
                       dict(members=dict.fromkeys(worker.audit.KINDS,1)),dict(extra=True)):
            with self.assertRaisesRegex(ValueError,'FIXTURE'):
                worker.restore({},fixture|change,False,ports)

    def test_cleanup_allowlist(self):
        for calls in (worker.INVERSE,worker.READS):
            self.assertFalse({'upload','submit','owner_refresh','build_token','cancel'} & set(calls))
            self.assertFalse(any(name.endswith('_add') for name in calls))
        self.assertFalse(any(name.endswith('_remove') for name in worker.READS))
        for kind in worker.audit.KINDS:
            self.assertEqual(worker.INVERSE.count(kind+'_remove'),1)

    def test_no_live_cli(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--live'],['--recover'],['--check','--retry']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)


if __name__=='__main__':
    unittest.main()
