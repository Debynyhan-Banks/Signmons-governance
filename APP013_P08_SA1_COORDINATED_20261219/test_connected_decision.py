"""Synthetic records and terminal only. Never dispatch a worker or publish a receipt."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import connected_decision as d
from test_attended_operator import Fixture, O, TIMES, a

NS = a.clock.NS
ANSWER = ' 21111\n'


def sample(offset):
    return ((O+offset)*NS, (1000+offset)*NS)


class Decisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.source = Fixture(cls.inputs)

    def setUp(self):
        self.reader = deepcopy(self.source, {id(self.inputs):self.inputs})
        self.session = self.reader.data[self.reader.packet['setup']['path']]

    def args(self, i):
        previous = prior = qualification = None
        if i:
            previous = self.reader.packet['stages'][i-1]
            prior = O + (TIMES[i-1][3] or TIMES[i-1][2])
        if i == 4:
            ref = self.reader.packet['stages'][2]['receipt']
            qualification = (ref, self.reader.data[ref['path']])
        return self.session, a.ORDER[i], self.inputs, previous, prior, qualification

    def intent(self, i, issued=None):
        with patch.object(d, '_sample', return_value=sample(TIMES[i][0] if issued is None else issued)):
            shown = d.preview(*self.args(i), origin=O if i else None)
        return dict(preview=shown, text=d.reply(shown), affirmativeReviewed=True)

    def prepare(self, i, intent, now=None):
        with patch.object(d, '_sample', return_value=now or sample(TIMES[i][1])):
            return d.prepare(*self.args(i), intent)

    def test_each_on_demand_response_replays_under_existing_scope_and_clock_checks(self):
        responses = set()
        for i, name in enumerate(a.ORDER):
            intent = self.intent(i)
            responses.add(intent['text'])
            raw = self.prepare(i, intent)
            # Prior evidence in Fixture was prepared against its own decision.
            # Isolate each new triple so that historical prefix stays intact.
            reader = deepcopy(self.source, {id(self.inputs):self.inputs})
            packet = reader.packet_at(i)
            refs = packet['stages'][-1]
            self.assertEqual(set(raw), {a.filename(self.reader.session, name, k) for k in d.TRIPLE})
            for k, ref in refs.items():
                value = raw[ref['path']]
                ref['sha256'] = d.digest(value)
                reader.data[ref['path']] = json.loads(value)
            b, w, mono, plan = a.resolve(reader, packet, self.inputs)
            self.assertEqual(b['name'], name)
            self.assertEqual(w['approved'], w['recorded'])
            self.assertEqual((w['recorded']*NS, mono), sample(TIMES[i][1]))
            self.assertEqual(w['origin'], O)
            self.assertEqual(w['grantExpiry'], O+6960)
            self.assertEqual(w['coverageThrough'], O+3060)
            self.assertEqual(w['attendedUntil'], O+7200)
            self.assertEqual(plan['operationId'], self.session['operations'][name])
            self.assertEqual(reader.data[refs['response']['path']]['text'], intent['text'])
        self.assertEqual(len(responses), 5)

    def test_exact_fresh_owner_line_required(self):
        intent = self.intent(0)
        for text in ('yes', 'I approve', '', intent['text']+'\n', self.intent(0)['text'], self.intent(1)['text']):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.prepare(0, dict(intent, text=text))
        for changed in (dict(intent, affirmativeReviewed=1), dict(intent, affirmativeReviewed=False),
                        dict(intent, override=True)):
            with self.assertRaises(ValueError):
                self.prepare(0, changed)

    def test_altered_preview_cannot_be_saved_even_with_recomputed_reply(self):
        for key, wrong in dict(owner='other', action=a.ACTIONS['policy'], operationId=self.reader.session,
                session=self.session['operations']['BUILD'], targetOperationId='other', prior=O,
                approvedAllowanceUsd=True, noOverlapConfirmed=1, reachableFrom='now', oneUse=False,
                retry=True, latestRecorded=O+4000, requestSha256='0'*64, priorEvidenceSha256='0'*64,
                stage='policy', coordinatedReview={}, qualificationSha256='0'*64).items():
            intent = self.intent(4)
            intent['preview'][key] = wrong
            intent['text'] = d.reply(intent['preview'])
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.prepare(4, intent)

    def test_prerequisite_drift(self):
        intent = self.intent(4)
        ref = self.reader.packet['stages'][2]['receipt']
        self.reader.data[ref['path']]['targetOperationId'] = self.reader.session
        with self.assertRaises(ValueError):
            self.prepare(4, intent)
        intent = self.intent(2)
        self.reader.packet['stages'][1]['purge']['commit'] = '1'*40
        with self.assertRaises(ValueError):
            self.prepare(2, intent)

    def test_recording_follows_real_receipt_and_expires_on_either_clock(self):
        intent = self.intent(0, -130)
        wall, mono = sample(-130)
        for dw, dm in ((-1,0), (0,-1), (3,0), (0,3), (600,599), (599,600)):
            with self.assertRaises(ValueError):
                self.prepare(0, intent, (wall+dw*NS, mono+dm*NS))
        raw = self.prepare(0, intent, (wall+599*NS, mono+599*NS))
        saved = json.loads(raw[a.filename(self.reader.session, 'credential', 'APPROVAL')])
        self.assertEqual(saved['window']['origin'], O-130+599+120)

    def test_inclusive_first_and_last_recording_seconds(self):
        for i, first, last in ((1,151,480), (2,1419,1860), (3,2858,3240), (4,3000,3300)):
            args = self.args(i)
            self.assertEqual(d.bounds(args[1], O, args[4]), (O+first, O+last))
            self.intent(i, first)
            self.assertEqual(len(self.prepare(i, self.intent(i, last), sample(last))), 3)
            with self.assertRaises(ValueError):
                self.intent(i, first-1)
            with self.assertRaises(ValueError):
                self.prepare(i, self.intent(i, last), sample(last+1))

    def policy(self):
        packet = self.reader.packet_at(3)
        b, w, mono, p = a.resolve(self.reader, packet, self.inputs)
        task = dict(binding=b, window=w, recordedNs=mono, plan=p, packet=packet)
        request = d.access.route(b, w, p, 'forward', None, packet=packet).args[0]['request']
        return task, request

    def test_policy_observation_binds_current_claim_and_stops_before_publication_reserve(self):
        task, request = self.policy()
        issued = sample(2902)
        ticks = [tuple(t+1 for t in issued), sample(2903), sample(2904), sample(2944)]

        def entered(target, challenge, remaining):
            self.assertEqual(target, request)
            self.assertEqual(remaining(), 41)
            return (challenge+ANSWER).encode()
        with patch.object(d,'_sample',side_effect=ticks), patch.object(d,'_prompt',side_effect=entered), \
                patch.object(d.time,'sleep') as delay:
            result = d.observer(task, request)
        delay.assert_called_once()
        self.assertEqual(result['completedAt'], a.stamp(O+2944))
        self.assertEqual(result['qualificationSha256'], request['qualificationSha256'])
        self.assertEqual(result['decisionCommit'], task['binding']['decisionCommit'])

    def test_partial_repeated_stale_or_unknown_observation_is_never_accepted(self):
        task, request = self.policy()
        for line in ('', ANSWER.rstrip(), ANSWER+'x', ANSWER*2, ' 21110\n',
                     ' 2111\n', ' 21113\n', ' 21111\r\n', ' 21111\n\n',
                     ' MISSING PERMITS PERMITS COMPLETE_ALLOW_DENY_NO_CONFLICT VERIFIED\n'):
            with patch.object(d,'_sample',return_value=sample(2902)), \
                    patch.object(d,'_prompt',side_effect=lambda r,c,t:(c+line).encode()), \
                    self.assertRaisesRegex(ValueError, 'OBSERVATION'):
                d.observer(task, request)
        with patch.object(d,'_sample',return_value=sample(2902)), patch.object(d,'_prompt',return_value=b'stale'), \
                self.assertRaisesRegex(ValueError, 'OBSERVATION'):
            d.observer(task, request)
        for late in (sample(2901), sample(2945), sample(2960), (sample(2944)[0], sample(2945)[1]),
                     (sample(2906)[0], sample(2902)[1])):
            with patch.object(d,'_sample',side_effect=[sample(2902),late]), \
                    patch.object(d,'_prompt',side_effect=lambda r,c,t:(c+ANSWER).encode()), \
                    self.assertRaises(ValueError):
                d.observer(task, request)


    def test_all_243_policy_combinations_require_the_exact_five_findings(self):
        from itertools import product
        task, request = self.policy()
        counts = dict(unknown=0, conflict=0, verified=0)
        with patch.object(d, '_sample', return_value=sample(2902)):
            for digits in product('012', repeat=5):
                code = ''.join(digits)
                def answer(target, challenge, remaining):
                    return (challenge+' '+code+'\n').encode('ascii')
                with self.subTest(code=code), patch.object(d, '_prompt', side_effect=answer) as prompt:
                    if '0' in code:
                        with self.assertRaisesRegex(ValueError, '^OBSERVATION_UNKNOWN$'):
                            d.observer(task, request)
                        counts['unknown'] += 1
                    elif code != '21111':
                        with self.assertRaisesRegex(ValueError, '^POLICY$'):
                            d.observer(task, request)
                        counts['conflict'] += 1
                    else:
                        result = d.observer(task, request)
                        self.assertEqual(result['status'], 'POLICY_VERIFIED')
                        self.assertEqual(result['qualificationSha256'], request['qualificationSha256'])
                        counts['verified'] += 1
                    prompt.assert_called_once()
        self.assertEqual(counts, dict(unknown=211, conflict=31, verified=1))

    def test_five_answers_are_required_and_all_conflicts_refused(self):
        task, request = self.policy()
        for i, answer in enumerate('21111'):
            for other in '012':
                if answer == other:
                    continue
                wrong = ANSWER[:i+1]+other+ANSWER[i+2:]
                with self.subTest(row=i+1, choice=other), patch.object(d,'_sample',return_value=sample(2902)), \
                        patch.object(d,'_prompt',side_effect=lambda r,c,t:(c+wrong).encode()) as prompt, \
                        self.assertRaisesRegex(ValueError,'OBSERVATION_UNKNOWN|POLICY'):
                    d.observer(task, request)
                prompt.assert_called_once()

    def test_rerouted_or_stale_challenge_and_duplicate_input_refused(self):
        task, request = self.policy()
        seen = []
        def answer(r,c,t):
            seen.append(c)
            return (seen[0]+ANSWER).encode()
        with patch.object(d,'_sample',return_value=sample(2902)), patch.object(d,'_prompt',side_effect=answer):
            result = d.observer(task, request)
            with self.assertRaisesRegex(ValueError,'OBSERVATION'):
                d.observer(task, request)
        self.assertNotEqual(seen[0],seen[1])
        self.assertNotIn(seen[0], json.dumps(result))
        self.assertEqual(result['allow'],'MISSING')
        self.assertEqual(result['deny'],result['boundary'])
        self.assertEqual(result['visibility'],'COMPLETE_ALLOW_DENY_NO_CONFLICT')
        self.assertIs(result['cleanupAuthorityReviewed'],True)
        self.assertEqual(result['deny'],'PERMITS')

    def test_visible_policy_choices_show_resources_and_all_permissions_without_default(self):
        _, request = self.policy()
        challenge = '0123456789abcdef'
        message = d._question(request,challenge)
        for key in ('principal','resource','permission','qualificationSha256'):
            self.assertIn(request[key],message)
        for values in request['ownerPermissions'].values():
            for value in values:
                self.assertIn(value,message)
        for field in ('Granted','Missing','Permits','Blocks','Complete and clear',
                      'Incomplete or conflicting','Verified','Failed or incomplete','0 for unknown',
                      'one space and five digits','All 21 owner permissions'):
            self.assertIn(field,message)
        self.assertNotIn(ANSWER.strip(),message)
        self.assertEqual(message.count(challenge),1)
        changed = deepcopy(request)
        changed['ownerPermissions']['identity'].pop()
        with self.assertRaisesRegex(ValueError,'PERMISSIONS'):
            d._question(changed,challenge)

    def test_terminal_refuses_queued_extra_lost_and_late_input(self):
        _, request = self.policy()
        empty, ready = ([],[],[]), ([7],[],[])
        for events, error, expected in (([ready],None,'TERMINAL'), ([empty,empty],None,'TIMEOUT'),
                ([empty,ready,ready],None,'EXTRA_INPUT'), ([empty,ready],BlockingIOError,None)):
            with patch.object(d.sys,'stdin') as stdin, patch.object(d.sys,'stdout') as stdout, \
                 patch.object(d.os,'isatty',return_value=True), patch.object(d.os,'get_blocking',return_value=True), \
                 patch.object(d.os,'set_blocking') as blocking, patch.object(d.os,'read',side_effect=error) as read, \
                 patch.object(d.select,'select',side_effect=events):
                stdin.fileno.return_value = 7
                stdout.fileno.return_value = 8
                with self.assertRaisesRegex(ValueError,expected) if expected else self.assertRaises(BlockingIOError):
                    d._prompt(request, '0123456789abcdef', lambda:0.1)
                if read.called:
                    self.assertEqual([call.args for call in blocking.call_args_list], [(7,False),(7,True)])
                else:
                    blocking.assert_not_called()


    def test_owner_can_read_limits_prior_operation_and_timing_without_private_data(self):
        plans = self.inputs[0]
        build = plans['BUILD']['forward']
        old = d.predecessor(plans, O-120, ())
        required = [
            ['1 CLI call', '1 conditional cache read', '55 minutes', 'persistent cache', '3060s'],
            [old['condition']['title'], *old['members'], old['role'], 'iam.serviceAccounts.getAccessToken',
             '2 CLI', '9 direct HTTPS', '1 policy write', '0 role writes', a.stamp(O+6960), 'No automatic rollback'],
            ['20 CLI', '40 direct HTTPS', '1 cache read', '0 SQL', 'No provider changes', '1080s'],
            ['serviceusage.services.use', '//cloudresourcemanager.googleapis.com/projects/signmons',
             'complete visibility', 'unknowns', '45s', '15s'],
            ['40 CLI', '220 direct HTTPS', '2 cache reads', '0 SQL', *build['roles'].values(),
             'do not expire automatically', 'cannot cap the invoice', 'continuing costs', build['sourceCommit'],
             'one fresh masked v3beta request (10s)', 'No policy retry', 'allow, deny and access boundary',
             'Reserve 90s', 'Both cleanup windows retain 360s', 'outcome unknown',
             *[a.stamp(O+n) for n in (3420,4530,6030,6390,6480,6840,6900)], 'sole attendance'],
        ]
        for i, name in enumerate(a.ORDER):
            shown = self.intent(i)['preview']
            text = d.describe(shown)
            self.assertLessEqual(len(text.splitlines()), 35)
            self.assertTrue(all(len(line) <= 125 for line in text.splitlines()))
            self.assertNotRegex(text, r"(/Users/|/private/|argv|challenge|issuedNs|issuedMonotonicNs|sdkReview|Bearer)")
            self.assertNotIn(shown['challenge'], text)
            fields = [a.OWNER, self.session['session'], self.session['review'], self.session['operations'][name],
                      'USD '+str(int(i==4))+' allowance', '122 minutes', 'unverified evidence', 'No retry',
                      plans['credential']['forward']['ownerPrincipal'], shown['requestSha256'], *required[i]]
            if i:
                fields += [self.session['operations'][a.ORDER[i-1]], a.stamp(O+7200),
                           a.stamp(shown['latestRecorded']), build['principal']]
            if i >= 2:
                fields += [build['request']['bucket'], build['request']['repository'], '21 ']
            for field in fields:
                with self.subTest(stage=name, field=field):
                    self.assertIn(field, text)

    def test_update_is_bound_to_the_new_review_and_exact_grant(self):
        import renewal_history as history
        original = self.inputs[0]['renewal']['forward']['expectedPredecessor']
        prior = history.current(original)
        self.assertEqual(prior['condition']['title'], 'IT1-R11-56da78b7-f9db-494e-a612-61c8db84efa3')
        self.assertEqual(prior['condition']['expression'], "request.time < timestamp('2026-12-30T02:33:18Z')")
        intent = self.intent(1)
        shown = intent['preview']
        text = d.describe(shown)
        self.assertNotIn(original['condition']['title'], text)
        for part in ('Template SHA-256', d.digest(prior), prior['condition']['title'],
                     prior['condition']['expression'], 'IT1-R11-'+self.session['operations']['renewal']):
            self.assertIn(part, text)
        for old,new in ((d.digest(prior), d.digest(original)),
                        (prior['condition']['title'], original['condition']['title']),
                        (prior['condition']['expression'], original['condition']['expression']),
                        ('IT1-R11-'+self.session['operations']['renewal'], prior['condition']['title'])):
            changed = deepcopy(intent)
            preview = changed['preview']
            preview['terms'] = [line.replace(old,new) for line in preview['terms']]
            changed['text'] = d.reply(preview)
            with self.subTest(part=old), self.assertRaisesRegex(ValueError, 'PREVIEW'):
                self.prepare(1, changed)
        with patch.object(history,'current',side_effect=ValueError('UNVERIFIED_HISTORY')):
            with self.assertRaisesRegex(ValueError, 'UNVERIFIED_HISTORY'):
                self.prepare(1, intent)
            with self.assertRaisesRegex(ValueError, 'UNVERIFIED_HISTORY'):
                self.intent(0)

    def test_prior_session_and_retired_operations_cannot_be_reused(self):
        import renewal_history as history
        def preview(t):
            with patch.object(d, '_sample', return_value=(t*NS, 1000*NS)):
                return d.preview(*self.args(0))
        with self.assertRaisesRegex(ValueError, 'PRIOR_SESSION_OPEN'):
            preview(history.closed_until()-1)
        self.assertEqual(preview(history.closed_until())['stage'], 'credential')
        for key in a.ORDER:
            old = self.session['operations'][key]
            self.session['operations'][key] = '628b4118-303b-4622-adfb-30946e5bc4d5'
            with self.subTest(name=key), self.assertRaisesRegex(ValueError, 'RETIRED_OPERATION'):
                self.intent(0)
            self.session['operations'][key] = old
        self.session['session'] = '694f3b39-1529-4bcd-a682-3648bedfe247'
        with self.assertRaisesRegex(ValueError, 'RETIRED_OPERATION'):
            self.intent(0)

    def test_policy_preview_binds_automatic_observation_without_changing_the_decision_scope(self):
        intent = self.intent(3)
        shown = intent['preview']
        text = d.describe(shown)
        for detail in ('separate policy approval', 'one-use claim', 'interprets the result automatically',
                       'No manual policy answer', 'Build requires a separate decision',
                       '1 owner CLI sign-in lookup and 1 masked v3beta HTTPS request share an 8s limit',
                       'refresh sign-in, retry internally and update its cache', 'No impersonation or policy retry',
                       '21 owner cleanup permissions', 'purge recorded by qualification in this same session',
                       'Finish observation before recording + 45s', 'Reserve 15s for verified publication',
                       'No IAM edit or Build'):
            self.assertIn(detail, text)
        self.assertNotIn('Reply before recording', text)
        self.assertEqual(shown['approvedAllowanceUsd'], 0)
        self.assertEqual(shown['requestSha256'], d.digest(self.inputs[0]['BUILD']['forward']['policy']))
        rows = self.prepare(3, intent)
        body = json.loads(rows[a.filename(self.reader.session, 'policy', 'DECISION')])
        self.assertEqual(set(body), {'owner', 'operationId', 'decision', 'externalActionAuthorized', 'scopeSha256'})
        self.assertEqual(body['decision'], a.ACTIONS['policy'])
        self.assertNotIn('coordinatedReview', shown)

    def test_policy_read_limits_cannot_be_removed_or_substituted_even_with_recomputed_reply(self):
        intent = self.intent(3)
        for original, replacement in (('1 owner CLI', '2 owner CLI'), ('8s limit', '80s limit'),
                                      ('No manual policy answer', 'Enter the five findings'),
                                      ('separate decision', 'shared decision'),
                                      ('No impersonation or policy retry', '')):
            changed = deepcopy(intent)
            preview = changed['preview']
            preview['terms'] = [line.replace(original, replacement) for line in preview['terms']]
            changed['text'] = d.reply(preview)
            self.assertNotEqual(changed['text'], intent['text'])
            with self.subTest(original=original), self.assertRaisesRegex(ValueError, 'PREVIEW'):
                self.prepare(3, changed)

    def test_owner_terms_bound_even_if_rehashed_or_taken_from_another_stage(self):
        for i in range(5):
            intent = self.intent(i)
            shown = intent['preview']
            shown['terms'] = self.intent((i+1)%5)['preview']['terms']
            self.assertNotEqual(intent['text'], d.reply(shown))
            intent['text'] = d.reply(shown)
            with self.assertRaisesRegex(ValueError, 'PREVIEW'):
                self.prepare(i, intent)
        intent = self.intent(1)
        intent['preview']['previousOperation'] = self.session['operations']['policy']
        intent['text'] = d.reply(intent['preview'])
        with self.assertRaisesRegex(ValueError, 'PREVIEW'):
            self.prepare(1, intent)

    def test_cross_stage_display_pin_and_control_characters(self):
        plans = deepcopy(self.inputs[0])
        plans['BUILD']['forward']['request']['bucket'] = 'changed'
        args = list(self.args(2))
        args[2] = (plans, *self.inputs[1:])
        with patch.object(d,'_sample',return_value=sample(1600)), self.assertRaisesRegex(ValueError,'DISPLAY_SOURCE'):
            d.preview(*args, origin=O)
        shown = self.intent(0)['preview']
        shown['terms'].append('untrusted\nline')
        with self.assertRaisesRegex(ValueError, 'DISPLAY'):
            d.describe(shown)

    def test_foreign_policy_question_never_prompts(self):
        task, request = self.policy()
        for key in request:
            with self.subTest(field=key), patch.object(d,'_prompt') as prompt, self.assertRaises(ValueError):
                d.observer(task, dict(request, **{key:'changed'}))
            prompt.assert_not_called()


if __name__ == '__main__':
    unittest.main()
