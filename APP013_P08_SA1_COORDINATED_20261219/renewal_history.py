"""Last confirmed expired binding, never a prediction of current provider state.

Extend the ordered review anchors only after the next session closes and its
worker, source and complete records have been reviewed. No HEAD or live input.
"""
from datetime import datetime
from functools import cache
import json
import re
from types import SimpleNamespace
from uuid import UUID

import attended_operator as a
from operation_state import encode
from review_controls import HERE, R11, digest, need
import reviewed_sources as sources

# The terminal Build decision records no Build outcome or authority to resume.
BASE = '8d3c8d67d32cc44ebf37c0c0b99c59845eedd0ed'
SEED = '3a11c0b1836a5b39125045562d4b553a13c6efc3e90b3644c08b48ae3cff9488'
# Review, last session commit, renewal completion, reviewed worker, expected input.
_ANCHORS = (('7a1129481a1dc6f5e64a5e97401395fb52bce408',
             '87036bade58ef615908f09b3207d6f91576ca93e',
             '2e56090ce8ec86da155f81d3c2301a5a55a3bd82',
             '46538ab8ccf0880de6aa1d7c4dce0d43943f746810ca80ee7736e141df179a06', SEED),
            ('917a6a084690c08b97a375704b73eec93d6b0e6a',
             '1ce02a23b6e24f2730c566b5066ff86d45e8c1a1',
             '0531f2a1f2eefb2d1aeed4b1cadb6201984465ab',
             '9029492eecb6aa4662a789a69d63794a1718f28e9c9eb63ca7ba9f1f853b1880',
             '1868d86f06364381dd5f337c15b3a4b2e9b72bc1018519ecff1ef76b6dda9793'),
            ('7146366ddf5e516f096894b4700dbda5d0e282ca', BASE,
             '2faff01993b55b1f16daee4736489efd423801eb',
             '9029492eecb6aa4662a789a69d63794a1718f28e9c9eb63ca7ba9f1f853b1880',
             '94ed2eec15007c72df3255bf18f98d7f6067134269a4e46ef6eae69241520c05'))
_STAGES = ('credential', 'renewal')
_KINDS = ('decision', 'approval', 'response', 'result', 'purge')


def _seconds(value):
    seconds = int(datetime.fromisoformat(value).timestamp())
    need(a.stamp(seconds) == value, 'RENEWAL_TIMESTAMP')
    return seconds


def _blobs(revision, paths):
    request = ''.join(revision+':'+path+'\n' for path in paths).encode()
    data = sources._git(HERE.parent, 'cat-file', '--batch', raw=request)
    for _ in paths:
        header, _, data = data.partition(b'\n')
        _, kind, size = header.split()
        n = int(size)
        need(kind == b'blob' and 0 < n <= 1048576 and data[n:n+1] == b'\n', 'HISTORY_BLOB')
        yield data[:n]
        data = data[n+1:]
    need(not data, 'HISTORY_TRAILING')


def _group(anchor, until):
    review, stopped, result, worker_digest, predecessor = anchor
    root = HERE.parent
    sid = str(UUID(sources._suffix(root, review, stopped)))
    line = sources._git(root, 'rev-list', '--reverse', '--first-parent', review+'..'+stopped).decode().splitlines()
    need(len(line) >= 5 and line[4] == result, 'RENEWAL_RESULT_COMMIT')
    # A later unresolved decision, deletion or even a reverted change must stop
    # resolution. Never silently skip to the most recent successful receipt.
    sources._git(root, 'merge-base', '--is-ancestor', stopped, until)
    need(not sources._git(root, 'log', '-1', '--format=%H', '--full-history', '--no-renames',
                          stopped+'..'+until, '--', 'APP013_P08_SA1_*_SESSION_REVIEW.json',
                          'APP013_P08_SA1_*_RENEWAL_*.json', a.filename(sid,'*','*')),
         'UNREVIEWED_HISTORY')
    prefix = HERE.name+'/'
    worker, integrated, planner, package, prior = _blobs(review, (
        prefix+'operational_renewal.py', prefix+'integrated_review.json', prefix+'planner_results.json',
        R11+'EXECUTION_PACKAGE_20261221.json', R11+'PREDECESSOR_20261221.json'))
    desc = json.loads(integrated)['review']['descriptors']
    summary, package, prior = map(json.loads, (planner, package, prior))
    f = desc['renewal']
    need(digest(worker) == worker_digest and digest(summary['reviews']) == summary['reviewSha256']
         and digest(package) == f['priorPackageSha256'] and digest(prior) == package['retirementSha256']
         and prior['priorBindingSha256'] == SEED == digest(f['expectedPredecessor'])
         and prior['reusable'] is False and prior['externalActionAuthorized'] is False
         and f['target'] == 'signmons-build@signmons.iam.gserviceaccount.com'
         and f['role'] == f['expectedPredecessor']['role'] and [f['member']] == f['expectedPredecessor']['members']
         and f['permissions'] == ['iam.serviceAccounts.getAccessToken'], 'RENEWAL_SOURCE')
    a.exact([f[k] for k in ('policyWrites','roleWrites','serviceAccountTokens','retry')], [1,0,0,False], 'LIMITS')
    plans = dict(credential=dict(forward=dict(relativeSeconds=desc['credential']['offsets'])),
                 renewal=dict(forward=dict(f, **{k:package[k] for k in ('steps','accountPermissions','finalPermissions')})))
    paths = [a.filename(sid,'SESSION','REVIEW')] + [
        a.filename(sid,name,kind.upper()) for name in _STAGES for kind in _KINDS]
    session, *rows = map(a.recovery._object, _blobs(result, paths))
    need(session['session'] == sid, 'RENEWAL_SESSION')
    return dict(session=session, review=review, plans=plans, summary=summary, predecessor=predecessor,
                previousEnd=_seconds(prior['sessionEnd']), commits=line[1:5],
                credential=dict(zip(_KINDS, rows[:5])), renewal=dict(zip(_KINDS, rows[5:])))


def _history():
    anchors = [entry[0] for entry in _ANCHORS] + [BASE]
    return tuple(_group(entry, until) for entry, until in zip(_ANCHORS, anchors[1:], strict=True))


def _verify(group):
    session, plans, summary = group['session'], group['plans'], group['summary']
    # Bind both stages to the original reviewed terms without loading a worker.
    need(digest(plans) == '73d8503f22c5cd56ce3afbdbf14b21fbfd422e8a280cc7563534a2e608881084'
         and digest(summary) == '29e9509392ca67cbd1a1baf94a6bccf47e412940dee96710ae4d8b4a6d82e18f',
         'RENEWAL_TERMS')
    a.check_session(session, group['review'], summary)
    inputs = (plans, summary, None, None, None)
    previous = prior = None
    for index, name in enumerate(_STAGES):
        rows = group[name]
        need(set(rows) == set(_KINDS), 'RENEWAL_INCOMPLETE')
        refs = {kind:dict(path=a.filename(session['session'],name,kind.upper()),
                          commit=group['commits'][index*2 + (kind in ('result','purge'))],
                          sha256=digest(row)) for kind,row in rows.items()}
        record, response = rows['approval'], rows['response']
        recorded, mono = _seconds(record['recordedAt']), record['recordedMonotonicNs']
        if not index:
            origin, first_mono = recorded+120, mono
        w = a.clock.window(name, origin, recorded, recorded, prior)
        plan = a.scope(inputs, session, name, w, None)
        scope = a.verify_decision(name, plan, rows['decision'], plans)
        a.approval(record, name, session, summary, previous, scope, w, refs['decision'])
        need(abs((recorded-origin+120)*a.clock.NS-(mono-first_mono)) <= 2*a.clock.NS, 'RENEWAL_CLOCK')
        text = response['text']
        need(type(text) is str and re.fullmatch('APPROVE ONCE [0-9a-f]{16}', text)
             and digest(text.encode()) == record['ownerResponseSha256'], 'RENEWAL_RESPONSE')
        a.exact(response, dict(owner=a.OWNER, action=a.ACTIONS[name], operationId=plan['operationId'],
                text=text, disposition='APPROVED_ONCE', affirmativeReviewed=True, approvedAt=record['approvedAt'],
                session=session['session'], scopeSha256=scope), 'RESPONSE')
        prior = a.completion(name, plan, refs['decision'], rows['decision'], w, rows['result'], rows['purge'],
                             plans, SimpleNamespace(timestamp=_seconds))
        previous = refs
    return w


def _fold(expected_predecessor, groups, as_of):
    """Replay every reviewed group in order. No clock, provider lookup or fallback."""
    need(type(as_of) is int and groups and digest(expected_predecessor) == SEED, 'RENEWAL_SEED')
    row, closed = expected_predecessor, groups[0]['previousEnd']
    seen = set()
    revisions = set()
    for group in groups:
        commits = {a.revision(c) for c in (group['review'], *group['commits'])}
        need(len(commits) == 5 and '0'*40 not in commits and not commits.intersection(revisions),
             'RENEWAL_COMMITS')
        revisions.update(commits)
        need(group['predecessor'] == digest(row), 'RENEWAL_PREDECESSOR')
        w = _verify(group)
        session = group['session']
        ids = {session['session'], *session['operations'].values()}
        need(not seen.intersection(ids) and closed <= w['origin']-120
             and w['grantExpiry'] < w['attendedUntil'] <= as_of, 'RENEWAL_SEQUENCE')
        seen.update(ids)
        closed = w['attendedUntil']
        row = dict(row, condition=dict(title='IT1-R11-'+session['operations']['renewal'],
                   expression="request.time < timestamp('"+a.stamp(w['grantExpiry'])+"')"))
    return row


@cache
def _verified():
    groups = _history()
    need(groups, 'RENEWAL_ANCHOR')
    seed = groups[0]['plans']['renewal']['forward']['expectedPredecessor']
    # The last commit precedes the end of the reservation. Replay to its
    # published boundary only. The caller must still prove actual availability.
    close = _seconds(groups[-1]['renewal']['approval']['reachableThrough'])
    row = _fold(seed, groups, close)
    retired = frozenset(value for g in groups for value in (
        g['session']['session'], *g['session']['operations'].values()))
    need(close == groups[-1]['renewal']['approval']['window']['attendedUntil']
         and len(retired) == 6*len(groups), 'RENEWAL_BOUNDARY')
    return encode(row), retired, close


def current(expected_predecessor):
    """Return a fresh value. No operational data or revisions accepted."""
    need(type(expected_predecessor) is dict and digest(expected_predecessor) == SEED, 'RENEWAL_SEED')
    return json.loads(_verified()[0])


def retired_ids():
    return _verified()[1]


def closed_until():
    return _verified()[2]
