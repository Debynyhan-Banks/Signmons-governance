"""Compare saved Cloud Build JSON to one reviewed request. Never authorize or adopt it."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
from urllib.parse import urlencode

# Public project-number pin from the reviewed qualification receipt.
_PROJECT = '37d4aa0f46ca5b8f0b81b1148bda235a0f4a9a424b6b4638ec993d889563be54'
_UUID = r'[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}'
_API = 'type.googleapis.com/google.devtools.cloudbuild.v1.'
_FAILURES = ('FAILURE', 'INTERNAL_ERROR', 'TIMEOUT', 'CANCELLED', 'EXPIRED')
_ACTIVE = ('PENDING', 'QUEUED', 'WORKING')
_STATES = _ACTIVE + ('SUCCESS',) + _FAILURES


def history_query(operation_id, start, end):
    """Render only the b17d73e history lookup. No client, credentials or dispatch."""
    # The search uses the full recorded window, not the earlier primary worker cutoff.
    if (type(operation_id) is not str or type(start) is not int or type(end) is not int
            or (operation_id, start, end) != ('5b6445ab-4fa1-4d85-9a3d-03923a0ae503', 1798636738, 1798639438)):
        raise ValueError('HISTORY_SCOPE')
    tag = 'sa1-' + operation_id.replace('-', '')
    first, last = (datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                   for t in (start, end))
    # Search fields use create_time. Returned Build objects still use createTime.
    query = f'tags="{tag}" AND create_time>="{first}" AND create_time<="{last}"'
    base = 'https://cloudbuild.googleapis.com/v1/projects/signmons/locations/global/builds'
    return base + '?' + urlencode({'projectId': 'signmons', 'pageSize': 2, 'filter': query})


def _matches(pattern, value):
    return type(value) is str and re.fullmatch(pattern, value) is not None


def _resource(name, suffix):
    if type(name) is not str:
        return False
    match = re.fullmatch(r'projects/(signmons|[0-9]+)/locations/global/' + suffix, name)
    return bool(match and (match[1] == 'signmons' or sha256(json.dumps(match[1]).encode()).hexdigest() == _PROJECT))


def _same(first, second):
    # JSON booleans must not compare equal to numeric fields.
    return json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)


def _direct(row):
    if type(row) is not dict or not {'id', 'projectId', 'status'} <= row.keys():
        raise ValueError('INVALID_BUILD')
    if {'metadata', 'builds', 'nextPageToken', 'response', 'error', 'done', 'build'} & row.keys():
        raise ValueError('CONFLICTING_ENVELOPE')
    return row


def select_build(payload):
    """Select one observation without interpreting a list or operation as a Build."""
    if type(payload) is not dict:
        raise ValueError('INVALID_ENVELOPE')
    if 'builds' in payload or 'nextPageToken' in payload:
        if payload.keys() - {'builds', 'nextPageToken'}:
            raise ValueError('CONFLICTING_ENVELOPE')
        rows = payload.get('builds')
        if type(rows) is not list or len(rows) != 1 or payload.get('nextPageToken', '') != '':
            raise ValueError('AMBIGUOUS_LIST')
        return _direct(rows[0])
    if 'metadata' not in payload:
        return _direct(payload)
    if payload.keys() - {'name', 'metadata', 'done', 'response', 'error'}:
        raise ValueError('CONFLICTING_ENVELOPE')
    meta = payload['metadata']
    done = payload.get('done', False)
    if (type(meta) is not dict or meta.get('@type') != _API+'BuildOperationMetadata'
            or not _resource(payload.get('name'), r'operations/[A-Za-z0-9_-][A-Za-z0-9_+.-]*={0,2}')
            or type(done) is not bool or done != ('response' in payload or 'error' in payload)
            or ('response' in payload and 'error' in payload)):
        raise ValueError('INVALID_OPERATION')
    row = _direct(meta.get('build'))
    if 'response' in payload:
        result = payload['response']
        if (type(result) is not dict or result.get('@type') != _API+'Build'
                or not _same({k:v for k,v in result.items() if k != '@type'}, row)
                or row['status'] != 'SUCCESS'):
            raise ValueError('CONFLICTING_RESULT')
    if 'error' in payload and (type(payload['error']) is not dict
            or type(payload['error'].get('code')) is not int or payload['error']['code'] <= 0
            or row['status'] not in _FAILURES):
        raise ValueError('CONFLICTING_RESULT')
    if not done and row['status'] not in _ACTIVE:
        raise ValueError('CONFLICTING_RESULT')
    return row


def _created(value, start, end):
    if not _matches(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,9})?Z', value):
        return False
    try:
        second = datetime.fromisoformat(value[:19]+'+00:00').timestamp()
    except ValueError:
        return False
    # Keep sub-microsecond precision at the inclusive historical cutoff.
    return start <= second < end or (second == end and not value[20:-1].strip('0'))


def _identity(b, op, builder, start, end):
    bid = b.get('id')
    if not _matches(_UUID, bid) or bid == op:
        return 'ID_MISMATCH'
    if (b.get('projectId') != 'signmons' or b.get('location', 'global') != 'global'
            or ('name' in b and not _resource(b['name'], 'builds/'+bid))):
        return 'RESOURCE_MISMATCH'
    if not _created(b.get('createTime'), start, end):
        return 'TIME_MISMATCH'
    tag = 'sa1-'+op.replace('-', '')
    image = 'us-east5-docker.pkg.dev/signmons/signmons/signmons-calldesk-backend:'+tag
    if b.get('tags') != [tag] or b.get('images') != [image]:
        return 'TARGET_MISMATCH'
    source = b.get('source')
    storage = source.get('storageSource') if type(source) is dict else None
    if (type(storage) is not dict or set(source) != {'storageSource'}
            or storage.get('bucket') != 'signmons_cloudbuild'
            or storage.get('object') != 'source/sa1-'+op+'.tar.gz'
            or not _matches(r'[1-9][0-9]{0,24}', storage.get('generation'))):
        return 'SOURCE_MISMATCH'
    proof = b.get('sourceProvenance', {})
    if type(proof) is not dict or proof.get('resolvedStorageSource', storage) != storage:
        return 'SOURCE_MISMATCH'
    if b.get('serviceAccount') != 'projects/signmons/serviceAccounts/signmons-build@signmons.iam.gserviceaccount.com':
        return 'ACCOUNT_MISMATCH'
    steps = b.get('steps')
    commands = (['build', '-t', image, '.'], ['push', image])
    if (type(steps) is not list or len(steps) != 2 or any(type(s) is not dict
            or s.get('name') != builder or s.get('args') != args for s,args in zip(steps,commands))):
        return 'STEP_MISMATCH'
    return 'MATCH'


def observe(build, operation_id, builder, start, end):
    """Identity means matching visible fields only. Reservation checks remain separate."""
    identity = _identity(_direct(build), operation_id, builder, start, end)
    status = failed = 'UNKNOWN'
    if identity == 'MATCH' and type(build['status']) is str and build['status'] in _STATES:
        status = build['status']
        steps = build['steps']
        failures = []
        for label, step in zip(('BUILD', 'PUSH'), steps):
            state = step.get('status')
            code = step.get('exitCode', 0)
            # A sequential Build can be running its push after completing the first step.
            allowed_active = _ACTIVE + ('SUCCESS',) if status == 'WORKING' else ('PENDING', 'QUEUED')
            if (type(code) is not int or ('status' in step and state not in _STATES)
                    or (status in _ACTIVE and (code or ('status' in step and state not in allowed_active)))
                    or (status == 'SUCCESS' and (code or state not in (None, 'SUCCESS')))
                    or (code and state in _ACTIVE + ('SUCCESS',))):
                return dict(identity=identity, status='UNKNOWN', failedStep='UNKNOWN')
            if state == 'FAILURE' or code:
                failures.append(label)
        if status == 'FAILURE' and len(failures) == 1:
            failed = failures[0]
        if status == 'SUCCESS' and not failures:
            failed = 'NONE'
    return dict(identity=identity, status=status, failedStep=failed)
