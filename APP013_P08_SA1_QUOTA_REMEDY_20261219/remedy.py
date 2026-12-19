"""Offline-only APP-013 project policy rehearsal. No transport, credentials or CLI."""
import ast
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import Lock

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT / 'APP013_P08_SA1_POLICY_EXPLANATION_20261219'
source = PRIOR / 'policy.py'
raw = source.read_bytes()
if source.is_symlink() or sha256(raw).hexdigest() != 'e713b5d710bcc4e8fe7b6fd3c2f52e3ccc5d91ff0b0a10c178aecebcc9b4dfca':
    raise ValueError('POLICY_SOURCE')
prior = {'__file__': str(source)}
exec(compile(raw, str(source), 'exec'), prior)
c, need = prior['c'], prior['c'].need
prior['checked'](PRIOR / 'CONSOLE_REVIEW.md',
                 'd3526ae7721ff854aed8ed0c59adda78761bd2f34d1bf382d7690c05bb5dccae')
PINS = prior['evidence']()
PROJECT = 'projects/signmons'
MEMBER = 'serviceAccount:' + prior['BUILD']
PERMISSION = prior['PERMISSION']
ROLE = PROJECT + '/roles/SignmonsBuildQuotaUse'
TITLE = 'Signmons Build Quota Use'
BUILD_HASH = 'f06eddd6c531ff6272d35bd0b86c0247ff26be1b05c83d99c3a53f890013af9d'


def load_parser():
    """Load only the pinned pure policy validator, never the Build controller."""
    tree = ast.parse(prior['checked'](prior['SA'] / 'build.py', BUILD_HASH))
    parser, = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'policy_membership']
    scope = {'need': need, 'MEMBER': MEMBER}
    exec(compile(ast.Module([parser], []), '<SA1 parser>', 'exec'), scope)
    return scope['policy_membership']


membership = load_parser()


def definition():
    return dict(name=ROLE, title=TITLE, stage='GA', includedPermissions=[PERMISSION])


@dataclass(frozen=True)
class Window:
    operation: str
    start: str
    end: str

    def binding(self):
        need(c.matches(c.UUID, self.operation)
             and 0 < c.timestamp(self.end) - c.timestamp(self.start) <= 7200, 'WINDOW')
        return dict(role=ROLE, members=[MEMBER], condition={
            'title': 'SA1-quota-' + self.operation,
            'expression': (f"request.time >= timestamp('{self.start}') && "
                           f"request.time < timestamp('{self.end}')")})


def check_subject(obs, pins):
    project, account = obs['project'], obs['account']
    number, uid = project['projectNumber'], account['uniqueId']
    need(obs['caller'] == prior['OWNER'] and obs['resource'] == PROJECT
         and project['projectId'] == 'signmons' and project['lifecycleState'] == 'ACTIVE'
         and c.matches(r'[1-9][0-9]{5,24}', number)
         and c.digest(number) == pins['projectNumberSha256'], 'PROJECT')
    need(account['projectId'] == 'signmons' and account['email'] == prior['BUILD']
         and account['name'] in (prior['ACCOUNT'], PROJECT + '/serviceAccounts/' + uid)
         and c.matches(r'[1-9][0-9]{5,29}', uid)
         and c.digest(uid) == pins['accountIdSha256']
         and account.get('disabled', False) is False, 'ACCOUNT')


def etag(value):
    tag = value['etag']
    need(c.matches(r'[A-Za-z0-9+/]{1,1022}={0,2}', tag) and len(tag) % 4 == 0, 'ETAG')
    return tag


def policy_state(policy):
    """Retain all settings. Ignore only ordering of bindings and their members."""
    membership(policy, ROLE)
    version = policy.get('version', 1)
    need(version in (1, 3), 'VERSION')
    etag(policy)
    data = deepcopy(policy)
    rows = data.setdefault('bindings', [])
    seen = set()
    for row in rows:
        members, role = row['members'], row['role']
        condition = row.get('condition', {})
        need(role.strip() == role and role and '_withcond_' not in role
             and members and all(v.strip() for v in members)
             and len(set(members)) == len(members), 'BINDING')
        if condition:
            need(version == 3 and condition['title'].strip() and condition['expression'].strip(),
                 'CONDITION')
        key = (role, c.canonical(condition))
        need(key not in seen, 'DUPLICATE')
        seen.add(key)
        members.sort()
    rows.sort(key=c.canonical)
    data['version'] = version
    return data


def observe(obs, pins):
    check_subject(obs, pins)
    need(obs['visibilityVerified'] is True and obs['inventoryComplete'] is True, 'VISIBILITY')
    need(obs['requestedPolicyVersion'] == 3 and type(obs['requestedPolicyVersion']) is int, 'VERSION')
    need(obs['otherEquivalentRoles'] == [] and obs['roleIdReserved'] is False, 'ROLE_REVIEW')
    state = policy_state(obs['policy'])
    role = obs['role']
    if role is None:
        need(obs['roleStatus'] == 'CONFIRMED_ABSENT', 'ROLE_UNKNOWN')
    else:
        need(obs['roleStatus'] == 'PRESENT' and type(role) is dict
             and set(role) <= set(definition()) | {'etag', 'deleted', 'description'}
             and role.get('deleted', False) is False
             and type(role.get('description', '')) is str
             and all(role[k] == v for k, v in definition().items()), 'ROLE_CONFLICT')
        etag(role)
    return state, deepcopy(role)


def delta(policy, binding):
    need(all(row['role'] != ROLE and row.get('condition', {}).get('title') != binding['condition']['title']
             for row in policy.get('bindings', [])), 'COLLISION')
    result = deepcopy(policy)
    result['version'] = 3
    result.setdefault('bindings', []).append(binding)
    return result


def same_update(before, expected, observed):
    """Both the acknowledgement and an independent read must match the entire edit."""
    tag = etag(observed)
    need(tag != etag(before) and policy_state(dict(expected, etag=tag)) == observed, 'READBACK')


def effective_check(observation, window, pins):
    """Separate synthetic quota-only check. Policy readback cannot substitute for this."""
    try:
        check_subject(observation, pins)
        window.binding()
        need(observation['principal'] == prior['BUILD'] and observation['operation'] == window.operation
             and observation['requested'] == [PERMISSION]
             and c.timestamp(window.start) <= c.timestamp(observation['time']) < c.timestamp(window.end)
             and type(observation['status']) is int and observation['status'] == 200
             and observation['result'] == {'permissions': [PERMISSION]}, 'UNCONFIRMED')
        return 'SYNTHETIC_PERMISSION_ONLY'
    except (ValueError, TypeError, KeyError, AttributeError):
        return 'ACCESS_UNCONFIRMED'


def role_rehearsal(snapshots, window, pins):
    """Simulate a new role separately. Never transition from creation to a grant."""
    failure = 'PREFLIGHT_HOLD'
    try:
        rows = iter(snapshots)
        condition = window.binding()
        last = c.timestamp(window.start)
        base = None
        created = None
        for step in ('BASE', 'FRESH', 'CREATE_ACK', 'CREATE_READ'):
            item = next(rows)
            now = c.timestamp(item['time'])
            need(item['step'] == step and last <= now < c.timestamp(window.end), 'ORDER')
            last = now
            policy, role = observe(item, pins)
            if base is None:
                base = policy
                delta(base, condition)  # Refuse stale bindings before a role could activate them.
            need(policy == base, 'POLICY_DRIFT')
            if step in ('BASE', 'FRESH'):
                need(role is None and item['quotaFinding'] == 'MISSING_ALLOW', 'REASSESS')
                if step == 'FRESH':
                    failure = 'CREATION_UNKNOWN'
            elif step == 'CREATE_ACK':
                need(role is not None, 'MISSING_ROLE')
                created = role
            else:
                need(role == created, 'ROLE_DRIFT')
        return 'SYNTHETIC_UNBOUND_ROLE'
    except (ValueError, TypeError, KeyError, AttributeError, StopIteration, TimeoutError,
            InterruptedError, RecursionError):
        return failure


class Rehearsal:
    """Single in-memory sequence of synthetic snapshots. Output is a label only."""
    def __init__(self, window, pins):
        self.window = window
        self.pins = dict(pins)
        self.used = Lock()

    def once(self, snapshots):
        if not self.used.acquire(blocking=False):
            return 'CONSUMED'
        failure = 'PREFLIGHT_HOLD'
        try:
            rows = iter(snapshots)
            binding = self.window.binding()
            last = c.timestamp(self.window.start)
            end = c.timestamp(self.window.end)

            def read(step):
                nonlocal last
                item = next(rows)
                now = c.timestamp(item['time'])
                need(item['step'] == step and last <= now < end, 'ORDER')
                last = now
                if step in ('BASE', 'FRESH'):
                    need(item['quotaFinding'] == 'MISSING_ALLOW', 'REASSESS')
                return observe(item, self.pins)

            base, role = read('BASE')
            planned = delta(base, binding)
            if role is None:
                return 'ROLE_CREATION_REVIEW'
            need(read('FRESH') == (base, role), 'STALE')
            failure = 'GRANT_UNKNOWN'
            applied, current = read('GRANT_ACK')
            need(current == role, 'ROLE_DRIFT')
            same_update(base, planned, applied)
            need(read('GRANT_READ') == (applied, role), 'GRANT_DRIFT')
            failure = 'REMOVAL_REVIEW'
            need(read('CLEANUP_FRESH') == (applied, role), 'OWNERSHIP')
            # Remove exactly our binding from the current policy, never restore a snapshot.
            removal = deepcopy(applied)
            removal['bindings'].remove(binding)
            failure = 'REMOVAL_UNKNOWN'
            removed, current = read('REMOVE_ACK')
            need(current == role, 'ROLE_DRIFT')
            # A service can return v1 again after removal of its last condition.
            if removed['version'] == 1 and not any('condition' in r for r in removal['bindings']):
                removal['version'] = 1
            same_update(applied, removal, removed)
            need(etag(removed) != etag(base) and read('REMOVE_READ') == (removed, role), 'FINAL')
            return 'SYNTHETIC_ROUND_TRIP'
        except (ValueError, TypeError, KeyError, AttributeError, StopIteration, TimeoutError,
                InterruptedError, RecursionError):
            return failure
