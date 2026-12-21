"""TR78 proposal and one-use planning only. No launcher or live decision writer."""
import os
from pathlib import Path
import runpy
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path.insert(0, str(HERE))
import on_demand_75 as prior

c, t, stamp, git = prior.c, prior.t, prior.stamp, prior.git
import on_demand_77 as last
SOURCE, B, OWNER, DAY, LEAD = '3acf9aeded35a8bf49d26bb547a38c2114140e69', prior.B, prior.OWNER, '_20261221', prior.LEAD
BASE = '37788af4abf6d68b8ea5de2f7bc64cb4260751d6'
TR = 'APP013_P08_TR78_'
R11 = 'APP013_P08_SA1_IT1_R11_'
RECORD = HERE / 'TR78_schedule.json'
REVIEW = HERE / 'TR78_REVIEW.json'
PREVIOUS_END = '2026-12-21T16:56:54Z'
PACKAGE = 'd7621fec48fa887a19aed5248b3fba7c190fd826594e868725f407c7d0dc127a'
REVIEW_PINS = {
    "APP013_P08_SA1_IT1_R11_CLOSEOUT_20261221.py.txt": "173eb5629a162405700b23d5536f52d672d97ff9d05c3526daf9a082b11fd8bd",
    "APP013_P08_SA1_IT1_R11_EXECUTION_PACKAGE_20261221.json": "d7621fec48fa887a19aed5248b3fba7c190fd826594e868725f407c7d0dc127a",
    "APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt": "ba3c1da95a87d969d93e417c3d0fe4d972779d9f1598cf41bc84c5121b4e14a3",
    "APP013_P08_SA1_IT1_R11_PREDECESSOR_20261221.json": "dcc36c7cafd89ed6ee08f13a581785e5956d4fbe47f4959d4fff1d5cf111d1cb",
    "APP013_P08_SA1_IT1_R11_RESULTS_20261221.json": "9dffed72a74df194740fcf55b32f0789314c452c93719bbbbf005d8103098342",
    "APP013_P08_SA1_IT1_R11_VALIDATION_20261221.py.txt": "78cce4c414e0742886616a2d484cbbf966319b2c52cfee40449810ac2b6eabbe"
}
ROOTS = dict(credential='tr78',renewal='it1-r11',BUILD_QUALIFY='sa1-build-qualify',BUILD='sa1-build')


CLOSURE_PIN = 'cdb0a9947bbac4f5a49e083185bd5d7045cb166e9c71306fc847e7a96d02462f'
c.need(c.digest(c.local_bytes(HERE/'early_closure.py')) == CLOSURE_PIN, 'CLOSURE_SOURCE')
import early_closure as closure


def pinned(name):
    raw = c.local_bytes(G/name)
    if name in REVIEW_PINS:
        c.need(c.digest(raw) == REVIEW_PINS[name], 'TR78_SOURCE')
    else:
        c.need(raw == git(G,'show',BASE+':'+name),'TR78_SOURCE')
    return raw


def history():
    retired = last.history()
    expired = c.strict_json(pinned('APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.json'))
    c.need(expired['status']=='BQ23_EXPIRED_UNEXECUTED' and expired['reusable'] is False, 'RETIREMENT')
    h = c.strict_json(pinned(R11+'PREDECESSOR'+DAY+'.json'))
    plan = c.strict_json(pinned(HERE.name+'/TR77_PLAN.json'),1048576)
    seal = c.strict_json(pinned(HERE.name+'/TR77_schedule.json'))
    review = c.strict_json(pinned(HERE.name+'/TR77_REVIEW.json'))
    ids = review['operations']
    c.need(c.digest(plan)==seal['planSha256'] and plan['review']==review
           and review['sessionId']==seal['sessionId']==h['sessionId']
           and ids==dict(h['blockedTargets'],credential=h['credentialOperationId'],renewal=h['operationId'])
           and h['sessionEnd']==plan['sessionEnd']==PREVIOUS_END
           and h['priorExpiry']<PREVIOUS_END and h['reusable'] is False, 'TR77_RETIREMENT')
    for stage,prefix in last.ROOTS.items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+ids[stage]),'PRIOR_ROOT')
    prefix='APP013_P08_SA1_BQ23_'
    expected=git(G,'ls-tree','--name-only',BASE).decode().splitlines()
    c.need({p.name for p in G.glob(prefix+'*')}=={n for n in expected if n.startswith(prefix)}, 'BQ23_DRIFT')
    return retired | {h['sessionId'], *ids.values()}


def operator():
    path = R11+'OPERATOR_TEMPLATE'+DAY+'.py.txt'
    raw = pinned(R11+'EXECUTION_PACKAGE'+DAY+'.json')
    package = c.strict_json(raw,1048576)
    evidence = c.strict_json(pinned(R11+'RESULTS'+DAY+'.json'))
    c.need(c.digest(raw) == evidence['packageSha256'] == PACKAGE
           and package['sourceCommit'] == SOURCE and package['externalActionAuthorized'] is False
           and c.digest(pinned(path)) == package['operatorTemplateSha256']
           and c.digest(pinned(R11+'CLOSEOUT'+DAY+'.py.txt')) == package['closeoutSha256']
           and c.digest(pinned(R11+'VALIDATION'+DAY+'.py.txt')) == evidence['validationSha256'], 'R11_PACKAGE')
    op = runpy.run_path(str(G/path))
    op['verify_package'](package)
    op['verify_history'](c.strict_json(pinned(prior.prior.R7+'RENEWAL_PROPOSAL'+prior.DAY+'.json')))
    c.need(op['CREDENTIAL'] == TR and op['COMMIT'] == op['DECISION_SHA256'] == 'PENDING_IT1_R11_APPROVAL',
           'R11_BOUND')
    return op


def _review(key):
    c.need(c.matches(c.UUID,key) and uuid.UUID(key).version==4, 'SESSION_ID')
    ops = {stage:str(uuid.uuid5(uuid.UUID(key),'SA1/'+stage)) for stage in ROOTS}
    ids = {key,*ops.values()}
    c.need(len(ids)==5 and ids.isdisjoint(history()),'RETIRED_SESSION')
    op = operator()
    c.need(ids.isdisjoint(op['USED_IDS']),'RETIRED_SESSION')
    c.need(git(B,'rev-parse','HEAD').decode().strip()==SOURCE and c.verify_local()
           and c.strict_json(c.local_bytes(c.HERE/'release-binding.json'))==c.DISABLED, 'SOURCE')
    build = c.strict_json(pinned(HERE.name+'/build_package.json'))
    terms = c.strict_json(pinned(HERE.name+'/qualification_terms.json'))
    proposal = c.strict_json(pinned(HERE.name+'/qualification_session.json'))
    tests = c.strict_json(pinned(HERE.name+'/qualification_integration_results.json'))
    c.need(c.digest(proposal)==tests['sessionSha256'] and tests['externalActionAuthorized'] is False
           and tests['proofRootPurged'] is True and proposal['earliestDecision']==PREVIOUS_END
           and proposal['qualificationTermsSha256']==c.digest(terms)
           and terms['plannerSha256']==c.digest(pinned(HERE.name+'/qualification_timing.py'))
           and terms['inventorySha256']==c.digest(t.vectors(dict(stage='BUILD_QUALIFY')))
           and terms['limits']==c.LIMITS['BUILD_QUALIFY'] and terms['latestStart']==1980
           and terms['latestRecording']==1860 and terms['coverageThrough']==3060
           and terms['buildAnchor']==3420 and terms['minimumGap']==360, 'QUALIFICATION_TERMS')
    c.need(build['backend']==SOURCE and build['externalActionAuthorized'] is False
           and c.digest(build)==proposal['buildPackageSha256']
           and c.digest(proposal['renewal']['replaceOnly'])==op['predecessor']()['priorBindingSha256']
           and build['sourceManifest']==c.digest(c.local_bytes(c.HERE/'source-manifest.json'))
           and all(c.digest(c.local_bytes(c.APP/n))==pin for n,pin in build['dependencies'].items()),
           'BUILD_PACKAGE')
    return dict(sessionId=key, operations=ops, qualificationTermsSha256=c.digest(terms),
                qualificationEnvelope=dict(earliestAfterPurge=360,lead=120,recordThrough=1860,
                                           latestStart=1980,purgeBy=3060,decision=None),
                qualificationPackageSha256=c.digest(c.local_bytes(HERE/'qualification_24.py')),
                proposalSha256=c.digest(proposal), sourceCommit=SOURCE, governanceBase=BASE,
                plannerSha256=c.digest(c.local_bytes(__file__)), owner=OWNER,
                credentialScopeSha256=c.digest(pinned(prior.TR+'SCOPE'+prior.DAY+'.json')),
                leadSeconds=LEAD, attendanceSecondsAfterStart=7200, earliestApproval=PREVIOUS_END,
                timingSha256=c.digest(pinned(HERE.name+'/build_timing.py')), buildPackageSha256=c.digest(build),
                reviewAfterQualificationPurge=True, advanceIam=op['advance_terms'](ops['renewal']),
                renewalPackageSha256=PACKAGE, approvalScope='TR78_ONCE_ONLY',
                decision=None, externalActionAuthorized=False)


def review():
    return _review(str(uuid.uuid4()))


def _credential(reviewed, recorded, consent):
    scope = c.strict_json(pinned(prior.TR+'SCOPE'+prior.DAY+'.json'),1048576)
    def derive(kind,pin):
        raw = pinned(prior.TR+kind+prior.DAY+'.py.txt')
        c.need(c.digest(raw)==scope[pin], 'TEMPLATE')
        return raw.replace(b'TR75',b'TR78').replace(b'tr75',b'tr78').replace(b'_20261220',b'_20261221')
    template = derive('OPERATOR_TEMPLATE','operatorTemplateSha256')
    closeout = derive('CLOSEOUT','closeoutSha256')
    c.need(c.timestamp(consent['approvedAt']) >= c.timestamp(PREVIOUS_END), 'PRIOR_SESSION')
    scope['sourceCommit'] = SOURCE
    start = recorded + LEAD
    w = {k:stamp(start+scope['relativeSeconds'][k]) for k in ('cutoff','closeoutEnd','purgeEnd','validThrough')}
    w.update(start=stamp(start), reachableUntilIfConfirmed=stamp(start+7200))
    scope.update(operationId=reviewed['operations']['credential'], reservation='owner-renewal-tr78-'+reviewed['sessionId'],
                 earliestStart=w['start'], boundWindow=w, recordedAt=stamp(recorded), approvedAt=consent['approvedAt'],
                 earliestStartBasis='Recorded TR78 decision plus 120 seconds, frozen once.',
                 reviewSha256=c.digest(reviewed), operatorTemplateSha256=c.digest(template),
                 closeoutSha256=c.digest(closeout))
    return scope, template, closeout


def _timeline(reviewed, consent, recorded):
    c.need(type(reviewed) is dict and c.canonical(reviewed) == c.canonical(_review(reviewed.get('sessionId'))), 'REVIEW')
    c.need(type(consent) is dict and set(consent) == {
        'reviewSha256', 'owner', 'decision', 'approvedAt', 'noOverlapConfirmed', 'attendThroughEnd'
    } and consent['owner'] == OWNER and consent['decision'] == 'APPROVE_TR78_ON_DEMAND_ONCE'
           and consent['reviewSha256'] == c.digest(reviewed)
           and consent['noOverlapConfirmed'] is True and consent['attendThroughEnd'] is True, 'READINESS')
    s = recorded + LEAD
    c.need(s-600 <= c.timestamp(consent['approvedAt']) <= recorded, 'DECISION_AGE')
    scope, _, _ = _credential(reviewed, recorded, consent)
    ids = reviewed['operations']
    renewal = dict(operationId=ids['renewal'], packageSha256=PACKAGE, start=stamp(s+300),
                   qualificationStart=stamp(s+1980), buildStart=stamp(s+3420), expiry=stamp(s+6960))
    operator()['validate_schedule'](renewal)
    def window(stage, start):
        return {k:stamp(c.timestamp(start)+offset)
                for k, offset in zip(c.WINDOW_KEYS, c.OFFSETS[stage], strict=True)}
    # The sealed qualification window is a latest-start envelope, never a dispatch plan.
    qualify = window('BUILD_QUALIFY', renewal['qualificationStart'])
    build = window('BUILD', renewal['buildStart'])
    c.need(qualify['purgeEnd'] == scope['boundWindow']['validThrough']
           and build['purgeEnd'] == stamp(s+6900) < renewal['expiry'] < stamp(s+7200), 'HORIZONS')
    spec = c.strict_json(pinned(HERE.name+'/build_package.json'))
    for stage,times in [('BUILD_QUALIFY',qualify),('BUILD',build)]:
        c.need(times=={k:stamp(s+n) for k,n in spec['stages'][stage]['secondsFromStart'].items()}, 'BUILD_CLOCK')
    return dict(review=reviewed, consent=consent, recordedAt=stamp(recorded),
                credential=scope, renewal=renewal, BUILD_QUALIFY=qualify, BUILD=build,
                sessionEnd=stamp(s+7200), externalActionAuthorized=False)


def record(reviewed, consent):
    """One exclusive, non-secret planning record per review. No operator is bound here."""
    with closure.exclusive():
        return _reserve(reviewed, consent)


def verify_files():
    scope=c.strict_json(pinned(prior.TR+'SCOPE'+prior.DAY+'.json'),1048576)
    renewal=c.strict_json(pinned(R11+'EXECUTION_PACKAGE'+DAY+'.json'),1048576)
    sdk={}
    for n,h in renewal['sourceFiles'].items():
        c.need(c.digest(c.local_bytes(B/n))==h==c.digest(git(B,'show',SOURCE+':'+n)), 'SOURCE')
    for inventory in (scope['sdkFiles'],renewal['sdkFiles'],
                      c.strict_json(pinned('APP013_P08_SA1_BQ23_PLAN_CANDIDATE_20261221.json'),1048576)['sdkReview']['files']):
        for n,h in inventory.items():
            c.need(Path(n).is_relative_to('/opt/homebrew') and sdk.setdefault(n,h)==h,'SDK_INVENTORY')
    c.need(len(sdk)==1330 and all(c.digest(Path(n).read_bytes())==h for n,h in sdk.items()),'SDK_DRIFT')
    return len(sdk)


def _reserve(reviewed, consent):
    first = time.time()
    origin = time.monotonic()
    recorded = int(first)
    plan = _timeline(reviewed, consent, recorded)
    key = reviewed['sessionId']
    c.need(c.canonical(reviewed).encode() == c.local_bytes(REVIEW), 'UNTIMED_REVIEW')
    if RECORD.parent == HERE:
        c.need(git(G,'show','HEAD:'+HERE.name+'/TR78_REVIEW.json')==c.canonical(reviewed).encode()
               and git(G,'show','HEAD:APP013_P08_SA1_TR78_ADVANCE_20261221.json')==c.canonical(reviewed).encode(),
               'REVIEW_COMMIT')
        for filename in ('on_demand_78.py','qualification_24.py'):
            c.need(git(G,'show','HEAD:'+HERE.name+'/'+filename)==c.local_bytes(HERE/filename),'SOURCE')
        for filename in REVIEW_PINS:
            c.need(git(G,'show','HEAD:'+filename)==pinned(filename),'SOURCE')
        for filename in ('APP013_P08_SA1_BQ24_OPERATOR_TEMPLATE_20261221.py.txt',
                         'APP013_P08_SA1_BQ24_CLOSEOUT_TEMPLATE_20261221.py.txt'):
            c.need(git(G,'show','HEAD:'+filename)==c.local_bytes(G/filename),'SOURCE')
        c.need(not any(os.path.lexists(HERE/n) for n in
               ['TR78_PLAN.json','BQ24_schedule.json','BQ24_admission.json']),'PRIOR_OPERATION')
        verify_files()
        proposal = c.strict_json(pinned(HERE.name+'/qualification_session.json'))
        c.need(key==proposal['sessionId'] and reviewed['operations']==proposal['operations']
               and reviewed['advanceIam']==proposal['renewal']
               and c.local_bytes(G/'APP013_P08_SA1_TR78_ADVANCE_20261221.json')==c.canonical(reviewed).encode(),
               'ADVANCE_REVIEW')
    path = RECORD
    for stage,prefix in ROOTS.items():
        c.need(not os.path.lexists('/private/tmp/signmons-'+prefix+'-'+reviewed['operations'][stage]), 'PRIOR_ROOT')
    for pattern in (TR+'*','APP013_P08_SA1_BQ24_OWNER_*','APP013_P08_SA1_BQ24_FINAL_*',R11+'PLAN_*',R11+'DECISION_*',R11+'RESULT_*',R11+'LOCAL_CLOSEOUT_*'):
        c.need(not any(G.glob(pattern)), 'PRIOR_OPERATION')
    c.need(not git(G, 'ls-tree', 'HEAD', '--', str(Path(HERE.name) / 'TR78_schedule.json')), 'ALREADY_RECORDED')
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
    return dict(terms,approvalScope='TR78_ONCE_ONLY',scopeSha256=c.digest(scope),
                reachableFrom=scoped['recordedAt'],reachableUntil=scoped['sessionEnd'],
                approvalRecordedAt=scoped['recordedAt'],decision=None,externalActionAuthorized=False)



def iam_preview(plan):
    """Display only. A sealed timeline proves neither cleanup nor owner consent to IAM."""
    current = pending(plan)
    start = c.timestamp(current['credential']['boundWindow']['start'])
    terms = current['review']['advanceIam']
    times = {name:stamp(start+offset) for name,offset in terms['relativeSeconds'].items()}
    renewal = current['renewal']
    c.need(times['anchor'] == renewal['start'] and times['expiry'] == renewal['expiry']
           and terms['operationId'] == renewal['operationId'], 'IAM_PREVIEW')
    return dict(terms, utc=times, packageSha256=renewal['packageSha256'],
                reviewSha256=c.digest(current['review']), sessionEnd=current['sessionEnd'])
