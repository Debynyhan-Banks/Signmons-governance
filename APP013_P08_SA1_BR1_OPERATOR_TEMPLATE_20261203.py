"""BR1 one bounded bucket-read repair. Inert until exact committed external authority."""
import copy, datetime, fcntl, json, os, pathlib, signal, stat, subprocess, sys, time, urllib.parse
B = pathlib.Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery')
sys.path.insert(0, str(B / 'evidence/APP-013/p08-sa1-release-local-20261129'))
import contract as c, transport as t
G = c.GOVERNANCE
PREFIX = 'APP013_P08_SA1_BR1_'
COMMIT = 'PENDING_EXACT_BR1_APPROVAL'
DECISION_SHA256 = 'PENDING_EXACT_BR1_APPROVAL'
MEMBER = 'user:debynyhan@signmons.com'
ROLE = 'roles/storage.legacyObjectReader'
BUCKET = 'signmons_cloudbuild'
RESOURCE = 'projects/_/buckets/' + BUCKET
BASE = 'https://storage.googleapis.com/storage/v1/b/' + BUCKET
PERMISSIONS = tuple(t.PERMISSIONS['bucket'])
PROJECT_ARGV = [t.GCLOUD, 'projects', 'describe', 'signmons', '--format=json(projectId,projectNumber,lifecycleState)', '--quiet', '--verbosity=none']
TOKEN_ARGV = [t.GCLOUD, 'auth', 'print-access-token', '--account=debynyhan@signmons.com', '--quiet', '--verbosity=none']
URLS = {
    'ROLE': 'https://iam.googleapis.com/v1/' + ROLE,
    'BUCKET': BASE + '?fields=name,id,projectNumber',
    'POLICY': BASE + '/iam?optionsRequestedPolicyVersion=3',
    'PRECHECK': BASE + '/iam/testPermissions?' + urllib.parse.urlencode({'permissions': list(PERMISSIONS)}, doseq=True),
    'WRITE': BASE + '/iam',
}
URLS['READBACK'] = URLS['POLICY']
URLS['POSTCHECK'] = URLS['PRECHECK']
ORDER = ('ROLE', 'BUCKET', 'POLICY', 'PRECHECK', 'WRITE', 'READBACK', 'POSTCHECK')
LIMITS = {'cli': 2, 'directHttps': 7, 'writes': 1, 'sql': 0, 'directCacheReads': 0,
          'bytes': 65536, 'callSeconds': 30, 'retry': 0}
TIMES = {'launch': 60, 'dispatch': 300, 'requestExit': 330, 'cleanup': 420, 'purge': 480}
OUTCOMES = ('CHECK_UNCONFIRMED', 'PREFLIGHT_REFUSED', 'ALREADY_SUFFICIENT', 'REPAIR_VERIFIED',
            'MUTATION_REJECTED', 'MUTATION_OUTCOME_UNKNOWN', 'READBACK_MISMATCH', 'PERMISSION_NOT_VERIFIED')
REASONS = ('ROLE_DRIFT','BUCKET_DRIFT','POLICY_SHAPE','POLICY_ETAG','POLICY_VERSION','POLICY_RESOURCE',
           'POLICY_BINDINGS','POLICY_BINDING','POLICY_ROLE','POLICY_MEMBERS','POLICY_DUPLICATE','POLICY_CONDITION',
           'CONDITIONAL_TARGET','EXISTING_INEFFECTIVE_BINDING','DUPLICATE_TARGET','PERMISSION_SHAPE','PERMISSION_GAP',
           'WRITE_OUTPUT_LIMIT','WINDOW','CALL_ORDER','CALL_BODY','TOKEN_SHAPE','HTTP_UNCONFIRMED','HTTP_DEADLINE',
           'HTTP_CLOSEOUT_UNKNOWN','HTTP_OUTPUT_LIMIT','JSON_INVALID','WRITE_UNKNOWN','WRITE_ACK')


def policy(value):
    c.need(type(value) is dict and set(value) <= {'version', 'kind', 'resourceId', 'bindings', 'etag'} and
           {'bindings', 'etag'} <= set(value), 'POLICY_SHAPE')
    c.need(type(value['etag']) is str and 0 < len(value['etag']) <= 1024, 'POLICY_ETAG')
    c.need('version' not in value or (type(value['version']) is int and value['version'] in (1, 3)), 'POLICY_VERSION')
    c.need(value.get('kind', 'storage#policy') == 'storage#policy' and value.get('resourceId', RESOURCE) == RESOURCE, 'POLICY_RESOURCE')
    c.need(type(value['bindings']) is list and len(value['bindings']) <= 512, 'POLICY_BINDINGS')
    seen = set()
    for binding in value['bindings']:
        c.need(type(binding) is dict and set(binding) in ({'role', 'members'}, {'role', 'members', 'condition'}), 'POLICY_BINDING')
        c.need(type(binding['role']) is str and 0 < len(binding['role']) <= 1024, 'POLICY_ROLE')
        members = binding['members']
        c.need(type(members) is list and 0 < len(members) <= 1500 and
               all(type(m) is str and 0 < len(m) <= 2048 for m in members), 'POLICY_MEMBERS')
        c.need(len(set(members)) == len(members), 'POLICY_DUPLICATE')
        condition = binding.get('condition')
        if 'condition' in binding:
            c.need(value.get('version') == 3 and type(condition) is dict and
                   {'title', 'expression'} <= set(condition) <= {'title', 'expression', 'description', 'location'} and
                   all(type(v) is str for v in condition.values()) and condition['expression'], 'POLICY_CONDITION')
        key = (binding['role'], c.canonical(condition))
        c.need(key not in seen, 'POLICY_DUPLICATE')
        seen.add(key)
    return copy.deepcopy(value)


def propose(value):
    result = policy(value)
    target = []
    for binding in result['bindings']:
        # Do not broaden a conditional relationship for either target role or target principal.
        c.need(not ('condition' in binding and (binding['role'] == ROLE or MEMBER in binding['members'])), 'CONDITIONAL_TARGET')
        if binding['role'] == ROLE:
            c.need(MEMBER not in binding['members'], 'EXISTING_INEFFECTIVE_BINDING')
            target.append(binding)
    c.need(len(target) <= 1, 'DUPLICATE_TARGET')
    if target:
        target[0]['members'].append(MEMBER)
    else:
        result['bindings'].append({'role': ROLE, 'members': [MEMBER]})
    policy(result)
    return result


def semantic(value):
    value = policy(value)
    value.pop('etag')
    # API may omit version 1 and synthesize these response-only fields.
    value.setdefault('version', 1)
    value.setdefault('kind', 'storage#policy')
    value.setdefault('resourceId', RESOURCE)
    for binding in value['bindings']:
        binding['members'].sort()
    value['bindings'].sort(key=c.canonical)
    return value


def permissions(value):
    c.need(type(value) is dict and set(value) in ({'permissions'}, {'kind', 'permissions'}) and
           value.get('kind', 'storage#testIamPermissionsResponse') == 'storage#testIamPermissionsResponse', 'PERMISSION_SHAPE')
    rows = value['permissions']
    c.need(type(rows) is list and all(type(x) is str and x in PERMISSIONS for x in rows) and
           len(rows) == len(set(rows)), 'PERMISSION_SHAPE')
    return {p: p in rows for p in PERMISSIONS}


def run_repair(request, number):
    """request is the bounded native adapter, or an inert synthetic test double."""
    result = {'outcome': 'PREFLIGHT_REFUSED', 'writeState': 'NOT_DISPATCHED', 'stage': 'ROLE', 'reason': None,
              'policyDeltaVerified': False, 'permissions': dict.fromkeys(PERMISSIONS, None)}
    try:
        role = request('ROLE')
        c.need(type(role) is dict and role.get('name') == ROLE and role.get('includedPermissions') == ['storage.objects.get'] and
               role.get('deleted', False) is False and role.get('stage') == 'GA', 'ROLE_DRIFT')
        result['stage'] = 'BUCKET'
        bucket = request('BUCKET')
        c.need(type(bucket) is dict and bucket.get('name') == BUCKET and bucket.get('id') == BUCKET and
               bucket.get('projectNumber') == number, 'BUCKET_DRIFT')
        result['stage'] = 'POLICY'
        original = policy(request('POLICY'))
        result['stage'] = 'PRECHECK'
        before = permissions(request('PRECHECK'))
        result['permissions'] = before
        if all(before.values()):
            result['outcome'] = 'ALREADY_SUFFICIENT'
            return result
        c.need([p for p in PERMISSIONS if not before[p]] == ['storage.objects.get'], 'PERMISSION_GAP')
        result['stage'] = 'TRANSFORM'
        proposed = propose(original)
        # Adapter rejects oversize/predispatch failure before setting its write reservation.
        c.need(len(c.canonical(proposed).encode()) <= LIMITS['bytes'], 'WRITE_OUTPUT_LIMIT')
        result['writeState'] = 'UNKNOWN'
        result['outcome'] = 'MUTATION_OUTCOME_UNKNOWN'
        result['stage'] = 'WRITE'
        try:
            acknowledgement = request('WRITE', proposed)
            c.need(acknowledgement == {'writeStatus': 'ACKNOWLEDGED'}, 'WRITE_ACK')
            result['writeState'] = 'ACKNOWLEDGED'
        except WriteRejected:
            result['writeState'] = 'REJECTED'
            result['outcome'] = 'MUTATION_REJECTED'
            return result
        except (c.Stop, TimeoutError, OSError, ValueError):
            pass  # One already-budgeted readback; never repeat the PUT.
        result['stage'] = 'READBACK'
        observed = request('READBACK')
        result['policyDeltaVerified'] = semantic(observed) == semantic(proposed)
        result['stage'] = 'POSTCHECK'
        result['permissions'] = permissions(request('POSTCHECK'))
        if result['policyDeltaVerified'] and all(result['permissions'].values()):
            result['outcome'] = 'REPAIR_VERIFIED'
        elif result['writeState'] == 'ACKNOWLEDGED':
            result['outcome'] = 'READBACK_MISMATCH' if not result['policyDeltaVerified'] else 'PERMISSION_NOT_VERIFIED'
    except (c.Stop, TimeoutError, OSError, ValueError, TypeError) as error:
        code = error.args[0] if type(error) is c.Stop and len(error.args) == 1 else None
        result['reason'] = code if code in REASONS else 'UNCONFIRMED'
    return result


class WriteRejected(Exception):
    pass


class NativeRequests:
    def __init__(self, token, start, root, reserve, proof, counts):
        self.token, self.start, self.root, self.reserve, self.proof, self.counts = token, start, root, reserve, proof, counts
        self.index = 0
        self.wall, self.mono = time.time(), time.monotonic()
    def gate(self):
        now = time.time()
        c.need(now >= self.wall and abs((now-self.wall)-(time.monotonic()-self.mono)) <= 2 and
               self.start <= now < self.start+TIMES['dispatch'], 'WINDOW')
    def __call__(self, name, body=None):
        self.gate()
        c.need(self.index < len(ORDER) and name == ORDER[self.index], 'CALL_ORDER')
        c.need((name == 'WRITE') == (body is not None), 'CALL_BODY')
        payload = c.canonical(policy(body)).encode() if name == 'WRITE' else None
        c.need(payload is None or len(payload) <= LIMITS['bytes'], 'WRITE_OUTPUT_LIMIT')
        c.need(c.matches(r'[A-Za-z0-9._~+/=-]{20,4096}', self.token), 'TOKEN_SHAPE')
        self.reserve(self.root/('http-'+str(self.index)+'.json'), self.proof)
        self.index += 1
        self.counts['directHttps'] += 1
        if name == 'WRITE': self.counts['writes'] += 1
        deadline = time.monotonic()+min(30, self.start+TIMES['requestExit']-time.time())
        headers = {'Authorization': 'Bearer '+self.token, 'x-goog-user-project': 'signmons'}
        if payload is not None: headers['Content-Type'] = 'application/json'
        status, _, raw = t.bounded_http('PUT' if name == 'WRITE' else 'GET', URLS[name], payload, headers, deadline, limit=65536)
        if name == 'WRITE':
            if type(status) is int and status in (400, 401, 403, 404, 409, 412, 429): raise WriteRejected()
            c.need(type(status) is int and status == 200, 'WRITE_UNKNOWN')
            return {'writeStatus': 'ACKNOWLEDGED'}
        c.need(type(status) is int and status == 200, 'HTTP_UNCONFIRMED')
        return c.strict_json(raw, 65536)


def authorize(scope, decision, now, *, closeout=False):
    c.need(scope['limits'] == LIMITS and scope['relativeSeconds'] == TIMES and scope['permissions'] == list(PERMISSIONS) and
           scope['projectArgv'] == PROJECT_ARGV and scope['tokenArgv'] == TOKEN_ARGV and scope['urls'] == URLS and
           scope['member'] == MEMBER and scope['role'] == ROLE and scope['bucket'] == BUCKET and
           scope['persistent'] is True, 'SCOPE_DRIFT')
    c.need(decision['owner'] == 'Debynyhan Banks' and decision['decision'] == 'APPROVE_EXACT_BR1_REPAIR_ONCE' and
           decision['externalActionAuthorized'] is True and decision['noOverlapConfirmed'] is True and
           decision['scopeSha256'] == c.digest(scope) and c.matches(c.UUID, decision['operationId']), 'AUTHORITY')
    S, approved = c.timestamp(decision['start']), c.timestamp(decision['approvedAt'])
    c.need(approved <= S <= approved+600 and S <= c.timestamp(decision['latestStart']) and
           c.timestamp(decision['reachableFrom']) <= S and c.timestamp(decision['reachableUntil']) >= S+TIMES['purge'], 'READINESS')
    c.need(S <= now < S+(TIMES['purge'] if closeout else TIMES['launch']), 'WINDOW')
    return S


def preflight(*, closeout=False):
    package_raw = c.local_bytes(G/(PREFIX+'VALIDATION_20261203.json'))
    package = c.strict_json(package_raw, 1048576)
    scope = package['scope']
    raw = c.read_receipt({'commit': COMMIT, 'path': PREFIX+'DECISION_20261203.json', 'sha256': DECISION_SHA256})
    decision = c.strict_json(raw)
    c.need(c.digest(raw) == DECISION_SHA256 and decision['packageSha256'] == c.digest(package_raw), 'DECISION_DRIFT')
    S = authorize(scope, decision, time.time(), closeout=closeout)
    template = c.local_bytes(G/(PREFIX+'OPERATOR_TEMPLATE_20261203.py'))
    expected = template.replace(b'PENDING_EXACT_BR1_APPROVAL', COMMIT.encode(), 1).replace(b'PENDING_EXACT_BR1_APPROVAL', DECISION_SHA256.encode(), 1)
    c.need(c.local_bytes(__file__) == expected and c.digest(template) == scope['operatorTemplateSha256'], 'OPERATOR_DRIFT')
    for name, h in scope['sourceFiles'].items():
        c.need(c.digest(c.local_bytes(B/name)) == h, 'SOURCE_DRIFT')
        c.need(c.digest(subprocess.check_output(['/usr/bin/git','show',scope['sourceCommit']+':'+name],cwd=B,timeout=5)) == h, 'COMMITTED_SOURCE_DRIFT')
    for name, h in scope['sdkFiles'].items():
        c.need(c.digest(pathlib.Path(name).read_bytes()) == h, 'SDK_DRIFT')
    c.need(sys.platform == 'darwin' and sys.version_info[:3] == (3,14,2), 'RUNTIME')
    authorize(scope, decision, time.time(), closeout=closeout)
    return scope, decision, S


def proof_for(scope, decision):
    return {'operationId': decision['operationId'], 'scopeSha256': c.digest(scope), 'decisionCommit': COMMIT}


def root_for(decision):
    c.need(c.matches(c.UUID, decision['operationId']), 'OPERATION_ID')
    return pathlib.Path('/private/tmp/signmons-br1-'+decision['operationId'])


def main():
    c.need(sys.argv[1:] == [], 'ARGUMENT')
    scope, decision, S = preflight()
    root = root_for(decision)
    os.umask(0o077)
    root.mkdir(mode=0o700)  # Exclusive attempt; retained until after all admission has ended.
    disk = t.load('p08-key-correction-20261110/correction.py','br1_storage')
    acl = t.load('p08-narrow-access-check-local-20261101/source/access_check.py','br1_config')
    fd = os.open(root/'entry.lock', os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW, 0o600)
    fcntl.flock(fd, fcntl.LOCK_EX|fcntl.LOCK_NB)
    proof = proof_for(scope, decision)
    disk.reserve(root/'attempt.json', proof)
    result = {**proof, 'phase': 'CONFIGURATION', 'category': 'CHECK_UNCONFIRMED', 'cliReservations': 0,
              'directHttps': 0, 'writes': 0, 'sql': 0, 'directCacheReads': 0, 'sdkInternalRequestCount': 'UNKNOWN',
              'observation': None, 'configurationUnchanged': False, 'normalProcessReturn': False,
              'independentGroupAbsence': 'NOT_MEASURED'}
    before = token = number = raw = native = None
    cleaning = False
    def interrupted(*args):
        if not cleaning: raise KeyboardInterrupt()
    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        with acl.http_deadline(8):
            c.need(os.environ.get('HOME') == '/Users/debynyhanbanks', 'HOME')
            before = acl.config_snapshot(acl.CONFIG_ROOT, os.environ)
        env = {'HOME':'/Users/debynyhanbanks','PATH':'/usr/bin:/bin:/opt/homebrew/bin','LANG':'en_US.UTF-8',
               'PYTHONDONTWRITEBYTECODE':'1','CLOUDSDK_PYTHON':t.PYTHON,
               'CLOUDSDK_CORE_DISABLE_FILE_LOGGING':'true','CLOUDSDK_CORE_MAX_LOG_DAYS':'0',
               'CLOUDSDK_CORE_DISABLE_USAGE_REPORTING':'true','CLOUDSDK_CORE_DISABLE_PROMPTS':'true','CLOUDSDK_CORE_LOG_HTTP':'false'}
        for index, argv in enumerate((PROJECT_ARGV, TOKEN_ARGV)):
            c.need(S <= time.time() < S+TIMES['launch'], 'WINDOW')
            if index:
                restore = t.load('p08-restoration-local-20261028/source/restore.py','br1_environment')
                with acl.http_deadline(8): restore.local_environment_gate()
            result['phase'] = 'PROJECT' if not index else 'TOKEN'
            disk.reserve(root/('cli-'+str(index)+'.json'), proof)
            result['cliReservations'] += 1
            raw = t.owned_process(argv, time.monotonic()+30, env, limit=65536)
            if not index:
                project = c.strict_json(raw,65536)
                c.need(type(project) is dict and project.get('projectId') == 'signmons' and project.get('lifecycleState') == 'ACTIVE' and
                       c.matches(r'[1-9][0-9]{5,24}',project.get('projectNumber')) and c.digest(project['projectNumber']) == scope['projectNumberSha256'], 'PROJECT')
                number = project['projectNumber']; project = None
            else:
                token = raw.decode('utf-8','strict').strip()
                c.need(c.matches(r'[A-Za-z0-9._~+/=-]{20,4096}',token), 'TOKEN_SHAPE')
            raw = None
        result['phase'] = 'HTTP'
        native = NativeRequests(token, S, root, disk.reserve, proof, result)
        result['observation'] = run_repair(native, number)
        result['category'] = result['observation']['outcome']
        result['normalProcessReturn'] = True
    except BaseException:
        if result['writes']: result['category'] = 'MUTATION_OUTCOME_UNKNOWN'
    finally:
        cleaning = True
        if native is not None: native.token = None
        raw = token = number = native = None
        if before is not None:
            try:
                with acl.http_deadline(8): result['configurationUnchanged'] = acl.config_snapshot(acl.CONFIG_ROOT,os.environ) == before
            except BaseException: pass
        result['completedAt'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        result['onTime'] = time.time() < S+TIMES['cleanup']
        disk.reserve(root/'result.json',result)
        for sig, handler in handlers.items(): signal.signal(sig, handler)
        os.close(fd)
    print(c.canonical(result))


def validate_result(result, proof):
    c.need(type(result) is dict and set(result) == set(proof)|{'phase','category','cliReservations','directHttps','writes','sql','directCacheReads',
           'sdkInternalRequestCount','observation','configurationUnchanged','normalProcessReturn','independentGroupAbsence','completedAt','onTime'} and
           all(result[k] == v for k,v in proof.items()), 'RESULT_SHAPE')
    c.need(result['phase'] in ('CONFIGURATION','PROJECT','TOKEN','HTTP') and result['category'] in OUTCOMES, 'RESULT_CATEGORY')
    for key in ('cliReservations','directHttps','writes'):
        c.need(type(result[key]) is int and 0 <= result[key] <= {'cliReservations':2,'directHttps':7,'writes':1}[key], 'RESULT_COUNT')
    c.need(result['writes'] == int(result['directHttps'] >= 5) and result['sql'] == result['directCacheReads'] == 0 and
           result['sdkInternalRequestCount'] == 'UNKNOWN' and result['independentGroupAbsence'] == 'NOT_MEASURED', 'RESULT_COUNT')
    c.need(all(type(result[k]) is bool for k in ('configurationUnchanged','normalProcessReturn','onTime')), 'RESULT_BOOL')
    c.timestamp(result['completedAt'])
    v = result['observation']
    if v is not None:
        c.need(type(v) is dict and set(v) == {'outcome','writeState','stage','reason','policyDeltaVerified','permissions'} and v['outcome'] in OUTCOMES and
               v['stage'] in ORDER+('TRANSFORM',) and v['reason'] in REASONS+(None,'UNCONFIRMED') and
               v['writeState'] in ('NOT_DISPATCHED','UNKNOWN','ACKNOWLEDGED','REJECTED') and type(v['policyDeltaVerified']) is bool and
               type(v['permissions']) is dict and set(v['permissions']) == set(PERMISSIONS) and
               all(x is None or type(x) is bool for x in v['permissions'].values()), 'OBSERVATION')
    return result


def purge(scope, decision, *, worker_exited):
    """Called by a separate local invocation after observed worker exit. No provider calls."""
    S = authorize(scope, decision, time.time(), closeout=True)
    c.need(worker_exited is True and S+TIMES['requestExit'] < time.time() < S+TIMES['purge'], 'PURGE_WINDOW')
    root = root_for(decision)
    s = root.lstat()
    c.need(stat.S_ISDIR(s.st_mode) and root.resolve() == root and s.st_uid == os.getuid() and stat.S_IMODE(s.st_mode) == 0o700, 'ROOT_OWNER')
    fd = os.open(root/'entry.lock',os.O_WRONLY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        files = {p.name for p in root.iterdir()}
        allowed = {'entry.lock','attempt.json','result.json'}|{'cli-'+str(i)+'.json' for i in range(2)}|{'http-'+str(i)+'.json' for i in range(7)}
        c.need({'entry.lock','attempt.json','result.json'} <= files <= allowed, 'ROOT_INVENTORY')
        for name in files:
            s = (root/name).lstat()
            c.need(stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid() and s.st_nlink == 1 and stat.S_IMODE(s.st_mode) == 0o600, 'FILE_OWNER')
        proof = proof_for(scope,decision)
        c.need(c.strict_json(c.local_bytes(root/'attempt.json')) == proof, 'ROOT_BINDING')
        result = validate_result(c.strict_json(c.local_bytes(root/'result.json')),proof)
        expected = {'entry.lock','attempt.json','result.json'}|{'cli-'+str(i)+'.json' for i in range(result['cliReservations'])}|{'http-'+str(i)+'.json' for i in range(result['directHttps'])}
        c.need(files == expected, 'RESERVATION_INVENTORY')
        for name in files-{'entry.lock','result.json'}:
            c.need(c.strict_json(c.local_bytes(root/name)) == proof, 'RESERVATION_BINDING')
        for name in sorted(files): (root/name).unlink()
        root.rmdir()
        c.need(not os.path.lexists(root),'PURGE_ABSENCE')
    finally:
        os.close(fd)
    return {'result':result,'rootAbsent':True,'workerExitConfirmed':True,'providerCleanupCalls':0,'sdkCachePreserved':True,
            'beforeCleanupEnd':time.time()<S+TIMES['cleanup'],'beforePurgeEnd':time.time()<S+TIMES['purge'],
            'independentGroupAbsence':'NOT_MEASURED','completedAt':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}


if __name__ == '__main__':
    try: main()
    except BaseException: print('{"phase":"ENTRY","category":"CHECK_UNCONFIRMED"}')
