"""Offline-only test of one qualification, review, Build and independent cleanup chain."""
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_package as pkg
from build_package import Q, BUILD, artifact, c, launch, refused, stamp, t, timing
import preflight_review as offline
import test_build_timing as boundaries
import test_qualification as qual
import test_release as fixture
import build

S = fixture.NOW
ORIGIN = S - pkg.START[BUILD]


def purge(plan, root, now):
    with patch.object(launch, 'canonical_root', return_value=root):
        launch.purge(plan, root, clock=lambda:now)
    assert not root.exists()


def collect(plan, bad=False):
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        ports = qual.Ports(plan)
        if bad:
            ports.overrides['owner_permissions'] = {'permissions':None}
        result = launch.execute(plan, Q, ports=ports, root=root, clock=lambda:S-1424,
                                monotonic=lambda:0, pause=lambda _:None)
        assert ports.closed and result['execution'] == 'PROOF_ONLY'
        if bad:
            assert result['status'] == 'QUALIFICATION_UNKNOWN' and result['receipt'] is None
            assert all(name != 'registry_metadata' for name, _, _ in ports.calls)
        else:
            assert result['status'] == 'BUILD_PREREQUISITES_QUALIFIED' and not result['residuals']
        purge(plan, root, S-1379)
        return result['receipt']


def chain(spec):
    target = fixture.OP
    assert c.digest(target) != spec['previous']['retiredTargetSha256']
    pins = dict(projectNumberSha256=c.digest('123456789012'),
                billingAccountSha256=t.billing_digest('billingAccounts/ABCDEF-123456-ABCDEF'))
    q = pkg.stage(spec, Q, fixture.JOB, ORIGIN, dict(pins, targetOperationId=target, qualifiedUntil=stamp(S+3480)))
    assert collect(q, bad=True) is None
    receipt = collect(q)
    obs = receipt['observations']
    assert obs['credentialCoverageScope'] == 'THIS_QUALIFICATION_ONLY'
    assert obs['credentialCoveredUntil'] == stamp(S-360)
    assert obs['buildPrincipalAccess'] == 'PENDING_POST_GRANT'
    upload, hashes = artifact.prepared_upload(target, obs['resolvedInputs'])
    request = artifact.build_request(target, obs['resolvedInputs'])
    assert request['source']['storageSource']['generation'] == '<OWNED_GENERATION>'
    assert all(request[k] == spec['request'][k] for k in ('options','timeout','queueTtl','serviceAccount'))
    assert request['source']['storageSource']['bucket'] == spec['request']['bucket'].removeprefix('gs://')
    assert hashes['templateSha256'] == c.digest(request) and hashes['sha256'] == c.digest(upload)
    resources = dict(pins, upload=hashes, resolvedInputs=obs['resolvedInputs'],
                     qualificationResourcesSha256=receipt['resourcesSha256'])
    p = pkg.stage(spec, BUILD, target, ORIGIN, resources)
    times = spec['timing']
    # cleanup_verified represents independent review of rights only. The attempt
    # must still establish actual token coverage before granting anything.
    facts = timing.Review(S-1379, S-410, ORIGIN+times['grantExpiry'], ORIGIN+times['attendanceEnd'],
                          True, True, True, True)
    inputs = p, q, receipt, facts
    timing.review(*inputs)
    old = pkg.record(pkg.OLD + 'QUALIFICATION_RECEIPT_20261221.json')
    refused('LOCAL_ONLY', timing.review, p, q, old, facts)
    refused('QUALIFICATION_BINDING', timing.review, p, q, dict(old, execution='PROOF_ONLY'), facts)
    refused('QUALIFICATION', timing.review, p, q, dict(receipt, stageScopeSha256='0'*64), facts)
    modified = copy.deepcopy(spec)
    modified['stages'][BUILD]['inventorySha256'] = '0'*64
    refused('INVENTORY_DRIFT', pkg.stage, modified, BUILD, target, ORIGIN, resources)
    return inputs, upload


def native_schema(spec, inputs):
    # No real receipts. Use non-resolvable references in the existing isolated
    # validator. Never pass a native plan to launch.execute.
    p, q, receipt, _ = inputs
    def schema(plan, prefix):
        sdk = pkg.record(pkg.OLD + prefix + 'PLAN_CANDIDATE_20261221.json')['sdkReview']
        assert c.digest(sdk) == spec['stages'][plan['stage']]['sdkSha256']
        return dict(plan, execution='EXTERNAL', sdkReview=sdk,
                    resources=dict(plan['resources'], projectNumberSha256=spec['projectNumberSha256'],
                                   billingAccountSha256=spec['billingAccountSha256']))
    q2, p2 = schema(q, ''), schema(p, 'BUILD_')
    obs = dict(receipt['observations'], projectNumberSha256=spec['projectNumberSha256'],
               billingAccountSha256=spec['billingAccountSha256'])
    sample = dict(receipt, execution='EXTERNAL', observations=obs, resourcesSha256=c.digest(obs),
                  stageScopeSha256=c.digest({k:v for k,v in q2.items() if k != 'decision'}))
    p2['resources']['qualificationResourcesSha256'] = sample['resourcesSha256']
    assert spec['reviewRequirements'] == dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
        cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS', cleanupAuthorityReviewed=None, ownerRefreshOnce=True)
    assert spec['accountIdSha256'] == t.ACCOUNT_PIN and spec['principal'] == t.MEMBER
    assert spec['proposedRoles'] == dict(t.GRANTS, conditionalProject=t.QUOTA_ROLE)
    assert spec['ownerPermissions'] == t.PERMISSIONS
    offline.validate_fixture(q2, 'run')
    for phase in ('run', 'closeout'):
        offline.validate_fixture(p2, phase, sample)
        refused('BUILD_NATIVE_AUTHORITY', t.authorize_native, p, phase)
    assert p['decision'] is p['qualification'] is q['decision'] is None


def windows(spec, inputs):
    boundaries.timing(inputs)  # races, consumed entry, drift, freshness and clock tests
    assert spec['timing']['entrySeconds'] == 60
    for delta, start in ((-120, 0), (-61, 59)):
        d = boundaries.simulate(inputs, delta, delta)
        assert pkg.admission(inputs, d, spec) == (S+start, S+60)
    drift = copy.deepcopy(spec)
    drift['timing']['entrySeconds'] = 61
    refused('OPERATOR_CLOSED', pkg.admission, inputs, boundaries.simulate(inputs, -60, -60), drift)
    for delta in (-60, 0, 20):
        d = boundaries.simulate(inputs, delta, delta)
        refused('OPERATOR_CLOSED', pkg.admission, inputs, d, spec)
    return {'fullMinuteRecordOffset':-120, 'lastOneSecondRecordOffset':-61,
            'closedAtRecordOffset':-60, 'timingRejections':boundaries.checks,
            'singleReservationAndAdmission':True}


def rehearse(spec, inputs, archive, case):
    p = inputs[0]
    d = boundaries.simulate(inputs, -180, -160)
    first, stop = pkg.admission(inputs, d, spec)
    assert first == S < stop
    with TemporaryDirectory() as seals, TemporaryDirectory() as tmp:
        lock, root = Path(seals).resolve(), Path(tmp).resolve()
        timing.reserve(lock, inputs, d, d.recorded_at)
        timing.admit(lock, inputs, d, S, S-d.recorded_at)
        now = [S]
        def advance(seconds):
            now[0] += seconds
        ports = fixture.Ports(p, archive)
        if case == 'coverage':
            ports.overrides['cache'] = {'horizonVerified':False}
        if case == 'policy':
            ports.overrides['quota_explanation'] = {'state':'UNKNOWN'}
        if case == 'owner':
            ports.overrides['owner_permissions'] = {'permissions':[]}
        if case == 'quota':
            original = ports.call
            def missing_quota(name, variables, deadline, cleanup):
                value = original(name, variables, deadline, cleanup)
                if name == 'principal_permissions' and variables['kind'] == 'project':
                    value['permissions'].remove(t.QUOTA_PERMISSION)
                return value
            ports.call = missing_quota
        if case == 'interrupted':
            def interrupt():
                raise KeyboardInterrupt()
            ports.overrides['build_token'] = interrupt
        def execute(stage):
            return launch.execute(p, stage, ports=ports, root=root, clock=lambda:now[0],
                                  monotonic=lambda:now[0]-S, pause=advance)
        if case == 'interrupted':
            with patch.object(build.Build, 'cleanup', side_effect=KeyboardInterrupt):
                try:
                    execute(BUILD)
                except KeyboardInterrupt:
                    pass
                else:
                    raise AssertionError('missing interruption')
            assert all(ports.members.values())
        else:
            primary = execute(BUILD)
            assert primary['status'] == ('BUILD_AWAITING_INDEPENDENT' if case == 'success' else 'BUILD_UNCONFIRMED')
        before = list(ports.calls)
        refused('ENTRY_CONSUMED', timing.admit, lock, inputs, d, S, S-d.recorded_at)
        assert ports.calls == before
        forward = [name for name,cleanup in before if not cleanup]
        writes = [n for n in forward if n.endswith('_add') or n in ('build_token','upload','submit')]
        expected = ['bucket_add','repository_add','project_add','build_token']
        if case in ('success','quota','interrupted'):
            assert forward[:forward.index('bucket_add')].count('owner_permissions') == 4
            assert writes == (expected + ['upload','submit'] if case == 'success' else expected)
        else:
            assert not writes
        if case == 'quota':
            assert forward.count('principal_permissions') == 2
        ports.overrides.clear()
        closed = execute('BUILD_CLOSEOUT')
        assert closed['independent'] is True and closed['execution'] == 'PROOF_ONLY'
        assert closed['status'] == ('BUILT' if case == 'success' else 'BUILD_UNCONFIRMED')
        assert closed['grantsAbsent'] == bool(writes) and not closed['residuals'] and not any(ports.members.values())
        assert ports.calls.count(('owner_refresh', False)) == 1
        assert ports.calls[len(before):len(before)+3] == [('owner',True),('owner_token',True),('cache',True)]
        assert all(v <= p['limits'][k] for k,v in closed['counts'].items())
        if case == 'success':
            request = artifact.build_request(p['operationId'], p['resources']['resolvedInputs'], '123')
            assert closed['requestSha256'] == c.digest(request)
            assert closed['sourceVerified'] and closed['registryDigestVerified']
        purge(p, root, S+3479)
        return dict(simulatedStatus=closed['status'], forwardChanges=writes, counts=closed['counts'],
                    cleanup=closed['cleanup'], replayRejected=True, purged=True)


def main():
    spec = pkg.package()
    assert spec == c.strict_json(c.local_bytes(HERE / 'build_package.json'))
    assert all(v is None for v in spec['pending'].values())
    assert not spec['externalActionAuthorized'] and spec['approvedSpendUsd'] == 0
    with patch.object(t.NativeTransport,'__init__',side_effect=AssertionError('native transport')), \
         patch.object(t,'bounded_http',side_effect=AssertionError('HTTP')), \
         patch.object(t,'owned_process',side_effect=AssertionError('SDK')):
        inputs, upload = chain(spec)
        native_schema(spec, inputs)
        timing_result = windows(spec, inputs)
        with patch.object(t,'PROJECT_PIN',c.digest('123456789012')), patch.object(t,'ACCOUNT_PIN',c.digest('123456789123')):
            runs = {name:rehearse(spec,inputs,upload,name) for name in
                    ('success','coverage','owner','policy','quota','interrupted')}
    print(json.dumps(dict(backend=pkg.SOURCE, packageSha256=c.digest(spec), testSha256=c.digest(Path(__file__).read_bytes()),
                          syntheticOnly=True, approvedSpendUsd=0, liveAuthority=False, providerCalls=0,
                          freshSyntheticQualification=True, incompleteQualificationRejected=True,
                          staleQualificationRejected=True, decisionChecks=[Q,BUILD,'BUILD_CLOSEOUT'],
                          mockUpload=inputs[0]['resources']['upload'], timing=timing_result,
                          scenarios=runs), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
