"""Attended SA1 control plane. Inspect committed records only. No provider dispatch."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from uuid import UUID

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))

import attended_clock as clock
import attended_recovery as recovery
import operation_entry as prior
from review_controls import digest, need, _reader

BASE = '08ec972e46751c3ef951c070f6a1aad804ccebe5'
BRANCH = 'codex/app013-stripe-recovery-20261225'
ORDER = ('credential','renewal','BUILD_QUALIFY','policy','BUILD')
OWNER = 'Debynyhan Banks'
PROOF = '1ffe47bdc6dddcb2ebcabd6434056bac9422a2b9eb30328342e8e533d7e886ba'
OUTPUT = HERE/'attended_results.json'
NATIVE = ('BUILD_QUALIFY','BUILD')
ACTIONS = {'credential':'APPROVE_TR1_CREDENTIAL_RENEWAL_SDK_RETRY_CACHE_AND_CLEANUP',
           'renewal':'APPROVE_EXACT_IT1_RENEWAL_ONCE',
           'BUILD_QUALIFY':'APPROVE_EXACT_SA1_BUILD_QUALIFY',
           'policy':'APPROVE_READ_ONLY_POLICY_AND_CLEANUP_ACCESS_ONCE',
           'BUILD':'APPROVE_EXACT_SA1_BUILD'}


def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def revision(value):
    need(type(value) is str and re.fullmatch('[0-9a-f]{40}',value),'REVISION')
    return value


def exact(actual,expected,reason):
    need(digest(actual)==digest(expected),'ATTENDED_'+reason)


def git(*args):
    return subprocess.run(['/usr/bin/git','--no-replace-objects',*args],cwd=HERE.parent,
                          env=prior.native.ENV,check=True,capture_output=True,timeout=15).stdout


def load_inputs():
    read = _reader(HERE.parent,BASE)
    record = read(HERE.name+'/operation_results.json')
    need(digest(record)==PROOF and json.loads(record)['modules']==prior.sources(),'OPERATION_INPUT')
    plans,summary = prior.inputs()
    need(summary['decisionOrder']==list(ORDER) and summary['reviewSha256']==json.loads(record)['reviewSha256'],
         'REVIEW_CHAIN')
    sdk = {}
    for name,prefix in [('BUILD_QUALIFY',''),('BUILD','BUILD_')]:
        # Only the published SDK inventory is reused. Never open an SDK file here.
        key = 'APP013_P08_SA1_BQ22_'+prefix+'PLAN_CANDIDATE_20261221.json'
        sdk[name] = json.loads(read(key))['sdkReview']
        f = plans[name]['forward']
        need(digest(sdk[name])==f['sdkSha256'] and len(sdk[name]['files'])==f['sdkFiles'],'SDK_REVIEW')
    base = prior.native.ROOT/prior.native.SA1
    sys.path.insert(0,str(base))
    try:
        import contract,launch,transport,artifact
        for module in (contract,launch,transport,artifact):
            need(Path(module.__file__).resolve()==base/(module.__name__+'.py'),'NATIVE_SOURCE')
        need(contract.BACKEND==prior.native.ROOT and contract.GOVERNANCE==HERE.parent
             and contract.verify_local() and contract.strict_json((base/'release-binding.json').read_bytes())
             ==contract.DISABLED,'RELEASE')
        return plans,summary,sdk,launch,artifact
    finally:
        sys.path.pop(0)


def modules():
    paths = ('attended_clock.py','attended_recovery.py','attended_operator.py')
    return {name:digest((HERE/name).read_bytes()) for name in paths}


def manifest():
    plans,summary,sdk,launch,_ = load_inputs()
    return dict(governanceInput=BASE,operationSha256=PROOF,reviewSha256=summary['reviewSha256'],
                modules=modules(),toolCommit=summary['toolCommit'],applicationSource=summary['applicationSource'],
                stages={k:summary['reviews'][k]['requestSha256'] for k in ORDER},
                stageOrder=list(ORDER),sdkInventory={k:digest(v) for k,v in sdk.items()},
                release='DISABLED',status='HOLD',externalActionAuthorized=False,providerCalls=0,
                session=None,approvedSpendUsd=0,authentication='AUTH_OUTCOME_UNKNOWN')


def filename(session,name,kind):
    return 'APP013_P08_SA1_'+UUID(session).hex.upper()+'_'+name.upper()+'_'+kind+'.json'


class Records:
    """Each reference must point at newly added bytes on the focused first-parent line."""
    def __init__(self,review):
        self.review = revision(review)
        need(git('branch','--show-current').decode().strip()==BRANCH,'BRANCH')
        self.head = git('rev-parse','HEAD').decode().strip()
        self.line = git('rev-list','--first-parent',self.head).decode().splitlines()
        need(review in self.line and BASE in self.line and self.line.index(review)<self.line.index(BASE),
             'REVIEW_ANCESTRY')
        read = _reader(HERE.parent,review)
        for name in (*modules(),OUTPUT.name):
            read(HERE.name+'/'+name)
        need(OUTPUT.read_bytes()==prior.op.planner.encode(manifest()),'REVIEW_DRIFT')

    def current(self,session,name):
        # A prior packet prefix cannot be selected once another stage or its
        # own completed outcome is on the branch.
        paths = [filename(session,name,'RESULT')]
        paths.extend(filename(session,later,'DECISION') for later in ORDER[ORDER.index(name)+1:])
        need(not git('log','-1','--full-history','--format=%H',self.head,'--',*paths),'SUPERSEDED')

    def read(self,ref,path,after):
        need(type(ref) is dict and set(ref)=={'commit','path','sha256'} and ref['path']==path,'REFERENCE')
        commit = revision(ref['commit'])
        need(commit in self.line and after in self.line and self.line.index(commit)<self.line.index(after)
             and len(git('rev-list','--parents','-n','1',commit).split())==2,'ORDER')
        need(git('diff-tree','--no-commit-id','--name-status','-r',commit,'--',path)==
             ('A\t'+path+'\n').encode() and not git('log','-1','--format=%H',commit+'..'+self.head,'--',path),
             'IMMUTABLE')
        need(not git('log','-1','--format=%H',commit+'^','--',path),'REUSED_PATH')
        raw = _reader(HERE.parent,commit)(path)
        need(digest(raw)==ref['sha256'] and len(raw)<=131072,'RECEIPT_HASH')
        return raw


def scope(inputs,session,name,w,qualification):
    """Materialize exact stage inputs without a decision or a transport."""
    plans,summary,sdk,launch,artifact = inputs
    op = session['operations'][name]
    target = session['operations']['BUILD']
    if name not in NATIVE:
        f = plans['BUILD' if name=='policy' else name]['forward']
        return dict(name=name,operationId=op,targetOperationId=target,session=session['session'],
                    window=w,requestSha256=summary['reviews'][name]['requestSha256'],
                    tools=summary['toolCommit'],source=summary['applicationSource'],
                    terms=f['policy'] if name=='policy' else f['relativeSeconds'])
    f = plans[name]['forward']
    p = deepcopy(f['nativeInputs'])
    window = {k:stamp(w['start']+offset) for k,offset in f['offsets'].items()}
    need(all(stamp(w[k])==window[k] for k in window),'NATIVE_WINDOW')
    p.update(execution='EXTERNAL',operationId=op,window=window,sdkReview=sdk[name])
    p['retention']['privatePurge'] = window['purgeEnd']
    until = stamp(w['origin']+6900)
    if name=='BUILD_QUALIFY':
        p['resources'].update(targetOperationId=target,qualifiedUntil=until)
    else:
        ref,q = qualification
        resolved = q['observations']['resolvedInputs']
        _,upload = artifact.prepared_upload(target,resolved,prior.archive(summary))
        p['resources'].update(resolvedInputs=resolved,upload=upload,
                              qualificationResourcesSha256=q['resourcesSha256'])
        p.update(qualification=launch.c.receipt_reference(ref),allowanceUsd=f['proposedAllowanceUsd'])
        need(q['qualifiedUntil']==until==window['purgeEnd'],'HORIZON')
    # launch.validate imports transport lazily. Resolve only the reviewed module.
    need(Path(sys.modules['transport'].__file__).parent==launch.c.HERE,'TRANSPORT')
    times,_ = launch.validate(p,name)
    if name=='BUILD':
        launch.c.qualification_receipt(p,q,times)
    return p


def verify_decision(name,plan,body,plans):
    scope_hash = digest({k:v for k,v in plan.items() if k!='decision'})
    expected = dict(owner=OWNER,operationId=plan['operationId'],decision=ACTIONS[name],
                    scopeSha256=scope_hash,externalActionAuthorized=True)
    if name=='BUILD':
        f = plans[name]['forward']
        expected['coordinatedReview'] = dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
            cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS',cleanupAuthorityReviewed=True,
            role=f['roles']['conditionalProject'],principal=f['principal'],quotaStart=plan['window']['start'],
            quotaEnd=plan['window']['purgeEnd'],accountIdSha256=f['accountIdSha256'],ownerRefreshOnce=True)
    exact(body,expected,'OWNER_DECISION')
    return scope_hash


def require_fields(row,fields):
    need(type(row) is dict and set(row)==set(fields.split()),'FIELDS')


def result_shape(name,result,closed):
    shared = 'operationId execution decisionCommit decisionSha256 scopeSha256 completedAt '
    fields = {
        'credential':'status localResiduals validThrough configurationUnchanged groupAbsent leaderReaped '
                     'onTime outputDisposition cliReserved cacheReserved exitCode',
        'renewal':'observation category phase onTime configurationUnchanged normalProcessReturn expiry '
                  'writes cliReservations directHttps directCacheReads sql',
        'BUILD_QUALIFY':'receipt status independent residuals calls counts',
        'policy':'status principal resource permission allow deny boundary cleanupAuthorityReviewed '
                 'visibility qualificationSha256'}
    require_fields(result,shared+fields[name])
    if name=='policy':
        return
    common = 'operationId decisionCommit resultSha256 rootAbsent workerExitConfirmed retry status completedAt '
    require_fields(closed,common+'providerCleanupCalls beforePurgeEnd '+
        ('credentialCachePurged globalReleaseLockPreserved canonicalRoot qualificationStatus'
         if name=='BUILD_QUALIFY' else 'sdkCachePreserved beforeCloseoutEnd'))
    need(type(closed['providerCleanupCalls']) is int and closed['providerCleanupCalls']==0
         and closed['beforePurgeEnd'] is True,'CLEANUP_SCOPE')
    if name!='BUILD_QUALIFY':
        need(closed['beforeCloseoutEnd'] is True,'CLEANUP_LATE')


def qualification_shape(contract,plan,result,closed):
    q = result['receipt']
    require_fields(q,'version execution operationId targetOperationId status sourceManifestSha256 checkedAt '
                     'qualifiedUntil resourcesSha256 observations checks inventorySha256 stageScopeSha256 principal')
    obs = q['observations']
    require_fields(obs,'billingAccountSha256 projectNumberSha256 buildPrincipalAccess credentialCoverageScope '
                       'credentialCoveredUntil resolvedInputs bucketLifecycleRules bucketRetentionPresent bucketSha256 '
                       'bucketSoftDeleteSeconds bucketVersioningEnabled costDisposition encryption repositoryCleanupDryRun '
                       'repositoryCleanupPolicies repositorySha256 retentionPolicy')
    need(type(q['version']) is int and q['version']==2 and result['independent'] is False
         and all(obs[k]==plan['resources'][k] for k in ('projectNumberSha256','billingAccountSha256'))
         and obs['buildPrincipalAccess']=='PENDING_POST_GRANT' and contract.resolved_inputs(obs['resolvedInputs'])
         and obs['retentionPolicy']=='RETAIN_REVIEWED_EXISTING_POLICY' and obs['encryption']=='GOOGLE_MANAGED'
         and obs['costDisposition']=='CONTINUING_STORAGE_IMAGE_LOG_COSTS_POSSIBLE'
         and all(contract.matches(contract.DIGEST,obs[k]) for k in ('bucketSha256','repositorySha256'))
         and all(type(obs[k]) is bool for k in ('bucketRetentionPresent','bucketVersioningEnabled',
                                               'repositoryCleanupDryRun'))
         and all(type(obs[k]) is int and 0<=obs[k]<=100 for k in ('bucketLifecycleRules','repositoryCleanupPolicies'))
         and contract.matches(r'UNREPORTED|[0-9]{1,12}',obs['bucketSoftDeleteSeconds']),'QUALIFICATION_RESOURCES')
    counts = result['counts']
    need(type(counts) is dict and counts.keys()==plan['limits'].keys()
         and all(type(n) is int and 0<=n<=plan['limits'][k] for k,n in counts.items())
         and counts['cache']==1 and counts['cli']>0 and counts['https']>0
         and type(result['calls']) is int and sum(counts.values())==result['calls'],'QUALIFICATION_COUNTS')
    need(closed['globalReleaseLockPreserved'] is True and closed['credentialCachePurged'] is False
         and closed['canonicalRoot']=='/private/tmp/signmons-sa1-build-qualify-'+plan['operationId']
         and closed['qualificationStatus']==result['status'],'QUALIFICATION_CLEANUP')


def completion(name,plan,ref,body,w,result,closed,plans,contract):
    """Verify the published evidence needed by the next gate. Unknown never advances."""
    result_shape(name,result,closed)
    op = plan['operationId']
    need(result['operationId']==op and result['execution']=='EXTERNAL'
         and result['decisionCommit']==ref['commit'] and result['decisionSha256']==digest(body)
         and result['scopeSha256']==body['scopeSha256'],'RESULT_SCOPE')
    end = int(contract.timestamp(result['completedAt']))
    need(w['start']<=end<w['workEnd'],'RESULT_TIME')
    if name=='policy':
        need(closed is None and result['status']=='POLICY_VERIFIED'
             and result['principal']==plans['BUILD']['forward']['principal']
             and result['resource']=='//cloudresourcemanager.googleapis.com/projects/signmons'
             and result['permission']=='serviceusage.services.use' and result['allow']=='MISSING'
             and result['deny']==result['boundary']=='PERMITS' and result['cleanupAuthorityReviewed'] is True
             and result['visibility']=='COMPLETE_ALLOW_DENY_NO_CONFLICT','POLICY')
        return end
    done = int(contract.timestamp(closed['completedAt']))
    need(closed['operationId']==op and closed['decisionCommit']==ref['commit']
         and closed['resultSha256']==digest(result) and closed['rootAbsent'] is True
         and closed['workerExitConfirmed'] is True and closed['retry'] is False
         and closed['status']=='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED'
         and end<=done<w['purgeEnd'] and done>=w['stop']
         and (name=='BUILD_QUALIFY' or done<w['cleanupEnd']),'CLOSEOUT')
    if name=='credential':
        need(result['status']=='VALID_THROUGH_CUTOFF' and result['localResiduals']==[]
             and result['validThrough']==stamp(w['coverageThrough']) and closed['sdkCachePreserved'] is True
             and all(result[k] is True for k in ('configurationUnchanged','groupAbsent','leaderReaped','onTime'))
             and result['outputDisposition']=='OS_DEVNULL','CREDENTIAL')
        exact([result[k] for k in ('cliReserved','cacheReserved','exitCode')],[1,1,0],'COUNTS')
    elif name=='renewal':
        obs = result['observation']
        f = plans[name]['forward']
        require_fields(obs,'outcome policyWrite roleWrite policyDeltaVerified finalRoleMatches accountIdVerified '
                           'roleReadbackMatches accountPermissions finalPermissions ledger')
        exact(obs['accountPermissions'],{k:k!='iam.serviceAccounts.getAccessToken' for k in f['accountPermissions']},
              'ACCOUNT_PERMISSIONS')
        need(result['category']=='OBSERVATION_COMPLETE' and result['phase']=='HTTP'
             and obs['outcome']=='REPAIR_VERIFIED' and obs['policyWrite']=='ACKNOWLEDGED'
             and obs['roleWrite']=='NOT_DISPATCHED' and closed['sdkCachePreserved'] is True
             and all(result[k] is True for k in ('onTime','configurationUnchanged','normalProcessReturn'))
             and all(obs[k] is True for k in ('policyDeltaVerified','finalRoleMatches','accountIdVerified',
                                            'roleReadbackMatches'))
             and obs['accountPermissions']['iam.serviceAccounts.getAccessToken'] is False
             and end>=w['start']+f['settleSeconds'] and done<w['cleanupEnd']
             and result['expiry']==stamp(w['grantExpiry']),'RENEWAL')
        exact(obs['finalPermissions'],dict.fromkeys(f['finalPermissions'],True),'PERMISSIONS')
        exact(obs['ledger'],[dict(step=k,httpStatus=200,category='HTTP_RESPONSE') for k in f['steps']],'READBACK')
        exact([result[k] for k in ('writes','cliReservations','directHttps','directCacheReads','sql')],
              [1,2,9,0,0],'COUNTS')
    else:
        qualification_shape(contract,plan,result,closed)
        q = result['receipt']
        need(result['status']==q['status']=='BUILD_PREREQUISITES_QUALIFIED'
             and result['residuals']==[] and done>w['cutoff']
             and q['execution']=='EXTERNAL' and q['operationId']==op and q['checkedAt']==result['completedAt']
             and q['stageScopeSha256']==body['scopeSha256'] and q['inventorySha256']==digest(plan['inventory'])
             and q['sourceManifestSha256']==plan['sourceManifestSha256'] and q['principal']==contract.OWNER
             and q['targetOperationId']==plan['resources']['targetOperationId']
             and q['qualifiedUntil']==plan['resources']['qualifiedUntil']
             and q['observations']['credentialCoveredUntil']==plan['window']['purgeEnd']
             and q['observations']['credentialCoverageScope']=='THIS_QUALIFICATION_ONLY'
             and q['resourcesSha256']==digest(q['observations']),'QUALIFICATION')
        exact(q['checks'],dict.fromkeys(('owner','billing','services','resources','ownerEffectiveAccess',
                                       'retention'),True),'QUALIFICATION_CHECKS')
    return done


def check_session(session,review,summary):
    ids = session['operations']
    need(type(ids) is dict and set(ids)==set(ORDER),'IDENTITIES')
    values = [session['session'],*ids.values()]
    need(len(set(values))==6 and all(type(k) is str and str(UUID(k))==k and UUID(k).version==4
                                   for k in values),'IDENTITIES')
    exact(session,dict(session=values[0],operations=ids,review=review,reviewSha256=summary['reviewSha256'],
                       toolCommit=summary['toolCommit'],applicationSource=summary['applicationSource'],
                       owner=OWNER,packageSha256=digest(modules()),externalActionAuthorized=False),'SESSION')


def approval(record,name,session,summary,previous,scope_hash,w,decision_ref):
    # Owner intent is an independent, human-reviewed input. A Git author or
    # free-text message alone does not grant authority.
    mono = record['recordedMonotonicNs']
    need(type(mono) is int and mono>0,'CLOCK')
    expected = dict(owner=OWNER,session=session['session'],operationId=session['operations'][name],
        targetOperationId=session['operations']['BUILD'],stage=name,oneUse=True,retry=False,
        noOverlapConfirmed=True,approvedAt=stamp(w['approved']),recordedAt=stamp(w['recorded']),
        recordedMonotonicNs=mono,reachableFrom=stamp(w['origin']-120),reachableThrough=stamp(w['attendedUntil']),
        review=session['review'],reviewSha256=summary['reviewSha256'],sessionSha256=digest(session),
        requestSha256=summary['reviews'][name]['requestSha256'],scopeSha256=scope_hash,
        priorEvidenceSha256=digest(previous),decisionSha256=decision_ref['sha256'],
        approvedAllowanceUsd=1 if name=='BUILD' else 0,window=w,
        ownerResponseSha256=record['ownerResponseSha256'])
    need(type(record['ownerResponseSha256']) is str and re.fullmatch('[0-9a-f]{64}',record['ownerResponseSha256'])
         and record['ownerResponseSha256']!='0'*64,'RESPONSE')
    exact(record,expected,'APPROVAL')


def resolve(records,packet,inputs):
    """Replay committed evidence from the reviewed session through exactly one current decision."""
    plans,summary,_,launch,_ = inputs
    c = launch.c
    session_id = packet['session']
    def get(ref,name,kind,after):
        return c.strict_json(records.read(ref,filename(session_id,name,kind),after))
    session = get(packet['setup'],'SESSION','REVIEW',records.review)
    check_session(session,records.review,summary)
    stages = packet['stages']
    need(session_id==session['session'] and type(stages) is list and 1<=len(stages)<=len(ORDER)
         and set(packet)=={'session','setup','stages'},'SESSION')
    cursor = packet['setup']['commit']
    previous,prior_time,qualification,origin,first_mono = None,None,None,None,None
    for index,refs in enumerate(stages):
        name = ORDER[index]
        last = index==len(stages)-1
        required = {'decision','approval','response'}
        if not last:
            required.add('result')
            if name!='policy':
                required.add('purge')
            if name=='BUILD_QUALIFY':
                required.add('receipt')
        need(set(refs)==required,'EVIDENCE')
        decision = refs['decision']
        body = get(decision,name,'DECISION',cursor)
        need(decision['sha256']==digest(body),'CANONICAL_DECISION')
        record = get(refs['approval'],name,'APPROVAL',cursor)
        need(refs['approval']['commit']==decision['commit'],'APPROVAL_COMMIT')
        # Compare the actual response to the separately reviewed session reference.
        response = get(refs['response'],name,'RESPONSE',cursor)
        require_fields(response,'owner action operationId text disposition affirmativeReviewed approvedAt session scopeSha256')
        need(refs['response']['commit']==decision['commit'] and response['owner']==OWNER
             and response['disposition']=='APPROVED_ONCE' and response['affirmativeReviewed'] is True
             and response['approvedAt']==record['approvedAt'] and response['session']==session_id
             and response['scopeSha256']==body['scopeSha256']
             and response['action']==ACTIONS[name] and response['operationId']==session['operations'][name]
             and type(response['text']) is str and 0<len(response['text'].strip())<=4096
             and digest(response['text'].encode())==record['ownerResponseSha256'],'RESPONSE')
        approved,recorded = (int(c.timestamp(record[k])) for k in ('approvedAt','recordedAt'))
        mono = record['recordedMonotonicNs']
        if index==0:
            origin,first_mono = recorded+120,mono
        w = clock.window(name,origin,approved,recorded,prior_time)
        plan = scope(inputs,session,name,w,qualification)
        scope_hash = verify_decision(name,plan,body,plans)
        approval(record,name,session,summary,previous,scope_hash,w,decision)
        need(abs((recorded-origin+120)*clock.NS-(mono-first_mono))<=2*clock.NS,'CLOCK_CHAIN')
        if name in NATIVE:
            plan['decision'] = c.receipt_reference(decision)
        if last:
            break
        result = get(refs['result'],name,'RESULT',decision['commit'])
        closed = None
        cursor = refs['result']['commit']
        if name!='policy':
            closed = get(refs['purge'],name,'PURGE',decision['commit'])
            need(refs['purge']['commit']==cursor,'COMPLETION_COMMIT')
        prior_time = completion(name,plan,decision,body,w,result,closed,plans,c)
        if name=='BUILD_QUALIFY':
            receipt = get(refs['receipt'],name,'RECEIPT',decision['commit'])
            need(refs['receipt']['commit']==cursor,'RECEIPT_COMMIT')
            exact(receipt,result['receipt'],'QUALIFICATION_RECEIPT')
            qualification = (refs['receipt'],receipt)
        if name=='policy':
            need(result['qualificationSha256']==digest(qualification[1]),'POLICY_TARGET')
        previous = refs
    records.current(session_id,name)
    binding = dict(session=session_id,name=name,operationId=body['operationId'],
        targetOperationId=session['operations']['BUILD'],review=records.review,toolCommit=summary['toolCommit'],
        scopeSha256=scope_hash,decisionCommit=decision['commit'],decisionSha256=decision['sha256'],
        packetSha256=digest(packet),expiresNs=mono+(w['purgeEnd']-recorded)*clock.NS)
    if name in NATIVE:
        binding['planSha256'] = digest(plan)
    elif name=='renewal':
        binding['entry'] = dict(first=stamp(w['start']),stopExclusive=stamp(w['stop']),
                                preliminaryStop=stamp(w['preliminaryStop']))
    return binding,w,mono,plan


def prepare(review,packet,mode):
    """Read-only inspection. No state creation, waiting, approval issuance or dispatch."""
    records = Records(review)
    binding,w,mono,plan = resolve(records,packet,load_inputs())
    need(git('rev-parse','HEAD').decode().strip()==records.head,'HEAD_DRIFT')
    clock.check(binding['name'],w,w['recorded'],mono,mode)
    return binding,w,mono,plan


def control(review,packet,mode,folder,key,root=None,worker_exited=None,save=False):
    """One-use control interface for review. Never calls a provider or removes a work root."""
    binding,w,mono,plan = prepare(review,packet,mode)
    name = binding['name']
    expected = Path('/private/tmp')/('signmons-attended-'+binding['session'])/binding['operationId']
    need(folder==expected,'CONTROL_ROOT')
    def consume(fn,*args):
        result = fn(*args)
        clock.check(name,w,w['recorded'],mono,mode)
        return result
    if mode=='forward':
        need(not save and root is worker_exited is None,'FORWARD_ONLY')
        return consume(recovery.reserve,folder,binding,key)
    prefix = {'credential':'signmons-tr-','renewal':'signmons-it1-',
              'BUILD_QUALIFY':'signmons-sa1-build-qualify-','BUILD':'signmons-sa1-build-'}
    need(root==Path('/private/tmp')/(prefix[name]+binding['operationId']),'ROOT')
    phase = 'BUILD_CLOSEOUT' if mode=='closeout' else 'PURGE'
    if save:
        return consume(recovery.save,folder,binding,key,root,worker_exited,phase)
    need(worker_exited is None,'RECOVERY_ONLY')
    return consume(recovery.recover,folder,binding,key,root,phase)


def main(args):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,'ISOLATION')
    if args in (['--check'],['--review']):
        data = prior.op.planner.encode(manifest())
        if args==['--review']:
            sys.stdout.buffer.write(data)
        else:
            need(data==OUTPUT.read_bytes(),'RESULT_DRIFT')
            print('Attended controls verified. No decision, session or dispatch. HOLD.')
        return
    need(len(args)==4 and args[0]=='--inspect' and args[2] in ('forward','closeout','purge'),'LOCAL_ONLY')
    raw = sys.stdin.buffer.read(65537)
    need(len(raw)<=65536 and digest(raw)==args[3],'PACKET')
    packet = json.loads(raw)
    need(raw==prior.op.planner.encode(packet),'PACKET_ENCODING')
    binding,_,_,_ = prepare(args[1],packet,args[2])
    print(json.dumps(dict(stage=binding['name'],bindingSha256=digest(binding),mode=args[2],
                          externalActionAuthorized=False,status='HOLD'),sort_keys=True))


if __name__=='__main__':
    main(sys.argv[1:])
