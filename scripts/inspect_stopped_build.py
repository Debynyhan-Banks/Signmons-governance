"""Offline comparison for the stopped Dec 30 Build. No dispatch or receipt writer.

Run with python3 -IB from the paired recovery checkouts. The default reads
only local evidence. --stdin also compares one previously saved JSON response.
--preview-query shows the corrected history search without sending a request.
"""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from uuid import UUID

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path[:0] = [str(TOOLS), str(ROOT / 'APP013_P08_SA1_COORDINATED_20261219')]
import attended_operator as records
import attended_recovery as history
import build_observation
import build_reserve
import cloud_build_observation as cloud
import integrated_records
import recovery_evidence
import reviewed_sources
from review_controls import digest, need

REVIEW = 'd1a035122867fee097902cc756d01b37165786d1'
STOP = 'b17d73e7f0fd8ea8f95f7e7e0be5bdf7d94eb494'
LIMIT = 131072
# These are call reservations, never confirmation of dispatch or a response.
TAIL = """reconcile bucket_policy bucket_remove bucket_policy repository_policy
repository_remove repository_policy project_policy quota_account quota_role project_remove
project_policy quota_account quota_role owner owner_token cache reconcile bucket_policy
repository_policy project_policy quota_account quota_role""".split()


def local_case():
    sid = reviewed_sources._suffix(ROOT, REVIEW, STOP, count=10)
    session = json.loads((ROOT / records.filename(sid, 'SESSION', 'REVIEW')).read_bytes())
    chain = records.Records(REVIEW)
    packet = integrated_records.packet(chain, session, 'BUILD')
    inputs = records.load_inputs()
    binding, window, _, plan = records.resolve(chain, packet, inputs)
    need(binding['decisionCommit'] == STOP and chain.head == records.git('rev-parse', 'HEAD').decode().strip(),
         'CHANGED_HISTORY')
    # load_inputs checked the staged source manifest and disabled release binding.
    # Only the unbound, pure owned() method is used. Never instantiate an operation.
    stage = inputs[3].c.HERE
    sys.path.insert(0, str(stage))
    try:
        import build
        need(Path(build.__file__).resolve() == stage / 'build.py', 'WORKER')
    finally:
        sys.path.pop(0)
    return SimpleNamespace(session=str(UUID(sid)), plan=plan, window=window, worker=build)


def reservation(case, name, cleanup, variables):
    return digest(dict(operationId=case.plan['operationId'], planSha256=digest(case.plan),
                       name=name, kind=case.plan['inventory'][name]['kind'],
                       variablesSha256=digest(variables), cleanup=cleanup))


def inventory(case):
    """Read only the two existing inventories. The process key is gone."""
    op = case.plan['operationId']
    root = Path('/private/tmp') / ('signmons-attended-' + case.session)
    work = Path('/private/tmp') / ('signmons-sa1-build-' + op)
    with history._directory(root) as parent, history._directory(root / op) as folder:
        def load(phase):
            raw = history._read(folder, phase)
            need(raw[:32] == history._read(parent, 'claimed-' + op + '-' + phase), 'CLAIM')
            ledger = history._object(raw[32:])['ledger']
            need(ledger['path'] == digest(str(work)), 'LOCATION')
            return ledger['files']

        first, last = load(history.CLOSE), load(history.PURGE)
        need(first == load(history.CLOSE + '.ready') and last == load(history.PURGE + '.ready')
             and first.items() <= last.items(), 'INVENTORY')
        proof = digest(dict(operationId=op, planSha256=digest(case.plan)))
        need(first['attempt.json'] == last['independent-attempt.json'] == proof, 'ATTEMPT')
        for files, count in ((first, 57), (last, 66)):
            need({k for k in files if k.startswith('call-')} ==
                 {f'call-{n:04}.json' for n in range(1, count+1)}, 'COUNT')
        calls = [last[f'call-{n:04}.json'] for n in range(1, 67)]
        permissions = iter(('project', 'bucket', 'repository', 'identity', 'repository', 'project'))
        prefix = [reservation(case, name, False, {'kind': next(permissions)}
                              if name.endswith('_permissions') else {})
                  for name in recovery_evidence.SUBMIT[:40]]
        need(calls[:40] == prefix and calls[43:] == [reservation(case, n, True, {}) for n in TAIL],
             'ORDER')
        return calls[40:43]


def historical_reader(case, row, generation, end):
    view = SimpleNamespace(p=case.plan, j=dict(generation=generation, buildId=None),
                           times=dict(start=case.window['start'], workEnd=end))
    try:
        case.worker.Build.owned(view, build_observation._response(row))
        return 'ACCEPTED_FIELDS'
    except ValueError as exc:
        reason = str(exc)
        return reason if reason in {
            'BUILD_RESPONSE', 'BUILD_POOL', 'BUILD_ARTIFACTS', 'BUILD_POLL_ID',
            'BUILD_OUTPUT_PINS', 'BUILD_OPTIONS', 'BUILD_STEPS', 'BUILD_UNREQUESTED_CONFIGURATION',
            'BUILD_CREATE_TIME', 'BUILD_FOREIGN_ID', 'BUILD_STATUS'
        } else 'REJECTED'


def compare(case, calls, raw):
    try:
        payload = case.worker.c.strict_json(raw, limit=LIMIT)
        # Keep a rejected query distinct from a successful search with no rows.
        # Neither is evidence of what happened to the submitted Build.
        if type(payload) is dict and set(payload) == {'error'}:
            error = payload['error']
            code = error.get('code') if type(error) is dict else None
            if type(code) is int and 400 <= code <= 599:
                return dict(identity='API_ERROR', httpStatus=code, status='UNKNOWN', failedStep='UNKNOWN')
        if type(payload) is dict and not set(payload) - {'builds', 'nextPageToken'}:
            if payload.get('builds', []) == [] and payload.get('nextPageToken', '') == '':
                return dict(identity='NO_ROWS', status='UNKNOWN', failedStep='UNKNOWN')
        row = cloud.select_build(payload)
    except ValueError as exc:
        # Keep known shape errors distinct without printing a provider error or field.
        reason = str(exc)
        allowed = {'INVALID_BUILD', 'INVALID_ENVELOPE', 'CONFLICTING_ENVELOPE', 'AMBIGUOUS_LIST',
                   'INVALID_OPERATION', 'CONFLICTING_RESULT', 'JSON_INVALID', 'JSON_SIZE'}
        return dict(identity=reason if reason in allowed else 'INVALID_OBSERVATION',
                    status='UNKNOWN', failedStep='UNKNOWN')
    w = case.window
    result = cloud.observe(row, case.plan['operationId'], case.plan['resources']['resolvedInputs']['builder'],
                           w['start'], w['workEnd'])
    if result['identity'] != 'MATCH':
        return result
    generation = row['source']['storageSource']['generation']
    expected = [reservation(case, name, False, dict(generation=generation))
                for name in ('source', 'principal_source', 'submit')]
    result['generationReservations'] = ('UNAVAILABLE' if calls is None else
                                        'MATCH' if calls == expected else 'MISMATCH')
    if calls != expected:
        result.update(status='UNKNOWN', failedStep='UNKNOWN')
        return result
    if 'metadata' in payload:
        # Build.observe checks the operation name *after* owned() but before saving its ID.
        # No such envelope exists in a history row, even for the same Build.
        pattern = r'projects/(signmons|[0-9]+)/locations/global/operations/[A-Za-z0-9_-]+'
        result['submitName'] = ('ACCEPTED' if case.worker.c.matches(pattern, payload['name'])
                                else 'BUILD_OPERATION_NAME')
    result['primaryReader'] = historical_reader(case, row, generation, build_reserve.limits(w['origin'])['workEnd'])
    result['closeoutReader'] = historical_reader(case, row, generation, w['workEnd'])
    return result


def main(args, stream):
    report = dict(release='DISABLED', retryAllowed=False, cloudOutcome='UNKNOWN',
                  registryDigest='UNVERIFIED', cleanup='UNVERIFIED', cost='UNKNOWN')
    code = 0
    try:
        need(args in ([], ['--stdin'], ['--preview-query']), 'USAGE')
        case = local_case()
        report['record'] = 'FOUR_STAGES_THEN_BUILD_DECISION'
        try:
            calls = inventory(case)
            report['reservations'] = dict(primary=57, independent=9, searches=[44, 61],
                                          identifiedStatusPolls=0, identifiedRegistryReads=0)
        except (OSError, KeyError, TypeError, ValueError, RecursionError):
            calls = None
            report['reservations'] = 'UNVERIFIED'
            code = 2
        if args == ['--stdin']:
            report['savedObservation'] = compare(case, calls, stream.read(LIMIT+1))
            observed = report['savedObservation']
            if observed.get('generationReservations') != 'MATCH' or observed['status'] == 'UNKNOWN':
                code = 2
        else:
            report['savedObservation'] = 'NOT_SUPPLIED'
            if args == ['--preview-query'] and calls is not None:
                query = cloud.history_query(case.plan['operationId'], case.window['start'], case.window['workEnd'])
                report['preview'] = dict(method='GET', url=query, requestsSent=0)
    except Exception:
        # A malformed observation or missing local prerequisite must never echo input.
        report['error'] = 'INVALID_OBSERVATION' if 'record' in report else 'CHECK_LOCAL_EVIDENCE_OR_USAGE'
        code = 2
    print(json.dumps(report, sort_keys=True, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:], sys.stdin.buffer))
