"""Reconstruct only the unbound BQ23 candidate from the sealed TR77 and IT1-R10 receipts."""
from pathlib import Path
import os
import runpy
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import on_demand_77 as session
from on_demand_77 import c, G, git

BASE = '969328137d88531002a31d5ef74c21d994dc5d3e'
CREDENTIAL = '4c624284c3b86b631c66b019ce0b53c67e4a4fc6'
DECISION = 'fb059dc7e204c8c61503009c0ff36785bb253521'
REVIEW = '5a06cfc7047d1c1cb09077e5defe1268b2b98727'
TR77 = '3f5940369bd6083848b8a9be44c63a3c837051254317185126d85bb544a95cd0'
R10 = '17dcd87b67b6276a011246284ff6877ec7c9bc97e05ca2380e263837862bce57'
PREFIX = 'APP013_P08_SA1_BQ23_'
EXPORT = Path('/private/tmp/signmons-20261221-102954-bq23-review')
builder = session.prior.prior  # Reuse the independent purge check only.


def snapshot(name, commit=BASE):
    raw = c.local_bytes(G/name)
    c.need(raw == git(G, 'show', commit+':'+name), 'BQ23_SNAPSHOT')
    return c.strict_json(raw, 1048576)


def verify_renewal(plan, decision, result, purge):
    """Recheck the one-use decision, policy and effective permission evidence at the real handoff."""
    renewal = plan['renewal']
    op = session.operator()
    start = op['validate_schedule'](renewal)
    c.need(decision['owner'] == session.OWNER and decision['decision'] == 'APPROVE_EXACT_IT1_R10_RENEWAL_ONCE'
           and decision['approvalScope'] == 'IT1_R10_ONCE_ONLY' and decision['noOverlapConfirmed'] is True
           and decision['externalActionAuthorized'] is True and decision['retry'] is False
           and decision['approvedSpendUsd'] == 0 and decision['review'] == REVIEW
           and decision['credentialCloseout'] == CREDENTIAL and decision['sourceCommit'] == session.SOURCE
           and decision['sessionSha256'] == c.digest(plan['review']) == TR77
           and renewal['packageSha256'] == R10 == session.PACKAGE
           and decision['expiry'] == renewal['expiry'], 'BQ23_RENEWAL_AUTHORITY')
    c.need(decision['operationId'] == result['operationId'] == purge['operationId'] == renewal['operationId']
           and result['decisionCommit'] == DECISION
           and result['decisionSha256'] == purge['decisionSha256'] == c.digest(decision)
           and result['scopeSha256'] == decision['scopeSha256'] == c.digest(renewal)
           and result['entry'] == decision['entry'], 'BQ23_EVIDENCE')
    obs = result['observation']
    c.need(obs is not None and type(obs) is dict and obs.get('policyDeltaVerified') is True
           and obs.get('finalRoleMatches') is True and obs.get('policyWrite')=='ACKNOWLEDGED'
           and obs.get('roleWrite')=='NOT_DISPATCHED', 'BQ23_RENEWAL_RESULT')
    c.need(result['phase'] == 'HTTP' and result['category'] == 'OBSERVATION_COMPLETE'
           and all(result[k] is True for k in ('onTime','normalProcessReturn','configurationUnchanged'))
           and all(type(result[k]) is int and result[k] == v for k,v in
                   dict(writes=1,cliReservations=2,directHttps=9,directCacheReads=0,sql=0).items())
           and type(obs) is dict and obs['outcome'] == 'REPAIR_VERIFIED'
           and obs['accountPermissions']['iam.serviceAccounts.getAccessToken'] is False
           and obs['finalPermissions'] == dict.fromkeys(session.t.PERMISSIONS['identity'], True)
           and all(v is True for v in obs['finalPermissions'].values())
           and obs['ledger'] == [dict(step=step, httpStatus=200, category='HTTP_RESPONSE')
                                 for step in op['STEPS']], 'BQ23_RENEWAL_RESULT')
    c.need(purge['beforeCloseoutEnd'] is True and purge['retry'] is False and purge['sdkCachePreserved'] is True
           and not os.path.lexists('/private/tmp/signmons-it1-r10-'+renewal['operationId']), 'BQ23_PURGE')
    end = builder._closed(renewal['operationId'], start, start+1320, purge)
    pkg = c.strict_json(session.pinned(session.R10+'EXECUTION_PACKAGE'+session.DAY+'.json'),1048576)
    check = runpy.run_path(str(G/(session.R10+'CLOSEOUT'+session.DAY+'.py.txt')))
    check['observation'](obs, pkg, result['directHttps'], result['writes'])
    done = op['credential_proof'](renewal, decision)
    first, stop, _ = op['interval'](start, decision, done)
    completed = c.timestamp(result['completedAt'])
    c.need(first + op['SETTLE_SECONDS'] <= completed <= end < start+1260 and stop <= end
           and end < c.timestamp(renewal['qualificationStart']), 'BQ23_ORDER')


def qualification(plan, package, old):
    # Only the immutable SDK and billing pins come from the retired candidate.
    stage = 'BUILD_QUALIFY'
    ids = plan['review']['operations']
    spec = package['stages'][stage]
    window = plan[stage]
    sdk = old['sdkReview']
    c.need(package['backend']==session.SOURCE and package['externalActionAuthorized'] is False
           and package['release']=='DISABLED' and package['approvedSpendUsd']==0
           and c.digest(package)==plan['review']['buildPackageSha256']
           and package['application']==c.APPLICATION_SOURCE
           and package['projectNumberSha256']==session.t.PROJECT_PIN
           and package['billingAccountSha256']==old['resources']['billingAccountSha256']
           and c.digest(sdk)==spec['sdkSha256'] and len(sdk['files'])==spec['sdkFiles']==878,
           'BQ23_PACKAGE')
    p = dict(version=2,stage=stage,execution='EXTERNAL',owner=session.OWNER,ownerPrincipal=c.OWNER,
             operationId=ids[stage],sourceCommit=package['application'],toolCommit=session.SOURCE,
             sourceManifestSha256=package['sourceManifest'],dependencyManifests=package['dependencies'],
             resources=dict(projectNumberSha256=session.t.PROJECT_PIN,
                            billingAccountSha256=package['billingAccountSha256'],
                            targetOperationId=ids['BUILD'],qualifiedUntil=plan['BUILD']['purgeEnd']),
             window=window,limits=spec['limits'],allowanceUsd=0,qualification=None,decision=None,
             retention=dict(cloudArtifacts='RETAIN_REVIEWED_EXISTING_POLICY',privatePurge=window['purgeEnd']),
             sdkReview=sdk,inventory=session.t.vectors(dict(stage=stage)))
    c.need(len(p['inventory'])==spec['descriptors']==18 and c.digest(p['inventory'])==spec['inventorySha256']
           and p['limits']==c.LIMITS[stage] and c.digest(c.local_bytes(c.HERE/'source-manifest.json'))==p['sourceManifestSha256']
           and all(c.digest(c.local_bytes(c.APP/n))==h for n,h in p['dependencyManifests'].items()),'BQ23_STAGE')
    builder.launch.validate(p,stage)
    return p


def candidate():
    sealed = snapshot(HERE.name+'/TR77_PLAN.json', CREDENTIAL)
    plan = session.pending(sealed)
    c.need(plan['review'] == snapshot(HERE.name+'/TR77_REVIEW.json', REVIEW)
           and c.digest(plan['credential']) == '0da68fc7ad8e3f13d9afae5156de74819ffb38bbebe743a315a7f222a50bcf12'
           and c.timestamp(plan['consent']['approvedAt']) >= c.timestamp(session.PREVIOUS_END)
           and 'priorClosureSha256' not in plan['credential']
           and plan['renewal'] == snapshot(session.R10+'PLAN'+session.DAY+'.json', CREDENTIAL),
           'BQ23_HANDOFF')
    decision = snapshot(session.R10+'DECISION'+session.DAY+'.json', DECISION)
    result, purge = (snapshot(session.R10+key+session.DAY+'.json') for key in ('RESULT','LOCAL_CLOSEOUT'))
    verify_renewal(plan,decision,result,purge)
    ids = plan['review']['operations']
    old = snapshot('APP013_P08_SA1_BQ22_PLAN_CANDIDATE_20261221.json')
    package = snapshot(HERE.name+'/build_package.json', REVIEW)
    p = qualification(plan, package, old)
    c.need(p['decision'] is None and p['qualification'] is None
           and p['operationId'] == ids['BUILD_QUALIFY'] and p['resources']['targetOperationId'] == ids['BUILD']
           and set(ids.values()).isdisjoint({old['operationId'],old['resources']['targetOperationId']})
           and p['window']['start'] == plan['renewal']['qualificationStart']
           and p['window']['purgeEnd'] == plan['credential']['boundWindow']['validThrough']
           and p['resources']['qualifiedUntil'] == plan['BUILD']['purgeEnd'] < plan['renewal']['expiry']
           and p['ownerPrincipal'] == c.OWNER and p['allowanceUsd'] == 0, 'BQ23_TARGET')
    c.need(not os.path.lexists(EXPORT) and not os.path.lexists(builder.launch.canonical_root(p)), 'BQ23_ROOT')
    for kind in ('OWNER_DECISION','APPROVAL_RECEIPT','FINAL_PLAN','RESULT','LOCAL_CLOSEOUT','QUALIFICATION_RECEIPT'):
        c.need(not any(G.glob(PREFIX+kind+'_*')), 'BQ23_PRIOR_USE')
    c.need(time.time() < c.timestamp(p['window']['start']), 'BQ23_PREPARATION_CLOSED')
    return p
