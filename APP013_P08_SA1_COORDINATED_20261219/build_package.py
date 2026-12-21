"""Rebuild the untimed SA1 review. No session, live decisions or transport."""
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from preflight_review import B, G, SOURCE, TOOL, artifact, c, git, launch, refused, stamp, t
import build_timing as timing

BASE = 'bcde1fa8b2ea54c16a08fc3b78317cd854166297'
Q, BUILD = 'BUILD_QUALIFY', 'BUILD'
OLD = 'APP013_P08_SA1_BQ22_'
R9 = 'APP013_P08_SA1_IT1_R9_'
START = {Q: 1980, BUILD: 3420}


def saved(name):
    raw = git(G, 'show', BASE + ':' + name)
    c.need(c.local_bytes(G / name) == raw, 'INPUT_DRIFT')
    return raw


def record(name):
    return c.strict_json(saved(name), 1048576)


def history():
    session = record(HERE.name + '/TR76_PLAN.json')
    seal = record(HERE.name + '/TR76_schedule.json')
    assert c.digest(session) == seal['planSha256']
    assert seal['sessionId'] == session['review']['sessionId']
    ids = session['review']['operations']
    held = saved(OLD + 'BUILD_HELD_UNEXECUTED_20261221.md')
    assert ids[BUILD].encode() in held and b'is retired without execution' in held
    approval = record(OLD + 'BUILD_APPROVAL_RECEIPT_20261221.json')
    candidate = record(OLD + 'BUILD_PLAN_CANDIDATE_20261221.json')
    assert candidate['operationId'] == approval['operationId'] == ids[BUILD]
    assert candidate['decision'] is None and approval['oneUse'] is True
    assert c.digest({k:v for k,v in candidate.items() if k != 'decision'}) == approval['scopeSha256']
    credential = record('APP013_P08_TR76_RESULT_20261220.json')
    purge = record('APP013_P08_TR76_LOCAL_CLOSEOUT_20261220.json')
    assert credential['operationId'] == purge['operationId'] == ids['credential']
    assert credential['scopeSha256'] == c.digest(session['credential'])
    assert credential['validThrough'] == session[Q]['purgeEnd'] and credential['status'] == 'VALID_THROUGH_CUTOFF'
    assert all(purge[k] is True for k in ('rootAbsent','beforePurgeEnd','workerExitConfirmed'))
    assert purge['retry'] is False and credential['completedAt'] <= purge['completedAt']
    assert len(set(ids.values())) == 4
    plan = record(R9 + 'PLAN_20261220.json')
    prior = record(R9 + 'EXECUTION_PACKAGE_20261220.json')
    decision = record(R9 + 'DECISION_20261220.json')
    result = record(R9 + 'RESULT_20261220.json')
    close = record(R9 + 'LOCAL_CLOSEOUT_20261220.json')
    assert session['renewal'] == plan and plan['packageSha256'] == c.digest(saved(R9 + 'EXECUTION_PACKAGE_20261220.json'))
    assert all(row['operationId'] == ids['renewal'] for row in (plan, decision, result, close))
    assert c.digest(plan) == decision['scopeSha256'] == result['scopeSha256']
    assert c.digest(decision) == result['decisionSha256'] == close['decisionSha256']
    assert c.digest(credential) == decision['credentialProofSha256']
    assert c.digest(purge) == decision['credentialCloseoutSha256']
    assert purge['completedAt'] <= decision['approvedAt'] <= result['completedAt']
    obs = result['observation']
    assert obs['outcome'] == 'REPAIR_VERIFIED' and obs['policyDeltaVerified'] is True
    assert obs['roleWrite'] == 'NOT_DISPATCHED' and obs['policyWrite'] == 'ACKNOWLEDGED'
    assert c.canonical(obs['finalPermissions']) == c.canonical(dict.fromkeys(t.PERMISSIONS['identity'], True))
    assert all(close[k] is True for k in ('rootAbsent', 'workerExitConfirmed', 'beforePurgeEnd'))
    assert close['retry'] is False and result['completedAt'] <= close['completedAt']
    assert (prior['projectNumberSha256'], prior['accountIdSha256']) == (t.PROJECT_PIN, t.ACCOUNT_PIN)
    template = R9 + 'OPERATOR_TEMPLATE_20261220.py.txt'
    assert c.digest(saved(template)) == prior['operatorTemplateSha256']
    op = runpy.run_path(str(G / template))
    row = op['binding'](plan['operationId'], plan['expiry'], 'IT1-R9-')
    expiry = int(c.timestamp(plan['expiry']))
    # Only the archived pure policy transform is called on this fabricated row.
    refused('R9_POLICY_TARGET', op['policy_change'], dict(version=3, etag='BwE=', bindings=[row]),
            '11111111-2222-4333-8444-555555555555', stamp(expiry + 7200), expiry + 1)
    changed = []
    for name, pin in prior['sourceFiles'].items():
        assert c.digest(git(B, 'show', prior['sourceCommit'] + ':' + name)) == pin
        current = git(B, 'show', SOURCE + ':' + name)
        assert current == c.local_bytes(B / name)
        if c.digest(current) != pin:
            changed.append(name)
    assert len(changed) == 5 and len(prior['sourceFiles']) == 31 and session['review']['sourceCommit'] == prior['sourceCommit'] != SOURCE
    assert expiry + 240 == c.timestamp(session['sessionEnd'])
    return dict(previousAttendanceEnd=session['sessionEnd'], previousGrantExpiry=plan['expiry'],
                previousBindingSha256=c.digest(row), previousParser='R9_POLICY_TARGET',
                renewalPinsChanged=sorted(changed), retiredTargetSha256=c.digest(ids[BUILD]),
                priorAuthorityReusable=False), ids


def package():
    assert git(B, 'rev-parse', 'HEAD').decode().strip() == SOURCE
    assert c.verify_local() and c.strict_json(c.local_bytes(TOOL / 'release-binding.json')) == c.DISABLED
    for name in ('preflight_review.py', 'build_timing.py'):
        saved(HERE.name + '/' + name)
    baseline = record(HERE.name + '/preflight_results.json')
    previous, ids = history()
    manifest = c.digest(c.local_bytes(TOOL / 'source-manifest.json'))
    deps = {name:c.digest(c.local_bytes(c.APP / name)) for name in c.DEPENDENCY_MANIFESTS}
    assert baseline['backend'] == SOURCE and baseline['sourceManifest'] == manifest and baseline['dependencies'] == deps
    ref = record(OLD + 'QUALIFICATION_RECEIPT_20261221.json')
    assert ref['operationId'] == ids[Q] and ref['targetOperationId'] == ids[BUILD]
    result = record(OLD + 'RESULT_20261221.json')
    purge = record(OLD + 'LOCAL_CLOSEOUT_20261221.json')
    assert result['result']['receipt'] == ref and not result['result']['residuals']
    assert result['scopeSha256'] == ref['stageScopeSha256']
    assert purge['operationId'] == ids[Q] and purge['qualificationStatus'] == ref['status']
    assert all(purge[k] is True for k in ('noRetry','rootAbsent','beforePurgeEnd','workerExitConfirmedByTool'))
    assert ref['checkedAt'] <= purge['completedAt'] < ref['observations']['credentialCoveredUntil']
    stages = {}
    for stage, prefix in ((Q, ''), (BUILD, 'BUILD_')):
        old = record(OLD + prefix + 'PLAN_CANDIDATE_20261221.json')
        assert old['operationId'] == ids[stage] and old['sourceCommit'] == artifact.SOURCE
        assert old['toolCommit'] != SOURCE and old['sourceManifestSha256'] != manifest
        assert old['resources']['projectNumberSha256'] == t.PROJECT_PIN
        assert old['resources']['billingAccountSha256'] == ref['observations']['billingAccountSha256']
        inventory = t.vectors(dict(stage=stage))
        assert inventory == old['inventory'] and old['limits'] == c.LIMITS[stage]
        sdk = old['sdkReview']
        assert len(sdk['files']) == (878 if stage == Q else 1330)
        for path, pin in sdk['files'].items():
            assert Path(path).is_relative_to('/opt/homebrew') and c.digest(Path(path).read_bytes()) == pin
        stages[stage] = dict(inventorySha256=c.digest(inventory), descriptors=len(inventory),
                             sdkSha256=c.digest(sdk), sdkFiles=len(sdk['files']), limits=c.LIMITS[stage],
                             secondsFromStart={k:START[stage]+s for k,s in zip(c.WINDOW_KEYS,c.OFFSETS[stage],strict=True)})
    assert stages[Q]['secondsFromStart']['purgeEnd'] == START[BUILD] - 360
    assert stages[BUILD]['secondsFromStart']['purgeEnd'] == 6900
    assert sum(map(len,t.PERMISSIONS.values())) == 21 and len(t.PERMISSIONS) == 4
    assert t.BUILD_RESERVE == dict(cli=12, https=28, cache=1)
    assert 24 + len(t.PERMISSIONS) + t.BUILD_POLLS + t.BUILD_RESERVE['https'] == c.LIMITS[BUILD]['https']
    request = artifact.build_request('11111111-2222-4333-8444-555555555555',
                                     dict(node='docker.io/library/node@sha256:'+'b'*64,
                                          builder='gcr.io/cloud-builders/docker@sha256:'+'c'*64))
    assert request['serviceAccount'].endswith('/'+t.IDENTITY)
    assert request['source']['storageSource']['generation'] == '<OWNED_GENERATION>'
    return dict(status='LOCAL_REVIEW_ONLY', backend=SOURCE, governanceBase=BASE,
                plannerSha256=c.digest(Path(__file__).read_bytes()), timingSha256=c.digest(Path(timing.__file__).read_bytes()),
                application=artifact.SOURCE, archiveSha256=artifact.SHA256, sourceManifest=manifest, dependencies=deps,
                previous=previous, stages=stages, projectNumberSha256=t.PROJECT_PIN, accountIdSha256=t.ACCOUNT_PIN,
                billingAccountSha256=ref['observations']['billingAccountSha256'], principal=t.MEMBER,
                ownerPermissions=t.PERMISSIONS, proposedRoles=dict(t.GRANTS, conditionalProject=t.QUOTA_ROLE),
                reviewRequirements=dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
                                        cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS',
                                        cleanupAuthorityReviewed=None, ownerRefreshOnce=True),
                request=dict(serviceAccount=request['serviceAccount'], options=request['options'],
                             timeout=request['timeout'], queueTtl=request['queueTtl'], bucket=t.BUCKET,
                             repository=t.REPOSITORY, createOnly=True, submissions=1, retries=0),
                cleanupReserve=t.BUILD_RESERVE, maxForwardPolls=t.BUILD_POLLS,
                timing=dict(entrySeconds=60, decisionLead=timing.LEAD, maxDecisionAge=timing.FRESH,
                            submissionReserve=timing.THROUGH_SUBMIT, grantExpiry=6960, attendanceEnd=7200),
                pending=dict.fromkeys(('session','credential','renewal','qualification','policyReview',
                                       'cleanupAuthority','costReview','target','resolvedInputs','generation','decision')),
                externalActionAuthorized=False, proposedAllowanceUsd=1, approvedSpendUsd=0, release='DISABLED')


def stage(spec, name, fixture_id, origin, resources):
    """Bind the relative stage to a synthetic identity, never to external authority."""
    data = spec['stages'][name]
    window = {k:stamp(origin + s) for k,s in data['secondsFromStart'].items()}
    p = dict(version=2, stage=name, execution='PROOF_ONLY', owner='Debynyhan Banks', ownerPrincipal=c.OWNER,
             operationId=fixture_id, sourceCommit=spec['application'], toolCommit=spec['backend'],
             sourceManifestSha256=spec['sourceManifest'], dependencyManifests=spec['dependencies'],
             resources=resources, window=window, limits=data['limits'], decision=None, qualification=None,
             retention=dict(cloudArtifacts='RETAIN_REVIEWED_EXISTING_POLICY', privatePurge=window['purgeEnd']),
             allowanceUsd=spec['proposedAllowanceUsd'] if name == BUILD else 0, sdkReview=None,
             inventory=t.vectors(dict(stage=name)))
    c.need(c.digest(p['inventory']) == data['inventorySha256'], 'INVENTORY_DRIFT')
    launch.validate(p, name)
    return p


def admission(inputs, decision, spec):
    """Intersect the timing proof with the operator's original first minute."""
    slot = timing.interval(*inputs, decision)
    start = int(c.timestamp(inputs[0]['window']['start']))
    stop = min(slot.stop, start + spec['timing']['entrySeconds'])
    c.need(spec['timing']['entrySeconds'] == 60 and slot.first < stop, 'OPERATOR_CLOSED')
    return slot.first, stop


if __name__ == '__main__':
    print(json.dumps(package(), sort_keys=True, indent=2))
