"""Offline interpretation of the narrow v3beta IAM response selected by FIELDS.

No transport, status verification, clocks, authority or storage. The caller
must bind a successful fresh response to the request, decision and deadline.
An echoed receiveTime is a context check, never proof of provider freshness.
"""
from datetime import datetime
import hashlib
import json
import re


def _target():
    return dict(principal='signmons-build@signmons.iam.gserviceaccount.com',
                fullResourceName='//cloudresourcemanager.googleapis.com/projects/signmons',
                permission='serviceusage.services.use')


TARGET = _target()
# Same canonical JSON string digest as the reviewed SA1 transport.PROJECT_PIN.
PROJECT_PIN = '37d4aa0f46ca5b8f0b81b1148bda235a0f4a9a424b6b4638ec993d889563be54'
# https://docs.cloud.google.com/apis/docs/system-parameters
# https://docs.cloud.google.com/policy-intelligence/docs/reference/policytroubleshooter/rest/v3beta/iam/troubleshoot
# Only the state, public resource and visibility indicators. Never request
# member maps, policy bodies, role identifiers, conditions or error messages.
FIELDS = (
    'overallAccessState,accessTuple(principal,fullResourceName,permission,permissionFqdn,'
    'conditionContext/request/receiveTime),'
    'allowPolicyExplanation(allowAccessState,explainedPolicies(fullResourceName,allowAccessState,'
    'relevance,bindingExplanations(allowAccessState,rolePermission,combinedMembership/membership,'
    'conditionExplanation(value,errors/code,evaluationStates/errors/code)))),'
    'denyPolicyExplanation(denyAccessState,permissionDeniable,explainedResources(fullResourceName,'
    'denyAccessState,relevance,explainedPolicies/denyAccessState)),'
    'pabPolicyExplanation(principalAccessBoundaryAccessState,'
    'explainedBindingsAndPolicies/bindingAndPolicyAccessState)'
)
ALLOW = 'ALLOW_ACCESS_STATE_NOT_GRANTED'
DENY = 'DENY_ACCESS_STATE_NOT_DENIED'
ERROR = 'POLICY_EXPLANATION_UNCONFIRMED'


def _need(ok):
    if not ok:
        raise ValueError(ERROR)


def _unique(pairs):
    out = {}
    for key, value in pairs:
        _need(key not in out)
        out[key] = value
    return out


def _fields(row, required, optional=()):
    _need(type(row) is dict and set(required.split()) <= row.keys() <= set(required.split()).union(optional))


def _project(rows):
    # This profile supports one project only. Never discard a hidden or
    # additional inherited policy. Google may return the numeric project alias.
    _need(type(rows) is list and len(rows) == 1)
    row = rows[0]
    _need(type(row) is dict and row['relevance'] in ('HEURISTIC_RELEVANCE_NORMAL', 'HEURISTIC_RELEVANCE_HIGH'))
    resource = row['fullResourceName']
    if resource != _target()['fullResourceName']:
        _need(type(resource) is str)
        match = re.fullmatch(r'//cloudresourcemanager\.googleapis\.com/projects/([1-9][0-9]{0,18})', resource)
        _need(match and hashlib.sha256(json.dumps(match[1]).encode()).hexdigest() == PROJECT_PIN)
    return row


def _allow(value):
    _fields(value, 'allowAccessState explainedPolicies')
    row = _project(value['explainedPolicies'])
    _fields(row, 'fullResourceName relevance allowAccessState bindingExplanations')
    _need(value['allowAccessState'] == row['allowAccessState'] == ALLOW)
    bindings = row['bindingExplanations']
    _need(type(bindings) is list and bindings)
    for binding in bindings:
        # Reject any condition explanation, including evaluation errors. Do
        # not salvage a partially visible role or a contradictory binding.
        _fields(binding, 'allowAccessState rolePermission combinedMembership')
        _fields(binding['combinedMembership'], 'membership')
        role = binding['rolePermission']
        member = binding['combinedMembership']['membership']
        _need(binding['allowAccessState'] == ALLOW
              and role in ('ROLE_PERMISSION_INCLUDED', 'ROLE_PERMISSION_NOT_INCLUDED')
              and member in ('MEMBERSHIP_MATCHED', 'MEMBERSHIP_NOT_MATCHED')
              and not (role == 'ROLE_PERMISSION_INCLUDED' and member == 'MEMBERSHIP_MATCHED'))


class DenyDetailsError(ValueError):
    """Only the resource container shape may leave the decoder."""
    __slots__ = ('shape',)

    def __init__(self, shape):
        _need(type(shape) is str and shape in ('omitted', 'empty', 'single', 'multiple', 'malformed'))
        super().__init__(ERROR)
        self.shape = shape


def _deny_shape(value):
    # v3beta lists resources with evaluated deny policies. ProtoJSON may
    # omit an empty repeated field. Neither case supplies the aggregate.
    _fields(value, 'denyAccessState permissionDeniable', ('explainedResources',))
    _need(value['permissionDeniable'] is True and value['denyAccessState'] == DENY)
    if 'explainedResources' not in value:
        return 'omitted'
    rows = value['explainedResources']
    if type(rows) is not list:
        return 'malformed'
    if not rows:
        return 'empty'
    return 'single' if len(rows) == 1 else 'multiple'


def _deny_resources(value, shape):
    if shape in ('omitted', 'empty'):
        return
    row = _project(value['explainedResources'])
    _fields(row, 'fullResourceName relevance denyAccessState', ('explainedPolicies',))
    _need(row['denyAccessState'] == DENY and row.get('explainedPolicies', []) == [])


def _boundary(value):
    _fields(value, 'principalAccessBoundaryAccessState', ('explainedBindingsAndPolicies',))
    # A non-enforced binding might depend on its policy version. The only
    # supported non-enforcement case has no binding rows and an explicit
    # determinate aggregate. Missing boundary state never means permission.
    _need(value.get('explainedBindingsAndPolicies', []) == []
          and value['principalAccessBoundaryAccessState'] in (
              'PAB_ACCESS_STATE_ALLOWED', 'PAB_ACCESS_STATE_NOT_ENFORCED'))


def parse_with_detail(raw: bytes, *, when: str):
    """Report resource shape only after every other check has passed."""
    shape = data = None
    try:
        _need(type(raw) is bytes and 0 < len(raw) <= 131072)
        _need(type(when) is str and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', when))
        datetime.fromisoformat(when)
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique)
        _fields(data, 'overallAccessState accessTuple allowPolicyExplanation denyPolicyExplanation pabPolicyExplanation')
        _need(data['overallAccessState'] == 'CANNOT_ACCESS')
        _need(data['accessTuple'] == dict(_target(), permissionFqdn='serviceusage.googleapis.com/services.use',
             conditionContext=dict(request=dict(receiveTime=when))))
        _allow(data['allowPolicyExplanation'])
        _boundary(data['pabPolicyExplanation'])
        shape = _deny_shape(data['denyPolicyExplanation'])
        _deny_resources(data['denyPolicyExplanation'], shape)
    except (KeyError, TypeError, ValueError, RecursionError, OverflowError):
        pass
    else:
        return dict(allow='MISSING', deny='PERMITS', boundary='PERMITS',
                    visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT'), shape
    del raw, data, when
    if shape is not None:
        raise DenyDetailsError(shape)
    raise ValueError(ERROR)


def parse(raw: bytes, *, when: str):
    """Preserve the existing findings-only interface."""
    try:
        return parse_with_detail(raw, when=when)[0]
    finally:
        del raw, when
