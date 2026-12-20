"""TR75 proposal and one-use planning only. No launcher or live decision writer."""
import os
from pathlib import Path
import runpy
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path.insert(0, str(HERE))
import on_demand_74 as prior

c, t, stamp, git = prior.c, prior.t, prior.stamp, prior.git
SOURCE, B, OWNER, DAY, LEAD = prior.SOURCE, prior.B, prior.OWNER, prior.DAY, prior.LEAD
BASE = 'fbc184bd0ed6c2bcc4ed932c9b55f61975a7998b'
TR = 'APP013_P08_TR75_'
R8 = 'APP013_P08_SA1_IT1_R8_'
RECORD = HERE / 'TR75_schedule.json'
REVIEW = HERE / 'TR75_REVIEW.json'
PREVIOUS_END = '2026-12-20T17:28:18Z'
PACKAGE = '10e7ab97ba9620d193aa3ccb2603473efa22d431c989573c97e97a32fc83da2c'
ROOTS = dict(credential='tr75',renewal='it1-r8',BUILD_QUALIFY='sa1-build-qualify',BUILD='sa1-build')


def pinned(name):
    raw = c.local_bytes(G/name)
    c.need(raw == git(G,'show',BASE+':'+name),'TR75_SOURCE')
    return raw


def history():
    def saved(name):
        return c.strict_json(pinned(name),1048576)
    old = saved(HERE.name+'/TR74_PLAN.json')
    previous = saved(HERE.name+'/TR74_REVIEW.json')
    seal = saved(HERE.name+'/TR74_schedule.json')
    expired = saved(prior.R7+'EXPIRED_UNEXECUTED'+DAY+'.json')
    ids = previous['operations']
    c.need(previous == old['review'] and previous['sessionId'] == seal['sessionId'] == expired['sessionId']
           and old['recordedAt'] == seal['recordedAt'] and old['sessionEnd'] == expired['sessionEnd'] == PREVIOUS_END
           and c.digest(old) == seal['planSha256'] == expired['sessionPlanSha256']
           and old['renewal'] == saved(prior.R7+'PLAN'+DAY+'.json')
           and expired['status'] == 'IT1_R7_EXPIRED_UNEXECUTED' and expired['reusable'] is False
           and expired['operatorInvocations'] == expired['iamWrites'] == 0
           and ids == dict(expired['blockedTargets'],credential=expired['credentialOperationId'],
                           renewal=expired['operationId']), 'TR74_RETIREMENT')
    decision,result,closed = (saved(prior.TR+k+DAY+'.json') for k in ('DECISION','RESULT','LOCAL_CLOSEOUT'))
    c.need(decision['operationId'] == result['operationId'] == closed['operationId'] == ids['credential']
           and decision['scopeSha256'] == result['scopeSha256'] == c.digest(old['credential'])
           and c.digest(result) == expired['credentialResultSha256']
           and c.digest(closed) == expired['credentialCloseoutSha256']
           and closed['status'] == prior.PURGED and closed['rootAbsent'] is True
           and closed['workerExitConfirmed'] is True and closed['beforePurgeEnd'] is True
           and closed['retry'] is False, 'TR74_CLOSEOUT')
    for stage,prefix in dict(ROOTS,credential='tr74',renewal='it1-r7').items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+ids[stage]),'PRIOR_ROOT')
    for kind in ('DECISION','RESULT','LOCAL_CLOSEOUT'):
        c.need(not any(G.glob(prior.R7+kind+'_*')),'R7_DRIFT')
    return {previous['sessionId'], *ids.values()}


def operator():
    path = R8+'OPERATOR_TEMPLATE'+DAY+'.py.txt'
    raw = pinned(R8+'EXECUTION_PACKAGE'+DAY+'.json')
    package = c.strict_json(raw,1048576)
    evidence = c.strict_json(pinned(R8+'RESULTS'+DAY+'.json'))
    c.need(c.digest(raw) == evidence['packageSha256'] == PACKAGE
           and package['sourceCommit'] == SOURCE and package['externalActionAuthorized'] is False
           and c.digest(pinned(path)) == package['operatorTemplateSha256']
           and c.digest(pinned(R8+'CLOSEOUT'+DAY+'.py.txt')) == package['closeoutSha256']
           and c.digest(pinned(R8+'VALIDATION'+DAY+'.py.txt')) == evidence['validationSha256'], 'R8_PACKAGE')
    op = runpy.run_path(str(G/path))
    op['verify_package'](package)
    op['verify_history'](c.strict_json(pinned(prior.R7+'RENEWAL_PROPOSAL'+DAY+'.json')))
    c.need(op['CREDENTIAL'] == TR and op['COMMIT'] == op['DECISION_SHA256'] == 'PENDING_IT1_R8_APPROVAL',
           'R8_BOUND')
    return op


def _review(key):
    pinned(HERE.name+'/on_demand_74.py')
    base = prior._review(key)  # Includes retirement checks through TR73 and backend pins.
    ids = {key,*base['operations'].values()}
    c.need(len(ids) == 5 and ids.isdisjoint(history()),'RETIRED_SESSION')
    op = operator()
    c.need(ids.isdisjoint(op['USED_IDS']),'RETIRED_SESSION')
    return dict(base, governanceBase=BASE, plannerSha256=c.digest(c.local_bytes(__file__)),
                credentialScopeSha256=c.digest(pinned(prior.TR+'SCOPE'+DAY+'.json')),
                earliestApproval=PREVIOUS_END, renewalPackageSha256=PACKAGE, approvalScope='TR75_ONCE_ONLY')


def review():
    return _review(str(uuid.uuid4()))


def _credential(reviewed, recorded, consent):
    scope = c.strict_json(pinned(prior.TR+'SCOPE'+DAY+'.json'),1048576)
    def derive(kind,pin):
        raw = pinned(prior.TR+kind+DAY+'.py.txt')
        c.need(c.digest(raw)==scope[pin], 'TEMPLATE')
        return raw.replace(b'TR74',b'TR75').replace(b'tr74',b'tr75')
    template = derive('OPERATOR_TEMPLATE','operatorTemplateSha256')
    closeout = derive('CLOSEOUT','closeoutSha256')
    start = recorded + LEAD
    w = {k:stamp(start+scope['relativeSeconds'][k]) for k in ('cutoff','closeoutEnd','purgeEnd','validThrough')}
    w.update(start=stamp(start), reachableUntilIfConfirmed=stamp(start+7200))
    scope.update(operationId=reviewed['operations']['credential'], reservation='owner-renewal-tr75-'+reviewed['sessionId'],
                 earliestStart=w['start'], boundWindow=w, recordedAt=stamp(recorded), approvedAt=consent['approvedAt'],
                 earliestStartBasis='Recorded TR75 decision plus 120 seconds, frozen once.',
                 reviewSha256=c.digest(reviewed), operatorTemplateSha256=c.digest(template),
                 closeoutSha256=c.digest(closeout))
    return scope, template, closeout


def _timeline(reviewed, consent, recorded):
    c.need(type(reviewed) is dict and c.canonical(reviewed) == c.canonical(_review(reviewed.get('sessionId'))), 'REVIEW')
    c.need(type(consent) is dict and set(consent) == {
        'reviewSha256', 'owner', 'decision', 'approvedAt', 'noOverlapConfirmed', 'attendThroughEnd'
    } and consent['owner'] == OWNER and consent['decision'] == 'APPROVE_TR75_ON_DEMAND_ONCE'
           and consent['reviewSha256'] == c.digest(reviewed)
           and consent['noOverlapConfirmed'] is True and consent['attendThroughEnd'] is True, 'READINESS')
    s = recorded + LEAD
    c.need(s-600 <= c.timestamp(consent['approvedAt']) <= recorded, 'DECISION_AGE')
    c.need(c.timestamp(PREVIOUS_END) <= c.timestamp(consent['approvedAt']), 'PRIOR_SESSION')
    scope, _, _ = _credential(reviewed, recorded, consent)
    ids = reviewed['operations']
    renewal = dict(operationId=ids['renewal'], packageSha256=PACKAGE, start=stamp(s+300),
                   qualificationStart=stamp(s+1980), buildStart=stamp(s+3420), expiry=stamp(s+6960))
    operator()['validate_schedule'](renewal)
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
    for stage,prefix in ROOTS.items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+reviewed['operations'][stage]), 'PRIOR_ROOT')
    for pattern in (TR+'*',R8+'PLAN_*',R8+'DECISION_*',R8+'RESULT_*',R8+'LOCAL_CLOSEOUT_*'):
        c.need(not any(G.glob(pattern)), 'PRIOR_OPERATION')
    c.need(not git(G, 'ls-tree', 'HEAD', '--', str(Path(HERE.name) / 'TR75_schedule.json')), 'ALREADY_RECORDED')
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
    return {TR+'REVIEW'+DAY+'.json': c.canonical(current['review']).encode(),
            TR+'SCOPE'+DAY+'.json': c.canonical(scope).encode(),
            TR+'OPERATOR_TEMPLATE'+DAY+'.py.txt': template, TR+'CLOSEOUT'+DAY+'.py.txt': closeout}


def credential_terms(plan):
    """Fields for comparison only. Live permission and an actual owner reply are never generated."""
    scoped = pending(plan)
    scope = scoped['credential']
    terms = {k:scope[k] for k in ('owner','operationId','sourceCommit','reservation','reviewSha256','approvedAt')}
    w = scope['boundWindow']
    terms.update({k:w[k] for k in ('start','cutoff','closeoutEnd','purgeEnd','validThrough')})
    return dict(terms,approvalScope='TR75_ONCE_ONLY',scopeSha256=c.digest(scope),
                reachableFrom=scoped['recordedAt'],reachableUntil=scoped['sessionEnd'],
                approvalRecordedAt=scoped['recordedAt'],decision=None,externalActionAuthorized=False)
