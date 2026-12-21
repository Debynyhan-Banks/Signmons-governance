"""Disposable adapters for the qualification rehearsal. No live entry point."""
from contextlib import redirect_stdout
import datetime
import io
import json
import os
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from qualification_session import (KEY, R10, Q, BUILD, PROOF, c, d, credential, local,
                                   operations, pin, read, stamp)

T = credential.S
disk = d.t.load('p08-key-correction-20261110/correction.py', 'integrated_proof_storage')


def second(value):
    return int(c.timestamp(value))


def record(path, value):
    try:
        disk.reserve(path, value)
    except FileExistsError:
        raise c.Stop('CONSUMED') from None


def exact(path, value):
    c.need(c.local_bytes(path) == c.canonical(value).encode(), 'RECEIPT')


def bind(folder, proposal, approved, recorded, attended, overlap):
    """One fixture reservation. No actual clock, approval or credential material."""
    disk.private_root(folder)
    c.need(c.canonical(proposal) == c.canonical(c.strict_json(c.local_bytes(HERE/'qualification_session.json')))
           and proposal['sessionId'] == KEY and proposal['operations'] == operations(KEY)
           and proposal['status'] == 'UNBOUND_OFFLINE_REVIEW' and proposal['decision'] is None
           and proposal['externalActionAuthorized'] is False and proposal['approvedSpendUsd'] == 0
           and proposal['integrationSha256'] == c.digest(c.local_bytes(__file__)), 'REVIEW')
    c.need(all(type(v) is int for v in (approved,recorded,attended))
           and second(proposal['earliestDecision']) <= approved <= recorded == T-120
           and approved >= T-600 and attended == T+7200 and overlap is False, 'ATTENDANCE')
    seal = dict(execution=PROOF, review=c.digest(proposal), operations=proposal['operations'],
                approved=approved, recorded=recorded, attended=attended, noOverlap=True)
    record(folder/'session',seal)
    return seal


def run_credential(folder, proposal, seal, fault=None):
    """Reuse the isolated credential worker, fake process/cache and independent purge."""
    exact(folder/'session',seal)
    c.need(seal['execution'] == PROOF and seal['review'] == c.digest(proposal), 'SESSION')
    record(folder/'credential.used',seal)
    scope, worker, purger = d._credential(proposal,seal['recorded'],dict(approvedAt=stamp(seal['approved'])))
    scope['reservation'] = 'proof-only-'+KEY
    plan = dict(credential=scope)
    files = {d.TR+'SCOPE'+d.DAY+'.json':c.canonical(scope).encode(),
             d.TR+'OPERATOR_TEMPLATE'+d.DAY+'.py.txt':worker,
             d.TR+'CLOSEOUT'+d.DAY+'.py.txt':purger}
    def compare(current):
        c.need(c.digest(current) == c.digest(plan) and scope['reviewSha256'] == seal['review']
               and scope['operationId'] == seal['operations']['credential'], 'SCOPE')
        terms = {k:scope[k] for k in ('owner','operationId','sourceCommit','reservation','reviewSha256','approvedAt')}
        terms.update({k:scope['boundWindow'][k] for k in ('start','cutoff','closeoutEnd','purgeEnd','validThrough')})
        return dict(terms,scopeSha256=c.digest(scope),approvalRecordedAt=scope['recordedAt'],
                    reachableFrom=scope['recordedAt'],reachableUntil=stamp(seal['attended']),
                    decision=None,externalActionAuthorized=False)
    # All authority and provider reads in this helper are in-memory test doubles.
    with patch.object(d,'credential_terms',side_effect=compare):
        choice, result, close = credential.credential(folder,plan,files,fault)
    c.need(result['operationId'] == close['operationId'] == choice['operationId'] == scope['operationId']
           and result['scopeSha256'] == c.digest(scope) and result['status'] == 'VALID_THROUGH_CUTOFF'
           and result['exitCode'] == 0 and result['leaderReaped'] is True and result['localResiduals'] == []
           and result['groupAbsent'] is True and result['configurationUnchanged'] is True and result['onTime'] is True
           and result['cliReserved'] == result['cacheReserved'] == 1 and result['outputDisposition']=='OS_DEVNULL'
           and result['validThrough'] == stamp(T+3060)
           and all(close[k] is True for k in ('rootAbsent','workerExitConfirmed','sdkCachePreserved','beforePurgeEnd'))
           and close['retry'] is False and close['providerCleanupCalls'] == 0
           and T <= second(result['completedAt']) <= second(close['completedAt']) < T+240, 'CREDENTIAL')
    report = dict(execution=PROOF, owner=c.OWNER, source=d.SOURCE, separateDecision=True,
                  operationId=result['operationId'], sessionSha256=c.digest(seal), resultSha256=c.digest(result),
                  purgeSha256=c.digest(close), status=result['status'], through=second(result['validThrough']),
                  completed=second(result['completedAt']), purged=second(close['completedAt']), retry=False,
                  rootAbsent=True,workerExited=True,onTime=True,configurationUnchanged=True,groupAbsent=True)
    record(folder/'credential.closed',report)
    return report


def renewal_choice(proposal, cred, approved, recorded):
    c.need(type(approved) is int and type(recorded) is int
           and cred['purged'] < approved <= recorded, 'IAM_ORDER')
    first = max(T+300, recorded+120)
    stop = min(first+60, approved+601, T+660)
    c.need(first < stop, 'IAM_LATE')
    return dict(owner=d.OWNER, action='SIMULATE_ONE_RENEWAL', execution=PROOF, approvalRecordedAt=stamp(recorded),
                approvedAt=stamp(approved), recordedMonotonicNs=1000000000, reachableFrom=stamp(T-120),
                reachableUntil=stamp(T+7200), noOverlapConfirmed=True, credentialSha256=c.digest(cred),
                review=c.digest(proposal), operationId=proposal['operations']['renewal'],
                entry=dict(first=stamp(first), stopExclusive=stamp(stop), preliminaryStop=stamp(min(first+240,T+850))))


def policy_change(op, proposal, policy, operation, expiry, now):
    """Only the verified R10 condition may be replaced in the mock policy."""
    terms = proposal['renewal']
    old = terms['replaceOnly']
    c.need(operation == terms['operationId'] and operation == operations(KEY)['renewal']
           and expiry == stamp(T+6960) and second(proposal['predecessor']['expiry']) <= now < T+900,
           'R10_EXPIRY')
    op['normalize_policy'](policy)
    out = json.loads(c.canonical(policy))
    rows = out.get('bindings',[])
    c.need(out.get('version') == 3 and rows.count(old) == 1, 'R10_POLICY_TARGET')
    index = rows.index(old)
    rows.pop(index)
    c.need(op['policy_category'](out) == 'POLICY_TARGET_CLEAR'
           and all(row.get('condition',{}).get('title') not in (old['condition']['title'],terms['newTitle'])
                   for row in rows), 'R10_POLICY_TARGET')
    rows.insert(index,op['binding'](operation,expiry,'IT1-R11-'))
    op['normalize_policy'](out)
    return out


def once(source, old, new):
    c.need(source.count(old) == 1, 'ADAPTER_DRIFT')
    return source.replace(old,new)


def run_renewal(folder, proposal, seal, cred, decision, mode='verified'):
    """Run the pinned exchange, journal and cleanup inside a disposable fixture."""
    exact(folder/'session',seal)
    exact(folder/'credential.closed',cred)
    c.need(cred['sessionSha256'] == c.digest(seal) and seal['review'] == c.digest(proposal)
           and cred['status']=='VALID_THROUGH_CUTOFF' and cred['rootAbsent'] is True
           and cred['through']==T+3060 and decision == renewal_choice(proposal,cred,second(decision['approvedAt']),
                                                                     second(decision['approvalRecordedAt'])), 'IAM_INPUT')
    record(folder/'iam.used',decision)
    test = runpy.run_path(str(d.G/(R10+'VALIDATION'+d.DAY+'.py.txt')))
    c.need(test['T'] == T, 'CLOCK')
    clock = test['Clock'](second(decision['approvalRecordedAt']))
    entry = second(decision['entry']['first'])
    clock.sleep(entry-clock.time())
    plan = dict(operationId=decision['operationId'],start=stamp(T+300),expiry=stamp(T+6960),
                review=c.digest(proposal), credentialSha256=c.digest(cred))
    package = test['package']
    root = folder/'iam-proof'
    raw = pin(R10+'OPERATOR_TEMPLATE'+d.DAY+'.py.txt')
    close_raw = pin(R10+'CLOSEOUT'+d.DAY+'.py.txt')
    c.need(c.digest(raw)==package['operatorTemplateSha256'] and c.digest(close_raw)==package['closeoutSha256']
           and c.digest(test['raw_package']) == d.PACKAGE, 'TEMPLATE')
    # Redirect only the private root, preflight inputs and fake transport. Retain
    # the actual worker's window checks, exchange ordering, settle and readback.
    prefix = "pathlib.Path('/private/tmp/signmons-it1-r10-'+plan['operationId'])"
    src = once(raw.decode(),prefix,'proof_root')
    close_src = once(close_raw.decode(),prefix,'proof_root')
    close_src = once(close_src,"decision['decision']=='APPROVE_EXACT_IT1_R10_RENEWAL_ONCE'",
                     "decision['action']=='SIMULATE_ONE_RENEWAL'")
    close_src = once(close_src,"decision['externalActionAuthorized'] is True","decision['execution']=='PROOF_ONLY'")
    path = folder/'independent.py'
    path.write_text(close_src)
    close = runpy.run_path(str(path))['purge']
    close.__globals__.update(time=clock,proof_root=root)
    ns = dict(__name__='fixture',proof_root=root)
    exec(compile(src,'renewal-proof','exec'),ns)
    class Date(datetime.datetime):
        @classmethod
        def now(cls,tz=None):
            return cls.fromtimestamp(clock.time(),tz)
    record_view = dict(decision,scopeSha256=c.digest(plan),expiry=plan['expiry'])
    fake_package = dict(package,closeoutSha256=c.digest(close_src.encode()),
                        accountIdSha256=c.digest(test['UID']),projectNumberSha256=c.digest(test['NUMBER']))
    def inputs(closeout=False):
        exact(folder/'iam.used',decision)
        exact(folder/'credential.closed',cred)
        ns['interval'](T+300,decision,cred['purged'])
        ns['check_window'](decision,T+300,closeout)
        return fake_package,plan,record_view,T+300
    ns.update(time=clock,datetime=SimpleNamespace(datetime=Date,timezone=datetime.timezone),
              COMMIT='d'*40,DECISION_SHA256=c.digest(record_view),preflight=inputs,
              policy_change=lambda *args:policy_change(ns,proposal,*args))
    run = SimpleNamespace(clock=clock,plan=plan,ns=ns,bounds=dict(preliminaryStop=entry+240,writeStop=T+900))
    ports = test['Ports'](run,'verified' if mode=='missing' else mode)
    prior = ports.responses[3]['bindings'][0]
    if mode != 'old':
        ports.responses[3]['bindings'][0] = proposal['renewal']['replaceOnly']
    if mode == 'missing':
        ports.responses[3]['bindings'].pop(0)
    if mode == 'changed':
        ports.responses[3]['bindings'][0] = dict(proposal['renewal']['replaceOnly'],members=['user:other@example.test'])
    ports.expected['bindings'][0] = ns['binding'](plan['operationId'], plan['expiry'],'IT1-R11-')
    if mode == 'readback':
        ports.responses[7] = dict(ports.expected,bindings=[prior])
    load = d.t.load
    def loader(rel,name):
        return ports if name in ('it1r1_config','it1r1_environment') else load(rel,name)
    out = io.StringIO()
    with (patch.object(d.t,'load',side_effect=loader),patch.object(d.t,'owned_process',side_effect=ports.cli),
          patch.object(d.t,'bounded_http',side_effect=ports.http),patch.object(sys,'argv',['proof']),
          patch.dict(os.environ,{'HOME':'/Users/debynyhanbanks'},clear=True),redirect_stdout(out)):
        ns['main']()
    c.need(ports.token not in out.getvalue(),'OUTPUT')
    if mode in ('old','missing','changed','role','drift'):
        c.need(len(ports.calls)<=5,'UNEXPECTED_WRITE')
    result = c.strict_json(out.getvalue())
    stop = second(decision['entry']['stopExclusive'])
    if clock.time() < stop:
        clock.sleep(stop-clock.time())
    closed = close(ns,True)
    z = closed['closeout']
    c.need(result == closed['result'] and not root.exists() and z['rootAbsent'] is True
           and z['workerExitConfirmed'] is True and z['beforeCloseoutEnd'] is True
           and z['retry'] is False and z['decisionSha256']==c.digest(record_view),'IAM_PURGE')
    obs = result['observation']
    c.need(result['category']=='OBSERVATION_COMPLETE' and result['configurationUnchanged'] is True
           and result['normalProcessReturn'] is True and result['onTime'] is True
           and obs['outcome']=='REPAIR_VERIFIED' and ports.cli_count==2 and len(ports.calls)==9
           and ports.calls[6]-ports.calls[5] >= 420 and result['writes']==1
           and all(row['httpStatus']==200 for row in obs['ledger']), 'IAM_UNVERIFIED')
    report = dict(execution=PROOF, owner=c.OWNER, source=d.SOURCE, separateDecision=True,
                  operationId=result['operationId'], credentialSha256=c.digest(cred), decisionSha256=c.digest(decision),
                  resultSha256=c.digest(result), purgeSha256=c.digest(z), status=obs['outcome'],
                  roleWrite=obs['roleWrite'],policyWrite=obs['policyWrite'],finalRoleMatches=obs['finalRoleMatches'],
                  policyDeltaVerified=obs['policyDeltaVerified'],permissions=obs['finalPermissions'],
                  entered=entry,written=T+ports.calls[5],verified=second(result['completedAt']),
                  purged=second(z['completedAt']),expires=second(plan['expiry']),retry=False,workerExited=True,
                  rootAbsent=True,onTime=True,configurationUnchanged=True)
    record(folder/'iam.closed',report)
    return report


def handoff(folder, proposal, seal, cred, iam):
    import qualification_timing as gate
    exact(folder/'session',seal)
    exact(folder/'credential.closed',cred)
    exact(folder/'iam.closed',iam)
    c.need(seal['review']==c.digest(proposal) and seal['execution']==PROOF
           and seal['operations']==operations(KEY) and cred['sessionSha256']==c.digest(seal)
           and iam['decisionSha256']==c.digest(c.local_bytes(folder/'iam.used')), 'CHAIN')
    terms = gate.advance()
    c.need(c.digest(terms)==proposal['qualificationTermsSha256'], 'TERMS')
    facts = gate.Evidence(PROOF,KEY,T,seal['operations'],c.digest(terms),cred,iam,seal['attended'],seal['noOverlap'])
    return terms, facts, gate.review(terms,facts)


def qualify(args, failure=False):
    import qualification_timing as gate
    from test_qualification import Ports
    folder, terms, facts, choice = args
    proposed = gate.reserve(*args,choice.recorded_at)
    start = second(proposed['window']['start'])
    p = gate.admit(*args,start,start-choice.recorded_at)
    c.need(p == proposed and p['execution']==PROOF and p['decision'] is None,'QUALIFICATION_PLAN')
    ports = Ports(p)
    if failure:
        ports.overrides['cache'] = {'horizonVerified':False}
    root = folder/'qualification'
    root.mkdir(mode=0o700)
    result = gate.launch.execute(p,Q,ports=ports,root=root,clock=lambda:start,
                                 monotonic=lambda:0,pause=lambda _:None)
    c.need(ports.closed and c.strict_json(c.local_bytes(root/'result.json'))==result,'RESULT')
    now = start+61
    with patch.object(gate.launch,'canonical_root',return_value=root):
        gate.launch.purge(p,root,clock=lambda:now)
    cleanup = dict(at=now,workerExited=ports.closed,rootAbsent=not os.path.lexists(root),
                   resultSha256=c.digest(result),execution=PROOF,operationId=p['operationId'])
    record(folder/'qualification.closed',cleanup)
    c.need(cleanup['rootAbsent'] and result['execution']==PROOF and not result['residuals']
           and result['status']=='BUILD_PREREQUISITES_QUALIFIED' and result['receipt'] is not None,
           'QUALIFICATION_UNKNOWN')
    return p,result,cleanup


class Downstream:
    """Proof-only Build review. Require the integrated handoff at review and admission."""
    def __init__(self, args, result, cleanup, plan, spec, upload, policy):
        self.args, self.result, self.cleanup = args,result,cleanup
        self.plan, self.spec, self.upload, self.policy = plan,spec,upload,policy

    def review(self, build, qualification, receipt, facts):
        import qualification_timing as gate
        from build_timing import LEAD, FRESH, DISPATCH, THROUGH_SUBMIT, _seconds
        folder, terms, evidence, choice = self.args
        session=c.strict_json(c.local_bytes(folder/'session'))
        c.need(c.digest(session)==evidence.credential['sessionSha256']
               and c.digest(c.local_bytes(folder/'iam.used'))==evidence.renewal['decisionSha256'], 'CHAIN')
        exact(folder/'credential.closed',evidence.credential)
        exact(folder/'iam.closed',evidence.renewal)
        exact(folder/'qualification.closed',self.cleanup)
        exact(folder/'policy.review',self.policy)
        exact(folder/'policy.used',dict(action='SIMULATE_POLICY_REVIEW_ONCE',
              target=evidence.operations[BUILD], qualificationSha256=self.cleanup['resultSha256'],
              approvedAt=T+2700, owner=d.OWNER, noOverlap=True, execution=PROOF))
        expected, _ = gate.derive(terms,evidence,choice)
        c.need(c.digest(qualification)==c.digest(expected) and c.digest(self.result['receipt'])==c.digest(receipt)
               and self.cleanup['at']==facts.cleanup_at, 'RECEIPT')
        c.need(gate.verify_handoff(*self.args,self.result,self.cleanup,build)
               == 'PROOF_ONLY_PENDING_SEPARATE_REVIEW', 'HANDOFF')
        c.need(c.digest(self.spec)==terms['buildPackageSha256'] and c.digest(build)==self.plan
               and build['limits']==c.LIMITS[BUILD] and build['allowanceUsd']==1
               and c.digest(self.upload)==build['resources']['upload']['sha256'], 'BUILD_SCOPE')
        w,_ = gate.launch.validate(build,BUILD)
        _seconds(facts.cleanup_at,facts.policy_at,facts.grant_until,facts.attended_until)
        c.need(facts.grant_until==evidence.renewal['expires']==w['purgeEnd']+60
               and facts.attended_until==evidence.attended_until==w['purgeEnd']+300, 'COVERAGE')
        c.need(c.canonical(self.policy)==c.canonical(policy_review(build,self.cleanup,facts.policy_at))
               and facts.cleanup_at < facts.policy_at
               and all(v is True for v in (facts.clear_policy,facts.no_overlap,facts.cleanup_verified,
                                             facts.cost_reviewed)), 'REVIEW')
        # The operator's one-minute admission also applies to the sealed interval.
        stop = int(min(w['cutoff']-THROUGH_SUBMIT,w['start']+DISPATCH))
        c.need(facts.policy_at+LEAD < stop,'NO_RECORDING_TIME')
        from dataclasses import asdict
        scope = c.digest(dict(planner=c.digest(c.local_bytes(__file__)),build=build,qualification=qualification,
                              receipt=receipt,policy=self.policy,cleanup=self.cleanup,facts=asdict(facts),
                              prerequisite=choice.review_sha256,lead=LEAD,freshness=FRESH,stop=stop))
        return scope,stop


def policy_review(build, cleanup, at):
    return dict(execution=PROOF,target=build['operationId'],planSha256=c.digest(build),cleanupSha256=c.digest(cleanup),
                at=at,principal=d.t.MEMBER,permission=d.t.QUOTA_PERMISSION,visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
                cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS',cleanupAuthorityReviewed=True,
                costReviewed=True,externalActionAuthorized=False,approvedSpendUsd=0)


def downstream(args, qualified, original, authorization):
    import qualification_timing as gate
    q,result,cleanup = qualified
    receipt = result['receipt']
    obs = receipt['observations']
    target = receipt['targetOperationId']
    spec = c.strict_json(local('build_package.json'))
    upload, hashes = gate.package.artifact.prepared_upload(target, obs['resolvedInputs'],original)
    resources = dict(projectNumberSha256=obs['projectNumberSha256'],billingAccountSha256=obs['billingAccountSha256'],
                     resolvedInputs=obs['resolvedInputs'],upload=hashes,qualificationResourcesSha256=receipt['resourcesSha256'])
    build = gate.package.stage(spec,BUILD,target,T,resources)
    gate.verify_handoff(*args,result,cleanup,build)
    # Require a separate synthetic policy decision after purge, even on a successful receipt.
    facts = gate.package.timing.Review(cleanup['at'],T+3010,T+6960,T+7200,True,True,True,True)
    c.need(c.canonical(authorization)==c.canonical(dict(action='SIMULATE_POLICY_REVIEW_ONCE',
           target=target, qualificationSha256=cleanup['resultSha256'], approvedAt=T+2700,
           owner=d.OWNER, noOverlap=True, execution=PROOF)) and cleanup['at'] < T+2700 < facts.policy_at,
           'POLICY_AUTHORITY')
    record(args[0]/'policy.used',authorization)
    policy = policy_review(build,cleanup,facts.policy_at)
    record(args[0]/'policy.review',policy)
    adapter = Downstream(args,result,cleanup,c.digest(build),spec,upload,policy)
    inputs = build,q,receipt,facts
    adapter.review(*inputs)
    return adapter,inputs
