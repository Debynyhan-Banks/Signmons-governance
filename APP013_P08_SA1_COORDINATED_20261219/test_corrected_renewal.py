"""Synthetic-only observations for the reviewed renewal interface."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import corrected_renewal as r
from integrated_access import a, digest, encode
from test_attended_operator import Fixture


def sample(ctx):
    w,f = ctx['plan']['window'],ctx['forward']
    start = w['start']
    cli = [dict(sent=start+5+30*i,received=start+30+30*i,argvSha256=digest(f[key]),exitCode=0,
                groupAbsent=True,observed=value) for i,(key,value) in enumerate((
                    ('projectArgv',dict(projectNumberSha256=f['projectNumberSha256'],active=True)),
                    ('tokenArgv',dict(ownerReady=True))))]
    role = dict(title='Signmons Build Access Token',name=f['role'],stage='GA',deleted=False,
                description='Signmons IT1-R1 operation bcdc6dae-414b-4fb0-ad58-64fc11616691',
                includedPermissions=['iam.serviceAccounts.getAccessToken'])
    prior = f['expectedPredecessor']
    before = dict(version=3,etag='fixture-before',bindings=[dict(unrelated=True),prior])
    replacement = dict(prior,condition=dict(proofOnly=ctx['binding']['operationId'],expiry=a.stamp(w['grantExpiry'])))
    after = dict(version=3,etag='fixture-after',bindings=[dict(unrelated=True),replacement])
    values = [dict(target=f['target'],accountIdSha256=f['accountIdSha256'],disabled=False),role,
              {key:key!='iam.serviceAccounts.getAccessToken' for key in f['accountPermissions']},before,before,
              dict(previousEtag=before['etag'],ack=after),role,after,dict.fromkeys(f['finalPermissions'],True)]
    http = [dict(step=step,sent=start+t,received=start+t+9,httpStatus=200,category='HTTP_RESPONSE',body=deepcopy(body))
            for step,body,t in zip(f['steps'],values,(95,106,117,128,139,151,581,592,603),strict=True)]
    return dict(execution='SYNTHETIC_ONLY',routeSha256=digest(ctx),cli=cli,http=http,
                configurationUnchanged=True,completedAt=start+641)


class Renewal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = a.load_inputs()
        fixture = Fixture(inputs)
        packet = fixture.packet_at(1)
        b,w,_,p = a.resolve(fixture,packet,inputs)
        path = Path('/private/tmp')/('signmons-it1-'+b['operationId'])
        cls.route = r.access.route(b,w,p,'forward',path,packet=packet).args[0]
        cls.result = fixture.data[a.filename(b['session'],'renewal','RESULT')]

    def setUp(self):
        self.ctx = deepcopy(self.route)
        self.start = self.ctx['plan']['window']['start']

    def run_worker(self,obs,reserve=None,now=None):
        return r.run(self.ctx,reserve or self.calls.append,obs,lambda:self.start+1 if now is None else now)

    def test_exact_handoff(self):
        self.calls = []
        def claim(name):
            self.calls.append(name)
            return encode(self.ctx['attempt'])
        result = self.run_worker(sample(self.ctx),claim)
        self.assertEqual(self.calls,['cli-reservation.json']+[f'http-{n}.json' for n in range(9)])
        self.assertEqual(encode(r.access._primary(self.ctx,encode(result))),encode(self.result))

    def test_scope_and_review_drift(self):
        for path in (('root',),('plan','tools'),('binding','entry','first'),('forward','expiry'),
                     ('attempt','decisionCommit'),('forward','steps'),('request','credentialProofSha256'),
                     ('binding','packetSha256'),('reviewedInputsSha256',),('mode',)):
            self.calls = []
            self.ctx = deepcopy(self.route)
            row = self.ctx
            for key in path[:-1]:
                row = row[key]
            row[path[-1]] = 'drift'
            obs = sample(self.route)
            obs['routeSha256'] = digest(self.ctx)
            with self.subTest(path=path),self.assertRaises(ValueError):
                self.run_worker(obs)
            self.assertFalse(self.calls)

    def test_historical_operation_id_refused(self):
        self.calls = []
        b,p = self.ctx['binding'],self.ctx['plan']
        p['operationId'] = b['operationId'] = r.ROLE_ID
        self.ctx['root'] = '/private/tmp/signmons-it1-'+r.ROLE_ID
        b['scopeSha256'] = digest(p)
        b['decisionSha256'] = digest(dict(owner=a.OWNER,operationId=r.ROLE_ID,decision=a.ACTIONS['renewal'],
                                          scopeSha256=digest(p),externalActionAuthorized=True))
        self.ctx['attempt'] = {k:b[k] for k in self.ctx['attempt']}
        with self.assertRaisesRegex(ValueError,'RETIRED'):
            self.run_worker(sample(self.ctx))
        self.assertFalse(self.calls)

    def test_reserve_before_observation_and_do_not_repeat(self):
        obs = sample(self.ctx)
        self.calls = []
        def claim(name):
            self.calls.append(name)
            if name=='http-5.json':
                raise ValueError('uncertain write')
        with self.assertRaisesRegex(ValueError,'uncertain write'):
            self.run_worker(obs,claim)
        self.assertEqual(self.calls,['cli-reservation.json']+[f'http-{i}.json' for i in range(6)])
        def drift(name):
            if name=='http-8.json':
                obs['http'][0]['body']['disabled'] = True
        with self.assertRaisesRegex(ValueError,'FINISH'):
            self.run_worker(obs,drift)

    def test_order_and_readbacks(self):
        for index in range(9):
            for field,value in [('body',{}),('httpStatus',201),('step','WRONG'),('category','UNKNOWN')]:
                self.calls = []
                obs = sample(self.ctx)
                obs['http'][index][field] = value
                with self.subTest(i=index,field=field),self.assertRaises(ValueError):
                    self.run_worker(obs)
                self.assertEqual(len(self.calls),index+2)
        for i in (0,1):
            self.calls = []
            obs = sample(self.ctx)
            obs['cli'][i]['exitCode'] = False
            with self.assertRaises(ValueError):
                self.run_worker(obs)
            self.assertEqual(self.calls,['cli-reservation.json'])

    def test_false_settlement_and_late_work(self):
        self.calls = []
        for now in (True,float('nan'),self.start-1,self.start+60):
            with self.assertRaises(ValueError):
                self.run_worker(sample(self.ctx),now=now)
        for idx,offset in ((6,579),(5,540),(8,1140),(1,90)):
            obs = sample(self.ctx)
            obs['http'][idx].update(sent=self.start+offset,received=self.start+offset+9)
            with self.assertRaises(ValueError):
                self.run_worker(obs)
        late = sample(self.ctx)
        late['completedAt'] = self.ctx['plan']['window']['workEnd']
        with self.assertRaises(ValueError):
            self.run_worker(late)

    def test_malformed_and_uncertain(self):
        for field,value in [('configurationUnchanged',1),('execution','EXTERNAL'),('http',[]),
                            ('cli',[]),('routeSha256','b'*64),('retry',False)]:
            self.calls = []
            with self.assertRaises(ValueError):
                self.run_worker(dict(sample(self.ctx),**{field:value}))
        for reserve in (lambda _:False,lambda _:b'{}'):
            with self.assertRaises(ValueError):
                self.run_worker(sample(self.ctx),reserve)

    def test_policy_delta_and_permissions(self):
        for index in (3,4,5,7):
            self.calls = []
            obs = sample(self.ctx)
            body = obs['http'][index]['body']
            body.get('ack',body)['bindings'].pop(0)
            with self.assertRaises(ValueError):
                self.run_worker(obs)
        for i in (2,8):
            self.calls = []
            obs = sample(self.ctx)
            key = 'iam.serviceAccounts.getAccessToken'
            obs['http'][i]['body'][key] = not obs['http'][i]['body'][key]
            with self.assertRaises(ValueError):
                self.run_worker(obs)
