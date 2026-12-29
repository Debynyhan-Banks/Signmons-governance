"""Immutable history replay and in-memory synthetic successors only."""
from copy import deepcopy
import unittest
from unittest.mock import patch
from uuid import UUID

import renewal_history as h
from renewal_history import a, digest


def synthetic(template, predecessor, delta=86400, reuse=False):
    """Inert in-memory fixture with deliberately fictitious commits and IDs."""
    g = deepcopy(template)
    g.update(review='a'*40, commits=[k*40 for k in 'bcde'], predecessor=digest(predecessor))
    session = g['session']
    session.update(review=g['review'], session=str(UUID(int=123,version=4)))
    for i, name in enumerate(a.ORDER,1):
        if not reuse or name != 'renewal':
            session['operations'][name] = str(UUID(int=i,version=4))
    previous = None
    for index, name in enumerate(h._STAGES):
        rows = g[name]
        record, response, body, result, purge = (rows[k] for k in ('approval','response','decision','result','purge'))
        old = record['window']
        w = a.clock.window(name, old['origin']+delta, old['approved']+delta, old['recorded']+delta,
                           old['prior']+delta if index else None)
        plan = a.scope((g['plans'],g['summary'],None,None,None),session,name,w,None)
        op, scope = plan['operationId'], digest(plan)
        commit = g['commits'][index*2]
        body.update(operationId=op,scopeSha256=scope)
        response.update(session=session['session'], operationId=op, scopeSha256=scope,
                        text='APPROVE ONCE '+str(index)*16, approvedAt=a.stamp(w['approved']))
        record.update(review=g['review'], session=session['session'], sessionSha256=digest(session),
                      operationId=op, targetOperationId=plan['targetOperationId'], window=w,
                      scopeSha256=scope, approvedAt=response['approvedAt'],recordedAt=response['approvedAt'],
                      reachableFrom=a.stamp(w['origin']-120), reachableThrough=a.stamp(w['attendedUntil']),
                      decisionSha256=digest(body), ownerResponseSha256=digest(response['text'].encode()),
                      priorEvidenceSha256=digest(previous))
        for row in (result,purge):
            row.update(operationId=op,decisionCommit=commit,completedAt=a.stamp(h._seconds(row['completedAt'])+delta))
        result.update(decisionSha256=digest(body),scopeSha256=scope)
        if index:
            result.update(expiry=a.stamp(w['grantExpiry']))
        else:
            result.update(validThrough=a.stamp(w['coverageThrough']))
        purge.update(resultSha256=digest(result))
        previous = {k:dict(path=a.filename(session['session'],name,k.upper()),sha256=digest(row),
                    commit=g['commits'][1] if k in ('purge','result') else commit) for k,row in rows.items()}
    return g


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.group, = h._history()
        cls.seed = cls.group['plans']['renewal']['forward']['expectedPredecessor']
        cls.row = h.current(cls.seed)

    def test_exact_committed_successor_and_fresh_return(self):
        self.assertEqual(self.row, dict(role='projects/signmons/roles/SignmonsBuildAccessToken',
            members=['user:debynyhan@signmons.com'], condition=dict(
                title='IT1-R11-628b4118-303b-4622-adfb-30946e5bc4d5',
                expression="request.time < timestamp('2026-12-29T14:17:41Z')")))
        self.assertEqual(h.retired_ids(), frozenset([self.group['session']['session'],*self.group['session']['operations'].values()]))
        h.current(self.seed)['members'].clear()
        self.assertEqual(self.row,h.current(self.seed))
        for stale in (self.row, dict(self.seed, role='other'), None):
            with self.assertRaises(ValueError):
                h.current(stale)

    def test_two_successive_verified_replacements(self):
        second = synthetic(self.group,self.row)
        later = h._fold(self.seed,[self.group,second],h.closed_until()+86400)
        self.assertEqual(later,dict(self.row,condition=dict(
            title='IT1-R11-'+second['session']['operations']['renewal'],
            expression="request.time < timestamp('2026-12-30T14:17:41Z')")))

    def test_resolver_follows_latest_verified_group_without_a_grant_id_setting(self):
        second = synthetic(self.group,self.row)
        until = second['renewal']['approval']['window']['attendedUntil']
        self.assertEqual(h.closed_until(),1798554101)
        h._verified.cache_clear()
        self.addCleanup(h._verified.cache_clear)
        with patch.object(h,'_history',return_value=(self.group,second)), \
             patch.object(h.sources,'_git',return_value=str(until).encode()):
            current = h.current(self.seed)
            self.assertEqual(current['condition']['title'], 'IT1-R11-'+second['session']['operations']['renewal'])
            self.assertEqual(h.closed_until(),until)
            self.assertEqual(len(h.retired_ids()),12)
            self.assertIn(second['session']['operations']['renewal'],h.retired_ids())
            self.assertIn(self.group['session']['operations']['renewal'],h.retired_ids())
            h._verified.cache_clear()
            second['renewal']['result']['observation']['policyDeltaVerified'] = False
            with self.assertRaises(ValueError):
                h.current(self.seed)

    def test_later_unknown_does_not_fall_back(self):
        for reason in ('stale','missing','unapproved','uncertain','replayed','overlap','unexpired'):
            g = synthetic(self.group,self.seed if reason=='stale' else self.row,
                          6000 if reason=='overlap' else 86400,reason=='replayed')
            stage = g['renewal']
            if reason=='missing':
                del stage['purge']
            if reason=='unapproved':
                stage['decision']['externalActionAuthorized'] = False
            if reason=='uncertain':
                stage['result']['observation']['outcome'] = 'POLICY_WRITE_UNKNOWN'
                stage['purge']['resultSha256'] = digest(stage['result'])
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                h._fold(self.seed,[self.group,g],h.closed_until()+86400-(reason=='unexpired'))

    def test_bad_decision_and_evidence(self):
        for path,value in [('session.owner','other'),('session.review','a'*40),('session.packageSha256','0'*64),
                ('credential.response.affirmativeReviewed',False),('credential.purge.rootAbsent',False),
                ('renewal.response.text','yes'),('renewal.approval.priorEvidenceSha256','a'*64),
                ('renewal.approval.noOverlapConfirmed',False),('renewal.approval.recordedMonotonicNs',1),
                ('renewal.approval.approvedAllowanceUsd',1),('renewal.result.writes',True),
                ('renewal.result.expiry','2026-12-29T14:17:42Z'),('renewal.result.observation.roleWrite','ACKNOWLEDGED'),
                ('renewal.result.observation.policyDeltaVerified',False),('renewal.result.observation.ledger',[]),
                ('renewal.result.observation.finalPermissions',{}),('renewal.purge.workerExitConfirmed',False),
                ('renewal.purge.retry',True),('renewal.purge.beforePurgeEnd',False),
                ('plans.renewal.forward.permissions',[])]:
            g = deepcopy(self.group)
            row = g
            *parts,key = path.split('.')
            for part in parts:
                row = row[part]
            row[key] = value
            if path.startswith('renewal.result.'):
                g['renewal']['purge']['resultSha256'] = digest(g['renewal']['result'])
            with self.subTest(path=path),self.assertRaises(ValueError):
                h._fold(self.seed,[g],h.closed_until())

    def test_unreviewed_or_divergent_history(self):
        for groups in ([],[self.group,self.group]):
            with self.assertRaises(ValueError):
                h._fold(self.seed,groups,h.closed_until())
        anchor, = h._ANCHORS
        for i in (2,3):
            with self.subTest(index=i), self.assertRaises(ValueError):
                h._group((*anchor[:i],'a'*len(anchor[i]),*anchor[i+1:]),h.BASE)
        real = h.sources._git
        def unresolved(root,*args,**kwargs):
            if args[:2] == ('log','-1') and anchor[1]+'..'+h.BASE in args:
                return b'newer unresolved record'
            return real(root,*args,**kwargs)
        with patch.object(h.sources,'_git',unresolved),self.assertRaisesRegex(ValueError,'UNREVIEWED_HISTORY'):
            h._history()
