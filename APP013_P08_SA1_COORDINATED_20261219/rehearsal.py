"""Signmons APP-013. Relative timing and proof-only Build port. Never a live operator."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import sys

if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv) != 1:
    raise RuntimeError('Use python3 -I -B rehearsal.py')

here = Path(__file__).resolve().parent
gov = here.parent
review = gov / 'APP013_P08_SA1_QUOTA_REMEDY_20261219'
prior = gov / 'APP013_P08_LOCAL_RECOVERY_20261219/build.py.txt'
sa = gov.parent / 'signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129'
pins = {
    review / 'ROLE_CREATED.md': 'ebe04c7b091ad14d8968ef5bcbaf6c87a617ff0194983dcdffbec5cf6cf16fb0',
    review / 'ASSIGNMENT_PLAN.md': '14df07697e4b33263bafecbe49be33c049aff83a761be21e5f7c61a412921f28',
    review / 'remedy.py': '9f3cb7a9a69b1f539f767605478ec75a7804650dd656e09bd89d73879a1ad849',
    prior: 'ba351f0d4b6d39656b5b614d111d4c4849140fafd70005445cdfc7fba172752e',
    sa / 'test_release.py': 'a562a71edc5f6ababcab08a4a020ae6b95f8ac6eaf00a5965ab03d3a2dfc37e3',
    sa / 'artifact.py': '7a0871128d927540179f480f2c3a759ff6ecfaa695332bc0b8efd95598e65933',
    sa / 'launch.py': 'a0a42ed1269ee20a048085cd9ed19521769af7980b7c9a33dbb0030bc7ca7e09',
    sa / 'qualification.py': 'd01f1cd3b79db610a73473c67448ec76520e85873aaf49902deb266be3f800af',
}
for path, digest in pins.items():
    assert not path.is_symlink() and sha256(path.read_bytes()).hexdigest() == digest
model = runpy.run_path(str(review / 'remedy.py'))
# The pinned comparison installs its offline audit hook and uses only synthetic Ports.
capture = io.StringIO()
with redirect_stdout(capture):
    previous = runpy.run_path(str(prior))
cache, comparison = [json.loads(line) for line in capture.getvalue().splitlines()]
fixture = previous['fixture']
c = fixture.c
assert c.strict_json((sa / 'release-binding.json').read_bytes()) == c.DISABLED
assert comparison['build']['original']['missing-quota'][:2] == [1, 0]
assert comparison['build']['earlier']['missing-quota'][:2] == [0, 0]
assert cache['syntheticCache']['equal'][0] == 'CACHED_TOKEN_EXPIRED'

# Seconds from an unspecified start. No wall clock, date, decision or grant ID.
def timeline(renew=300, qualify=1980, build=3420, expiry=6960):
    q = dict(zip(c.WINDOW_KEYS, (qualify + x for x in c.OFFSETS['BUILD_QUALIFY'])))
    b = dict(zip(c.WINDOW_KEYS, (build + x for x in c.OFFSETS['BUILD'])))
    c.need(240 < renew and renew + 1320 + 360 <= qualify, 'RENEWAL')
    c.need(q['purgeEnd'] + 300 <= build and b['purgeEnd'] <= qualify + 7200, 'QUALIFICATION')
    c.need(b['purgeEnd'] < expiry <= min(7200, renew + 7200), 'EXPIRY')
    c.need(b['purgeEnd'] + 300 <= 7200, 'FINAL_REVIEW')
    return dict(credentialPurge=240, renewalStart=renew, renewalPurge=renew + 1320,
                qualification=q, build=b, quotaExpiry=b['purgeEnd'],
                impersonationExpiry=expiry, end=7200)


times = timeline()
assert times['build']['purgeEnd'] == 6900
refusals = {}
for test, args in [('no decision gap', dict(renew=240)), ('early qualification', dict(qualify=1979)),
                   ('early Build', dict(build=3359)), ('late Build', dict(build=3421)),
                   ('equal expiry', dict(expiry=6900)), ('beyond attendance', dict(expiry=7201))]:
    try:
        timeline(**args)
    except c.Stop as error:
        refusals[test] = str(error)
    else:
        raise AssertionError(test)

# Alternative timing arithmetic only. No change to the real five-second polling loop.
work_after_cutoff = times['build']['workEnd'] - times['build']['cutoff']
queue_and_run = 120 + 1200
assert 168 * 5 < queue_and_run
# Start with the first observation at submission. Budget the 167 gaps between 168 reads.
proposed_span = 167 * 8
assert queue_and_run < proposed_span < work_after_cutoff
poll_model = dict(currentFastPathSeconds=168 * 5, queueAndRunSeconds=queue_and_run,
                  proposedLastPollOffset=proposed_span,
                  remainingSecondsAtLatestSubmission=work_after_cutoff - proposed_span)
for terminal in (0, 120, 840, 1200, 1320):
    assert next(t for t in range(0, proposed_span + 1, 8) if t >= terminal) <= proposed_span

member, writer = model['MEMBER'], 'roles/logging.logWriter'
assert fixture.t.GRANTS[-1] == ('project', writer) and member == fixture.t.MEMBER
# Only the previous suite's synthetic time and operation ID can enter this binding.
window = model['Window'](fixture.OP, fixture.iso(fixture.NOW), fixture.iso(fixture.NOW + 3480))
binding = window.binding()
normalize = model['policy_state']
same = model['same_update']
other = 'serviceAccount:other@example.invalid'


def writer_row(policy):
    rows = [row for row in policy['bindings'] if row['role'] == writer and 'condition' not in row]
    c.need(len(rows) <= 1, 'WRITER_COLLISION')
    return rows[0] if rows else None


def add_pair(current, fresh):
    base = normalize(current)
    c.need(base == normalize(fresh), 'PREWRITE_DRIFT')
    c.need(fixture.b.policy_membership(base, writer) == 'ABSENT', 'WRITER_EXISTS')
    updated = model['delta'](base, deepcopy(binding))
    row = writer_row(updated)
    if row is None:
        updated['bindings'].append(dict(role=writer, members=[member]))
    else:
        row['members'].append(member)
    return normalize(updated)


def remove_pair(current, owned, original):
    c.need(owned is not None and normalize(current) == owned, 'OWNERSHIP')
    result = deepcopy(owned)
    result['bindings'].remove(binding)
    row = writer_row(result)
    c.need(row and member in row['members'], 'WRITER_MISSING')
    row['members'].remove(member)
    if not row['members']:
        result['bindings'].remove(row)
    c.need(normalize(result) == normalize(dict(original, version=3, etag=current['etag'])), 'INVERSE')
    return result


class Joint(fixture.Ports):
    """One simulated policy per project. The real transport is never instantiated."""
    def __init__(self, f, case):
        super().__init__(f.p, f.archive)
        self.case = case
        self.f = f
        self.original = dict(version=3, etag='YWJj', bindings=[
            dict(role=writer, members=[other]),
            dict(role='roles/logging.viewer', members=[other], condition=dict(
                title='preserve', expression="request.time < timestamp('2025-01-01T00:00:00Z')"))],
            auditConfigs=[dict(service='allServices', auditLogConfigs=[dict(logType='ADMIN_READ')])])
        if case == 'no writer row':
            self.original = dict(version=1, etag='YWJj', bindings=[])
        if case == 'preexisting quota':
            self.original['bindings'].append(deepcopy(binding))
        self.policy = deepcopy(self.original)
        self.owned = None
        self.final = None
        self.writes = []
        self.checked = False
        self.readbacks = 0

    def update(self, wanted, action, tag):
        before = self.policy
        c.need(wanted['etag'] == before['etag'], 'ETAG')
        self.writes.append(action)
        self.policy = normalize(dict(wanted, etag=tag))
        if self.case == 'lost ' + action:
            raise TimeoutError
        ack = deepcopy(self.policy)
        if self.case == 'altered ' + action:
            ack['auditConfigs'] = []
        same(before, wanted, ack)
        c.need(ack == normalize(self.policy), 'ACK_READBACK')
        return ack

    def call(self, name, variables, deadline, cleanup):
        if name not in ('project_policy', 'project_add', 'project_remove'):
            if name == 'upload':
                assert self.checked and self.owned == normalize(self.policy)
            value = super().call(name, variables, deadline, cleanup)
            if name == 'principal_permissions' and variables['kind'] == 'project':
                if self.case == 'missing quota':
                    return {'permissions': ['logging.logEntries.create']}
                if self.case == 'empty response':
                    return {}
                if self.case == 'stale token':
                    self.f.pause(541)
                c.need(self.owned == normalize(self.policy) and binding in self.policy['bindings']
                       and self.f.now < c.timestamp(window.end), 'GRANT')
                self.checked = True
            return value
        self.calls.append((name, cleanup))
        if name == 'project_policy':
            if self.owned is None and not cleanup:
                add_pair(self.policy, self.policy)
            if cleanup and self.owned and not self.final and self.case == 'concurrent edit':
                self.policy['etag'] = 'YWJk'
                self.policy['bindings'].append(dict(role='roles/viewer', members=[other]))
            if cleanup and self.final and self.case == 'late quota':
                if binding not in self.policy['bindings']:
                    self.policy['bindings'].append(deepcopy(binding))
            if cleanup and self.final and self.case == 'independent drift' and self.readbacks:
                self.policy['etag'] = 'YWJk'
            if self.final and cleanup:
                self.readbacks += 1
            if self.owned and not self.final:
                c.need(normalize(self.policy) == self.owned, 'GRANT_DRIFT')
            if self.final:
                c.need(normalize(self.policy) == self.final, 'REMOVAL_DRIFT')
            return deepcopy(self.policy)
        if name == 'project_add':
            fresh = deepcopy(self.policy)
            if self.case == 'fresh etag drift':
                fresh['etag'] = 'YWJk'
            target = add_pair(self.original, fresh)
            self.owned = self.update(target, 'grant', 'ZGVm')
        else:
            target = remove_pair(self.policy, self.owned, self.original)
            self.final = self.update(target, 'removal', 'Z2hp')
        return {}


def exercise(case):
    f = fixture.BuildTests()
    f.setUp()
    try:
        assert f.p['execution'] == 'PROOF_ONLY' and f.p['decision'] is None
        p = Joint(f, case)
        if case == 'owner short':
            p.overrides['cache'] = {'horizonVerified': False}
        if case in ('upload', 'submit'):
            p.fail = (case, False)
        if case == 'long running':
            p.overrides['poll'] = p.build('WORKING')

        def driver(mode):
            return previous['EarlierChecks'](f.p, p, f.root, clock=lambda: f.now,
                                              monotonic=lambda: f.elapsed, pause=f.pause, mode=mode)

        first = driver('run').run()
        p.overrides.clear()
        final = driver('closeout').closeout()
        calls = [n for n, _ in p.calls]
        uploads, submissions = calls.count('upload'), calls.count('submit')
        assert uploads <= 1 and submissions <= uploads and calls.count('build_token') <= 1
        assert p.writes in ([], ['grant'], ['grant', 'removal'])
        assert not p.members['bucket'] and not p.members['repository']
        if uploads:
            assert calls.count('principal_permissions') == 2
            assert max(i for i, name in enumerate(calls) if name == 'principal_permissions') < calls.index('upload')
        if case in ('success', 'no writer row'):
            assert first['status'] == 'BUILD_AWAITING_INDEPENDENT' and final['status'] == 'BUILT'
            assert final['grantsAbsent'] and final['sourceVerified'] and final['registryDigestVerified']
            assert submissions == 1 and p.writes == ['grant', 'removal']
        else:
            assert final['status'] == 'BUILD_UNCONFIRMED', (case, final['status'])
        if case in ('owner short', 'preexisting quota', 'fresh etag drift', 'lost grant',
                    'altered grant', 'missing quota', 'empty response', 'stale token'):
            assert uploads == 0
        if case in ('owner short', 'preexisting quota', 'fresh etag drift'):
            assert not p.writes
        if case in ('lost grant', 'altered grant', 'concurrent edit'):
            assert p.writes == ['grant'] and binding in p.policy['bindings']
        if case in ('lost removal', 'altered removal', 'late quota'):
            assert p.writes == ['grant', 'removal'] and final['residuals']
        if case == 'independent drift':
            assert first['status'] == 'BUILD_AWAITING_INDEPENDENT'
            assert final['cleanup']['project'] == 'UNKNOWN'
        if case == 'long running':
            assert p.calls.count(('poll', False)) == 168 and f.elapsed >= 420 + 168 * 5
            assert calls.count('cancel') == 1 and submissions == 1
        if case in ('submit', 'upload'):
            assert uploads == 1 and submissions == int(case == 'submit')
        if p.final and case != 'late quota':
            assert p.final == normalize(dict(p.original, version=3, etag='Z2hp'))
            expected_tag = 'YWJk' if case == 'independent drift' else 'Z2hp'
            assert normalize(p.policy) == dict(p.final, etag=expected_tag)
        try:
            driver('run').run()
        except FileExistsError:
            assert f.elapsed < c.OFFSETS['BUILD'][1]
        except c.Stop as error:
            assert str(error) == 'BUILD_START_CUTOFF' and f.elapsed >= c.OFFSETS['BUILD'][1]
        else:
            raise AssertionError('duplicate run')
        assert len(calls) == len(p.calls)
        return dict(projectWrites=len(p.writes), uploads=uploads, submissions=submissions,
                    cancels=calls.count('cancel'), projectCleanup=final['cleanup']['project'],
                    outcome=final['status'])
    finally:
        f.doCleanups()


cases = ('success', 'no writer row', 'owner short', 'preexisting quota', 'fresh etag drift',
         'lost grant', 'altered grant', 'missing quota', 'empty response', 'stale token',
         'upload', 'submit', 'long running', 'concurrent edit', 'lost removal', 'altered removal', 'late quota',
         'independent drift')
print(json.dumps(dict(start=None, decision=None, liveAuthority=False, approvedSpendUsd=0,
                      release='DISABLED', relativeSeconds=times, rejectedSchedules=refusals,
                      pollingArithmetic=poll_model,
                      syntheticCases={case: exercise(case) for case in cases},
                      sourceSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                      previousCacheCases=len(cache['syntheticCache']),
                      previousBuildCases=sum(map(len, comparison['build'].values()))),
                 sort_keys=True, indent=2))
