"""Offline evidence only. No live inputs, dispatch, authentication or approvals."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import sys
from zoneinfo import ZoneInfo

if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv) != 1:
    raise RuntimeError('Use python3 -I -B check_assignment.py')

here = Path(__file__).resolve().parent
sources = {
    'ROLE_CREATED.md': 'ebe04c7b091ad14d8968ef5bcbaf6c87a617ff0194983dcdffbec5cf6cf16fb0',
    'remedy.py': '9f3cb7a9a69b1f539f767605478ec75a7804650dd656e09bd89d73879a1ad849',
    'test_remedy.py': 'dc241b5bd42d9bad57a2249ef542f51b84c2621beb773cb2632bbcea61dd4241',
    'results.json': '5c433f65fd845414c8d397d953d2dbf28aa5fc91445d0f50257fe13839b66760',
}
for name, digest in sources.items():
    path = here / name
    assert not path.is_symlink() and sha256(path.read_bytes()).hexdigest() == digest
# The original suite installs its no-network/no-process audit hook and uses synthetic pins.
captured = io.StringIO()
with redirect_stdout(captured):
    old = runpy.run_path(str(here / 'test_remedy.py'))
assert captured.getvalue().encode() == (here / 'results.json').read_bytes()
m, c = old['m'], old['c']
raw = (here / 'assignment.json').read_bytes()
plan = c.strict_json(raw)
operation = '01827c7f-f8c3-490d-b8fc-d954ac3951e7'
base_time = datetime(2026, 12, 19, 10, tzinfo=ZoneInfo('America/New_York')).timestamp()
minutes = dict(attendance=0, grantStart=10, grantCutoff=12, readbackCutoff=13,
               verifyStart=21, cleanupStart=24, cleanupCutoff=27, expiry=35,
               finalCheck=36, closeout=40, end=45)
times = {k: base_time + 60 * v for k, v in minutes.items()}
assert times['verifyStart'] - times['readbackCutoff'] >= 420
assert times['finalCheck'] - times['cleanupCutoff'] >= 420
assert times['end'] - times['attendance'] < c.OFFSETS['BUILD'][-1] == 3480
utc = plan['utc']
window = m['Window'](operation, utc['grantStart'], utc['expiry'])
expected = dict(status='REVIEW_ONLY', decision=None, liveAuthority=False, release='DISABLED',
                source='47dd46b575e32d5940f4c408ea0e011936955428', operation=operation,
                caller=m['prior']['OWNER'], project=m['PROJECT'], **m['PINS'],
                permission=m['PERMISSION'], binding=window.binding(), utc=utc,
                proposedLimits=dict(projectPolicyAdds=1, projectPolicyRemovals=1, policyEvaluations=3,
                                    roleWrites=0, buildTokens=0, uploads=0, builds=0, retries=0,
                                    additionalSpendUSD=0))


def matches(value):
    return (c.canonical(value) == c.canonical(expected)
            and {k: c.timestamp(t) for k, t in value['utc'].items()} == times)


assert matches(plan)
cases = {}
for key, wrong in [('decision', True), ('liveAuthority', 0), ('release', 'ENABLED'),
                   ('caller', old['subject']), ('project', 'projects/other'),
                   ('permission', 'logging.logEntries.create'), ('operation', old['op']),
                   ('projectNumberSha256', '0' * 64), ('accountIdSha256', '1' * 64),
                   ('utc', dict(utc, expiry=utc['end'])),
                   ('proposedLimits', dict(plan['proposedLimits'], builds=1))]:
    assert not matches(dict(plan, **{key: wrong}))
    cases['wrong ' + key] = 'REFUSED'
for field, change in [('members', [m['MEMBER'], 'user:other@example.invalid']),
                      ('role', 'roles/serviceusage.serviceUsageConsumer'),
                      ('condition', {'title': 'bypass', 'expression': 'true'})]:
    assert not matches(dict(plan, binding=dict(plan['binding'], **{field: change})))
    cases['wrong ' + field] = 'REFUSED'


def within(stamp, start, end):
    return times[start] <= stamp < times[end]


def trial():
    rows = old['fixtures']()
    for row, minute in zip(rows, [10, 10, 11, 12, 24, 25, 26]):
        row['time'] = f'2026-12-19T15:{minute:02}:00Z'
        for i, role in enumerate(row['policy']['bindings']):
            if role['role'] == m['ROLE']:
                row['policy']['bindings'][i] = deepcopy(plan['binding'])
    return rows


def cycle(label, rows, want):
    snapshot = deepcopy(rows)
    session = m['Rehearsal'](window, old['pins'])
    actual = session.once(rows)
    assert actual == want and rows == snapshot and session.once(rows) == 'CONSUMED', label
    cases[label] = actual


cycle('exact assignment and removal', trial(), 'SYNTHETIC_ROUND_TRIP')
cycle('lost assignment acknowledgement', trial()[:2], 'GRANT_UNKNOWN')
cycle('lost removal acknowledgement', trial()[:5], 'REMOVAL_UNKNOWN')
rows = trial()
rows[4]['policy']['bindings'].append(dict(role='roles/logging.logWriter', members=[m['MEMBER']]))
rows[4]['policy']['etag'] = 'YWJk'
cycle('intervening Logs Writer grant', rows, 'REMOVAL_REVIEW')
rows = trial()
rows[4]['time'] = utc['expiry']
cycle('no assumed removal at expiry', rows, 'REMOVAL_REVIEW')
rows = trial()
rows[1]['role']['includedPermissions'].append('logging.logEntries.create')
cycle('role expanded during preflight', rows, 'PREFLIGHT_HOLD')
rows = trial()
rows[0]['visibilityVerified'] = False
cycle('partial visibility', rows, 'PREFLIGHT_HOLD')

# Reuse the policy explanation parser. Do not substitute a simulated caller token test.
prior = m['prior']


def explanation(stamp, allowed):
    return dict(accessTuple=prior['access'](old['number'], stamp),
                overallAccessState='CAN_ACCESS' if allowed else 'CANNOT_ACCESS',
                allowPolicyExplanation={'allowAccessState': 'ALLOW_ACCESS_STATE_' +
                                        ('GRANTED' if allowed else 'NOT_GRANTED')},
                denyPolicyExplanation={'denyAccessState': 'DENY_ACCESS_STATE_NOT_DENIED',
                                       'permissionDeniable': True})


def verdict(evidence, rows):
    if len(evidence) != 3:
        return 'INCOMPLETE_RECORD'
    observed = []
    for (start, end), item in zip((('attendance', 'grantStart'), ('verifyStart', 'cleanupStart'),
                                   ('finalCheck', 'closeout')), evidence):
        try:
            stamp = item['accessTuple']['conditionContext']['request']['receiveTime']
            if not within(c.timestamp(stamp), start, end):
                observed.append('UNKNOWN')
                continue
            observed.append(prior['explain'](item, prior['access'](old['number'], stamp)))
        except (KeyError, ValueError, TypeError):
            observed.append('UNKNOWN')
    if observed[0] != 'V3_NO_ALLOW':
        return 'NO_GRANT'
    # A failed intermediate check cannot cancel cleanup of a confirmed owned binding.
    outcome = m['Rehearsal'](window, old['pins']).once(rows)
    if outcome != 'SYNTHETIC_ROUND_TRIP':
        return outcome
    if not all(within(c.timestamp(row['time']), 'cleanupStart', 'cleanupCutoff')
               for row in rows[4:7]):
        return 'CLEANUP_OUTSIDE_WINDOW'
    if observed[-1] != 'V3_NO_ALLOW':
        return 'POST_REMOVAL_UNKNOWN'
    timely = (all(within(c.timestamp(row['time']), 'grantStart', 'grantCutoff')
                  for row in rows[:2])
              and within(c.timestamp(rows[3]['time']), 'grantStart', 'readbackCutoff'))
    return 'CLEANED_POLICY_ONLY' if timely and observed[1] == 'V3_ALLOW' else 'CLEANED_UNCONFIRMED'


sequence = [explanation(utc[k], k == 'verifyStart') for k in ('attendance', 'verifyStart', 'finalCheck')]
for label, step, change, expected_result in [
        ('policy sequence only', 1, sequence[1], 'CLEANED_POLICY_ONLY'),
        ('missing baseline', 0, {}, 'NO_GRANT'),
        ('already allowed', 0, explanation(utc['attendance'], True), 'NO_GRANT'),
        ('missing intermediate', 1, {}, 'CLEANED_UNCONFIRMED'),
        ('late intermediate', 1, explanation(utc['expiry'], True), 'CLEANED_UNCONFIRMED'),
        ('not propagated', 1, explanation(utc['verifyStart'], False), 'CLEANED_UNCONFIRMED'),
        ('missing final evidence', 2, {}, 'POST_REMOVAL_UNKNOWN'),
        ('residual access', 2, explanation(utc['finalCheck'], True), 'POST_REMOVAL_UNKNOWN')]:
    values = deepcopy(sequence)
    values[step] = change
    assert verdict(values, trial()) == expected_result
    cases[label] = expected_result

for i, key, result in [(3, 'readbackCutoff', 'CLEANED_UNCONFIRMED'),
                       (4, 'verifyStart', 'CLEANUP_OUTSIDE_WINDOW'),
                       (6, 'cleanupCutoff', 'CLEANUP_OUTSIDE_WINDOW')]:
    rows = trial()
    rows[i]['time'] = utc[key]
    assert verdict(sequence, rows) == result
    cases['late ' + key] = result

for field, value in [('principal', old['subject'] + '.invalid'),
                     ('permission', 'logging.logEntries.create'),
                     ('fullResourceName', '//cloudresourcemanager.googleapis.com/projects/other')]:
    wrong = deepcopy(sequence)
    wrong[1]['accessTuple'][field] = value
    assert verdict(wrong, trial()) == 'CLEANED_UNCONFIRMED'
    cases['wrong evaluation ' + field] = 'CLEANED_UNCONFIRMED'

for label, start, end in [('add', 'grantStart', 'grantCutoff'),
                          ('read', 'verifyStart', 'cleanupStart'),
                          ('remove', 'cleanupStart', 'cleanupCutoff'),
                          ('final', 'finalCheck', 'closeout')]:
    lo, hi = times[start], times[end]
    assert [within(t, start, end) for t in (lo - 1, lo, hi - 1, hi)] == [False, True, True, False]
    cases[label + ' boundaries'] = 'HALF_OPEN'
print(json.dumps(dict(cases=cases, total=len(cases), sourceSha256=sha256(raw).hexdigest(),
                      checkerSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                      buildSeconds=c.OFFSETS['BUILD'][-1], attendedSeconds=int(times['end'] - base_time),
                      conditionSeconds=int(times['expiry'] - times['grantStart']),
                      liveAuthority=False, release='DISABLED'), sort_keys=True, indent=2))
