"""Deterministic local fixtures. Run only with python3 -I -B test_remedy.py."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from threading import Barrier

if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv) != 1:
    raise RuntimeError('Use python3 -I -B test_remedy.py')


def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.exec', 'os.spawn', 'os.posix_spawn',
                         'os.system', 'sqlite3.')):
        raise AssertionError('No external interfaces')
    if event == 'open' and isinstance(args[0], str):
        assert not any(s in args[0] for s in ('/.config/gcloud', '/.aws/', '/.netrc', '/.env'))
        assert not any(k in (args[1] or '') for k in 'wax+')


sys.addaudithook(offline)
here = Path(__file__).resolve().parent
m = runpy.run_path(str(here / 'remedy.py'))
c = m['c']
number, uid = '123456789012', '123456789012345678901'
pins = dict(projectNumberSha256=c.digest(number), accountIdSha256=c.digest(uid))
assert all(pins[k] != m['PINS'][k] for k in pins)
op = '2685dbff-0045-4519-83f7-445d4f5b7343'
window = m['Window'](op, '2026-01-01T00:00:00Z', '2026-01-01T01:00:00Z')
subject = 'signmons-build@signmons.iam.gserviceaccount.com'
role = dict(name='projects/signmons/roles/SignmonsBuildQuotaUse', title='Signmons Build Quota Use',
            stage='GA', includedPermissions=['serviceusage.services.use'])
binding = dict(role=role['name'], members=['serviceAccount:' + subject], condition={
    'title': 'SA1-quota-' + op,
    'expression': ("request.time >= timestamp('2026-01-01T00:00:00Z') && "
                   "request.time < timestamp('2026-01-01T01:00:00Z')")})
assert m['definition']() == role and window.binding() == binding
base = dict(version=3, etag='YWJj', bindings=[
    dict(role='roles/owner', members=['user:owner@example.invalid']),
    dict(role='roles/logging.viewer', members=['user:b@example.invalid', 'user:a@example.invalid'],
         condition=dict(title='keep', expression="request.time < timestamp('2026-01-10T00:00:00Z')"))],
    auditConfigs=[dict(service='allServices', auditLogConfigs=[dict(logType='ADMIN_READ')])])
original = deepcopy(base)
proposed = m['delta'](base, window.binding())
assert base == original and proposed == dict(base, bindings=base['bindings'] + [binding])


def fixtures(simple=False):
    initial = dict(version=1, bindings=base['bindings'][:1], etag=base['etag']) if simple else base
    update = dict(initial, version=3, etag='ZGVm', bindings=initial['bindings'] + [binding])
    final = dict(initial, etag='Z2hp')
    steps = ['BASE', 'FRESH', 'GRANT_ACK', 'GRANT_READ', 'CLEANUP_FRESH', 'REMOVE_ACK', 'REMOVE_READ']
    return [deepcopy(dict(
        step=step, requestedPolicyVersion=3, visibilityVerified=True, inventoryComplete=True,
        otherEquivalentRoles=[], roleIdReserved=False,
        time=f'2026-01-01T00:0{i}:00Z', caller='debynyhan@signmons.com', resource='projects/signmons',
        quotaFinding='MISSING_ALLOW', roleStatus='PRESENT', role=dict(role, etag='a2V5'),
        project=dict(projectId='signmons', projectNumber=number, lifecycleState='ACTIVE'),
        account=dict(projectId='signmons', name='projects/signmons/serviceAccounts/' + subject,
                     email=subject, uniqueId=uid), policy=policy))
        for i, (step, policy) in enumerate(zip(steps, [initial, initial, update, update, update, final, final]))]


outcomes = {}
ok, hold = 'SYNTHETIC_ROUND_TRIP', 'PREFLIGHT_HOLD'
grant, review, removal = 'GRANT_UNKNOWN', 'REMOVAL_REVIEW', 'REMOVAL_UNKNOWN'


def case(name, expected, rows=None, span=window, identity=pins):
    rows = fixtures() if rows is None else rows
    snapshot = deepcopy(rows)
    session = m['Rehearsal'](span, identity)
    result = session.once(rows)
    assert result == expected, (name, result)
    assert rows == snapshot and session.once(rows) == 'CONSUMED' and name not in outcomes
    outcomes[name] = result


case('preserve unrelated conditions and audits', ok)
case('upgrade v1 and accept v1 after final condition removed', ok, fixtures(True))
case('reviewed pins reject synthetic identity', hold, identity=m['PINS'])
rows = fixtures()
rows[3]['policy']['bindings'].reverse()
rows[4]['policy']['bindings'][1]['members'].reverse()
case('provider ordering', ok, rows)
rows = fixtures()
rows[0].update(role=None, roleStatus='CONFIRMED_ABSENT')
case('no implicit role creation', 'ROLE_CREATION_REVIEW', rows[:1])
for field, value in [('operation', 'bad'), ('end', window.start), ('end', '2026-01-01T02:00:01Z'),
                     ('end', 'invalid'), ('start', '2026-01-01T00:00:01Z')]:
    case('invalid window ' + field + ' ' + value, hold, span=replace(window, **{field: value}))


def edit(name, step, path, value, expected=hold):
    rows = fixtures()
    obj = rows[step]
    *parents, key = path.split('.')
    for part in parents:
        obj = obj[int(part)] if part.isdecimal() else obj[part]
    obj[key] = value
    case(name, expected, rows)


for path, value in [
    ('caller', 'other@example.invalid'), ('resource', 'projects/other'),
    ('project.projectId', 'other'), ('project.projectNumber', '123456789013'),
    ('project.lifecycleState', 'DELETE_REQUESTED'), ('account.uniqueId', uid + '1'),
    ('account.name', 'projects/other/serviceAccounts/' + subject), ('account.disabled', True),
    ('account.email', 'other@example.invalid'), ('account.projectId', 'other'),
    ('otherEquivalentRoles', ['existing']), ('roleIdReserved', True),
    ('visibilityVerified', 1), ('inventoryComplete', False), ('roleStatus', 'UNKNOWN'),
    ('quotaFinding', 'DENIED'), ('role', None), ('role.stage', 'DISABLED'), ('role.deleted', True),
    ('role.name', 'roles/serviceusage.serviceUsageConsumer'), ('role.title', 'Wrong'),
    ('role.includedPermissions', ['serviceusage.services.use', 'monitoring.timeSeries.list']),
    ('role.etag', ''), ('requestedPolicyVersion', 1), ('policy.version', 1), ('policy.etag', ' '),
    ('policy.bindings.0.members', []), ('policy.bindings.0.role', 'roles/viewer_withcond_123'),
    ('policy.bindings.1.condition.expression', ''), ('policy.auditConfigs', [None]),
    ('policy.extra', True)]:
    edit('refuse ' + path, 0, path, value)
for name, extra in [('existing target', binding), ('unrelated member on role', dict(binding, members=['user:x'])),
                    ('operation collision', dict(binding, role='roles/viewer')),
                    ('duplicate row', base['bindings'][0])]:
    edit(name, 0, 'policy.bindings', base['bindings'] + [extra])
for name, step, path, value, outcome in [
    ('effective already', 1, 'quotaFinding', 'GRANTED', hold),
    ('unknown access', 1, 'quotaFinding', 'UNKNOWN', hold),
    ('stale role', 1, 'role.etag', 'ZGVm', hold),
    ('stale policy', 1, 'policy.etag', 'ZGVm', hold),
    ('silent policy change', 1, 'policy.bindings.0.role', 'roles/editor', hold),
    ('expired', 1, 'time', window.end, hold),
    ('unchanged etag', 2, 'policy.etag', base['etag'], grant),
    ('extra member', 2, 'policy.bindings.2.members', binding['members'] + ['user:x'], grant),
    ('lost audit', 2, 'policy.auditConfigs', [], grant),
    ('lost condition', 2, 'policy.bindings.2.condition', None, grant),
    ('wrong expiry', 3, 'policy.bindings.2.condition.expression', 'true', grant),
    ('different role', 3, 'role.includedPermissions', ['iam.serviceAccounts.getAccessToken'], grant),
    ('clock rollback', 3, 'time', window.start, grant),
    ('intervening grant', 4, 'policy.etag', 'YWJk', review),
    ('changed ownership', 4, 'policy.bindings.2.condition.title', 'other', review),
    ('replaced subject', 4, 'account.uniqueId', uid + '2', review),
    ('expired before removal', 4, 'time', window.end, review),
    ('failed removal', 5, 'policy.bindings', proposed['bindings'], removal),
    ('removed unrelated row', 5, 'policy.bindings', [], removal),
    ('stale removal', 5, 'policy.etag', 'ZGVm', removal),
    ('readback drift', 6, 'policy.etag', 'dGVz', removal),
    ('post cleanup role drift', 6, 'role.deleted', True, removal)]:
    edit(name, step, path, value, outcome)
for i, expected in enumerate([hold, hold, grant, grant, review, removal, removal]):
    case('interruption ' + str(i), expected, fixtures()[:i])


def creation_cases():
    snapshots = fixtures()[:4]
    for row in snapshots[:2]:
        row.update(role=None, roleStatus='CONFIRMED_ABSENT')
    for row, step in zip(snapshots[2:], ('CREATE_ACK', 'CREATE_READ')):
        row.update(step=step, policy=deepcopy(base))

    def check(name, expected, rows):
        before = deepcopy(rows)
        assert m['role_rehearsal'](rows, window, pins) == expected, name
        assert before == rows
        outcomes[name] = expected

    unknown = 'CREATION_UNKNOWN'
    check('unbound single-permission definition', 'SYNTHETIC_UNBOUND_ROLE', snapshots)
    check('no creation response', unknown, snapshots[:2])
    check('no independent role read', unknown, snapshots[:3])
    for name, i, change, expected in [
        ('reserved name', 0, dict(roleIdReserved=True), hold),
        ('role exists on second read', 1, dict(roleStatus='PRESENT', role=snapshots[2]['role']), hold),
        ('ambiguous absence', 0, dict(roleStatus='FORBIDDEN'), hold),
        ('stale binding', 0, dict(policy=proposed), hold),
        ('other applicable role', 1, dict(otherEquivalentRoles=['existing']), hold),
        ('extra permission on creation', 2, dict(role=dict(role, etag='YWJj',
            includedPermissions=['serviceusage.services.use', 'logging.logEntries.create'])), unknown),
        ('unexpected grant on creation', 2, dict(policy=proposed), unknown),
        ('role replaced', 3, dict(role=dict(role, etag='YWJj')), unknown)]:
        rows = deepcopy(snapshots)
        rows[i].update(change)
        check(name, expected, rows)


creation_cases()


def permission_cases():
    example = fixtures()[3]
    response = {k: example[k] for k in ('project', 'account', 'caller', 'resource', 'time')}
    response.update(principal=subject, operation=op, requested=['serviceusage.services.use'],
                    status=200, result={'permissions': ['serviceusage.services.use']})
    for label, changes in [
        ('matched quota only', {}), ('omitted', dict(result={})), ('refused', dict(status=403)),
        ('empty permissions', dict(result={'permissions': []})),
        ('extra permission', dict(result={'permissions': ['logging.logEntries.create',
                                                         'serviceusage.services.use']})),
        ('expired check', dict(time=window.end)), ('foreign operation', dict(operation='another')),
        ('wrong subject', dict(principal='debynyhan@signmons.com')),
        ('wrong resource', dict(resource='projects/other')), ('missing request', dict(requested=[]))]:
        verdict = m['effective_check'](dict(response, **changes), window, pins)
        assert verdict == ('ACCESS_UNCONFIRMED' if changes else 'SYNTHETIC_PERMISSION_ONLY')
        outcomes[label] = verdict


permission_cases()


def timed_out():
    yield from fixtures()[:2]
    raise TimeoutError


session = m['Rehearsal'](window, pins)
assert session.once(timed_out()) == grant and session.once(fixtures()) == 'CONSUMED'
outcomes['ack timeout'] = grant
session = m['Rehearsal'](window, pins)
barrier = Barrier(2)


def contend(_):
    barrier.wait(timeout=5)
    return session.once(fixtures())


with ThreadPoolExecutor(2) as workers:
    assert sorted(workers.map(contend, range(2))) == ['CONSUMED', ok]
outcomes['concurrency'] = 'ONE_ATTEMPT'
print(json.dumps(dict(cases=outcomes, counts=dict(Counter(outcomes.values())), total=len(outcomes),
                      sources={n: sha256((here / n).read_bytes()).hexdigest()
                               for n in ('remedy.py', 'test_remedy.py')},
                      liveAuthority=False, release='DISABLED'), sort_keys=True, indent=2))
