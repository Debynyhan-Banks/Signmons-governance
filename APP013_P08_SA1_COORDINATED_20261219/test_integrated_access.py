"""Inspection of inert, in-memory inputs. Never invoke a bound action."""
from copy import deepcopy
import inspect
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import integrated_access as access
from integrated_access import a, digest, encode
from test_attended_operator import Fixture


class Access(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.rows = Fixture(cls.inputs)

    def inputs_for(self,name):
        index = a.ORDER.index(name)
        packet = self.rows.packet_at(index)
        b,w,_,p = a.resolve(self.rows,packet,self.inputs)
        root = None if name=='policy' else Path('/private/tmp')/(access.PREFIX[name]+b['operationId'])
        return b,w,p,root,packet

    def route(self,name,mode):
        b,w,p,root,packet = self.inputs_for(name)
        return access.route(b,w,p,mode,root,packet=packet)

    def evidence(self,ctx):
        b = ctx['binding']
        name = b['name']
        def row(kind):
            return deepcopy(self.rows.data[a.filename(b['session'],name,kind)])
        result = row('RESULT')
        if name=='policy':
            return result
        result.pop('execution')
        result['sdkInternalRequestCount'] = 'UNKNOWN'
        extras = ['cache-reservation.json']
        if name=='credential':
            result.pop('decisionSha256')
        else:
            result.pop('expiry')
            result.update(entry=b['entry'],independentGroupAbsence='NOT_MEASURED')
            result['observation'].update(reason=None,projectPermissions=dict.fromkeys(ctx['forward']['projectPermissions']))
            extras = ['cli-reservation.json']+[f'http-{i}.json' for i in range(9)]
        files = dict.fromkeys(['attempt.json',*extras],digest(ctx['attempt']))
        files.update({'entry.lock':digest(b''),'result.json':digest(result)})
        ledger = dict(path=digest(ctx['root']),owner=[1,2],files=files)
        recovery = dict(status='CLEANUP_ONLY',mode='PURGE',bindingSha256=digest(b),ledgerSha256=digest(ledger))
        return dict(ledger=ledger,raw=encode(result),recovery=recovery,closeout=row('PURGE'))

    def test_routes_and_adapted_evidence(self):
        for name in ('credential','renewal','policy'):
            for mode in ('forward','purge') if name!='policy' else ('forward',):
                target = self.route(name,mode)
                inspect.signature(target).bind()
                self.assertTrue(target.blockers)
                self.assertEqual(target.action,'purge' if mode=='purge' else name)
                ctx,seal = target.args
                self.assertEqual(seal,target.requestSha256)
                evidence = self.evidence(ctx)
                summary = access._validate(ctx,seal,evidence,mode)
                self.assertIs(summary['externalActionAuthorized'],False)
                with self.assertRaisesRegex(ValueError,'DISPATCH_DISABLED'):
                    access._validate(ctx,seal,None,mode)
                if mode=='purge':
                    self.assertEqual(ctx['request']['providerCleanupCalls'],0)
                    self.assertTrue(ctx['request']['workerExitRequired'])
                if name=='credential':
                    self.assertIn('NONCOMPACT_CREDENTIAL_RESERVATIONS',target.blockers)
                    legacy = json.dumps(ctx['attempt'],sort_keys=True).encode()
                    with self.assertRaises(ValueError):
                        a.recovery._object(legacy)
                    self.assertEqual(a.recovery._object(encode(ctx['attempt'])),ctx['attempt'])
                if name=='renewal':
                    self.assertEqual(ctx['forward']['steps'].count('POLICY_WRITE'),1)
                    self.assertEqual(ctx['forward']['expiry'],a.stamp(ctx['plan']['window']['grantExpiry']))

    def test_drift_and_wrong_roots(self):
        for name in ('credential','renewal','policy'):
            b,w,p,root,packet = self.inputs_for(name)
            for field in ('decisionSha256','scopeSha256','toolCommit','packetSha256'):
                with self.assertRaises(ValueError):
                    access.route(dict(b,**{field:'1'*64}),w,p,'forward',root,packet=packet)
            for transition,folder in [('closeout',root),('forward',Path('/private/tmp'))]:
                with self.assertRaises(ValueError):
                    access.route(b,w,p,transition,folder,packet=packet)
            with self.assertRaises(ValueError):
                access.route(b,dict(w,start=w['start']+1),p,'forward',root,packet=packet)
            with self.assertRaises(ValueError):
                access.route(b,w,dict(p,extra=True),'forward',root,packet=packet)
        with self.assertRaises(ValueError):
            self.route('policy','purge')

    def test_policy_receipt_and_visibility(self):
        ctx,seal = self.route('policy','forward').args
        for drift in [dict(qualificationSha256='a'*64),dict(deny='UNKNOWN'),dict(cleanupAuthorityReviewed=1)]:
            with self.assertRaises(ValueError):
                access._validate(ctx,seal,dict(self.evidence(ctx),**drift),'forward')

    def test_recovery_drift_and_reservation_tail(self):
        for name in ('credential','renewal'):
            ctx,seal = self.route(name,'purge').args
            evidence = self.evidence(ctx)
            evidence['ledger']['files'].pop('cache-reservation.json' if name=='credential' else 'http-8.json')
            evidence['recovery']['ledgerSha256'] = digest(evidence['ledger'])
            with self.assertRaises(ValueError):
                access._validate(ctx,seal,evidence,'purge')
            evidence = self.evidence(ctx)
            evidence['closeout']['workerExitConfirmed'] = False
            with self.assertRaises(ValueError):
                access._validate(ctx,seal,evidence,'purge')
            evidence = self.evidence(ctx)
            ctx['request']['workerExitRequired'] = False
            with self.assertRaisesRegex(ValueError,'ROUTE_DRIFT'):
                access._validate(ctx,seal,evidence,'purge')

    def test_template_and_packet_substitution(self):
        b,w,p,root,packet = self.inputs_for('renewal')
        old = Path.read_bytes
        def wrong(path):
            return old(path)+(b' ' if 'IT1_R11_OPERATOR' in path.name else b'')
        with patch.object(Path,'read_bytes',wrong),self.assertRaisesRegex(ValueError,'SOURCE'):
            access.route(b,w,p,'forward',root,packet=packet)
        packet['stages'][0]['result']['sha256'] = '0'*64
        with self.assertRaises(ValueError):
            access.route(b,w,p,'forward',root,packet=packet)
