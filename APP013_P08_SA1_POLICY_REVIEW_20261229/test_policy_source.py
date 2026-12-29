"""Offline source tests. No live operator, SDK, private input or network."""
from contextlib import nullcontext
from dataclasses import replace
import json
from pathlib import Path
import sys
from types import SimpleNamespace as Box
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy_review as review
import policy_source as source

NS = review.NS
NOW = 1800000000


class StandIn:
    def _policy(self):
        raise AssertionError


class Source(unittest.TestCase):
    def test_unattended_call_refused_before_native_helpers(self):
        with patch.object(source, '_inventory', side_effect=AssertionError) as inventory:
            self.refusal(Box(session={}, key=b''), {}, None)
        inventory.assert_not_called()

    def test_reviewed_inventory_uses_only_published_manifest(self):
        inputs = review.a.load_inputs()
        session = dict(reviewSha256=inputs[1]['reviewSha256'])
        operator = Box(inputs=inputs, session=session, pin=source.digest([session, inputs[:3]]))
        # Inspect only the committed list of hashes. Never dereference its paths.
        transport = Box(GCLOUD=source.ARGV[0], PYTHON=str(review.op.gate.PYTHON))
        self.assertEqual(len(source._inventory(operator, transport)), 1330)
        inputs[0]['renewal']['forward']['tokenArgv'].append('--other')
        with self.assertRaises(ValueError):
            source._inventory(operator, transport)

    def refusal(self, operator, task, query):
        with self.assertRaisesRegex(ValueError, '^OBSERVATION_UNAVAILABLE$') as caught:
            source.read(operator, task, query)
        self.assertIsNone(caught.exception.__context__)

    def fixture(self):
        # Shadow the complete dependency graph. Nothing delegates to real guards,
        # live transport, SDK configuration or operational paths.
        root = Path('/synthetic')
        native = Box(ROOT=root, APP='app', SA1='app/release')
        a = Box(prior=Box(native=native), stamp=review.a.stamp)
        action = Box(name='policy', head='decision')
        gate = Box(match=Mock(), allowed=Mock(return_value=True), PYTHON=root/'python',
                   _active=Box(stage=action))
        self.operator = runner = StandIn()
        runner.history = Box(sid='test', head=action.head, root=root/'history')
        runner.session, runner.base, runner.key = {}, root, b'synthetic'
        runner.folder = root/'signmons-attended-test'
        receipt = dict(receipt=dict(sha256='qualification'))
        runner.completed = [None, None, (None, receipt)]
        self.task = dict(binding=dict(name='policy', session='test', operationId='example',
                                      decisionCommit='decision'), packet=dict(stages=[None, None, receipt]))
        self.query = review.Query(a.stamp(NOW), source.digest(self.task['binding']), 'qualification')
        self.op = Box(Operator=StandIn, History=Box, gate=gate, FOCUSED=runner.history.root,
                      TMP=root, a=a, encode=review.op.encode)
        self.elapsed = 0
        self.seal = Mock(return_value=('seal', (NOW*NS, 100*NS)))
        def tick():
            return NOW*NS+self.elapsed, 100*NS+self.elapsed
        checker = Box(op=self.op, a=a, decision=Box(_sample=tick), Query=review.Query,
                      explanation=review.explanation, NS=NS, _claim=self.seal,
                      _sample=lambda task, then:(tick(), 40*NS-self.elapsed))
        self.cli = Mock(return_value=b'isolated-test-material-only\n')
        self.http = Mock(return_value=(200, {}, b'{}'))
        self.config = Mock(return_value='unchanged')
        acl = Box(BACKEND=root, OWNER=source.OWNER, CONFIG_ROOT=root/'ignored',
                  http_deadline=lambda seconds:nullcontext(), config_snapshot=self.config)
        restore = Box(OWNER=source.OWNER, ROOT=root/'app/p08-restoration-local-20261028/source',
                      local_environment_gate=Mock())
        t = Box(__file__=root/native.SA1/'transport.py', PYTHON=str(gate.PYTHON),
                c=Box(BACKEND=root, APP=root/native.APP, OWNER=source.OWNER, verify_local=lambda:True),
                load=Mock(side_effect=[acl, restore]), owned_process=self.cli, bounded_http=self.http)
        self.transport = t
        self.enterContext(patch.dict(sys.modules, connected_operator=self.op, policy_review=checker, transport=t))
        self.enterContext(patch.object(source, '_inventory', return_value={}))
        self.enterContext(patch.object(source, 'os', Box(environ=dict(HOME='/Users/debynyhanbanks'))))
        self.enterContext(patch.object(source, 'time', Box(monotonic=lambda:tick()[1]/NS)))

    def rejected(self):
        self.refusal(self.operator, self.task, self.query)

    def test_fixed_owner_and_masked_post_share_one_budget(self):
        self.fixture()
        def reply(method, url, data, headers, end, *, limit):
            self.assertEqual((method, url, limit), ('POST', review.ENDPOINT, 131072))
            self.assertEqual(json.loads(data), self.query.body())
            self.assertEqual(headers, {'Content-Type':'application/json', 'x-goog-user-project':'signmons',
                'Authorization':'Bearer isolated-test-material-only', 'X-Goog-FieldMask':review.explanation.FIELDS})
            self.assertEqual(end, 108)
            return 200, {}, b'{}'
        self.elapsed = NS+1  # A whole-second boundary passed after query sampling.
        self.http.side_effect = reply
        self.assertEqual(source.read(self.operator, self.task, self.query), (200, b'{}'))
        self.rejected()  # Same action cannot be used again.
        self.cli.assert_called_once()
        self.http.assert_called_once()
        argv, deadline, env = self.cli.call_args.args
        self.assertEqual(argv, ['/opt/homebrew/bin/gcloud', 'auth', 'print-access-token',
                                '--account=debynyhan@signmons.com', '--quiet', '--verbosity=none'])
        self.assertEqual(deadline, 108)
        self.assertEqual(env['CLOUDSDK_CORE_DISABLE_PROMPTS'], 'true')
        self.assertEqual(env['CLOUDSDK_CORE_DISABLE_FILE_LOGGING'], 'true')
        self.assertEqual(env['CLOUDSDK_CORE_LOG_HTTP'], 'false')
        self.assertEqual(self.http.call_args.args[3], {})

    def test_masked_reply_goes_through_the_corrected_reader(self):
        from test_policy_explanation import good, wire
        import policy_explanation
        for state in ('omitted', 'unknown', 'wrong-permission', 'wrong-account', 'stale'):
            with self.subTest(state=state):
                self.fixture()
                def respond(method, url, data, headers, deadline, *, limit):
                    request = json.loads(data)['accessTuple']
                    when = request['conditionContext']['request']['receiveTime']
                    reply = good(when)
                    del reply['denyPolicyExplanation']['explainedResources']
                    if state == 'unknown':
                        reply['denyPolicyExplanation']['denyAccessState'] = 'UNKNOWN'
                    elif state == 'wrong-account':
                        reply['accessTuple']['principal'] = 'other@example.invalid'
                    elif state == 'wrong-permission':
                        reply['accessTuple']['permission'] = 'other.permission'
                    elif state == 'stale':
                        reply['accessTuple']['conditionContext']['request']['receiveTime'] = review.a.stamp(NOW-1)
                    return 200, {}, wire(reply)
                self.http.side_effect = respond
                status, raw = source.read(self.operator, self.task, self.query)
                self.assertEqual(status, 200)
                if state == 'omitted':
                    findings, shape = policy_explanation.parse_with_detail(raw, when=self.query.when)
                    self.assertEqual(shape, state)
                    self.assertEqual(findings, dict(allow='MISSING', deny='PERMITS', boundary='PERMITS',
                                                   visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT'))
                else:
                    with self.assertRaises(ValueError):
                        policy_explanation.parse_with_detail(raw, when=self.query.when)
                self.rejected()
                self.cli.assert_called_once()
                self.http.assert_called_once()

    def test_refuse_changed_scope_or_request_without_sign_in(self):
        for field, value in (('binding','other'), ('qualification','other'), ('endpoint','wrong'),
                             ('fields','*'), ('timeout_seconds',9), ('when',review.a.stamp(NOW-1)),
                             ('when',review.a.stamp(NOW+1))):
            with self.subTest(field=field, value=value):
                self.fixture()
                self.query = replace(self.query, **{field:value})
                self.rejected()
                self.cli.assert_not_called()
                self.http.assert_not_called()

    def test_stage_reservation_precedes_lookup_and_survives_failure(self):
        self.fixture()
        self.cli.side_effect = RuntimeError('fake private error')
        self.rejected()
        self.rejected()
        self.cli.assert_called_once()
        self.http.assert_not_called()

    def test_failed_or_late_lookup_suppresses_request(self):
        for failure in ('late', 'malformed', 'drift', 'claim'):
            with self.subTest(failure=failure):
                self.fixture()
                def lookup(*args, **kwargs):
                    if failure == 'late':
                        self.elapsed = 8*NS
                    if failure == 'drift':
                        self.config.return_value = 'changed'
                    if failure == 'claim':
                        self.seal.return_value = ('other', (NOW*NS, 100*NS))
                    return b'two\nlines' if failure == 'malformed' else b'isolated-test-material-only'
                self.cli.side_effect = lookup
                self.rejected()
                self.cli.assert_called_once()
                self.http.assert_not_called()

    def test_incomplete_late_or_refused_post_cannot_retry_or_expose_data(self):
        for result in (302, 401, 429, 500, 'oversize', 'late', 'error'):
            with self.subTest(result=result):
                self.fixture()
                def send(*args, **kwargs):
                    if result == 'error':
                        raise OSError('synthetic detail')
                    if result == 'late':
                        self.elapsed = 8*NS
                    if result == 'oversize':
                        return 200, {}, b'a'*131073
                    return 200 if result == 'late' else result, {}, b'private detail'
                self.http.side_effect = send
                self.rejected()
                self.rejected()
                self.cli.assert_called_once()
                self.http.assert_called_once()
                self.assertEqual(self.http.call_args.args[3], {})

    def test_wrong_stage_or_tool_stops_before_inventory(self):
        for field in ('stage', 'history', 'tool', 'decision'):
            with self.subTest(field=field):
                self.fixture()
                if field == 'stage':
                    self.op.gate._active.stage.name = 'BUILD'
                elif field == 'history':
                    self.operator.history.root = Path('/different')
                elif field == 'tool':
                    self.transport.__file__ = '/other/transport.py'
                else:
                    self.operator.history.head = 'different'
                self.rejected()
                source._inventory.assert_not_called()
                self.cli.assert_not_called()
                self.http.assert_not_called()


if __name__ == '__main__':
    unittest.main()
