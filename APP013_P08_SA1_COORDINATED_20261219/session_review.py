"""Review the corrected SA1 package offline. Never issue an operation or save a plan."""
import datetime as dt
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Run python3 -I -B with assertions')
HERE = Path(__file__).resolve().parent
G = HERE.parent
B = G.parent / 'signmons-backend-r08-recovery'
BASE = '3b54643d07e55412a827a0caa41015a46cf47fd8'
SOURCE = '6f77aee3afcfe03180ffff0c72667a548a9e9d85'
TOOL = B / 'evidence/APP-013/p08-sa1-release-local-20261129'


def audit(event, args):
    if event.startswith('socket.') or event in ('os.system', 'os.exec', 'os.posix_spawn', 'sqlite3.connect'):
        raise AssertionError('Offline only')
    if event == 'subprocess.Popen':
        assert args[0] == '/usr/bin/git' and args[1][1] in ('show', 'rev-parse', 'ls-tree', 'cat-file')
    if event == 'open' and isinstance(args[0], (str, bytes)):
        assert not any(p in os.fsdecode(args[0]) for p in
                       ('/.config/gcloud', '/.aws/', '/.netrc', 'credentials.db', 'access_tokens.db'))


sys.addaudithook(audit)
sys.path.insert(0, str(TOOL))
import artifact
import contract as c
import launch
import transport as t


def git(repo, *args):
    return subprocess.check_output(['/usr/bin/git', *args], cwd=repo, timeout=10)


def saved(stem, suffix='json'):
    name = 'APP013_P08_' + stem + '_20261219.' + suffix
    raw = git(G, 'show', BASE + ':' + name)
    assert c.local_bytes(G / name) == raw
    return c.strict_json(raw, 1048576) if suffix == 'json' else G / name


def refused(category, function, *args):
    try:
        function(*args)
    except c.Stop as exc:
        assert str(exc) == category, exc
        return
    raise AssertionError('Expected refusal ' + category)


def renewal():
    prefix = 'SA1_IT1_R5_1555_'
    plan, package, result, close = [saved(prefix + name) for name in
                                    ('PLAN', 'EXECUTION_PACKAGE', 'RESULT', 'LOCAL_CLOSEOUT')]
    path = saved(prefix + 'OPERATOR_TEMPLATE', 'py.txt')
    assert c.digest(path.read_bytes()) == package['operatorTemplateSha256']
    assert c.digest((G / ('APP013_P08_' + prefix + 'EXECUTION_PACKAGE_20261219.json')).read_bytes()) == plan['packageSha256']
    assert plan['operationId'] == result['operationId'] == close['operationId']
    assert result['scopeSha256'] == c.digest(plan)
    evidence = result['observation']
    assert evidence['outcome'] == 'REPAIR_VERIFIED' and evidence['policyDeltaVerified']
    assert evidence['policyWrite'] == 'ACKNOWLEDGED' and evidence['roleWrite'] == 'NOT_DISPATCHED'
    assert close['workerExitConfirmed'] and close['rootAbsent'] and close['beforePurgeEnd']
    assert (package['accountIdSha256'], package['projectNumberSha256']) == (t.ACCOUNT_PIN, t.PROJECT_PIN)
    op = runpy.run_path(str(path))
    assert op['TIMES'] == package['relativeSeconds']
    # Replay the historical pure transformation on a fabricated policy, then try
    # the unchanged R5 parser on its own output one second past the old expiry.
    before = op['binding'](op['PRIOR_GRANT_ID'], op['PRIOR_EXPIRY'], 'IT1-R4-')
    start, end = c.timestamp(plan['start']), c.timestamp(plan['expiry'])
    after = op['policy_change'](dict(version=3, etag='Zml4dHVyZQ==', bindings=[before]),
                                plan['operationId'], plan['expiry'], start)
    assert after['bindings'] == [op['binding'](plan['operationId'], plan['expiry'], 'IT1-R5-')]
    refused('R5_POLICY_TARGET', op['policy_change'], after, '11111111-2222-4333-8444-555555555555',
            stamp(end + 7200), end + 1)
    drift = []
    for name, old in package['sourceFiles'].items():
        assert c.digest(git(B, 'show', package['sourceCommit'] + ':' + name)) == old
        current = c.local_bytes(B / name)
        assert git(B, 'show', SOURCE + ':' + name) == current
        if c.digest(current) != old:
            drift.append(name)
    assert len(drift) == 6 and all((B / n).parent == TOOL for n in drift)
    return package, dict(previousExpiry=plan['expiry'], oldParserAfterExpiry='R5_POLICY_TARGET',
                         checkedFiles=len(package['sourceFiles']), changedFiles=sorted(Path(n).name for n in drift))


def stamp(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def relative_window(stage, minute):
    return dict(zip(c.WINDOW_KEYS, [stamp(minute * 60 + s) for s in c.OFFSETS[stage]]))


def validate_fixture(plan, phase, receipt=None):
    # This stub only supplies in-memory evidence to the real validator. No transport is constructed.
    fixture = {}
    def reference(name, value):
        raw = c.canonical(value).encode()
        ref = dict(commit='0'*40, path='APP013_P08_SA1_FIXTURE_' + name + '.json', sha256=c.digest(raw))
        fixture[name] = (ref, raw)
        return ref
    def read(ref):
        return next(raw for expected, raw in fixture.values() if ref == expected)
    if receipt:
        plan = dict(plan, qualification=reference('RECEIPT', receipt))
    refused('RECEIPT_REFERENCE', t.authorize_native, plan, phase)
    decision = dict(owner=plan['owner'], decision='APPROVE_EXACT_SA1_' + plan['stage'],
                    externalActionAuthorized=True, operationId=plan['operationId'],
                    scopeSha256=c.digest({k:v for k,v in plan.items() if k != 'decision'}))
    def check(fields):
        return t.authorize_native(dict(plan, decision=reference('DECISION', fields)), phase)
    with patch.object(c, 'read_receipt', side_effect=read):
        if receipt:
            claims = dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT', cleanup='VERIFIED_THROUGH_PURGE',
                          role=t.QUOTA_ROLE, principal=t.MEMBER, quotaStart=plan['window']['start'],
                          quotaEnd=plan['window']['purgeEnd'], accountIdSha256=t.ACCOUNT_PIN, ownerRefreshOnce=True)
            for field in claims:
                incomplete = {k:v for k,v in claims.items() if k != field}
                refused('BUILD_OWNER_APPROVAL', check, dict(decision, coordinatedReview=incomplete))
            decision['coordinatedReview'] = claims
        assert check(decision) == t.validate_plan(plan)


def main():
    assert git(B, 'rev-parse', 'HEAD').decode().strip() == SOURCE
    assert c.verify_local() and c.strict_json((TOOL/'release-binding.json').read_bytes()) == c.DISABLED
    package, renewal_check = renewal()
    helper = saved('TR69_SCOPE')
    old_q = saved('SA1_BQ20_PLAN_CANDIDATE')
    old_b = saved('SA1_BQ20_BUILD_PLAN_CANDIDATE')
    old_receipt = saved('SA1_BQ20_QUALIFICATION_RECEIPT')
    assert old_b['decision'] is old_q['decision'] is None
    assert old_b['toolCommit'] == old_q['toolCommit'] == helper['sourceCommit'] == package['sourceCommit'] != SOURCE
    assert old_q['resources']['projectNumberSha256'] == t.PROJECT_PIN
    assert c.qualification_receipt(old_b, old_receipt, c.validate_stage(old_b)) == old_receipt
    sdk = {}
    for group in (old_q['sdkReview']['files'], helper['sdkFiles'], package['sdkFiles']):
        for path, pin in group.items():
            assert Path(path).is_relative_to('/opt/homebrew') and sdk.setdefault(path, pin) == pin
    assert len(sdk) == 1330 and sdk == old_b['sdkReview']['files']
    manifest = c.digest((TOOL/'source-manifest.json').read_bytes())
    deps = {name:c.digest(c.local_bytes(c.APP/name)) for name in c.DEPENDENCY_MANIFESTS}
    assert all(deps[k] != old_q['dependencyManifests'][k] for k in deps)
    # Epoch-relative times and reserved fixture IDs cannot serve as live operations.
    def fixture(previous, op, start, resources):
        stage = previous['stage']
        window = relative_window(stage, start)
        return dict(previous, operationId=op, toolCommit=SOURCE, window=window, resources=resources,
                    sourceManifestSha256=manifest, dependencyManifests=deps, qualification=None,
                    retention=dict(previous['retention'], privatePurge=window['purgeEnd']),
                    inventory=t.vectors(previous))
    target = '22222222-3333-4444-8555-666666666666'
    q = fixture(old_q, '33333333-4444-4555-8666-777777777777', 33,
                dict(old_q['resources'], targetOperationId=target, qualifiedUntil=stamp(115*60)))
    assert q['inventory'] == old_q['inventory'] and q['allowanceUsd'] == 0
    validate_fixture(q, 'run')
    # Historical resource shapes and image inputs are regression fixtures only.
    obs = dict(old_receipt['observations'], credentialCoveredUntil=q['window']['purgeEnd'])
    receipt = dict(old_receipt, operationId=q['operationId'], targetOperationId=target,
                   checkedAt=q['window']['start'], qualifiedUntil=q['resources']['qualifiedUntil'],
                   observations=obs, resourcesSha256=c.digest(obs), sourceManifestSha256=manifest,
                   inventorySha256=c.digest(q['inventory']),
                   stageScopeSha256=c.digest({k:v for k,v in q.items() if k != 'decision'}))
    original = artifact.reconstruct()
    upload, pins = artifact.prepared_upload(target, obs['resolvedInputs'], original)
    assert c.digest(upload) == old_b['resources']['upload']['sha256'] == pins['sha256']
    request = artifact.build_request(target, obs['resolvedInputs'])
    assert c.digest(request) == pins['templateSha256'] and request['source']['storageSource']['generation'] == '<OWNED_GENERATION>'
    b = fixture(old_b, target, 57, dict(old_b['resources'], upload=pins, qualificationResourcesSha256=c.digest(obs)))
    assert b['inventory'] == dict(old_b['inventory'], owner_permissions=q['inventory']['owner_permissions'])
    times, mode = launch.validate(b, 'BUILD')
    assert mode == 'run' and launch.validate(b, 'BUILD_CLOSEOUT') == (times, 'closeout')
    for phase in ('run', 'closeout'):
        validate_fixture(b, phase, receipt)
    refused('BUILD_INVENTORY', t.validate_plan, old_b)
    refused('QUALIFICATION_BINDING', c.qualification_receipt, b, old_receipt, times)
    refused('QUALIFICATION_BINDING', c.qualification_receipt, b, dict(receipt, sourceManifestSha256=old_receipt['sourceManifestSha256']), times)
    refused('STAGE_BRANCH_BUDGET', t.validate_plan, dict(b, limits=dict(b['limits'], https=219)))
    assert t.BUILD_RESERVE == dict(cli=12, https=28, cache=1)
    assert 24 + len(t.PERMISSIONS) + t.BUILD_POLLS + t.BUILD_RESERVE['https'] == b['limits']['https'] == 220
    assert t.BUILD_POLL_SPAN > int(request['timeout'][:-1]) + int(request['queueTtl'][:-1])
    assert 5*60 + package['relativeSeconds']['purgeEnd'] + 360 == c.timestamp(q['window']['start'])
    assert helper['relativeSeconds']['validThrough'] == c.timestamp(q['window']['purgeEnd']) == times['start'] - 360
    assert times['purgeEnd'] == c.timestamp(receipt['qualifiedUntil']) == 115*60
    assert times['purgeEnd'] < 116*60 < 120*60
    print(json.dumps(dict(governance=BASE, backend=SOURCE, sourceManifest=manifest, dependencies=deps,
                          sessionStart=None, externalActionAuthorized=False, approvedAllowanceUsd=0,
                          release='DISABLED', currentAccess='UNKNOWN', renewal=renewal_check,
                          historicalInputsOnly=True, sdkFilesVerified=len(sdk), application=artifact.SOURCE,
                          fixtureArchiveBytes=len(upload), fixtureArchiveSha256=c.digest(upload),
                          ownerRequests=len(t.PERMISSIONS), forwardPolls=t.BUILD_POLLS, cleanupReserve=t.BUILD_RESERVE,
                          checks=['qualification', 'build', 'closeout', 'missing authority', 'each missing review field',
                                  'old inventory', 'old receipt', 'old source', 'reduced HTTPS limit'],
                          stages={p['stage']:dict(inventorySha256=c.digest(p['inventory']), count=len(p['inventory']),
                                  limits=p['limits'], secondsFromStart={k:int(c.timestamp(v)) for k,v in p['window'].items()})
                                  for p in (q,b)}), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
