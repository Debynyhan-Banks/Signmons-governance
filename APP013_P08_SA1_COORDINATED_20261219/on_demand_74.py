"""Local SA1 plan preparation. No launcher, provider, decision writer or scheduler."""
import os
import datetime as dt
from pathlib import Path
import runpy
import subprocess
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
RECORD = HERE / 'TR74_schedule.json'
REVIEW = HERE / 'TR74_REVIEW.json'
G = HERE.parent
B = G.parent / 'signmons-backend-r08-recovery'
sys.path.insert(0, str(B / 'evidence/APP-013/p08-sa1-release-local-20261129'))
import artifact
import contract as c
import launch
import transport as t

BASE = 'b2ee98bc5d984f6eb3bff93bea190a1ac8746eec'
SOURCE = '6f77aee3afcfe03180ffff0c72667a548a9e9d85'
TR = 'APP013_P08_TR74_'
R7 = 'APP013_P08_SA1_IT1_R7_'
DAY = '_20261220'  # Review revision, never a start date.
LEAD = 120
OWNER = 'Debynyhan Banks'
PURGED = 'LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED'


def git(repo, *args):
    return subprocess.check_output(['/usr/bin/git', *args], cwd=repo, timeout=10)


NEW_FILES = {
    "APP013_P08_SA1_BQ21_BUILD_EXPIRED_UNEXECUTED_20261220.md": "4ab26aa782e55f322a2bd53ef698ddbf271b24e57cc4bb30916799612251265d",
    "APP013_P08_SA1_BQ21_BUILD_PLAN_CANDIDATE_20261220.json": "1b34c7d0416802f7cd9f2ffb454672497d1aaa919f20caef291392b5e89b780c",
    "APP013_P08_SA1_BQ21_LOCAL_CLOSEOUT_20261220.json": "2d3bddd9df0f388b597b67950201df65d53d1308e8c744c75a6b4224dfb88cab",
    "APP013_P08_SA1_BQ21_POLICY_VERIFICATION_20261220.md": "1250f377d602a43cabba058996a45efd6cb4293b87e2e5b068797c6309e5574b",
    "APP013_P08_SA1_BQ21_QUALIFICATION_RECEIPT_20261220.json": "ae77b1fc188cfd8e796c0c487cf587c4baf85c1229177a3ad640be9d4f1e6ff6",
    "APP013_P08_SA1_COORDINATED_20261219/BUILD_TIMING_REVIEW.md": "f6d93aed1cb47a432094db707dbd367ed6330dc9d9ab59c42390e021116e9aac",
    "APP013_P08_SA1_COORDINATED_20261219/TR73_PLAN.json": "44bbdf8411e7f89057fb01548d0410c657dbd678d75a8064ddd0486a3814af7e",
    "APP013_P08_SA1_COORDINATED_20261219/TR73_REVIEW.json": "a4b772cbe90caf968cc47176fa35957d6e03f5bbaeb8f8807d7bd232a37f0fa1",
    "APP013_P08_SA1_COORDINATED_20261219/TR73_schedule.json": "a6c6abacc6a35e18afcfa32e4fe54a2528d10df9e09b21846b59af4ec64d1d63",
    "APP013_P08_SA1_COORDINATED_20261219/build_timing.py": "769868b8b66b8e65ecf16cb5cbe8c86a8cf3ec15d70ec19a166943da18b41a7d",
    "APP013_P08_SA1_IT1_R6_TR73_DECISION_20261220.json": "8694a52bdbe44458c0f24294b0d5cb7212b9ed6b55d78a9012a5651f1e0bb8af",
    "APP013_P08_SA1_IT1_R6_TR73_LOCAL_CLOSEOUT_20261220.json": "3f17be3a7caa474bbe7e09516e727fdffcdc5a90119e3ea5b6ba958ec1667453",
    "APP013_P08_SA1_IT1_R6_TR73_PLAN_20261220.json": "c2eeafe534e6fd366a3272ff7ed20bc37d1ceaf461237966c0f3b02aee399836",
    "APP013_P08_SA1_IT1_R6_TR73_RESULT_20261220.json": "47d33018e87b38e6a8c913fb18accf816f4878aaa976b70a617818cc051aa61d",
    "APP013_P08_SA1_IT1_R7_CLOSEOUT_20261220.py.txt": "b4f959447eb9c2214a802df6e3f81726c1a1551ba5ae56172ee168f9f1664247",
    "APP013_P08_SA1_IT1_R7_EXECUTION_PACKAGE_20261220.json": "ffec680d517acf958b46839f819c9054231332a0a50dcabe3006960bd7f9c809",
    "APP013_P08_SA1_IT1_R7_LOCAL_DECISION_20261220.json": "e189d6c0705939a84d980c4fb775aac0872a8c39bf5c151958bd40278394237b",
    "APP013_P08_SA1_IT1_R7_OPERATOR_TEMPLATE_20261220.py.txt": "121aef71af830450a18743e8ddd854d576f7d18984064bafd531149aea65109e",
    "APP013_P08_SA1_IT1_R7_OPERATOR_VALIDATION_20261220.py.txt": "4caa706507a16bac75f483716d97c047398cd74af0683fadf102546f65bea9e9",
    "APP013_P08_SA1_IT1_R7_RENEWAL_PROPOSAL_20261220.json": "91cd9558277de0bd1d7fa1454d504ca1822cc2a68c1e3ead66e95ba1aca5ef73",
    "APP013_P08_TR73_DECISION_20261220.json": "631b6ddf55bc38dd867644a4eaa985f8e6ec2a5999aa353758fbf38f3e3d6fac",
    "APP013_P08_TR73_LOCAL_CLOSEOUT_20261220.json": "2a2d0aa4fc9b4477708fa5f4af39eefe52993fbfef6e7a5cdf9c349732213bac",
    "APP013_P08_TR73_RESULT_20261220.json": "abc35fde5fae3f3fdf052d576f932ef3af71c5f0e24eb463456100bf68209de9"
}


def pinned(name):
    raw = c.local_bytes(G / name)
    if name in NEW_FILES:
        c.need(c.digest(raw) == NEW_FILES[name], 'SUCCESSOR_DRIFT')
        return raw
    c.need(git(G, 'show', BASE + ':' + name) == raw, 'HISTORY_DRIFT')
    return raw


def saved(stem):
    return c.strict_json(pinned('APP013_P08_' + stem + '_20261219.json'), 1048576)


def stamp(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


PREVIOUS_END = '2026-12-20T15:22:03Z'


def retired():
    def prior(stem):
        return c.strict_json(pinned('APP013_P08_' + stem + DAY + '.json'), 1048576)
    old = c.strict_json(pinned(HERE.name+'/TR73_PLAN.json'),1048576)
    seal = c.strict_json(pinned(HERE.name+'/TR73_schedule.json'))
    review = c.strict_json(pinned(HERE.name+'/TR73_REVIEW.json'))
    ids = review['operations']
    c.need(old['review']==review and c.digest(old)==seal['planSha256']
           and seal['sessionId']==review['sessionId'] and old['sessionEnd']==PREVIOUS_END
           and old['renewal']==prior('SA1_IT1_R6_TR73_PLAN')
           and old['renewal']['expiry'] < PREVIOUS_END, 'PRIOR_SESSION')
    for name, stem, scope in [('credential','TR73_',old['credential']),
                              ('renewal','SA1_IT1_R6_TR73_',old['renewal'])]:
        decision, result, close = (prior(stem+k) for k in ('DECISION','RESULT','LOCAL_CLOSEOUT'))
        c.need(close['operationId']==result['operationId']==decision['operationId']==ids[name]
               and decision['scopeSha256']==result['scopeSha256']==c.digest(scope)
               and close['status']==PURGED and close['rootAbsent'] is True and close['workerExitConfirmed'] is True
               and result['onTime'] is True and close['beforePurgeEnd'] is True, 'PRIOR_SESSION')
    result = prior('SA1_IT1_R6_TR73_RESULT')
    c.need(result['observation']['outcome']=='REPAIR_VERIFIED'
           and result['observation']['policyDeltaVerified'] is True and result['writes']==1
           and result['observation']['roleWrite']=='NOT_DISPATCHED', 'PRIOR_RENEWAL')
    q = prior('SA1_BQ21_QUALIFICATION_RECEIPT')
    closed = prior('SA1_BQ21_LOCAL_CLOSEOUT')
    unused = prior('SA1_BQ21_BUILD_PLAN_CANDIDATE')
    c.need(q['operationId']==ids['BUILD_QUALIFY']==closed['operationId']
           and closed['rootAbsent'] is True and closed['workerExitConfirmedByTool'] is True
           and q['targetOperationId']==unused['operationId']==ids['BUILD']
           and unused['decision'] is None and q['qualifiedUntil']==old['BUILD']['purgeEnd'], 'PRIOR_SESSION')
    known = git(G, 'ls-tree', '--name-only', BASE).decode().splitlines()
    prefix = 'APP013_P08_SA1_BQ21_BUILD_'
    c.need({p.name for p in G.glob(prefix+'*')} == {n for n in known if n.startswith(prefix)}, 'PRIOR_BUILD')
    for name, prefix in dict(credential='tr73',renewal='it1-r6',BUILD_QUALIFY='sa1-build-qualify',BUILD='sa1-build').items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+ids[name]), 'PRIOR_ROOT')
    older = c.strict_json(pinned(HERE.name+'/TR72_EXPIRED_20261220.json'))['retiredReview']
    return {review['sessionId'], *ids.values(), older['sessionId'], *older['operations'].values()}


def review():
    """A new untimed review has no decision, start, reservation or access."""
    return _review(str(uuid.uuid4()))


def _review(key):
    c.need(c.matches(c.UUID, key) and uuid.UUID(key).version == 4, 'SESSION_ID')
    ids = {name: str(uuid.uuid5(uuid.UUID(key), 'SA1/' + name))
           for name in ('credential', 'renewal', 'BUILD_QUALIFY', 'BUILD')}
    c.need({key, *ids.values()}.isdisjoint(retired()), 'RETIRED_SESSION')
    for n in (70, 71):
        expired = saved('TR%d_EXPIRED_UNEXECUTED' % n)
        c.need(expired['status'] == 'TR%d_EXPIRED_UNEXECUTED' % n and expired['reusable'] is False
               and {key, *ids.values()}.isdisjoint((expired['operationId'], expired['iamOperationId'])),
               'OLD_OPERATION')
    for name in NEW_FILES:
        pinned(name)
    c.need(git(B, 'rev-parse', 'HEAD').decode().strip() == SOURCE and c.verify_local()
           and c.strict_json(c.local_bytes(c.HERE / 'release-binding.json')) == c.DISABLED, 'SOURCE')
    return dict(sessionId=key, operations=ids, sourceCommit=SOURCE, governanceBase=BASE,
                plannerSha256=c.digest(c.local_bytes(__file__)), owner=OWNER,
                credentialScopeSha256=c.digest(saved('TR72_SCOPE')), leadSeconds=LEAD,
                reviewAfterQualificationPurge=True, earliestApproval=PREVIOUS_END,
                timingSha256=c.digest(pinned(HERE.name+'/build_timing.py')),
                renewalPackageSha256=c.digest(pinned(R7+'EXECUTION_PACKAGE'+DAY+'.json')),
                attendanceSecondsAfterStart=7200, decision=None, externalActionAuthorized=False)


def _credential(reviewed, recorded, consent):
    """Retain the reviewed worker and purge. Replace only identity and time binding."""
    scope = saved('TR72_SCOPE')
    def derive(kind, pin):
        raw = pinned('APP013_P08_TR72_' + kind + '_20261219.py.txt')
        c.need(c.digest(raw) == scope[pin], 'TEMPLATE')
        return raw.replace(b'TR72',b'TR74').replace(b'tr72',b'tr74').replace(b'_20261219',b'_20261220')
    closeout = derive('CLOSEOUT', 'closeoutSha256')
    template = derive('OPERATOR_TEMPLATE', 'operatorTemplateSha256')
    start = recorded + LEAD
    valid = ('cutoff', 'closeoutEnd', 'purgeEnd', 'validThrough')
    w = {k:stamp(start + scope['relativeSeconds'][k]) for k in valid}
    w.update(start=stamp(start), reachableUntilIfConfirmed=stamp(start+7200))
    scope.update(operationId=reviewed['operations']['credential'],
                 reservation='owner-renewal-tr74-' + reviewed['sessionId'],
                 earliestStart=w['start'], boundWindow=w, recordedAt=stamp(recorded), approvedAt=consent['approvedAt'],
                 earliestStartBasis='Recorded TR74 decision plus 120 seconds, frozen once.',
                 bindRule='Separate committed decision with continuous attended coverage. No late start or retry.',
                 reviewSha256=c.digest(reviewed), operatorTemplateSha256=c.digest(template),
                 closeoutSha256=c.digest(closeout))
    return scope, template, closeout


def _timeline(reviewed, consent, recorded):
    c.need(type(reviewed) is dict and c.canonical(reviewed) == c.canonical(_review(reviewed.get('sessionId'))), 'REVIEW')
    c.need(type(consent) is dict and set(consent) == {
        'reviewSha256', 'owner', 'decision', 'approvedAt', 'noOverlapConfirmed', 'attendThroughEnd'
    } and consent['owner'] == OWNER and consent['decision'] == 'APPROVE_TR74_ON_DEMAND_ONCE'
           and consent['reviewSha256'] == c.digest(reviewed)
           and consent['noOverlapConfirmed'] is True and consent['attendThroughEnd'] is True, 'READINESS')
    s = recorded + LEAD
    c.need(s-600 <= c.timestamp(consent['approvedAt']) <= recorded, 'DECISION_AGE')
    c.need(c.timestamp(PREVIOUS_END) <= c.timestamp(consent['approvedAt']), 'PRIOR_SESSION')
    scope, _, _ = _credential(reviewed, recorded, consent)
    ids = reviewed['operations']
    pkg = pinned(R7 + 'EXECUTION_PACKAGE' + DAY + '.json')
    operator = R7 + 'OPERATOR_TEMPLATE' + DAY + '.py.txt'
    c.need(c.digest(pinned(operator)) == c.strict_json(pkg, 1048576)['operatorTemplateSha256'], 'R7_SOURCE')
    renewal = dict(operationId=ids['renewal'], packageSha256=c.digest(pkg), start=stamp(s+300),
                   qualificationStart=stamp(s+1980), buildStart=stamp(s+3420), expiry=stamp(s+6960))
    renewal_tool = runpy.run_path(str(G / operator))
    renewal_tool['verify_history'](c.strict_json(pinned(R7+'RENEWAL_PROPOSAL'+DAY+'.json')))
    renewal_tool['validate_schedule'](renewal)
    def window(stage, start):
        return {k:stamp(c.timestamp(start)+offset)
                for k, offset in zip(c.WINDOW_KEYS, c.OFFSETS[stage], strict=True)}
    qualify = window('BUILD_QUALIFY', renewal['qualificationStart'])
    build = window('BUILD', renewal['buildStart'])
    c.need(qualify['purgeEnd'] == scope['boundWindow']['validThrough']
           and build['purgeEnd'] == stamp(s+6900) < renewal['expiry'] < stamp(s+7200), 'HORIZONS')
    return dict(review=reviewed, consent=consent, recordedAt=stamp(recorded),
                credential=scope, renewal=renewal, BUILD_QUALIFY=qualify, BUILD=build,
                sessionEnd=stamp(s+7200), externalActionAuthorized=False)


def record(reviewed, consent):
    """One exclusive, non-secret planning record per review. No operator is bound here."""
    first = time.time()
    origin = time.monotonic()
    recorded = int(first)
    plan = _timeline(reviewed, consent, recorded)
    key = reviewed['sessionId']
    c.need(c.canonical(reviewed).encode() == c.local_bytes(REVIEW), 'UNTIMED_REVIEW')
    path = RECORD
    for pattern in (TR+'*',R7+'PLAN_*',R7+'DECISION_*',R7+'RESULT_*',R7+'LOCAL_CLOSEOUT_*'):
        c.need(not any(G.glob(pattern)), 'PRIOR_OPERATION')
    c.need(not git(G, 'ls-tree', 'HEAD', '--', str(Path(HERE.name) / 'TR74_schedule.json')), 'ALREADY_RECORDED')
    disk = t.load('p08-key-correction-20261110/correction.py', 'schedule_storage')
    now = time.time()
    elapsed = time.monotonic()-origin
    c.need(first <= now < recorded+LEAD and 0 <= elapsed < LEAD and abs(now-first-elapsed) <= 2,
           'RECORD_CLOCK')
    disk.reserve(path, dict(sessionId=key, recordedAt=plan['recordedAt'], planSha256=c.digest(plan)))
    return plan


def pending(plan):
    """Recheck the exact seal. Reopening never allocates a replacement start."""
    recorded = c.timestamp(plan['recordedAt'])
    original = _timeline(plan['review'], plan['consent'], recorded)
    c.need(c.canonical(original) == c.canonical(plan), 'TIMELINE')
    key = plan['review']['sessionId']
    seal = c.strict_json(c.local_bytes(RECORD))
    c.need(seal == dict(sessionId=key, recordedAt=plan['recordedAt'], planSha256=c.digest(original)), 'SEAL')
    return original


def credential_files(plan):
    current = pending(plan)
    now = time.time()
    c.need(c.timestamp(current['recordedAt']) <= now < c.timestamp(current['credential']['boundWindow']['start']),
           'PREPARATION_CLOSED')
    scope, template, closeout = _credential(current['review'], c.timestamp(current['recordedAt']), current['consent'])
    return {TR+'SCOPE'+DAY+'.json': c.canonical(scope).encode(),
            TR+'OPERATOR_TEMPLATE'+DAY+'.py.txt': template, TR+'CLOSEOUT'+DAY+'.py.txt': closeout}


def _closed(operation, start, purge, closed, qualification=False):
    c.need(type(closed) is dict and type(closed.get('providerCleanupCalls')) is int
           and closed['providerCleanupCalls'] == 0 and type(closed.get('completedAt')) is str, 'CLEANUP')
    end = c.timestamp(closed['completedAt'])
    worker = 'workerExitConfirmedByTool' if qualification else 'workerExitConfirmed'
    c.need(closed['operationId'] == operation and closed['status'] == PURGED
           and closed[worker] is True and closed['rootAbsent'] is True and closed['beforePurgeEnd'] is True
           and start+60 <= end < purge and end <= time.time(), 'CLEANUP')
    return end


def renewal_candidate(plan, result, closeout):
    plan = pending(plan)
    scope = plan['credential']
    w = scope['boundWindow']
    s = c.timestamp(w['start'])
    done = _closed(scope['operationId'], s, s+240, closeout)
    c.need(result['operationId'] == scope['operationId'] and result['scopeSha256'] == c.digest(scope)
           and result['status'] == 'VALID_THROUGH_CUTOFF' and result['validThrough'] == w['validThrough']
           and all(type(result[k]) is int for k in ('cliReserved','cacheReserved','exitCode'))
           and result['cliReserved'] == result['cacheReserved'] == 1 and result['outputDisposition'] == 'OS_DEVNULL'
           and closeout['sdkCachePreserved'] is True and closeout['retry'] is False
           and result['localResiduals'] == [] and result['exitCode'] == 0
           and all(result[k] is True for k in ('leaderReaped','groupAbsent','onTime','configurationUnchanged'))
           and s <= c.timestamp(result['completedAt']) <= done and c.timestamp(result['completedAt']) < s+180
           and done <= time.time() < s+300, 'CREDENTIAL_PROOF')
    return plan['renewal']


def _stage(plan, stage, resources):
    """Rebuild inventory and timing. No prior decision, qualification or image pin is carried forward."""
    suffix = 'BUILD_' if stage == 'BUILD' else ''
    previous = saved('SA1_BQ20_' + suffix + 'PLAN_CANDIDATE')
    proof = c.strict_json(pinned(HERE.name + '/session_results.json'))
    window = plan[stage]
    spec = proof['stages'][stage]
    pins = {k:previous['resources'][k] for k in ('projectNumberSha256', 'billingAccountSha256')}
    candidate = dict(previous, operationId=plan['review']['operations'][stage], toolCommit=SOURCE,
                     sourceManifestSha256=proof['sourceManifest'], dependencyManifests=proof['dependencies'],
                     window=window, resources={**pins, **resources}, decision=None, qualification=None,
                     retention=dict(previous['retention'], privatePurge=window['purgeEnd']),
                     inventory=t.vectors(previous))
    c.need(stage == previous['stage'] and c.digest(candidate['inventory']) == spec['inventorySha256']
           and candidate['limits'] == spec['limits'] and candidate['resources']['projectNumberSha256'] == t.PROJECT_PIN
           and c.digest(c.local_bytes(c.HERE/'source-manifest.json')) == proof['sourceManifest']
           and all(c.digest(c.local_bytes(c.APP/n)) == h for n,h in proof['dependencies'].items()), 'STAGE_DRIFT')
    launch.validate(candidate, stage)
    return candidate


def _qualify(plan):
    return _stage(plan, 'BUILD_QUALIFY', dict(targetOperationId=plan['review']['operations']['BUILD'],
                                             qualifiedUntil=plan['BUILD']['purgeEnd']))


def qualification_candidate(plan, result, closeout):
    plan = pending(plan)
    renewal = plan['renewal']
    start = c.timestamp(renewal['start'])
    done = _closed(renewal['operationId'], start, start+1320, closeout)
    obs = result['observation']
    c.need(result['operationId'] == renewal['operationId'] and result['scopeSha256'] == c.digest(renewal)
           and result['normalProcessReturn'] is True and result['onTime'] is True
           and result['configurationUnchanged'] is True and obs['outcome'] == 'REPAIR_VERIFIED'
           and result['writes'] == 1 and result['directHttps'] == 9 and result['cliReservations'] == 2
           and closeout['retry'] is False and closeout['sdkCachePreserved'] is True
           and obs['policyWrite'] == 'ACKNOWLEDGED' and obs['roleWrite'] == 'NOT_DISPATCHED'
           and obs['finalRoleMatches'] is True and obs['policyDeltaVerified'] is True
           and obs['accountIdVerified'] is True and set(obs['finalPermissions']) == set(t.PERMISSIONS['identity'])
           and all(flag is True for flag in obs['finalPermissions'].values())
           and start+420 <= c.timestamp(result['completedAt']) <= done
           and c.timestamp(result['completedAt']) < start+1260
           and done <= time.time() < c.timestamp(renewal['qualificationStart']), 'RENEWAL_PROOF')
    return _qualify(plan)


def build_candidate(plan, reference, closeout):
    """Begin review as soon as the independently verified purge is available."""
    plan = pending(plan)
    q = _qualify(plan)
    w = q['window']
    done = _closed(q['operationId'], c.timestamp(w['start']), c.timestamp(w['purgeEnd']), closeout, True)
    raw = c.read_receipt(c.receipt_reference(reference))
    c.need(c.digest(raw) == reference['sha256'], 'QUALIFICATION_DIGEST')
    receipt = c.strict_json(raw)
    obs = receipt['observations']
    c.need(receipt['operationId'] == q['operationId'] and receipt['targetOperationId'] == q['resources']['targetOperationId']
           and receipt['stageScopeSha256'] == c.digest({k:v for k,v in q.items() if k != 'decision'})
           and receipt['inventorySha256'] == c.digest(q['inventory'])
           and receipt['qualifiedUntil'] == plan['BUILD']['purgeEnd']
           and obs['credentialCoverageScope'] == 'THIS_QUALIFICATION_ONLY'
           and obs['credentialCoveredUntil'] == w['purgeEnd']
           and w['start'] <= receipt['checkedAt'] < w['workEnd']
           and c.timestamp(receipt['checkedAt']) <= done <= time.time() < c.timestamp(plan['BUILD']['start'])
           and closeout['canonicalRoot'] == str(launch.canonical_root(q)) and closeout['credentialCachePurged'] is False
           and closeout['globalReleaseLockPreserved'] is True and closeout['noRetry'] is True
           and closeout['qualificationStatus'] == 'BUILD_PREREQUISITES_QUALIFIED', 'QUALIFICATION_SCOPE')
    inputs = c.resolved_inputs(obs['resolvedInputs'])
    _, pins = artifact.prepared_upload(q['resources']['targetOperationId'], inputs, artifact.reconstruct())
    build = _stage(plan, 'BUILD', dict(resolvedInputs=inputs, upload=pins,
                                      qualificationResourcesSha256=receipt['resourcesSha256']))
    build['qualification'] = reference
    times, _ = launch.validate(build, 'BUILD_CLOSEOUT')
    c.qualification_receipt(build, receipt, times)
    c.need(done <= time.time() < times['start'], 'BUILD_PREPARATION_CLOSED')
    return build


def build_review(plan, reference, closeout, policy_at, *, clear_policy, cleanup_verified,
                 cost_reviewed, attended_until, no_overlap):
    # Bind the timing proof to this session without native authority.
    import build_timing as timing
    build = build_candidate(plan, reference, closeout)
    c.need(c.digest(c.local_bytes(timing.__file__)) == plan['review']['timingSha256'], 'TIMING_SOURCE')
    c.need(type(policy_at) is int and policy_at <= time.time()
           and attended_until == c.timestamp(plan['sessionEnd']), 'POLICY_TIME')
    qualification = _qualify(plan)
    raw = c.read_receipt(reference)
    c.need(c.digest(raw) == reference['sha256'], 'QUALIFICATION_DIGEST')
    receipt = c.strict_json(raw)
    c.need(receipt['execution']=='EXTERNAL' and build['decision'] is None, 'BUILD_REVIEW')
    # Native provenance validated above. Only these separate in-memory copies enter the local gate.
    q = dict(qualification, execution='PROOF_ONLY')
    copy = dict(receipt, execution='PROOF_ONLY',
                stageScopeSha256=c.digest({k:v for k,v in q.items() if k!='decision'}))
    facts = timing.Review(int(c.timestamp(closeout['completedAt'])), policy_at,
                          int(c.timestamp(plan['renewal']['expiry'])), attended_until,
                          no_overlap, clear_policy, cleanup_verified, cost_reviewed)
    inputs = (dict(build, execution='PROOF_ONLY'), q, copy, facts)
    timing.review(*inputs)
    return inputs
