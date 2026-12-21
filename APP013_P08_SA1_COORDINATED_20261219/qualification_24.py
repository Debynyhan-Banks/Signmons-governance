"""BQ24 operational review and receipt guards. No decision generator or automatic launch."""
import os
from pathlib import Path
import runpy
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import on_demand_78 as session
from on_demand_78 import G, c, git, stamp, t
import bq23_candidate as previous

builder = session.prior.prior
Q = 'BUILD_QUALIFY'
PREFIX = 'APP013_P08_SA1_BQ24_'
DAY = session.DAY
ADVANCE = 'APP013_P08_SA1_TR78_ADVANCE_20261221.json'
SLOT = HERE/'BQ24_schedule.json'
ENTRY = HERE/'BQ24_admission.json'


def name(kind, suffix='.json'):
    return PREFIX+kind+DAY+suffix


def snapshot(revision, path):
    c.need(c.matches(r'[0-9a-f]{40}',revision),'REVISION')
    raw = git(G,'show',revision+':'+path)
    c.need(raw==c.local_bytes(G/path),'SNAPSHOT')
    return c.strict_json(raw,1048576)


def verify_renewal(plan, decision, result, purge, review, credential, renewal_commit):
    renewal = plan['renewal']
    op = session.operator()
    start = op['validate_schedule'](renewal)
    c.need(decision['owner'] == session.OWNER and decision['decision'] == 'APPROVE_EXACT_IT1_R11_RENEWAL_ONCE'
           and decision['approvalScope'] == 'IT1_R11_ONCE_ONLY' and decision['noOverlapConfirmed'] is True
           and decision['externalActionAuthorized'] is True and decision['retry'] is False
           and decision['approvedSpendUsd'] == 0 and decision['review'] == review
           and decision['credentialCloseout'] == credential and decision['sourceCommit'] == session.SOURCE
           and decision['sessionSha256'] == c.digest(plan['review']) == c.digest(snapshot(review,ADVANCE))
           and renewal['packageSha256'] == session.PACKAGE
           and decision['expiry'] == renewal['expiry'], 'BQ24_RENEWAL_AUTHORITY')
    c.need(decision['operationId'] == result['operationId'] == purge['operationId'] == renewal['operationId']
           and result['decisionCommit'] == renewal_commit
           and result['decisionSha256'] == purge['decisionSha256'] == c.digest(decision)
           and result['scopeSha256'] == decision['scopeSha256'] == c.digest(renewal)
           and result['entry'] == decision['entry'], 'BQ24_EVIDENCE')
    obs = result['observation']
    c.need(obs is not None and type(obs) is dict and obs.get('policyDeltaVerified') is True
           and obs.get('finalRoleMatches') is True and obs.get('policyWrite')=='ACKNOWLEDGED'
           and obs.get('roleWrite')=='NOT_DISPATCHED', 'BQ24_RENEWAL_RESULT')
    c.need(result['phase'] == 'HTTP' and result['category'] == 'OBSERVATION_COMPLETE'
           and all(result[k] is True for k in ('onTime','normalProcessReturn','configurationUnchanged'))
           and all(type(result[k]) is int and result[k] == v for k,v in
                   dict(writes=1,cliReservations=2,directHttps=9,directCacheReads=0,sql=0).items())
           and type(obs) is dict and obs['outcome'] == 'REPAIR_VERIFIED'
           and obs['accountPermissions']['iam.serviceAccounts.getAccessToken'] is False
           and obs['finalPermissions'] == dict.fromkeys(session.t.PERMISSIONS['identity'], True)
           and all(v is True for v in obs['finalPermissions'].values())
           and obs['ledger'] == [dict(step=step, httpStatus=200, category='HTTP_RESPONSE')
                                 for step in op['STEPS']], 'BQ24_RENEWAL_RESULT')
    c.need(purge['beforeCloseoutEnd'] is True and purge['retry'] is False and purge['sdkCachePreserved'] is True
           and not os.path.lexists('/private/tmp/signmons-it1-r11-'+renewal['operationId']), 'BQ24_PURGE')
    end = builder._closed(renewal['operationId'], start, start+1320, purge)
    pkg = c.strict_json(session.pinned(session.R11+'EXECUTION_PACKAGE'+session.DAY+'.json'),1048576)
    check = runpy.run_path(str(G/(session.R11+'CLOSEOUT'+session.DAY+'.py.txt')))
    check['observation'](obs, pkg, result['directHttps'], result['writes'])
    ns=op['authority'].__globals__
    ns.update(COMMIT=renewal_commit,DECISION_SHA256=c.digest(decision))
    op['authority'](pkg,renewal,decision,start)
    done = op['credential_proof'](renewal, decision)
    first, stop, _ = op['interval'](start, decision, done)
    completed = c.timestamp(result['completedAt'])
    c.need(first + op['SETTLE_SECONDS'] <= completed <= end < start+1260 and stop <= end
           and end < c.timestamp(renewal['qualificationStart']), 'BQ24_ORDER')
    return int(end)


def prerequisites(review, credential, renewal_commit, closeout):
    """Reconstruct all prerequisites from committed evidence, including independent purge."""
    c.need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode,'INTERPRETER')
    refs = (review,credential,renewal_commit,closeout)
    c.need(len(set(refs))==4 and all(c.matches(r'[0-9a-f]{40}',r) for r in refs),'REVISIONS')
    for older,newer in zip(refs,refs[1:]):
        c.need(git(G,'rev-parse',newer+'^').strip().decode()==older or
               older in git(G,'rev-list',newer).decode().splitlines(),'ORDER')
    c.need(closeout in git(G,'rev-list','HEAD').decode().splitlines(), 'BRANCH')
    approved = snapshot(review,ADVANCE)
    plan = session.pending(snapshot(credential,HERE.name+'/TR78_PLAN.json'))
    c.need(approved==plan['review']==snapshot(review,HERE.name+'/TR78_REVIEW.json')
           and approved['sessionId']==c.strict_json(session.pinned(HERE.name+'/qualification_session.json'))['sessionId']
           and approved['qualificationPackageSha256']==c.digest(c.local_bytes(__file__))
           and c.canonical(approved)==c.canonical(session._review(approved['sessionId']))
           and snapshot(credential,HERE.name+'/TR78_schedule.json')['planSha256']==c.digest(plan)
           and plan['renewal']==snapshot(credential,session.R11+'PLAN'+DAY+'.json'),'PREDECESSOR')
    for path in [HERE.name+'/qualification_24.py',HERE.name+'/on_demand_78.py',
                 name('OPERATOR_TEMPLATE','.py.txt'),name('CLOSEOUT_TEMPLATE','.py.txt')]:
        c.need(c.local_bytes(G/path)==git(G,'show',review+':'+path),'TEMPLATE')
    def read(kind, rev=closeout):
        return snapshot(rev,session.R11+kind+DAY+'.json')
    decision = read('DECISION',renewal_commit)
    result, purge = read('RESULT'), read('LOCAL_CLOSEOUT')
    done = verify_renewal(plan,decision,result,purge,review,credential,renewal_commit)
    return plan,done


def schedule(plan, done, approval):
    """Determine one immutable window after R11. No old approval or derived target."""
    review = plan['review']
    ids = review['operations']
    origin = int(c.timestamp(plan['credential']['boundWindow']['start']))
    c.need(set(approval)=={'owner','decision','noOverlapConfirmed','approvalRecordedAt','approvedAt',
                           'recordedMonotonicNs','operationId','targetOperationId','review','credentialCloseout',
                           'renewalDecision','renewalCloseout','sessionSha256','reachableThrough','retry',
                           'approvedSpendUsd','externalActionAuthorized'}
           and approval['owner']==session.OWNER and approval['decision']=='APPROVE_BQ24_ON_DEMAND_ONCE'
           and approval['externalActionAuthorized'] is True and approval['noOverlapConfirmed'] is True
           and approval['retry'] is False and type(approval['approvedSpendUsd']) is int
           and approval['approvedSpendUsd']==0 and type(approval['recordedMonotonicNs']) is int
           and approval['recordedMonotonicNs']>0 and approval['operationId']==ids[Q]
           and approval['targetOperationId']==ids['BUILD'] and approval['sessionSha256']==c.digest(plan)
           and approval['reachableThrough']==plan['sessionEnd']==stamp(origin+7200),'BQ24_AUTHORITY')
    approved,recorded = (int(c.timestamp(approval[k])) for k in ('approvedAt','approvalRecordedAt'))
    c.need(origin+720<=done<origin+1560 and done<approved<=recorded,'BQ24_ORDER')
    first = max(done+360,recorded+120)
    c.need(first<=origin+1980 and first+59<=approved+600,'BQ24_COVERAGE')
    window = {k:stamp(first+n) for k,n in zip(c.WINDOW_KEYS,c.OFFSETS[Q],strict=True)}
    build = plan['BUILD']
    c.need(window['purgeEnd']<=plan['credential']['boundWindow']['validThrough']==stamp(origin+3060)
           and c.timestamp(window['purgeEnd'])+360<=c.timestamp(build['start'])==origin+3420
           and build['purgeEnd']==stamp(origin+6900) and plan['renewal']['expiry']==stamp(origin+6960),
           'BQ24_HORIZONS')
    spec = c.strict_json(session.pinned(HERE.name+'/build_package.json'))
    old = c.strict_json(session.pinned('APP013_P08_SA1_BQ23_PLAN_CANDIDATE_20261221.json'),1048576)
    c.need(set(ids.values()).isdisjoint([old['operationId'],old['resources']['targetOperationId']]),'RETIRED')
    p = previous.qualification(dict(plan,BUILD_QUALIFY=window),spec,old)
    c.need(p['decision'] is p['qualification'] is None and p['allowanceUsd']==0
           and p['operationId']==ids[Q] and p['toolCommit']==session.SOURCE,'BQ24_CANDIDATE')
    return p


def scope(p):
    return c.digest({k:v for k,v in p.items() if k!='decision'})


def reconstruct(approval):
    plan, done = prerequisites(*(approval[k] for k in
                               ('review','credentialCloseout','renewalDecision','renewalCloseout')))
    return schedule(plan,done,approval)


def clock(approval, window, phase):
    now = time.time()
    recorded = c.timestamp(approval['approvalRecordedAt'])
    elapsed = (time.monotonic_ns()-approval['recordedMonotonicNs'])/1e9
    estimate = recorded+elapsed
    c.need(elapsed>=0 and abs(now-estimate)<=2,'BQ24_CLOCK')
    first, stop = c.timestamp(window['start']), c.timestamp(window['cutoff'])
    if phase=='record':
        c.need(recorded<=min(now,estimate) and max(now,estimate)<first,'BQ24_BINDING_CLOSED')
    else:
        c.need(phase=='enter' and elapsed>=120 and first<=min(now,estimate)
               and max(now,estimate)<stop,'BQ24_ENTRY')


def seal(approval,p):
    return dict(operationId=p['operationId'],approvalSha256=c.digest(approval),
                scopeSha256=scope(p),window=p['window'])


def reserve(approval):
    """Only following a separate owner decision. Reserve once, never move the start."""
    p = reconstruct(approval)
    with session.closure.exclusive():
        for path in (ENTRY,SLOT,builder.launch.canonical_root(p),
                     Path('/private/tmp/signmons-bq24-'+p['operationId'])):
            c.need(not os.path.lexists(path),'BQ24_OCCUPIED')
        c.need(not git(G,'ls-tree','HEAD','--',HERE.name+'/BQ24_schedule.json',
                       HERE.name+'/BQ24_admission.json'),'BQ24_REPLAY')
        for kind in ('OWNER_DECISION','FINAL_PLAN','APPROVAL_RECEIPT','RESULT','LOCAL_CLOSEOUT','QUALIFICATION_RECEIPT'):
            c.need(not any(G.glob(PREFIX+kind+'_*')),'BQ24_REPLAY')
        clock(approval,p['window'],'record')
        storage = t.load('p08-key-correction-20261110/correction.py','bq24_record')
        storage.reserve(SLOT,seal(approval,p))
    return p


def validate_bound(commit, digest):
    c.need(c.matches(r'[0-9a-f]{40}',commit) and commit in git(G,'rev-list','HEAD').decode().splitlines(), 'BRANCH')
    owner = snapshot(commit,name('OWNER_DECISION'))
    approval = snapshot(commit,name('APPROVAL_RECEIPT'))
    p = reconstruct(approval)
    c.need(approval['renewalCloseout'] in git(G,'rev-list',commit+'^').decode().splitlines()
           and int(git(G,'show','-s','--format=%ct',commit)) < c.timestamp(p['window']['start']), 'BQ24_BINDING_CLOSED')
    c.need(snapshot(commit,HERE.name+'/BQ24_schedule.json')==seal(approval,p)
           and c.digest(owner)==digest and owner==dict(owner=session.OWNER,decision='APPROVE_EXACT_SA1_BUILD_QUALIFY',
           externalActionAuthorized=True,operationId=p['operationId'],scopeSha256=scope(p)),'BQ24_BINDING')
    p['decision']=c.receipt_reference(dict(commit=commit,path=name('OWNER_DECISION'),sha256=digest))
    c.need(c.canonical(p).encode()==c.local_bytes(G/name('FINAL_PLAN')),'BQ24_FINAL')
    builder.launch.validate(p,Q)
    return approval,p


def admit(commit,digest):
    approval,p = validate_bound(commit,digest)
    with session.closure.exclusive():
        c.need(not os.path.lexists(builder.launch.canonical_root(p)) and not os.path.lexists(ENTRY)
               and not os.path.lexists('/private/tmp/signmons-bq24-'+p['operationId']),'BQ24_REPLAY')
        disk = t.load('p08-key-correction-20261110/correction.py','bq24_entry')
        clock(approval,p['window'],'enter')
        disk.reserve(ENTRY,seal(approval,p))
    return p


def verify_target(p, result, cleanup, build):
    """Require exact qualification and cleanup before separate downstream review."""
    q,_ = builder.launch.validate(p,Q)
    w,_ = builder.launch.validate(build,'BUILD')
    receipt = result['receipt']
    c.need(p['execution']==build['execution']==result['execution']=='EXTERNAL'
           and p['operationId']==result['operationId']==cleanup['operationId']==receipt['operationId']
           and p['resources']['targetOperationId']==receipt['targetOperationId']==build['operationId']
           and result['status']==receipt['status']=='BUILD_PREREQUISITES_QUALIFIED'
           and result['residuals']==[] and result['independent'] is False
           and receipt['stageScopeSha256']==scope(p) and receipt['inventorySha256']==c.digest(p['inventory'])
           and build['toolCommit']==p['toolCommit']==session.SOURCE
           and build['sourceManifestSha256']==p['sourceManifestSha256']==receipt['sourceManifestSha256']
           and build['dependencyManifests']==p['dependencyManifests']
           and build['limits']==c.LIMITS['BUILD'] and build['allowanceUsd']==1
           and w['start']>=q['purgeEnd']+360
           and receipt['qualifiedUntil']==p['resources']['qualifiedUntil']==build['window']['purgeEnd']
           and receipt['observations']['credentialCoveredUntil']==p['window']['purgeEnd']
           and receipt['observations']['credentialCoverageScope']=='THIS_QUALIFICATION_ONLY','BQ24_TARGET')
    c.need(cleanup['status']=='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED'
           and all(cleanup[k] is True for k in ('rootAbsent','workerExitConfirmedByTool','noRetry',
                                               'beforePurgeEnd','globalReleaseLockPreserved'))
           and cleanup['qualificationStatus']==result['status'] and cleanup['providerCleanupCalls']==0
           and cleanup['canonicalRoot']==str(builder.launch.canonical_root(p))
           and not os.path.lexists(cleanup['canonicalRoot'])
           and q['start']<=c.timestamp(receipt['checkedAt'])<q['workEnd']
           and c.timestamp(receipt['checkedAt'])<=c.timestamp(cleanup['completedAt'])
           and q['cutoff']<c.timestamp(cleanup['completedAt'])<q['purgeEnd'],'BQ24_CLEANUP')
    c.need(all(receipt['observations'][k]==p['resources'][k] for k in ('projectNumberSha256','billingAccountSha256'))
           and cleanup['credentialCachePurged'] is False and c.timestamp(cleanup['completedAt'])<=time.time(),
           'BQ24_RESOURCES')
    c.qualification_receipt(build,receipt,w)
    return 'PENDING_SEPARATE_POLICY_CLEANUP_COST_AND_BUILD_REVIEW'


def review_target(decision_commit, decision_digest, evidence_commit, build):
    _,p = validate_bound(decision_commit,decision_digest)
    c.need(c.matches(r'[0-9a-f]{40}',evidence_commit)
           and evidence_commit in git(G,'rev-list','HEAD').decode().splitlines()
           and decision_commit in git(G,'rev-list',evidence_commit+'^').decode().splitlines(),'BRANCH')
    result = snapshot(evidence_commit,name('RESULT'))
    cleanup = snapshot(evidence_commit,name('LOCAL_CLOSEOUT'))
    receipt = snapshot(evidence_commit,name('QUALIFICATION_RECEIPT'))
    c.need(snapshot(evidence_commit,HERE.name+'/BQ24_admission.json')==c.strict_json(c.local_bytes(SLOT))
           and c.canonical(result['result']['receipt'])==c.canonical(receipt)
           and result['scopeSha256']==scope(p) and result['finalPlanSha256']==c.digest(p)
           and result['attemptSha256']==c.digest(dict(operationId=p['operationId'],planSha256=c.digest(p)))
           and result['sourceCommit']==session.SOURCE,'BQ24_RESULT')
    status = verify_target(p,result['result'],cleanup,build)
    import artifact
    _, pins = artifact.prepared_upload(build['operationId'],receipt['observations']['resolvedInputs'])
    spec = c.strict_json(session.pinned(HERE.name+'/build_package.json'))
    c.need(c.canonical(build['resources']['upload'])==c.canonical(pins)
           and c.digest(build['sdkReview'])==spec['stages']['BUILD']['sdkSha256']
           and build['decision'] is None and build['qualification']==dict(commit=evidence_commit,
               path=name('QUALIFICATION_RECEIPT'),sha256=c.digest(receipt)), 'BUILD_REVIEW_ONLY')
    return status
