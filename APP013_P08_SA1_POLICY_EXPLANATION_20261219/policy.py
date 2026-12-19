"""APP-013 3A. Offline review only. No credential resolver, live transport or CLI."""
import datetime as dt
import hashlib
import importlib.util
from pathlib import Path
from threading import Lock

G = Path(__file__).resolve().parents[1]
APP = G.parent / 'signmons-backend-r08-recovery/evidence/APP-013'
SA = APP / 'p08-sa1-release-local-20261129'
PINS = {
    'SCOPE': '03763ae5d66a5448d2a1b706433849282291840c04d065590d9b22e0042c4069',
    'RESULT': '1a070e2dba34d170185f64083a7b33bba0d9a309c273f867c66e8d1ef98061e7',
    'LOCAL_CLOSEOUT': 'b5651077f62c50f89563825c53d8ce33f57aeb379dcd564abcb7f1a6953e5770',
}


def checked(path, digest):
    raw = path.read_bytes()
    if path.is_symlink() or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('SOURCE_DRIFT')
    return raw


def module(name, path, digest):
    raw = checked(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), result.__dict__)
    return result


c = module('contract', SA / 'contract.py',
           'fb92a755bc1ac80e43fe2718a9c436a06004ee9c66871745054d04b533597075')
stage = module('diagnostics', APP / 'p08-stage-a-launch-binding-local-20261028/source/diagnostics_stage.py',
               '483b27f06ce844632e7bd2b43198920e88307c52d18f94b1b2b6d8ee979526d3')
OWNER = 'debynyhan@signmons.com'
BUILD = 'signmons-build@signmons.iam.gserviceaccount.com'
PERMISSION = 'serviceusage.services.use'
ACCOUNT = 'projects/signmons/serviceAccounts/' + BUILD
PROJECT = 'https://cloudresourcemanager.googleapis.com/v1/projects/signmons'
MASK = ('overallAccessState,accessTuple(principal,fullResourceName,permission,'
        'conditionContext(request(receiveTime))),allowPolicyExplanation(allowAccessState),'
        'denyPolicyExplanation(denyAccessState,permissionDeniable)')


def evidence():
    scope, result, closed = [c.strict_json(checked(
        G / f'APP013_P08_SA1_QP3_{key}_20261219.json', digest)) for key, digest in PINS.items()]
    c.need(scope['sourceCommit'] == 'f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed'
           and scope['buildPrincipal'] == BUILD and scope['ownerPrincipal'] == OWNER
           and scope['quotaProject'] == 'signmons'
           and scope['https'][-1][2] == {'permissions': [PERMISSION]}
           and result['operationId'] == closed['operationId'] == scope['operationId']
           and result['scopeSha256'] == closed['scopeSha256'] == c.digest(scope)
           and result['outcome'] == 'UNKNOWN' and result['reason'] == 'OMITTED_FIELD'
           and closed['rootAbsent'] is True and closed['workerExitConfirmed'] is True, 'QP3')
    bq = scope['prerequisites']['qualification']
    receipt = c.strict_json(checked(G / bq['path'], bq['sha256']))
    c.need(receipt['observations']['projectNumberSha256'] == scope['projectNumberSha256']
           and receipt['observations']['buildPrincipalAccess'] == 'PENDING_POST_GRANT', 'BQ19')
    transport = checked(SA / 'transport.py',
                        '9d583fd8ded27fa3d0bbaca7c87033a042ed2c5d07a16a8f40ed9d8b7fc3fa1f')
    c.need(PERMISSION.encode() in transport and b'x-goog-user-project' in transport, 'TRANSPORT')
    return {key: scope[key] for key in ('projectNumberSha256', 'accountIdSha256')}


def access(number, when):
    return dict(principal=BUILD, permission=PERMISSION,
                fullResourceName='//cloudresourcemanager.googleapis.com/projects/' + number,
                conditionContext={'request': {'receiveTime': when}})


def explain(value, target):
    """Return only fixed labels. Neither IAM action nor release authority is implied."""
    unknown = 'UNKNOWN'
    if set(value) != {'accessTuple', 'overallAccessState', 'allowPolicyExplanation', 'denyPolicyExplanation'}:
        return unknown
    if value['accessTuple'] != target:
        return unknown
    allow, deny = value['allowPolicyExplanation'], value['denyPolicyExplanation']
    if (type(allow) is not dict or set(allow) != {'allowAccessState'}
            or type(deny) is not dict or 'denyAccessState' not in deny
            or set(deny) - {'denyAccessState', 'permissionDeniable'}
            or deny.get('permissionDeniable') is not True):
        return unknown
    a, d, overall = allow['allowAccessState'], deny['denyAccessState'], value['overallAccessState']
    if a not in ('ALLOW_ACCESS_STATE_GRANTED', 'ALLOW_ACCESS_STATE_NOT_GRANTED'):
        return unknown
    if d == 'DENY_ACCESS_STATE_DENIED':
        return 'V3_DENY' if overall == 'CANNOT_ACCESS' else unknown
    if d != 'DENY_ACCESS_STATE_NOT_DENIED':
        return unknown
    if a == 'ALLOW_ACCESS_STATE_GRANTED' and overall == 'CAN_ACCESS':
        return 'V3_ALLOW'
    if a == 'ALLOW_ACCESS_STATE_NOT_GRANTED' and overall == 'CANNOT_ACCESS':
        return 'V3_NO_ALLOW'
    return unknown


class Rehearsal:
    """One in-memory attempt with fixed descriptors and prerecorded fixture responses."""
    def __init__(self, pins, replies, clock):
        self.pins = dict(pins)
        self.replies = iter(replies)
        self.clock = clock
        self.used = Lock()
        self.requests = []

    def read(self, desc):
        c.need(len(self.requests) < 4 and desc['redirect'] == 'error'
               and desc['timeoutSeconds'] == 8, 'BOUND')
        self.requests.append(desc)
        started = self.clock()
        status, raw = next(self.replies)
        if isinstance(raw, Exception):
            raise raw
        c.need(0 <= self.clock() - started < 8 and type(status) is int and status == 200
               and type(raw) is bytes and len(raw) <= 65536, 'READ')
        value = c.strict_json(raw.decode('utf-8'), 65536)
        c.need(type(value) is dict and 'error' not in value, 'SHAPE')
        return value

    def get(self, url, fields):
        return self.read(dict(method='GET', url=url, body=None, fields=fields,
                              timeoutSeconds=8, redirect='error'))

    def once(self, caller, visibility, when):
        if not self.used.acquire(blocking=False):
            return 'CONSUMED'
        try:
            if caller != OWNER or visibility is not True:
                return 'ADMIN_REVIEW'
            stamp = dt.datetime.strptime(when, '%Y-%m-%dT%H:%M:%SZ')
            c.need(stamp.strftime('%Y-%m-%dT%H:%M:%SZ') == when, 'TIME')
            project = self.get(PROJECT, 'projectId,projectNumber,lifecycleState')
            number = project.get('projectNumber')
            c.need(project.get('projectId') == 'signmons' and project.get('lifecycleState') == 'ACTIVE'
                   and c.matches(r'[1-9][0-9]{5,24}', number)
                   and c.digest(number) == self.pins['projectNumberSha256'], 'PROJECT')
            account = self.get('https://iam.googleapis.com/v1/' + ACCOUNT, 'name,projectId,email,uniqueId,disabled')
            uid = account.get('uniqueId')
            c.need(account.get('projectId') == 'signmons' and account.get('email') == BUILD
                   and account.get('disabled', False) is False and c.matches(r'[1-9][0-9]{5,29}', uid)
                   and account.get('name') in (ACCOUNT, 'projects/signmons/serviceAccounts/' + uid)
                   and c.digest(uid) == self.pins['accountIdSha256'], 'IDENTITY')
            target = access(number, when)

            def fixture(descriptor):
                # Reuse only the old bounded serializer. No controller or service-enable path.
                service = 'projects/' + number + '/services/' + stage.SERVICE
                if len(self.requests) == 2:
                    c.need(descriptor['method'] == 'GET' and descriptor['body'] is None
                           and descriptor['url'] == stage.SERVICE_HOST + service, 'SERVICE_SCOPE')
                    value = self.read(dict(descriptor, fields='name,state'))
                    c.need(value == {'name': service, 'state': 'ENABLED'}, 'SERVICE')
                else:
                    c.need(len(self.requests) == 3 and descriptor['method'] == 'POST'
                           and descriptor['url'] == stage.DIAGNOSTIC_URL
                           and descriptor['body'] == c.canonical({'accessTuple': target}), 'TUPLE')
                    value = self.read(dict(descriptor, fields=MASK))
                return {'httpStatus': 200, 'body': c.canonical(value)}

            adapter = stage.RequestAdapter({'projectNumber': number}, fixture)
            adapter.service_get()
            return explain(adapter.call('POST', stage.DIAGNOSTIC_URL, {'accessTuple': target}), target)
        except (c.Stop, stage.Stop, ValueError, TypeError, StopIteration, OSError, RecursionError):
            return 'UNKNOWN'
