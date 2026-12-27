"""Disposable in-memory observations only. No SDK, subprocess worker or credential storage."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import corrected_credential as credential
from integrated_access import a, digest, encode
import test_integrated_access as fixtures


def sample(ctx):
    return dict(execution='SYNTHETIC_ONLY',routeSha256=digest(ctx),
        refresh=dict(exitCode=0,cliReserved=1,outputDisposition='OS_DEVNULL',sdkInternalRequestCount='UNKNOWN',
                     leaderReaped=True,groupAbsent=True,configurationUnchanged=True,closed=True,timeout=False,retries=0),
        cache=dict(expiresAt=ctx['plan']['window']['coverageThrough']+1,reads=1,discarded=True,
                   configurationUnchanged=True,status='VALID_THROUGH_CUTOFF'))


class Credential(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.Access.setUpClass()
        fixture = fixtures.Access()
        cls.ctx,cls.seal = fixture.route('credential','forward').args
        cls.evidence = fixture.evidence(cls.ctx)

    def setUp(self):
        self.inputs = deepcopy(self.ctx)
        self.obs = sample(self.inputs)
        self.saved = {}
        self.offsets = [1,61,64,64,72]

    def reserve(self,name):
        if name in self.saved:
            raise ValueError('ONE_USE')
        self.saved[name] = encode(self.inputs['attempt'])
        return self.saved[name]

    def invoke(self,reserve=None):
        start = self.inputs['plan']['window']['start']
        steps = iter(self.offsets)
        return credential.run(self.inputs,reserve or self.reserve,self.obs,lambda: start+next(steps))

    def test_exact_private_and_public_projection(self):
        raw = encode(self.invoke())
        self.assertEqual(self.evidence['raw'],raw)
        self.assertEqual(self.saved,{'cache-reservation.json':encode(self.ctx['attempt'])})
        result = credential.access.credential(self.ctx,self.seal,self.evidence)
        self.assertEqual(result['resultSha256'],self.evidence['closeout']['resultSha256'])
        self.assertFalse(result['externalActionAuthorized'])
        with self.assertRaisesRegex(ValueError,'ONE_USE'):
            self.invoke()

    def test_invalid_refresh_does_not_reserve(self):
        for key,value in [('exitCode',1),('exitCode',False),('groupAbsent',False),('timeout',True),
                          ('leaderReaped',False),('configurationUnchanged',False),('closed',False),
                          ('cliReserved',True),('retries',1),('outputDisposition','UNKNOWN'),('extra',0)]:
            self.obs = sample(self.inputs)
            self.obs['refresh'][key] = value
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.invoke()
            self.assertFalse(self.saved)

    def test_unknown_coverage_consumes_one_reservation(self):
        horizon = self.ctx['plan']['window']['coverageThrough']
        for key,value in [('expiresAt',horizon),('expiresAt',None),('expiresAt',float(horizon+1)),
                          ('status','UNKNOWN'),('reads',2),('discarded',False),('configurationUnchanged',False)]:
            self.obs = sample(self.inputs)
            self.obs['cache'][key] = value
            self.saved.clear()
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.invoke()
            self.assertEqual(list(self.saved),['cache-reservation.json'])

    def test_mutation_and_wrong_proof(self):
        def change(name):
            self.inputs['root'] += '-other'
            return self.reserve(name)
        for invalid in (b'{}',False,encode(dict(self.ctx['attempt'],extra=True))):
            with self.assertRaises(ValueError):
                self.invoke(lambda name:invalid)
        with self.assertRaises(ValueError):
            self.invoke(change)

    def test_timing_and_reserved_tail(self):
        for offsets in [[-1],[60],[1,61.01],[1,0],[1,61,64.01],[1,61,64,63],
                        [1,61,64,172],[1,61,64,64,72.01],[1,61,64,64,float('nan')]]:
            self.saved.clear()
            self.offsets = offsets
            with self.subTest(offsets=offsets),self.assertRaises(ValueError):
                self.invoke()

    def test_path_decision_request_and_binding_drift(self):
        for group,k in [(None,'root'),(None,'templateSha256'),(None,'mode'),('binding','toolCommit'),
                        ('binding','decisionCommit'),('binding','decisionSha256'),('plan','requestSha256'),
                        ('attempt','scopeSha256'),('request','limits'),('forward','argv')]:
            self.inputs = deepcopy(self.ctx)
            (self.inputs[group] if group else self.inputs)[k] = '0'*40
            self.obs = sample(self.inputs)
            with self.subTest(k=k),self.assertRaises(ValueError):
                self.invoke()
        self.inputs = deepcopy(self.ctx)
        for bad in (dict(execution='EXTERNAL'),dict(routeSha256='1'*64),dict(unreviewed=True)):
            self.obs = dict(sample(self.ctx),**bad)
            with self.assertRaises(ValueError):
                self.invoke()
        self.assertFalse(self.saved)


if __name__=='__main__':
    unittest.main()
