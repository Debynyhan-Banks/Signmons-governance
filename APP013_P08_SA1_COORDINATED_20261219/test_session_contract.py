"""Offline contract checks using synthetic IDs and the public reviewed inputs only."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from uuid import UUID

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import session_contract as c
from session_contract import a, digest, history


class Terms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        summary = self.inputs[1]
        self.session = dict(owner=a.OWNER, session=str(UUID(int=42, version=4)),
            operations={name:str(UUID(int=i, version=4)) for i,name in enumerate(a.ORDER)},
            review='f'*40, reviewSha256=summary['reviewSha256'], toolCommit=summary['toolCommit'],
            applicationSource=summary['applicationSource'], externalActionAuthorized=False,
            packageSha256=digest(a.modules()))

    def test_all_stages_exact_terms_no_claims(self):
        value = c.review(self.session, self.inputs)
        self.assertEqual(value, json.loads(json.dumps(value)))
        self.assertEqual(c.review(self.session, self.inputs), value)
        self.assertEqual(value['sessionSha256'], digest(self.session))
        self.assertIs(value['externalActionAuthorized'], False)
        self.assertEqual(value['proposedAllowanceUsd'], 1)
        self.assertFalse({'approvedAt','approvedSpendUsd','decision','response','noOverlapConfirmed'} & set(value))
        text = c.describe(value)
        plans = self.inputs[0]
        for name in a.ORDER:
            pin = digest(plans['BUILD']['forward']['policy'] if name=='policy' else plans[name])
            self.assertEqual(value['requestSha256'][name], pin)
            self.assertIn(pin, text)
            self.assertIn(self.session['operations'][name], text)
        prior = history.current(plans['renewal']['forward']['expectedPredecessor'])
        for token in (*prior['condition'].values(), digest(prior), 'IT1-R11-'+self.session['operations']['renewal'],
                      self.session['review'], self.session['reviewSha256'], self.session['packageSha256'],
                      self.session['applicationSource'], self.session['toolCommit'], 'five separate decisions',
                      *plans['BUILD']['forward']['roles'].values(), '122 minutes', 'USD 1', 'No other authority',
                      '21 cleanup permissions', 'independent cleanup', 'cannot cap the invoice'):
            self.assertIn(token, text)
        for private in ('/Users/', '/private/', 'APPROVE ONCE', 'gcloud', 'access_token'):
            self.assertNotIn(private, text)

    def test_relative_limits_from_confirmation(self):
        text = c.describe(c.review(self.session, self.inputs))
        origin = 120
        for name, prior in zip(a.ORDER[1:], (150, 1418, 2857, 2951)):
            _, last = c.decision.bounds(name, origin, origin+prior)
            self.assertIn('+'+str(last), text)
        for second in c.build_reserve.limits(origin).values():
            self.assertIn('+'+str(second), text)
        for second in (120, 300, 420, 1020, 1620, 1680, 2100, 3180, 3120, 3540, 3600, 4740, 7080):
            self.assertIn('+'+str(second), text)

    def test_tampered_request_even_if_rehashed(self):
        for name in a.ORDER:
            with self.subTest(stage=name):
                plans, summary, sdk = deepcopy(self.inputs[:3])
                request = plans['BUILD']['forward']['policy'] if name=='policy' else plans[name]
                request['extra'] = True
                summary['reviews'][name]['requestSha256'] = digest(request)
                self.session['reviewSha256'] = summary['reviewSha256'] = digest(summary['reviews'])
                with self.assertRaisesRegex(ValueError, 'SESSION_INPUTS'):
                    c.review(self.session, (plans,summary,sdk,*self.inputs[3:]))

    def test_reject_drift_including_cleanup_and_inventory(self):
        for change in ('cleanup','sdk','allowance'):
            plans, summary, sdk = deepcopy(self.inputs[:3])
            if change == 'sdk':
                sdk.clear()
            elif change == 'cleanup':
                plans['BUILD']['cleanup']['requireGrantsAbsent'] = False
            else:
                plans['BUILD']['forward']['proposedAllowanceUsd'] = 2
            with self.assertRaisesRegex(ValueError, 'SESSION_INPUTS'):
                c.review(self.session, (plans,summary,sdk,*self.inputs[3:]))

    def test_reject_false_authority_stale_review_and_reuse(self):
        for key, value in [('review','0'*40), ('packageSha256','f'*64), ('owner','other'),
                           ('externalActionAuthorized', True), ('session',self.session['operations']['policy'])]:
            with self.assertRaises(ValueError):
                c.review(dict(self.session, **{key:value}), self.inputs)
        for old in history.retired_ids():
            self.session['operations']['BUILD'] = old
            with self.assertRaisesRegex(ValueError, 'RETIRED_OPERATION'):
                c.review(self.session, self.inputs)

    def test_review_detached_and_no_control_characters(self):
        value = c.review(self.session, self.inputs)
        before = c.describe(value)
        self.session['operations'].clear()
        self.assertEqual(c.describe(value), before)
        value['terms'].append('bad\nline')
        with self.assertRaisesRegex(ValueError, 'DISPLAY'):
            c.describe(value)


if __name__ == '__main__':
    unittest.main()
