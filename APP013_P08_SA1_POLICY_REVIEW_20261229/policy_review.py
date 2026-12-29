"""Interpret policy evidence after the attended operator's one-use decision.

The only CLI mode is historical status. It cannot start or authorize a read.
"""

from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'APP013_P08_SA1_COORDINATED_20261219')]

import connected_operator as op
import integrated_records
import policy_explanation as explanation
import policy_compatibility as compatibility
import policy_qualification as qualification
import policy_source
from connected_operator import NS, a, decision, digest, h, need

REVIEW = '7a1129481a1dc6f5e64a5e97401395fb52bce408'
STOPPED = '87036bade58ef615908f09b3207d6f91576ca93e'
SESSION = '694f3b39-1529-4bcd-a682-3648bedfe247'
# The public section card at this revision records a separate, one-use read.
COMPATIBILITY = '1483e36ab4003a8eede4a07d6812aec391d321d4'
ENDPOINT = 'https://policytroubleshooter.googleapis.com/v3beta/iam:troubleshoot'
TIMEOUT = 8
OBSERVATION = 'e0e47c0ce0af55e74aed712370033d400c04d21c'
EVIDENCE = HERE/'compatibility_20261229T143032Z.json'


def historical():
    """Check the fixed, uncompleted decision against the immutable qualification."""
    records = a.Records(REVIEW)
    need(COMPATIBILITY in records.line and STOPPED in records.line
         and records.line.index(COMPATIBILITY) < records.line.index(STOPPED), 'MISSING_COMPATIBILITY_HISTORY')
    op.sources._suffix(a.HERE.parent, REVIEW, STOPPED)
    path = a.filename(SESSION, 'SESSION', 'REVIEW')
    session = h._object(a.git('show', STOPPED+':'+path))
    packet = integrated_records.packet(records, session, 'policy')
    need(packet['session'] == SESSION and packet['stages'][-1]['decision']['commit'] == STOPPED,
         'HISTORICAL_SESSION')
    inputs = a.load_inputs()
    proof = qualification._verified(records, packet, inputs)

    # The new standalone observation is on the focused line, after the closed
    # attempt. Never use it as a session result or join it to that qualification.
    path = EVIDENCE.relative_to(HERE.parent).as_posix()
    ref = dict(commit=OBSERVATION, path=path, sha256=compatibility.EVIDENCE_SHA256)
    raw = records.read(ref, path, compatibility.GOVERNANCE)
    need(a.git('rev-parse', OBSERVATION+'^').decode().strip() == compatibility.GOVERNANCE,
         'COMPATIBILITY_PARENT')
    backend_line = op.sources._git(a.prior.native.BACKEND, 'rev-list', '--first-parent', 'HEAD')
    need(compatibility.BACKEND.encode() in backend_line.splitlines(), 'COMPATIBILITY_BACKEND')
    latest = compatibility.verify(raw, inputs)
    need(latest['endpoint'] == ENDPOINT and latest['elapsedMs'] < TIMEOUT*1000, 'COMPATIBILITY_REQUEST')
    need(a.git('rev-parse', 'HEAD').decode().strip() == records.head, 'HEAD_DRIFT')
    return proof, latest


def report(proof, latest):
    counts = proof['counts']
    return (
        'Signmons CallDesk | December 29, 2026 | Historical evidence only\n\n'
        'Latest compatibility check at 9:30:32 a.m. Eastern\n'
        f"Google returned HTTP {latest['httpStatus']} in {latest['elapsedMs']} ms. "
        f"The reader accepted the {latest['denyResources']} deny list.\n"
        f"Google reported no allow grant for {latest['permission']} on the Build account.\n"
        'No deny policy or principal access boundary blocked the permission.\n\n'
        'What this means for the Build\n'
        'The finding matches the prerequisite for the planned temporary SignmonsBuildQuotaUse binding.\n'
        'No access changed. Do not recreate the role or grant permanent access.\n'
        'The live operator still needs a fresh in-session policy and cleanup check, then a separate Build decision.\n'
        'Do not repeat this standalone check. Current access is unknown.\n\n'
        'Stopped session\n'
        f"Owner cleanup access passed at {proof['completedAt']} ({proof['total']} permissions).\n"
        f"Project {counts['project']}   Storage {counts['bucket']}   "
        f"Repository {counts['repository']}   Identity {counts['identity']}\n"
        f"Qualification files were removed at {proof['cleanupAt']}.\n"
        'The session ended without a policy result. No Build decision. This session cannot be resumed.\n\n'
        'Separate compatibility check at 9:02:43 a.m. Eastern (1483e36)\n'
        'Google reported no allow grant for the Build account to use Signmons project quota.\n'
        'Google reported no denial and no enforced access boundary. The checker rejected the deny details.\n'
        'The earlier list format was not saved.\n'
        'No input needed. None of these records can authorize a Build.'
    )


@dataclass(frozen=True)
class Query:
    """One bounded read. Only the access tuple belongs in the request body."""
    when: str
    binding: str
    qualification: str
    fields: str = explanation.FIELDS
    endpoint: str = ENDPOINT
    timeout_seconds: int = TIMEOUT

    def body(self):
        context = dict(request=dict(receiveTime=self.when))
        return dict(accessTuple=dict(explanation.TARGET, conditionContext=context))


def _sample(task, previous):
    wall, mono = decision._sample()
    window = task['window']
    a.clock.evaluate('policy', window, window['recorded'], task['recordedNs'], 'forward', wall, mono)
    need(wall >= previous[0] and mono >= previous[1], 'CLOCK_REVERSED')
    left = min(window['stop']*NS-wall, task['binding']['expiresNs']-mono) - decision.RESERVE*NS
    need(left > 0, 'PUBLICATION_RESERVE')
    return (wall, mono), left


def _evidence(operator, task):
    history = operator.history
    history.verify()
    a.exact(op.s._task(history, history.packet('policy'), operator.inputs), task, 'REPLAY')
    proof = qualification.summary(history, operator.inputs)
    b, w = task['binding'], task['window']
    route = op.s.records.access.route(b, w, task['plan'], 'forward', None, packet=task['packet'])
    request = route.args[0]['request']
    # The reviewed IAM binding uses a typed member. The API takes the bare email.
    need(request['principal'] == 'serviceAccount:'+explanation.TARGET['principal']
         and request['resource'] == explanation.TARGET['fullResourceName']
         and request['permission'] == explanation.TARGET['permission'], 'TARGET')
    need(proof['qualificationSha256'] == request['qualificationSha256'], 'QUALIFICATION')
    return proof


def _claim(folder, task, key):
    # Match supervised_records._inspect. Authenticate the same bytes we time.
    with h._directory(folder) as fd:
        raw = h._read(fd, 'FORWARD')
        op.supervisor._sealed(folder, task['binding'], key, task['window'])
        need(h._read(fd, 'FORWARD') == raw, 'CLAIM_DRIFT')
    mono, wall = h._object(raw[32:])['clock']
    return digest(raw), (wall, mono)


def _disposable(history, base):
    need(type(history) is op.History and history.root.parent == op.TMP
         and history.root.name.startswith('signmons-connected-') and history.root.resolve() == history.root
         and base.parent == op.TMP and base.name.startswith('signmons-connection-test-')
         and base.resolve() == base, 'DISPOSABLE_ONLY')


def assess(operator, task, simulate, *, diagnostics=None):
    """A test may supply a response only for a fresh disposable session."""
    _disposable(operator.history, operator.base)
    need(callable(simulate), 'OBSERVATION_UNAVAILABLE')
    return _observe(operator, task, simulate, diagnostics)


def observe(operator, task):
    """No source selection, saved verdict or questionnaire on the attended path."""
    if operator.base != op.TMP:
        _disposable(operator.history, operator.base)
        operator.diagnostics = {}
        return assess(operator, task, operator.policy_source, diagnostics=operator.diagnostics)
    return _observe(operator, task, None, None)


def _observe(operator, task, simulate, diagnostics):
    need(diagnostics is None or (type(diagnostics) is dict and not diagnostics), 'DIAGNOSTICS')
    history, base = operator.history, operator.base
    if simulate is None:
        need(type(operator) is op.Operator and type(history) is op.History
             and history.root == op.FOCUSED and base == op.TMP, 'OPERATIONAL_ROOT')
        op.gate.match(operator.session, task, operator.key)
        need(op.gate.allowed(op.Operator._policy.__code__), 'DISPATCH_DISABLED')
    else:
        _disposable(history, base)
    b, w = task['binding'], task['window']
    need(b['name'] == 'policy' and operator.folder == base/('signmons-attended-'+history.sid),
         'POLICY_ONLY')
    proof = _evidence(operator, task)
    initial, _ = _sample(task, (w['recorded']*NS, task['recordedNs']))
    folder = operator.folder/b['operationId']
    h.identity(folder.parent)
    folder.mkdir(mode=0o700)
    claim = h.reserve(folder, b, operator.key)
    need(claim['bindingSha256'] == digest(b), 'CLAIM_DRIFT')
    sealed, claimed = _claim(folder, task, operator.key)
    need(all(now >= then for now, then in zip(claimed, initial)), 'CLAIM_CLOCK')
    started, left = _sample(task, claimed)
    # A whole-second context and result must both be at or after the claim.
    if started[0] % NS:
        delay = NS - started[0] % NS
        need(left > delay + TIMEOUT*NS, 'READ_BUDGET')
        decision.time.sleep(delay/NS)
        rounded, left = _sample(task, started)
        need(rounded[0]//NS > started[0]//NS, 'CLOCK')
        started = rounded
    need(left > TIMEOUT*NS, 'READ_BUDGET')
    need(started[0]//NS*NS >= claimed[0], 'OBSERVATION_BEFORE_CLAIM')
    query = Query(a.stamp(started[0]//NS), digest(b), proof['qualificationSha256'])
    original = digest(task)
    try:
        if simulate is None:
            status, raw = policy_source.read(operator, task, query)
        else:
            status, raw = simulate(query)
    except Exception:
        raise ValueError('OBSERVATION_UNAVAILABLE') from None
    try:
        finished, _ = _sample(task, started)
        need(max(now-then for now, then in zip(finished, started)) < TIMEOUT*NS, 'READ_TIMEOUT')
        need(type(status) is int and status == 200, 'READ_FAILED')
        need(digest(task) == original, 'TASK_DRIFT')
        findings, shape = explanation.parse_with_detail(raw, when=query.when)
    except explanation.DenyDetailsError as error:
        if diagnostics is not None:
            diagnostics['denyResources'] = error.shape
        raise
    finally:
        del raw
    need(digest(task) == original, 'TASK_DRIFT')
    need(_claim(folder, task, operator.key) == (sealed, claimed), 'CLAIM_DRIFT')
    a.exact(_evidence(operator, task), proof, 'EVIDENCE_DRIFT')
    _sample(task, finished)
    if diagnostics is not None:
        diagnostics['denyResources'] = shape
    return dict(findings, cleanupAuthorityReviewed=True), a.stamp(finished[0]//NS)


class DisposableOperator(op.Operator):
    """Run the policy stage automatically in a disposable operator fixture.

    Only the synthetic worker supplies observations. This class inherits the
    disabled dispatch gate and has no provider, prompt or fallback reader.
    """
    def __init__(self, history, session, inputs, base):
        # The parent publishes a session record during initialization.
        _disposable(history, base)
        super().__init__(history, session, inputs, base)

    def policy_source(self, query):
        raise ValueError('OBSERVATION_UNAVAILABLE')


def main(args):
    if args != ['--status']:
        print('Only --status is available. No session can start.')
        return 2
    try:
        print(report(*historical()))
    except (ValueError, KeyError, OSError, TypeError, IndexError, subprocess.SubprocessError):
        print('Stopped. The saved evidence could not be verified. No session started.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
