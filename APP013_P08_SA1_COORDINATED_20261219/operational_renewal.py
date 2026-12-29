"""Review-only renewal entry. No execution switch, transport injection or retry."""


def _account(value,f):
    from review_controls import digest,need
    import re
    need(type(value) is dict and value.get('projectId')=='signmons' and value.get('email')==f['target']
         and value.get('disabled',False) is False,'IT1_ACCOUNT')
    number = value.get('uniqueId')
    path = 'projects/signmons/serviceAccounts/'
    need(type(number) is str and re.fullmatch('[1-9][0-9]{5,29}',number)
         and digest(number)==f['accountIdSha256'] and value.get('name') in (path+number,path+f['target']),
         'R1_ACCOUNT_DRIFT')
    return number


def _role(value,f,creation):
    return (type(value) is dict and set(value)<={'name','title','stage','description','includedPermissions',
            'deleted','etag'} and type(value.get('etag','')) is str and value.get('deleted',False) is False
            and value.get('name')==f['role'] and value.get('title')=='Signmons Build Access Token'
            and value.get('stage')=='GA' and value.get('description')=='Signmons IT1-R1 operation '+creation
            and value.get('includedPermissions')==f['permissions'])


def _permissions(response,names):
    from review_controls import need
    need(type(response) is dict and set(response)=={'permissions'} and type(response['permissions']) is list,
         'IT1_PERMISSION_SHAPE')
    found = response['permissions']
    need(all(type(x) is str and x in names for x in found) and len(found)==len(set(found)),'IT1_PERMISSION_SHAPE')
    return {k:k in found for k in names}


def _stamp(policy,build,content=False):
    from review_controls import need
    need(type(policy) is dict and policy.get('version')==3 and type(policy.get('etag')) is str
         and 0<len(policy['etag'])<=1024,'IT1_POLICY_VERSION')
    return build.project_stamp(policy,content_only=content)


def _predecessor(template,available,identities):
    """Resolve from closed public records only. Never select a row by role or date."""
    from datetime import datetime
    import renewal_history as history
    from review_controls import need

    prior = history.current(template)
    need(type(available) is int and available>=history.closed_until(),'PRIOR_SESSION_OPEN')
    need(not history.retired_ids().intersection(identities),'RETIRED_OPERATION')
    condition = prior['condition']
    stamp = condition['expression'].removeprefix("request.time < timestamp('").removesuffix("')")
    expires = int(datetime.fromisoformat(stamp).timestamp())
    need(condition['expression']=="request.time < timestamp('"+stamp+"')"
         and expires<=available and prior['members']==template['members']
         and prior['role']==template['role'] and prior!=template,'PREDECESSOR')
    return prior


def _effective(ctx):
    """Validate the original request first. Only its expired binding can advance."""
    import corrected_renewal as checked
    from review_controls import need

    w,template = checked._context(ctx)
    b = ctx['binding']
    ids = (b['session'],b['operationId'],b['targetOperationId'])
    prior = _predecessor(template['expectedPredecessor'],w['origin']-120,ids)
    need(template['expiry']==checked.a.stamp(w['grantExpiry']) and
         template['role']==prior['role'] and template['policyWrites']==1
         and template['roleWrites']==template['serviceAccountTokens']==0,'RENEWAL_LIMITS')
    return w,dict(template,expectedPredecessor=prior)


def _replace(policy,f,op,build):
    """Only the exact, previously verified expired row may be replaced."""
    from copy import deepcopy
    from review_controls import need
    _stamp(policy,build)
    proposed = deepcopy(policy)
    prior = f['expectedPredecessor']
    title = 'IT1-R11-'+op
    rows = proposed.get('bindings',[])
    need(rows.count(prior)==1,'R11_POLICY_TARGET')
    index = rows.index(prior)
    for i,row in enumerate(rows):
        if i!=index:
            need(row['role']!=f['role'] and ('condition' not in row or
                 (prior['members'][0] not in row['members'] and row['condition']['title'] not in
                  (prior['condition']['title'],title))),'R11_POLICY_TARGET')
    rows[index] = dict(prior,condition=dict(title=title,expression="request.time < timestamp('"+f['expiry']+"')"))
    _stamp(proposed,build)
    return proposed


def _observation(f):
    return dict(outcome='PREFLIGHT_REFUSED',reason=None,ledger=[],accountIdVerified=False,
                projectPermissions=dict.fromkeys(f['projectPermissions']),
                accountPermissions=dict.fromkeys(f['accountPermissions']),
                finalPermissions=dict.fromkeys(f['finalPermissions']),roleWrite='NOT_DISPATCHED',
                policyWrite='NOT_DISPATCHED',roleReadbackMatches=False,finalRoleMatches=False,
                policyDeltaVerified=False)


def _confirmed(obs,steps):
    """A successful readback cannot turn an uncertain write into an acknowledgement."""
    return (obs['policyWrite']=='ACKNOWLEDGED' and obs['roleWrite']=='NOT_DISPATCHED'
            and obs['reason'] is None and all(obs[k] is True for k in ('accountIdVerified',
                'roleReadbackMatches','finalRoleMatches','policyDeltaVerified'))
            and bool(obs['finalPermissions']) and all(v is True for v in obs['finalPermissions'].values())
            and obs['ledger']==[dict(step=s,httpStatus=200,category='HTTP_RESPONSE') for s in steps])


def run(ctx,reserve,gate):
    from operational_access import require_dispatch
    require_dispatch()

    import os
    from pathlib import Path
    import signal
    import sys
    import time
    import corrected_renewal as checked
    from review_controls import need,digest
    import contract as c
    import transport as t
    import build

    w,f = _effective(ctx)
    native = checked.a.prior.native
    base = native.ROOT/native.SA1
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site
         and Path.cwd()==native.ROOT
         and sys.platform=='darwin' and sys.version_info[:3]==(3,14,2) and Path(sys.executable).resolve()==Path(t.PYTHON)
         and all(Path(m.__file__)==base/(m.__name__+'.py') for m in (build,c,t))
         and build.c is t.c is c and build.t is t and c.BACKEND==native.ROOT and c.verify_local()
         and c.strict_json(c.local_bytes(base/'release-binding.json'))==c.DISABLED,'R11_RUNTIME')
    need(f['projectNumberSha256']==t.PROJECT_PIN and f['accountIdSha256']==t.ACCOUNT_PIN
         and f['target']==t.IDENTITY and f['finalPermissions']==t.PERMISSIONS['identity']
         and f['expectedPredecessor']['members']==['user:'+c.OWNER]
         and f['permissions']==['iam.serviceAccounts.getAccessToken']
         and f['projectArgv'][0]==f['tokenArgv'][0]==t.GCLOUD,'R11_IDENTITY')
    seal = digest([ctx,f])
    gate('entry')
    acl = t.load('p08-narrow-access-check-local-20261101/source/access_check.py','r11_config')
    restore = t.load('p08-restoration-local-20261028/source/restore.py','r11_environment')
    need(acl.BACKEND==native.ROOT and acl.OWNER==c.OWNER==restore.OWNER
         and restore.ROOT==c.APP/'p08-restoration-local-20261028/source','HELPER_SOURCE')
    result = dict(ctx['attempt'],phase='CONFIGURATION',category='CHECK_UNCONFIRMED',cliReservations=0,
                  directHttps=0,writes=0,directCacheReads=0,sql=0,sdkInternalRequestCount='UNKNOWN',
                  observation=None,configurationUnchanged=False,normalProcessReturn=False,
                  independentGroupAbsence='NOT_MEASURED')
    base_url = 'https://iam.googleapis.com/v1/'
    accounts = base_url+'projects/signmons/serviceAccounts/'
    before = token = raw = None
    cancelled = False

    def interrupted(*_):
        # Do not interrupt a staged helper between process creation and reaping.
        nonlocal cancelled
        cancelled = True

    def check(phase):
        need(not cancelled or phase=='cleanup','INTERRUPTED')
        need(digest([ctx,f])==seal,'CONTEXT_CHANGED')
        return gate(phase)

    def request(step,method,url,body=None):
        i = result['directHttps']
        need(i<len(f['steps']) and f['steps'][i]==step,'R1_ORDER')
        write = step=='POLICY_WRITE'
        data = None if body is None else c.canonical(body).encode()
        need(data is None or len(data)<=65536,'R1_BODY_LIMIT')
        phase = 'write' if write else 'work'
        check(phase)
        need(reserve(f'http-{i}.json') is None,'RESERVATION')
        result['directHttps'] += 1
        record = dict(step=step,httpStatus=None,category='TRANSPORT_UNCONFIRMED')
        obs['ledger'].append(record)
        if write:
            need(result['writes']==0,'R1_ORDER')
            result['writes'] = 1
            obs.update(outcome='POLICY_WRITE_UNKNOWN',policyWrite='UNKNOWN')
        now = check(phase)
        deadline = time.monotonic()+min(10,w['workEnd']-now)
        headers = {'Authorization':'Bearer '+token,'x-goog-user-project':'signmons'}
        if data is not None:
            headers['Content-Type'] = 'application/json'
        try:
            try:
                status,_,reply = t.bounded_http(method,url,data,headers,deadline,limit=65536)
            except Exception as exc:
                if len(exc.args)==1 and type(exc.args[0]) is str and exc.args[0] in (
                        'HTTP_TIMEOUT','HTTP_DEADLINE','HTTP_CLOSEOUT_UNKNOWN','HTTP_TIMER_CONFLICT','HTTP_UNCONFIRMED'):
                    record['category'] = exc.args[0]
                if write:
                    return None
                raise ValueError('R1_READ_UNCONFIRMED') from None
            check('work')
            if type(status) is int and 100<=status<=599:
                record.update(httpStatus=status,category='HTTP_RESPONSE')
                if write and status in (400,401,403,404,409,412,429):
                    obs.update(policyWrite='REJECTED',outcome='POLICY_WRITE_REJECTED')
                    raise ValueError('POLICY_WRITE_REJECTED')
                if status==200:
                    try:
                        return c.strict_json(reply,65536)
                    except c.Stop:
                        record['category'] = 'RESPONSE_UNSUPPORTED'
            if not write:
                raise ValueError('R1_READ_UNCONFIRMED')
        finally:
            headers.clear()
            reply = data = None

    handlers = {}
    try:
        for sig in (signal.SIGINT,signal.SIGTERM):
            handlers[sig] = signal.signal(sig,interrupted)
        check('preliminary')
        with acl.http_deadline(8):
            need(os.environ.get('HOME')=='/Users/debynyhanbanks','R1_HOME')
            before = acl.config_snapshot(acl.CONFIG_ROOT,os.environ)
        env = dict(HOME='/Users/debynyhanbanks',PATH='/usr/bin:/bin:/opt/homebrew/bin',LANG='en_US.UTF-8',
                   PYTHONDONTWRITEBYTECODE='1',CLOUDSDK_PYTHON=t.PYTHON,CLOUDSDK_CORE_DISABLE_FILE_LOGGING='true',
                   CLOUDSDK_CORE_MAX_LOG_DAYS='0',CLOUDSDK_CORE_DISABLE_USAGE_REPORTING='true',
                   CLOUDSDK_CORE_DISABLE_PROMPTS='true',CLOUDSDK_CORE_LOG_HTTP='false')
        check('preliminary')
        need(reserve('cli-reservation.json') is None,'RESERVATION')
        result.update(phase='PROJECT',cliReservations=1)
        check('preliminary')
        raw = t.owned_process(f['projectArgv'],time.monotonic()+30,env,limit=65536)
        project = c.strict_json(raw,65536)
        raw = None
        need(type(project) is dict and project.get('projectId')=='signmons' and project.get('lifecycleState')=='ACTIVE'
             and c.matches('[1-9][0-9]{5,24}',project.get('projectNumber'))
             and digest(project['projectNumber'])==f['projectNumberSha256'],'PROJECT_UNCONFIRMED')
        check('preliminary')
        with acl.http_deadline(8):
            restore.local_environment_gate()
        check('preliminary')
        result.update(phase='TOKEN',cliReservations=2)
        raw = t.owned_process(f['tokenArgv'],time.monotonic()+30,env,limit=65536)
        token = raw.decode('utf-8','strict').strip()
        raw = None
        need(c.matches(r'[A-Za-z0-9._~+/=-]{20,4096}',token),'TOKEN_SHAPE')
        check('preliminary')
        obs = _observation(f)
        result.update(phase='HTTP',observation=obs)
        ident = _account(request('SERVICE_ACCOUNT','GET',accounts+f['target']),f)
        obs['accountIdVerified'] = True
        role = base_url+f['role']
        obs['roleReadbackMatches'] = _role(request('ROLE','GET',role),f,checked.ROLE_ID)
        need(obs['roleReadbackMatches'],'R2_ROLE_DRIFT')
        account = accounts+ident
        permissions = account+':testIamPermissions'
        initial = _permissions(request('ACCOUNT_PERMISSIONS','POST',permissions,
                                       dict(permissions=f['accountPermissions'])),f['accountPermissions'])
        obs['accountPermissions'] = initial
        if all(initial[k] for k in f['finalPermissions']):
            obs['outcome'] = 'ALREADY_SUFFICIENT'
        need(initial=={k:k not in f['permissions'] for k in f['accountPermissions']},'R1_PREFLIGHT')
        get_policy = account+':getIamPolicy?options.requestedPolicyVersion=3'
        first = request('ACCOUNT_POLICY','POST',get_policy)
        op = ctx['binding']['operationId']
        _replace(first,f,op,build)
        fresh = request('POLICY_FRESH','POST',get_policy)
        need(_stamp(fresh,build)==_stamp(first,build),'R1_POLICY_DRIFT')
        proposal = _replace(fresh,f,op,build)
        expected = _stamp(proposal,build,True)
        ack = request('POLICY_WRITE','POST',account+':setIamPolicy',dict(policy=proposal,updateMask='bindings,etag'))
        try:
            if _stamp(ack,build,True)==expected:
                obs['policyWrite'] = 'ACKNOWLEDGED'
        except ValueError:
            pass  # Keep UNKNOWN. Reconcile once without repeating the write.
        settle = f['settleSeconds']
        need(check('work')+settle+30<w['workEnd'],'R1_SETTLE_WINDOW')
        finish = time.monotonic()+settle
        while time.monotonic()<finish:
            check('work')
            time.sleep(max(0,min(5,finish-time.monotonic())))
        check('work')
        obs['finalRoleMatches'] = _role(request('FINAL_ROLE','GET',role),f,checked.ROLE_ID)
        obs['policyDeltaVerified'] = _stamp(request('FINAL_POLICY','POST',get_policy),build,True)==expected
        if not (obs['finalRoleMatches'] and obs['policyDeltaVerified']):
            obs['outcome'] = 'READBACK_MISMATCH'
            raise ValueError('READBACK_MISMATCH')
        final = _permissions(request('FINAL_PERMISSIONS','POST',permissions,
                                     dict(permissions=f['finalPermissions'])),f['finalPermissions'])
        obs['finalPermissions'] = final
        if obs['policyWrite']=='ACKNOWLEDGED':
            obs['outcome'] = 'PROPAGATION_NOT_VERIFIED'
        need(_confirmed(obs,f['steps']) and check('work')<w['grantExpiry'],
             'PROPAGATION_NOT_VERIFIED')
        result.update(normalProcessReturn=True,category='OBSERVATION_COMPLETE')
    except (ValueError,KeyboardInterrupt,acl.Stop,restore.Stop) as error:
        if type(error) is c.Stop and error.args==('PROCESS_CLOSEOUT_UNCONFIRMED',):
            raise ValueError('UNVERIFIED_EXIT') from None
        if result['observation'] is not None:
            result['observation']['reason'] = 'UNCONFIRMED'
    finally:
        token = raw = None
        try:
            if before is not None:
                try:
                    with acl.http_deadline(8):
                        result['configurationUnchanged'] = acl.config_snapshot(acl.CONFIG_ROOT,os.environ)==before
                except (acl.Stop,OSError,ValueError):
                    result['configurationUnchanged'] = False
            when = check('cleanup')
            result.update(completedAt=checked.a.stamp(int(when)),onTime=when<w['cleanupEnd'])
        finally:
            for sig,handler in handlers.items():
                signal.signal(sig,handler)
    if cancelled or not result['configurationUnchanged'] or when>=w['workEnd']:
        result.update(normalProcessReturn=False,category='CHECK_UNCONFIRMED')
        if result['observation'] is not None:
            result['observation']['reason'] = 'UNCONFIRMED'
    elif result['normalProcessReturn']:
        result['observation']['outcome'] = 'REPAIR_VERIFIED'
    return result
