"""Check the committed SA1 preflight and decision boundary offline. Never issue an operation or save a plan."""
import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import subprocess
import sys
from unittest.mock import patch

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Run python3 -I -B with assertions')
HERE = Path(__file__).resolve().parent
G = HERE.parent
B = G.parent / 'signmons-backend-r08-recovery'
BASE = 'ec9e623e67a35aa918c8c2b6f51e83342399448b'
SOURCE = '3acf9aeded35a8bf49d26bb547a38c2114140e69'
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


def historical(name):
    raw = git(G, 'show', BASE + ':' + name)
    assert raw == c.local_bytes(G/name)
    return c.strict_json(raw, 1048576)


def refused(category, function, *args):
    try:
        function(*args)
    except c.Stop as exc:
        assert str(exc) == category, exc
        return
    raise AssertionError('Expected refusal ' + category)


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
            claims = dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT', cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS',
                          cleanupAuthorityReviewed=True,
                          role=t.QUOTA_ROLE, principal=t.MEMBER, quotaStart=plan['window']['start'],
                          quotaEnd=plan['window']['purgeEnd'], accountIdSha256=t.ACCOUNT_PIN, ownerRefreshOnce=True)
            legacy = dict(claims, cleanup='VERIFIED_THROUGH_PURGE')
            del legacy['cleanupAuthorityReviewed']
            refused('BUILD_OWNER_APPROVAL', check, dict(decision, coordinatedReview=legacy))
            refused('BUILD_OWNER_APPROVAL', check, dict(decision, coordinatedReview=dict(claims, cleanupAuthorityReviewed=False)))
            for field in claims:
                incomplete = {k:v for k,v in claims.items() if k != field}
                refused('BUILD_OWNER_APPROVAL', check, dict(decision, coordinatedReview=incomplete))
            decision['coordinatedReview'] = claims
        assert check(decision) == t.validate_plan(plan)


def main():
    assert git(B, 'rev-parse', 'HEAD').decode().strip() == SOURCE
    assert c.verify_local() and c.strict_json((TOOL/'release-binding.json').read_bytes()) == c.DISABLED
    old_q = historical('APP013_P08_SA1_BQ22_PLAN_CANDIDATE_20261221.json')
    old_b = historical('APP013_P08_SA1_BQ22_BUILD_PLAN_CANDIDATE_20261221.json')
    old_receipt = historical('APP013_P08_SA1_BQ22_QUALIFICATION_RECEIPT_20261221.json')
    assert old_b['decision'] is old_q['decision'] is None
    assert old_b['toolCommit'] == old_q['toolCommit'] == '6f77aee3afcfe03180ffff0c72667a548a9e9d85' != SOURCE
    assert c.digest(old_receipt) == 'e9ad49e7a428cb8dc91d4dd9d9bba48fef965ec919cc59de7af7f27786166229'
    assert c.qualification_receipt(old_b, old_receipt, c.validate_stage(old_b)) == old_receipt
    sdk = old_b['sdkReview']['files']
    assert len(sdk) == 1330
    assert all(Path(name).is_relative_to('/opt/homebrew') for name in sdk)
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
    assert old_b['inventory'] == b['inventory']
    refused('RECEIPT_REFERENCE', t.authorize_native, old_b, 'run')
    refused('QUALIFICATION_BINDING', c.qualification_receipt, b, old_receipt, times)
    refused('QUALIFICATION_BINDING', c.qualification_receipt, b, dict(receipt, sourceManifestSha256=old_receipt['sourceManifestSha256']), times)
    refused('STAGE_BRANCH_BUDGET', t.validate_plan, dict(b, limits=dict(b['limits'], https=219)))
    assert t.BUILD_RESERVE == dict(cli=12, https=28, cache=1)
    assert 24 + len(t.PERMISSIONS) + t.BUILD_POLLS + t.BUILD_RESERVE['https'] == b['limits']['https'] == 220
    assert t.BUILD_POLL_SPAN > int(request['timeout'][:-1]) + int(request['queueTtl'][:-1])
    assert times['purgeEnd'] == c.timestamp(receipt['qualifiedUntil']) == 115*60
    assert c.timestamp(q['window']['purgeEnd']) + 360 == times['start']
    with patch.object(t, 'PROJECT_PIN', c.digest('123456789012')), \
         patch.object(t, 'ACCOUNT_PIN', c.digest('123456789123')), \
         patch.object(t.NativeTransport, '__init__', side_effect=AssertionError('no native transport')):
        cases = {key: exercise(key) for key in (
            'success', 'coverage', 'authority', 'missing_right', 'lost_proof', 'short_window',
            'interrupted', 'interrupted_lost_proof', 'replaced_attempt', 'contention')}
    print(json.dumps(dict(backend=SOURCE, inputGovernance=BASE, sourceManifest=manifest,
                          dependencies=deps, sdkPins=len(sdk), primaryAndIndependentDecisionChecks=True,
                          oldClaimRejected=True, eachMissingReviewFieldRejected=True,
                          priorQualificationRejected=True, inventoryEntries=len(b['inventory']),
                          requiredOwnerPermissions=sum(map(len, t.PERMISSIONS.values())),
                          callsAllowed=b['limits'], reservedCleanup=t.BUILD_RESERVE,
                          simulated=cases, release='DISABLED', currentAccess='UNKNOWN',
                          providerCalls=0, realCredentialReads=0, externalActionAuthorized=False,
                          approvedSpendUsd=0, livePlan=None), indent=2, sort_keys=True))


def exercise(case):
    import build
    import test_release as fixture

    plan = fixture.plan()
    ports = fixture.Ports(plan, fixture.upload_fixture()[0])
    now = [fixture.NOW]
    def advance(seconds):
        now[0] += seconds
    if case == 'coverage':
        ports.overrides['cache'] = {'horizonVerified':False}
    if case == 'authority':
        ports.overrides['quota_explanation'] = {'state':'UNKNOWN'}
    if case == 'missing_right':
        ports.overrides['owner_permissions'] = {'permissions':t.PERMISSIONS['project'][1:]}
    if case.startswith('interrupted'):
        def interrupt():
            raise KeyboardInterrupt()
        ports.overrides['build_token'] = interrupt
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        def operation(mode):
            return build.Build(plan, ports, root, clock=lambda:now[0], monotonic=lambda:now[0]-fixture.NOW,
                               pause=advance, mode=mode)
        driver = operation('run')
        save = driver.save
        def observed_save():
            save()
            if driver.j.get('preflight') and not driver.j['intents'] and not driver.j['failure']:
                assert not any(ports.members.values()) and ports.calls.count(('owner_permissions',False)) == 4
                if case == 'lost_proof':
                    driver.disk.atomic(root/'journal.json', dict(driver.j, preflight=None))
                if case == 'short_window':
                    advance(450)
                if case == 'replaced_attempt':
                    driver.disk.atomic(root/'attempt.json', dict(operationId=fixture.JOB, planSha256=c.digest(plan)))
                if case == 'contention':
                    contender = operation('run')
                    try:
                        contender.run()
                    except c.Stop as exc:
                        assert str(exc) == 'BUILD_RUNNING'
                    else:
                        raise AssertionError('concurrent owner')
        driver.save = observed_save
        interrupted = case.startswith('interrupted')
        if interrupted:
            with patch.object(driver, 'cleanup', side_effect=KeyboardInterrupt):
                try:
                    driver.run()
                except KeyboardInterrupt:
                    pass
                else:
                    raise AssertionError('interruption expected')
            assert all(ports.members.values())
            if case == 'interrupted_lost_proof':
                journal = driver.read(root/'journal.json')
                del journal['preflight']
                driver.disk.atomic(root/'journal.json', journal)
        else:
            primary = driver.run()
            assert primary['status'] == ('BUILD_AWAITING_INDEPENDENT' if case in ('success','contention') else 'BUILD_UNCONFIRMED')
        calls = list(ports.calls)
        grants = sum(n.endswith('_add') for n,_ in calls)
        assert calls.count(('owner_refresh',False)) == 1
        if case not in ('success','contention') and not interrupted:
            assert not grants and not driver.j['intents']
            assert not any(n in ('upload','submit','build_token') for n,_ in calls)
        else:
            assert grants == 3
        if case == 'replaced_attempt':
            refused('BUILD_ATTEMPT_BINDING', operation('closeout').closeout)
            assert calls == ports.calls
            return dict(grantCalls=0, submissions=0, independent='REFUSED_FOREIGN_ATTEMPT')
        ports.overrides.clear()
        result = operation('closeout').closeout()
        assert result['status'] == ('BUILT' if case in ('success','contention') else 'BUILD_UNCONFIRMED')
        assert result['residuals'] == (['PREFLIGHT_UNCONFIRMED'] if case=='interrupted_lost_proof' else [])
        assert all(v<=plan['limits'][k] for k,v in result['counts'].items())
        assert not any(ports.members.values()) and ports.calls.count(('owner_refresh',False)) == 1
        assert ports.calls[len(calls):len(calls)+3]==[('owner',True),('owner_token',True),('cache',True)]
        return dict(grantCalls=grants, submissions=calls.count(('submit',False)), counts=result['counts'],
                    independent=result['status'], cleanup=result['cleanup'], residuals=result['residuals'])


if __name__ == '__main__':
    main()
