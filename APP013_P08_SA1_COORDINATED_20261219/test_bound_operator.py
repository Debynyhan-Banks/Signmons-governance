"""Test refusals against actual synthetic plans at the five binding checkpoints."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import bound_review as review

# Run sterile negative controls in the same isolated child. Give each its own
# state latch and replace both actions with hard failures before any mutation.
PROBES = """
from copy import copy,deepcopy
from threading import Lock
op = bound_operator.Operator
dispatch = op.dispatch
tested = []

def forbidden(*args,**kwargs):
    raise AssertionError('UNEXPECTED_LAUNCH')

def probe(self,stage,plan,folder,clock,ports,mono,pause):
    def reject(reason,change=None,action=stage,when=clock,elapsed=mono,values=plan):
        trial = copy(self)
        trial.lock = Lock()
        trial.run = trial.remove = forbidden
        trial.steps = self.steps.copy()
        if change:
            change(trial)
        try:
            dispatch(trial,action,deepcopy(values),folder,when,ports,elapsed,pause)
        except ValueError as error:
            assert str(error)==reason,(stage,reason,str(error))
            tested.append(reason)
            if reason!='BUSY':
                assert trial.failed and trial.cleanup_required
                try:
                    dispatch(trial,stage,plan,folder,clock,ports,mono,pause)
                except ValueError as stopped:
                    assert str(stopped)=='STOPPED'
                else:
                    raise AssertionError('RETRY')
            return
        raise AssertionError('ACCEPTED')

    reject('BUSY',lambda x:x.lock.acquire())
    reject('ORDER',action='REORDERED')
    reject('BINDING',lambda x:setattr(x,'binding','0'*64))
    reject('PROOF_ONLY',values=dict(plan,execution='EXTERNAL'))
    reject('PROOF_ONLY',values=dict(plan,toolCommit=self.record['candidateCommit']))
    reject('SOURCE_PLAN',values=dict(plan,sourceManifestSha256='1'*64))
    reject('ENTRY_TIME',when=lambda:clock()+1)
    if mono:
        reject('ENTRY_TIME',elapsed=lambda:mono()-1)
    if stage=='BUILD':
        reject('TARGET',values=dict(plan,operationId=self.handoff['operationId']))
        reject('TARGET',lambda x:setattr(x,'handoff',dict(x.handoff,checkedAt='stale')))
    if stage in ('BUILD_CLOSEOUT','QUALIFY_PURGE','BUILD_PURGE'):
        reject('MIXED_INPUT',values=dict(plan,operationId='different'))
        reject('MIXED_INPUT',lambda x:setattr(x,'saved','0'*64))
        tmp=folder/'result.tmp'
        with tmp.open('xb') as stream:
            stream.write(b'pending')
        try:
            reject('PENDING_RECORD')
        finally:
            tmp.unlink()
    if stage=='BUILD_CLOSEOUT':
        def changed(trial):
            def altered(*args,**kwargs):
                trial.saved = dict(trial.saved,**{'journal.json':'changed'})
            trial.run = altered
        reject('PRIMARY_DRIFT',changed)
    if stage=='BUILD_PURGE':
        reject('RESULT',lambda x:setattr(x,'closed',dict(x.closed,independent=False)))
        reject('CLOSEOUT_DRIFT',lambda x:setattr(x,'checked',{}))
    return dispatch(self,stage,plan,folder,clock,ports,mono,pause)

op.dispatch = probe
"""


class OperatorTests(unittest.TestCase):
    def test_real_boundaries(self):
        source = review.CHILD.replace('bound_operator.child()',PROBES+"""
bound_operator.child()
assert len(tested)==52
""")
        with patch.object(review,'CHILD',source):
            outcome = review.report()
        self.assertEqual(outcome,json.loads(review.OUT.read_bytes()))

    def test_operator_identity(self):
        saved = json.loads(review.OUT.read_bytes())
        self.assertEqual(saved['modules'],review.modules())
        self.assertEqual(saved['operator']['bindingSha256'],saved['operator']['closeout']['bindingSha256'])
        self.assertEqual(saved['run']['timing']['status']['packageSha256'],saved['simulationSha256'])
        self.assertTrue(saved['operator']['bothRootsAbsent'])
        self.assertTrue(saved['privateRootPurged'])
        self.assertFalse(saved['operator']['cleanupStillRequired'])
        self.assertEqual(saved['status'],'HOLD')
        self.assertEqual(saved['release'],'DISABLED')
        self.assertEqual(saved['authentication'],'AUTH_OUTCOME_UNKNOWN')
        for name in ('externalActionAuthorized','liveOperatorInstalled','providerCleanupVerified',
                     'automaticRetryAllowed','historicalApprovalReusable'):
            self.assertIs(saved[name],False)
        for name in ('toolCommit','operationalSourceCommit','decision','session','liveMeasurements'):
            self.assertIsNone(saved[name])

    def test_disabled_cli(self):
        with patch.object(review,'report',side_effect=AssertionError):
            for args in ([],['--live'],['--retry'],['--review','--session'],['--install']):
                with self.assertRaisesRegex(ValueError,'OFFLINE_ONLY'):
                    review.main(args)


if __name__=='__main__':
    unittest.main()
