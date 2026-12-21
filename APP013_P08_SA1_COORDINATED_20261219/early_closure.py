"""Optional early retirement of TR75 only. No CLI, clock override or provider calls."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import time

import contract as c
import transport as t

HERE = Path(__file__).resolve().parent
G = HERE.parent
RECEIPT = G / 'APP013_P08_SA1_TR75_EARLY_CLOSURE_20261221.json'
EXPIRY = 'APP013_P08_SA1_IT1_R8_EXPIRED_UNEXECUTED_20261221.json'
NEXT = 'a03b9e55-6585-404d-9738-756dbf2b3095'
END = '2026-12-21T13:51:22Z'


def planner():
    import on_demand_76 as d
    return d


@contextmanager
def exclusive():
    """Serialize closure publication against ordinary and early schedule reservation."""
    fd = os.open(HERE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def quiet():
    # Refuse unexpected attempts without reading private directories.
    with os.scandir('/private/tmp') as entries:
        c.need(not any(e.name.startswith(('signmons-tr', 'signmons-it1-', 'signmons-sa1-build-'))
                       for e in entries), 'ACTIVE_ATTEMPT')
    for path in G.glob('APP013_P08_SA1_BQ*_*'):
        number = path.name.split('_')[3][2:]
        c.need(not number.isdigit() or int(number) <= 21, 'DOWNSTREAM')
    for path in HERE.glob('TR*_schedule.json'):
        number = path.name.split('_')[0][2:]
        c.need(number.isdigit() and int(number) <= 76, 'OTHER_SESSION')


def terminal():
    """Recheck the original seal, decision, result, independent purge and retired targets."""
    d = planner()
    d.history()
    old = c.strict_json(d.pinned(HERE.name+'/TR75_PLAN.json'),1048576)
    d.prior.pending(old)
    ended = c.strict_json(d.pinned(EXPIRY))
    c.need(ended['sessionEnd'] == END and ended['sourceCommit'] == d.SOURCE
           and all(ended[k] is False for k in ('externalActionAuthorized','attemptRootsPresent',
               'renewalCloseoutPresent','renewalDecisionPresent','renewalResultPresent','reusable'))
           and all(type(ended[k]) is int and ended[k] == 0 for k in
                   ('operatorInvocations','iamWrites','providerCalls','approvedSpendUsd')), 'NOT_TERMINAL')
    refs = dict(review=ended['review'], credentialCloseout=ended['governanceBase'],
                credentialProofSha256=ended['credentialResultSha256'],
                credentialCloseoutSha256=ended['credentialCloseoutSha256'],
                sessionSha256=c.digest(old['review']), sourceCommit=d.SOURCE)
    done = d.prior.operator()['credential_proof'](old['renewal'], refs)
    c.need(d.stamp(done) == ended['credentialPurgedAt']
           and done < c.timestamp(ended['entryEndExclusive']) <= c.timestamp(ended['observedAt']),
           'RETIREMENT_ORDER')
    c.need(ended['credentialDecision'] == c.strict_json(d.pinned(
        'APP013_P08_TR75_RESULT_20261220.json'))['decisionCommit'], 'RETIREMENT_DECISION')
    return ended


def expected(review, approval, closed_at):
    d = planner()
    ended = terminal()
    c.need(review['sessionId'] == NEXT and review['externalActionAuthorized'] is False
           and review['decision'] is None and review['earliestApproval'] == END
           and c.local_bytes(d.REVIEW) == c.canonical(review).encode(), 'CLOSURE_TARGET')
    c.need(type(approval) is dict and 'approvedAt' in approval and c.canonical(approval) == c.canonical(dict(
        owner=d.OWNER, decision='CLOSE_TR75_ONLY', sessionId=ended['sessionId'],
        successorReviewSha256=c.digest(review), noOverlapConfirmed=True,
        approvedAt=approval['approvedAt'])), 'CLOSURE_AUTHORITY')
    c.need(c.timestamp(ended['observedAt']) < c.timestamp(approval['approvedAt'])
           <= c.timestamp(closed_at) < c.timestamp(END), 'CLOSURE_TIME')
    return dict(status='TR75_ATTENDANCE_CLOSED', ownerDecision=approval,
                sessionPlanSha256=ended['sessionPlanSha256'], expirySha256=c.digest(d.pinned(EXPIRY)),
                sourceCommit=d.SOURCE, priorEnd=END, closedAt=closed_at, successor=NEXT,
                externalActionAuthorized=False, approvedSpendUsd=0)


def unused():
    d = planner()
    quiet()
    for path in (d.RECORD, HERE/'TR76_PLAN.json', RECEIPT):
        c.need(not os.path.lexists(path) and not d.git(G,'ls-tree','HEAD','--',str(path.relative_to(G))),
               'ALREADY_RESERVED')
    for pattern in (d.TR+'*', d.R9+'PLAN_*', d.R9+'DECISION_*', d.R9+'RESULT_*', d.R9+'LOCAL_CLOSEOUT_*'):
        c.need(not any(G.glob(pattern)), 'PRIOR_OPERATION')


def close(approval):
    """One exclusive local receipt after a separate owner decision. Never schedules TR76."""
    d = planner()
    with exclusive():
        unused()
        review = d._review(NEXT)
        c.need(d.git(G,'show','HEAD:'+HERE.name+'/TR76_REVIEW.json') == c.canonical(review).encode(),
               'UNCOMMITTED_REVIEW')
        storage = t.load('p08-key-correction-20261110/correction.py','closure_storage')
        first, origin = time.time(), time.monotonic()
        item = expected(review, approval, d.stamp(int(first)))
        unused()
        now, elapsed = time.time(), time.monotonic()-origin
        c.need(first <= now < c.timestamp(END) and elapsed >= 0 and abs(now-first-elapsed) <= 2,
               'CLOSURE_CLOCK')
        item['closedAt'] = d.stamp(int(now))
        storage.reserve(RECEIPT, item)
        c.need(c.local_bytes(RECEIPT) == c.canonical(item).encode(), 'CLOSURE_WRITE')
        return item


def proof(review, approved, revision='HEAD'):
    """An early decision must follow a separate, committed closure for this exact successor."""
    d = planner()
    c.need(os.path.lexists(RECEIPT), 'PRIOR_SESSION')
    raw = c.local_bytes(RECEIPT)
    item = c.strict_json(raw)
    c.need(type(item) is dict and 'ownerDecision' in item and 'closedAt' in item, 'CLOSURE_SHAPE')
    c.need(raw == c.canonical(expected(review,item['ownerDecision'],item['closedAt'])).encode(),
           'CLOSURE_DRIFT')
    c.need(c.timestamp(item['closedAt']) < approved < c.timestamp(END), 'CLOSURE_ORDER')
    c.need(d.git(G,'show','HEAD:'+RECEIPT.name) == raw, 'CLOSURE_COMMIT')
    if revision != 'HEAD':
        c.need(c.matches(r'[a-f0-9]{40}',revision) and all(
            d.git(G,'show',rev+':'+RECEIPT.name) == raw for rev in (revision+'^',revision)),
            'CLOSURE_COMMIT')
    return c.digest(raw)


def admit(scope, revision):
    d = planner()
    approved = c.timestamp(scope['approvedAt'])
    review = c.strict_json(c.local_bytes(d.REVIEW))
    c.need(scope['reviewSha256'] == c.digest(review) and scope['operationId'] == review['operations']['credential']
           and scope['priorClosureSha256'] == proof(review,approved,revision), 'CLOSURE_BINDING')
    quiet()


def guard(template, digest):
    """Only the early credential path needs an additional admission check."""
    anchor = b'    env=q.sdk_environment(os.environ)'
    c.need(template.count(anchor) == 1, 'CLOSURE_TEMPLATE')
    hook = f"""    guard_path=review_contract.GOVERNANCE/'{HERE.name}'/'early_closure.py'
    m.need(review_contract.digest(review_contract.local_bytes(guard_path))=='{digest}','TR76_CLOSURE_SOURCE')
    sys.path.insert(0,str(guard_path.parent))
    import early_closure
    early_closure.admit(scope,COMMIT)
"""
    return template.replace(anchor,hook.encode()+anchor)
