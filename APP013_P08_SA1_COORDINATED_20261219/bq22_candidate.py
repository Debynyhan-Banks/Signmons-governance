"""Reconstruct only the unbound BQ22 candidate from the sealed TR76 and IT1-R9 receipts."""
from pathlib import Path
import os
import runpy
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import on_demand_76 as session
from on_demand_76 import c, G, git

BASE = '0e522ff78c29dd8d3db704ba9c8b959634234a26'
CREDENTIAL = '05e4c204cbce982db1530680591354bd40ec8c60'
DECISION = 'f8ba92cce55e85b671044fd2cb51b87200455600'
REVIEW = 'd179fefec20eba6a1f6641a03410c1d8542a5455'
TR76 = '8aab4c30656aa01a835dff159c2ce2a93ddb9643dc22ad0f366644fa1f83ccc8'
R9 = '0a7c76a13a3dbe78997b34a9f804e7e3f67facbbb161b9111329b1b101840133'
PREFIX = 'APP013_P08_SA1_BQ22_'
EXPORT = Path('/private/tmp/signmons-20261221-081857-bq22-review')
builder = session.prior.prior  # Shared coordinated stage constructor and independent purge check.


def snapshot(name, commit=BASE):
    raw = c.local_bytes(G/name)
    c.need(raw == git(G, 'show', commit+':'+name), 'BQ22_SNAPSHOT')
    return c.strict_json(raw, 1048576)


def verify_renewal(plan, decision, result, purge):
    """Recheck the one-use decision, policy and effective permission evidence at the real handoff."""
    renewal = plan['renewal']
    op = session.operator()
    start = op['validate_schedule'](renewal)
    c.need(decision['owner'] == session.OWNER and decision['decision'] == 'APPROVE_EXACT_IT1_R9_RENEWAL_ONCE'
           and decision['approvalScope'] == 'IT1_R9_ONCE_ONLY' and decision['noOverlapConfirmed'] is True
           and decision['externalActionAuthorized'] is True and decision['retry'] is False
           and decision['approvedSpendUsd'] == 0 and decision['review'] == REVIEW
           and decision['credentialCloseout'] == CREDENTIAL and decision['sourceCommit'] == session.SOURCE
           and decision['sessionSha256'] == c.digest(plan['review']) == TR76
           and renewal['packageSha256'] == R9 == session.PACKAGE
           and decision['expiry'] == renewal['expiry'], 'BQ22_RENEWAL_AUTHORITY')
    c.need(decision['operationId'] == result['operationId'] == purge['operationId'] == renewal['operationId']
           and result['decisionCommit'] == DECISION
           and result['decisionSha256'] == purge['decisionSha256'] == c.digest(decision)
           and result['scopeSha256'] == decision['scopeSha256'] == c.digest(renewal)
           and result['entry'] == decision['entry'], 'BQ22_EVIDENCE')
    obs = result['observation']
    c.need(result['phase'] == 'HTTP' and result['category'] == 'OBSERVATION_COMPLETE'
           and all(result[k] is True for k in ('onTime','normalProcessReturn','configurationUnchanged'))
           and all(type(result[k]) is int and result[k] == v for k,v in
                   dict(writes=1,cliReservations=2,directHttps=9,directCacheReads=0,sql=0).items())
           and type(obs) is dict and obs['outcome'] == 'REPAIR_VERIFIED'
           and obs['accountPermissions']['iam.serviceAccounts.getAccessToken'] is False
           and obs['finalPermissions'] == dict.fromkeys(session.t.PERMISSIONS['identity'], True)
           and all(v is True for v in obs['finalPermissions'].values())
           and obs['ledger'] == [dict(step=step, httpStatus=200, category='HTTP_RESPONSE')
                                 for step in op['STEPS']], 'BQ22_RENEWAL_RESULT')
    c.need(purge['beforeCloseoutEnd'] is True and purge['retry'] is False and purge['sdkCachePreserved'] is True
           and not os.path.lexists('/private/tmp/signmons-it1-r9-'+renewal['operationId']), 'BQ22_PURGE')
    end = builder._closed(renewal['operationId'], start, start+1320, purge)
    pkg = c.strict_json(session.pinned(session.R9+'EXECUTION_PACKAGE'+session.DAY+'.json'),1048576)
    check = runpy.run_path(str(G/(session.R9+'CLOSEOUT'+session.DAY+'.py.txt')))
    check['observation'](obs, pkg, result['directHttps'], result['writes'])
    done = op['credential_proof'](renewal, decision)
    first, stop, _ = op['interval'](start, decision, done)
    completed = c.timestamp(result['completedAt'])
    c.need(first + op['SETTLE_SECONDS'] <= completed <= end < start+1260 and stop <= end
           and end < c.timestamp(renewal['qualificationStart']), 'BQ22_ORDER')


def candidate():
    sealed = snapshot(HERE.name+'/TR76_PLAN.json', CREDENTIAL)
    plan = session.pending(sealed)
    c.need(plan['review'] == snapshot(HERE.name+'/TR76_REVIEW.json', REVIEW)
           and c.digest(plan['credential']) == 'c5dd86204fb50196c47ed1de68b08c87675c5d32d7664f2c56d99ffc0d51c863'
           and plan['credential']['priorClosureSha256'] == '6d642b67ab80c55cde654df8fddc8e342f941d649f8a322b58249d44cbc6a050'
           and plan['renewal'] == snapshot(session.R9+'PLAN'+session.DAY+'.json', CREDENTIAL),
           'BQ22_HANDOFF')
    decision = snapshot(session.R9+'DECISION'+session.DAY+'.json', DECISION)
    result, purge = (snapshot(session.R9+key+session.DAY+'.json') for key in ('RESULT','LOCAL_CLOSEOUT'))
    verify_renewal(plan,decision,result,purge)
    p = builder._qualify(plan)
    ids = plan['review']['operations']
    old = snapshot('APP013_P08_SA1_BQ21_PLAN_CANDIDATE_20261220.json')
    c.need(p['decision'] is None and p['qualification'] is None
           and p['operationId'] == ids['BUILD_QUALIFY'] and p['resources']['targetOperationId'] == ids['BUILD']
           and set(ids.values()).isdisjoint({old['operationId'],old['resources']['targetOperationId']})
           and p['window']['start'] == plan['renewal']['qualificationStart']
           and p['window']['purgeEnd'] == plan['credential']['boundWindow']['validThrough']
           and p['resources']['qualifiedUntil'] == plan['BUILD']['purgeEnd'] < plan['renewal']['expiry']
           and p['ownerPrincipal'] == c.OWNER and p['allowanceUsd'] == 0, 'BQ22_TARGET')
    c.need(not os.path.lexists(EXPORT) and not os.path.lexists(builder.launch.canonical_root(p)), 'BQ22_ROOT')
    for kind in ('OWNER_DECISION','APPROVAL_RECEIPT','FINAL_PLAN','RESULT','LOCAL_CLOSEOUT','QUALIFICATION_RECEIPT'):
        c.need(not any(G.glob(PREFIX+kind+'_*')), 'BQ22_PRIOR_USE')
    c.need(time.time() < c.timestamp(p['window']['start']), 'BQ22_PREPARATION_CLOSED')
    return p
