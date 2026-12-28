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
ANSWER = ' MISSING PERMITS PERMITS COMPLETE_ALLOW_DENY_NO_CONFLICT VERIFIED\n'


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
        for line in ('', ANSWER.rstrip(), ANSWER+'x', ANSWER*2, ANSWER.replace('MISSING','UNKNOWN'),
                     ANSWER.replace('PERMITS','DENY'), ANSWER.replace('VERIFIED','UNCONFIRMED')):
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


    def test_terminal_refuses_queued_extra_lost_and_late_input(self):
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
                    d._prompt({}, 'synthetic', lambda:0.1)
                if read.called:
                    self.assertEqual([call.args for call in blocking.call_args_list], [(7,False),(7,True)])
                else:
                    blocking.assert_not_called()

    def test_foreign_policy_question_never_prompts(self):
        task, request = self.policy()
        for key in request:
            with self.subTest(field=key), patch.object(d,'_prompt') as prompt, self.assertRaises(ValueError):
                d.observer(task, dict(request, **{key:'changed'}))
            prompt.assert_not_called()


if __name__ == '__main__':
    unittest.main()
