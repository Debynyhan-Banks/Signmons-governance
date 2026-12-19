"""Run with python3 -I -B test_policy.py. Standard library and pinned local sources only."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from threading import Barrier

if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv) != 1:
    raise RuntimeError('Use python3 -I -B test_policy.py')


def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.exec', 'os.spawn', 'os.system', 'sqlite3.')):
        raise AssertionError('External or process interface forbidden')
    if event == 'open' and isinstance(args[0], str):
        assert not any(part in args[0] for part in ('/.config/gcloud', '/.aws/', '/.netrc', '/.env'))


sys.addaudithook(offline)
here = Path(__file__).resolve().parent
p = runpy.run_path(str(here / 'policy.py'))
c = p['c']
reviewed = p['evidence']()
number = '123456789012'
uid = '123456789012345678901'
at = '2026-01-01T00:00:00Z'
pins = dict(projectNumberSha256=c.digest(number), accountIdSha256=c.digest(uid))
assert all(pins[key] != reviewed[key] for key in pins)
who = 'signmons-build@signmons.iam.gserviceaccount.com'
owner = 'debynyhan@signmons.com'
service = 'projects/' + number + '/services/policytroubleshooter.googleapis.com'
target = {'principal': who, 'permission': 'serviceusage.services.use',
          'fullResourceName': '//cloudresourcemanager.googleapis.com/projects/' + number,
          'conditionContext': {'request': {'receiveTime': at}}}
base = [
    dict(projectId='signmons', projectNumber=number, lifecycleState='ACTIVE'),
    dict(name='projects/signmons/serviceAccounts/' + who, projectId='signmons', email=who, uniqueId=uid),
    dict(name=service, state='ENABLED'),
    dict(accessTuple=target, overallAccessState='CAN_ACCESS',
         allowPolicyExplanation={'allowAccessState': 'ALLOW_ACCESS_STATE_GRANTED'},
         denyPolicyExplanation={'denyAccessState': 'DENY_ACCESS_STATE_NOT_DENIED', 'permissionDeniable': True}),
]
cases = {}


def run(name, expected='UNKNOWN', count=4, *, change=None, wire=None, caller=owner,
        scope=pins, visible=True, stamp=at, ticks=None, concurrent=False):
    replies = deepcopy(base)
    if change:
        change(replies)
    raw = [(200, c.canonical(value).encode()) for value in replies]
    if wire:
        raw[wire[0]] = wire[1:]
    timer = iter(ticks or [0] * 8)
    attempt = p['Rehearsal'](scope, raw, timer.__next__)

    def start():
        return attempt.once(caller, visible, stamp)

    if concurrent:
        gate = Barrier(2)

        def race(_):
            gate.wait(timeout=2)
            return start()
        with ThreadPoolExecutor(2) as pool:
            assert sorted(pool.map(race, range(2))) == sorted([expected, 'CONSUMED'])
        result = expected
    else:
        result = start()
    requests = attempt.requests
    assert result == expected and len(requests) == count, (name, result, len(requests))
    assert start() == 'CONSUMED' and len(requests) == count
    actual = [(x['method'], x['url']) for x in requests]
    assert actual == [
        ('GET', 'https://cloudresourcemanager.googleapis.com/v1/projects/signmons'),
        ('GET', 'https://iam.googleapis.com/v1/projects/signmons/serviceAccounts/' + who),
        ('GET', 'https://serviceusage.googleapis.com/v1/' + service),
        ('POST', 'https://policytroubleshooter.googleapis.com/v3/iam:troubleshoot'),
    ][:count]
    assert all(x['timeoutSeconds'] == 8 and x['redirect'] == 'error' for x in requests)
    assert all(x['body'] is None for x in requests[:3])
    if count == 4:
        assert requests[3]['body'] == c.canonical({'accessTuple': target})
        assert requests[3]['fields'] == p['MASK']
    assert name not in cases
    cases[name] = [result, count]


def edit(index, **fields):
    return lambda rows: rows[index].update(fields)


missing = dict(allowAccessState='ALLOW_ACCESS_STATE_NOT_GRANTED')
deny = dict(denyAccessState='DENY_ACCESS_STATE_DENIED', permissionDeniable=True)
run('allow', 'V3_ALLOW')
run('deny', 'V3_DENY', change=edit(3, overallAccessState='CANNOT_ACCESS', denyPolicyExplanation=deny))
run('no_allow', 'V3_NO_ALLOW', change=edit(3, overallAccessState='CANNOT_ACCESS', allowPolicyExplanation=missing))
run('both_block', 'V3_DENY', change=edit(3, overallAccessState='CANNOT_ACCESS',
                                        allowPolicyExplanation=missing, denyPolicyExplanation=deny))
run('concurrent', 'V3_ALLOW', concurrent=True)
run('caller', 'ADMIN_REVIEW', 0, caller=who)
run('visibility', 'ADMIN_REVIEW', 0, visible=None)
run('visibility_type', 'ADMIN_REVIEW', 0, visible=1)
run('bad_time', count=0, stamp='2026-02-30T00:00:00Z')
run('real_pins_refuse_synthetic', count=1, scope=reviewed)
run('project', count=1, change=edit(0, projectId='different'))
run('number', count=1, change=edit(0, projectNumber=123456789012))
run('inactive', count=1, change=edit(0, lifecycleState='DELETE_REQUESTED'))
run('identity', count=2, change=edit(1, email=owner))
run('recreated', count=2, change=edit(1, uniqueId='123456789012345678902'))
run('account_disabled', count=2, change=edit(1, disabled=True))
run('disabled_null', count=2, change=edit(1, disabled=None))
run('account_name', count=2, change=edit(1, name='other'))
run('numeric_name', 'V3_ALLOW', change=edit(1, disabled=False, name='projects/signmons/serviceAccounts/' + uid))
run('service_off', count=3, change=edit(2, state='DISABLED'))
run('service_scope', count=3, change=edit(2, name=service + 'x'))
for name, value in [('principal', owner), ('fullResourceName', 'projects/signmons'),
                    ('permission', 'logging.logEntries.create'), ('conditionContext', {})]:
    run(name, change=edit(3, accessTuple=dict(target, **{name: value})))
for state in ('UNKNOWN_INFO', 'UNKNOWN_CONDITIONAL', 'OVERALL_ACCESS_STATE_UNSPECIFIED',
              'CANNOT_ACCESS', 'future', None, 1):
    run('overall_' + str(state), change=edit(3, overallAccessState=state))
for key in base[3]:
    run('omit_' + key, change=lambda rows: rows[3].pop(key))
run('allow_conflict', change=edit(3, allowPolicyExplanation=missing))
run('deny_conflict', change=edit(3, denyPolicyExplanation=deny))
run('hidden_allow', change=edit(3, allowPolicyExplanation={'allowAccessState': 'ALLOW_ACCESS_STATE_UNKNOWN_INFO'}))
run('conditional_deny', change=edit(3, denyPolicyExplanation={'denyAccessState': 'DENY_ACCESS_STATE_UNKNOWN_CONDITIONAL', 'permissionDeniable': True}))
run('deniability', change=edit(3, overallAccessState='CANNOT_ACCESS',
                               denyPolicyExplanation=dict(deny, permissionDeniable=False)))
run('deniability_missing', change=lambda rows: rows[3]['denyPolicyExplanation'].pop('permissionDeniable'))
run('deniability_wrong_type', change=lambda rows: rows[3]['denyPolicyExplanation'].update(permissionDeniable=1))
run('connection_lost', wire=(3, 200, ConnectionError()))
run('depth', wire=(3, 200, b'[' * 1300 + b']' * 1300))
run('mask_ignored', change=edit(3, allowPolicyExplanation=dict(base[3]['allowPolicyExplanation'],
                                                             explainedPolicies=['PRIVATE_SENTINEL'])))
run('error_payload', change=edit(3, error='PRIVATE_SENTINEL'))
for i in range(4):
    run('http_' + str(i), count=i+1, wire=(i, 403, b'PRIVATE_SENTINEL'))
    run('timeout_' + str(i), count=i+1, wire=(i, 200, TimeoutError()))
for index, bad in enumerate([b'{}', b'null', b'[]', b'{"x":NaN}', b'{"x":1,"x":2}', b'\xff', b' ' * 65537]):
    run('body_' + str(index), wire=(3, 200, bad))
run('redirect', wire=(3, 302, b'{}'))
run('interrupted', wire=(3, 200, InterruptedError()))
run('deadline_equal', ticks=[0] * 7 + [8])
run('rollback', ticks=[0] * 7 + [-1])
assert 'PRIVATE_SENTINEL' not in c.canonical(cases)
print(json.dumps(dict(localOnly=True, liveDecision=None, permission='UNKNOWN', boundary='NOT_EVALUATED',
                      sdkInvocations=0, cloudRequests=0, externalActionAuthorized=False, release='DISABLED',
                      pins=reviewed, evidence=p['PINS'], cases=cases, total=len(cases),
                      files={f: sha256((here / f).read_bytes()).hexdigest()
                             for f in ('policy.py', 'test_policy.py')}), indent=2, sort_keys=True))
