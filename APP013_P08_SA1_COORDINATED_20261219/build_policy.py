"""Fresh Build-time policy explanation within the existing reserved read.

Keep the staged transport, project-number and service checks. Only the second
explanation uses the same wire format and decoder as the earlier policy step.
No CLI, alternate endpoint, previously observed response or grant operation.
"""
from datetime import datetime, timezone
from pathlib import Path
import sys
import time

from operation_state import encode
from review_controls import digest, need
import reviewed_sources as sources

NAME = 'quota_explanation'
VECTOR = dict(kind='https', descriptor='SA1_V2_QUOTA_EXPLANATION')


def contract():
    """The isolated child does not inherit the operator's imported reader."""
    folder = sources.HERE.parent / sources.POLICY_DIR
    pins = sources._policy_pins()
    for name in ('policy_explanation.py', 'policy_source.py'):
        need(digest(sources._file(folder/name)) == pins[sources.POLICY_DIR+'/'+name], 'POLICY_SOURCE')
    before = sys.path[:]
    try:
        sys.path.insert(0, str(folder))
        import policy_explanation as reader
        import policy_source as source
    finally:
        sys.path[:] = before
    need(Path(reader.__file__) == folder/'policy_explanation.py'
         and Path(source.__file__) == folder/'policy_source.py'
         and source.URL == 'https://policytroubleshooter.googleapis.com/v3beta/iam:troubleshoot'
         and source.MASK == digest(reader.FIELDS.encode()) and source.LIMIT == 131072,
         'POLICY_CONTRACT')
    return reader, source


def _fresh(ports, transport, deadline, reader, source):
    """Use only the existing Build owner's transport and remaining request time."""
    number = ports.context['number']
    need(type(number) is str and digest(number) == transport.PROJECT_PIN == reader.PROJECT_PIN
         == ports.p['resources']['projectNumberSha256'], 'BUILD_PROJECT_PIN')
    target = dict(principal=transport.IDENTITY, permission=transport.QUOTA_PERMISSION,
                  fullResourceName='//cloudresourcemanager.googleapis.com/projects/signmons')
    need(target == reader.TARGET and ports.owner_token and 0 < deadline-time.monotonic() <= 10,
         'BUILD_POLICY_TARGET')
    when = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    body = encode(dict(accessTuple=dict(target, conditionContext=dict(request=dict(receiveTime=when)))))
    headers = {'Content-Type':'application/json', 'x-goog-user-project':'signmons',
               'X-Goog-FieldMask':reader.FIELDS, 'Authorization':'Bearer '+ports.owner_token}
    try:
        status, _, raw = transport.bounded_http('POST', source.URL, body, headers, deadline, limit=source.LIMIT)
        need(type(status) is int and status == 200 and time.monotonic() < deadline, 'POLICY_RESPONSE')
        findings = reader.parse(raw, when=when)
        need(findings == dict(allow='MISSING', deny='PERMITS', boundary='PERMITS',
                              visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT')
             and time.monotonic() < deadline, 'QUOTA_ACCESS_UNKNOWN')
        return {'state':'MISSING_ALLOW_NO_DENY'}
    finally:
        headers.clear()
        raw = _ = None


def bind(ports, transport):
    """Bind one already-authorized forward instance, never the transport class."""
    need(type(ports) is transport.NativeTransport and ports.mode == 'run' and not ports.closed
         and ports.p['stage'] == 'BUILD' and ports.p['execution'] == 'EXTERNAL'
         and ports.p['inventory'][NAME] == VECTOR and transport.call_seconds(NAME, VECTOR) == 10
         and 'quota_read' not in vars(ports), 'BUILD_POLICY_ROUTE')
    reader, source = contract()
    original = ports.quota_read
    consumed = False

    def quota_read(name, deadline):
        nonlocal consumed
        if name == 'quota_service':
            return original(name, deadline)
        op = ports.operation
        need(name == NAME and not consumed and not ports.closed and ports.mode == 'run'
             and ports.active == (NAME, {}) and op is not None and op.ports is ports
             and op.p == ports.p and op.mode == 'run' and op.named.get(NAME) == 1
             and op.dispatch_reservation == (op.calls, NAME, digest({}), False),
             'BUILD_POLICY_RESERVATION')
        consumed = True
        try:
            return _fresh(ports, transport, deadline, reader, source)
        except Exception:
            pass
        raise ValueError('QUOTA_ACCESS_UNKNOWN')

    ports.quota_read = quota_read
