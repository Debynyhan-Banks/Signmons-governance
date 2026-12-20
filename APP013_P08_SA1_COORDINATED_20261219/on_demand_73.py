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
RECORD = HERE / 'TR73_schedule.json'
G = HERE.parent
B = G.parent / 'signmons-backend-r08-recovery'
sys.path.insert(0, str(B / 'evidence/APP-013/p08-sa1-release-local-20261129'))
import artifact
import contract as c
import launch
import transport as t

BASE = 'f7724527ebe3874a7f80227c31afb61e7b9225d3'
SOURCE = '6f77aee3afcfe03180ffff0c72667a548a9e9d85'
TR = 'APP013_P08_TR73_'
R6 = 'APP013_P08_SA1_IT1_R6_TR73_'
DAY = '_20261220'  # Review revision, never a start date.
LEAD = 120
OWNER = 'Debynyhan Banks'
PURGED = 'LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED'


def git(repo, *args):
    return subprocess.check_output(['/usr/bin/git', *args], cwd=repo, timeout=10)


NEW_FILES = {
    HERE.name+'/TR72_EXPIRED_20261220.json': 'c53c064413af93cad136f20de2546fc3e45aa0b2861fac632380d967e9ba732e',
    R6+'OPERATOR_TEMPLATE'+DAY+'.py.txt': '95a50addf49a4d479658c909eae6f3a6039e7ea34a089f011796e18ee437800b',
    R6+'EXECUTION_PACKAGE'+DAY+'.json': '844973455c0524502209951b0a7a25470e7d2f76a2e05fb6cfbd54c405e9365c',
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


def retired():
    """Only the exact, closed December 19 session may precede this review."""
    end = c.strict_json(pinned(HERE.name+'/TR72_EXPIRED_20261220.json'))
    plan = c.strict_json(pinned(HERE.name+'/TR72_PLAN.json'),1048576)
    seal = c.strict_json(pinned(HERE.name+'/TR72_schedule.json'))
    result, close = saved('TR72_RESULT'), saved('TR72_LOCAL_CLOSEOUT')
    ids = plan['review']['operations']
    c.need(end['status']=='SESSION_EXPIRED_R6_UNEXECUTED' and end['reusable'] is False
           and c.digest(plan)==seal['planSha256']==end['planSha256']
           and plan['review']==end['retiredReview'] and plan['sessionEnd']==end['sessionEnd']<end['observedAt']
           and c.timestamp(end['observedAt']) <= time.time()
           and c.digest(result)==end['credentialResultSha256'] and c.digest(close)==end['credentialCloseoutSha256']
           and close['operationId']==result['operationId']==ids['credential']
           and close['rootAbsent'] is True and close['workerExitConfirmed'] is True
           and plan['renewal']==saved('SA1_IT1_R6_PLAN')
           and c.digest(plan['renewal'])==end['renewalPlanSha256'], 'PRIOR_SESSION')
    for kind in ('DECISION','RESULT','LOCAL_CLOSEOUT'):
        c.need(not any(G.glob('APP013_P08_SA1_IT1_R6_'+kind+'_*')), 'PRIOR_R6_EVIDENCE')
    for name, prefix in dict(credential='tr72',renewal='it1-r6',BUILD_QUALIFY='sa1-build-qualify',BUILD='sa1-build').items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+ids[name]), 'PRIOR_ROOT')
    return {plan['review']['sessionId'], *ids.values()}


def review():
    """A new untimed review has no decision, start, reservation or access."""
    return _review(str(uuid.uuid4()))


def _review(key):
    c.need(c.matches(c.UUID, key) and uuid.UUID(key).version == 4, 'SESSION_ID')
    ids = {name: str(uuid.uuid5(uuid.UUID(key), 'SA1/' + name))
           for name in ('credential', 'renewal', 'BUILD_QUALIFY', 'BUILD')}
    c.need({key, *ids.values()}.isdisjoint(retired()), 'RETIRED_TR72')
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
                attendanceSecondsAfterStart=7200, decision=None, externalActionAuthorized=False)


def _credential(reviewed, recorded, consent):
    """Retain the reviewed worker and purge. Replace only identity and time binding."""
    scope = saved('TR72_SCOPE')
    def derive(kind, pin):
        raw = pinned('APP013_P08_TR72_' + kind + '_20261219.py.txt')
        c.need(c.digest(raw) == scope[pin], 'TEMPLATE')
        return raw.replace(b'TR72',b'TR73').replace(b'tr72',b'tr73').replace(b'_20261219',b'_20261220')
    closeout = derive('CLOSEOUT', 'closeoutSha256')
    template = derive('OPERATOR_TEMPLATE', 'operatorTemplateSha256')
    start = recorded + LEAD
    valid = ('cutoff', 'closeoutEnd', 'purgeEnd', 'validThrough')
    w = {k:stamp(start + scope['relativeSeconds'][k]) for k in valid}
    w.update(start=stamp(start), reachableUntilIfConfirmed=stamp(start+7200))
    scope.update(operationId=reviewed['operations']['credential'],
                 reservation='owner-renewal-tr73-' + reviewed['sessionId'],
                 earliestStart=w['start'], boundWindow=w, recordedAt=stamp(recorded), approvedAt=consent['approvedAt'],
                 earliestStartBasis='Recorded TR73 decision plus 120 seconds, frozen once.',
                 bindRule='Separate committed decision with continuous attended coverage. No late start or retry.',
                 reviewSha256=c.digest(reviewed), operatorTemplateSha256=c.digest(template),
                 closeoutSha256=c.digest(closeout))
    return scope, template, closeout


def _timeline(reviewed, consent, recorded):
    c.need(type(reviewed) is dict and c.canonical(reviewed) == c.canonical(_review(reviewed.get('sessionId'))), 'REVIEW')
    c.need(type(consent) is dict and set(consent) == {
        'reviewSha256', 'owner', 'decision', 'approvedAt', 'noOverlapConfirmed', 'attendThroughEnd'
    } and consent['owner'] == OWNER and consent['decision'] == 'APPROVE_TR73_ON_DEMAND_ONCE'
           and consent['reviewSha256'] == c.digest(reviewed)
           and consent['noOverlapConfirmed'] is True and consent['attendThroughEnd'] is True, 'READINESS')
    s = recorded + LEAD
    c.need(s-600 <= c.timestamp(consent['approvedAt']) <= recorded, 'DECISION_AGE')
    scope, _, _ = _credential(reviewed, recorded, consent)
    ids = reviewed['operations']
    pkg = pinned(R6 + 'EXECUTION_PACKAGE' + DAY + '.json')
    operator = R6 + 'OPERATOR_TEMPLATE' + DAY + '.py.txt'
    c.need(c.digest(pinned(operator)) == c.strict_json(pkg, 1048576)['operatorTemplateSha256'], 'R6_SOURCE')
    renewal = dict(operationId=ids['renewal'], packageSha256=c.digest(pkg), start=stamp(s+300),
                   qualificationStart=stamp(s+1980), buildStart=stamp(s+3420), expiry=stamp(s+6960))
    runpy.run_path(str(G / operator))['validate_schedule'](renewal)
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
    path = RECORD
    for pattern in (TR+'*',R6+'PLAN_*',R6+'DECISION_*',R6+'RESULT_*',R6+'LOCAL_CLOSEOUT_*'):
        c.need(not any(G.glob(pattern)), 'PRIOR_OPERATION')
    c.need(not git(G, 'ls-tree', 'HEAD', '--', str(Path(HERE.name) / 'TR73_schedule.json')), 'ALREADY_RECORDED')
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
