"""Local SA1 Build timing. Only inert proof plans are accepted. No dispatch or approval writer."""
from dataclasses import asdict, dataclass
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'signmons-backend-r08-recovery' /
                       'evidence/APP-013/p08-sa1-release-local-20261129'))
import contract as c
import launch
import transport as t

# Reproduced from the pinned owner review by the regression suite.
THROUGH_SUBMIT = 1000
LEAD = 120
FRESH = 600
DISPATCH = 60


@dataclass(frozen=True)
class Review:
    cleanup_at: int      # confirmed qualification exit and local purge
    policy_at: int       # complete scoped explanation after purge
    grant_until: int
    attended_until: int
    no_overlap: bool
    clear_policy: bool
    cleanup_verified: bool
    cost_reviewed: bool


@dataclass(frozen=True)
class Decision:
    review_sha256: str
    approved_at: int
    recorded_at: int
    owner: str
    action: str


@dataclass(frozen=True)
class Interval:
    first: int
    stop: int            # exclusive, even at nominal call caps
    scope_sha256: str
    decision_sha256: str


def _seconds(*values):
    c.need(all(type(v) is int and v >= 0 for v in values), 'TIME')


def review(build, qualification, receipt, facts):
    """Return a review digest and the absolute latest safe dispatch boundary."""
    c.need(all(p['execution'] == 'PROOF_ONLY' and p['decision'] is None
               for p in (build, qualification)) and receipt['execution'] == 'PROOF_ONLY', 'LOCAL_ONLY')
    w, _ = launch.validate(build, 'BUILD')
    q, _ = launch.validate(qualification, 'BUILD_QUALIFY')
    c.need(w['start'] == q['purgeEnd'] + 360 and
           build['limits'] == c.LIMITS['BUILD'] and build['allowanceUsd'] == 1, 'STAGE')
    # Adapt a copy for the native schema validator, as in test_qualification.
    # Neither the input nor the output is an external receipt.
    c.qualification_receipt(build, dict(receipt, execution='EXTERNAL'), w)
    obs = receipt['observations']
    c.need(receipt['operationId'] == qualification['operationId']
           and receipt['targetOperationId'] == qualification['resources']['targetOperationId']
           and receipt['inventorySha256'] == c.digest(qualification['inventory'])
           and receipt['stageScopeSha256'] == c.digest({k:v for k,v in qualification.items() if k != 'decision'})
           and receipt['sourceManifestSha256'] == qualification['sourceManifestSha256']
           and receipt['qualifiedUntil'] == qualification['resources']['qualifiedUntil'] == build['window']['purgeEnd']
           and obs['credentialCoverageScope'] == 'THIS_QUALIFICATION_ONLY'
           and obs['credentialCoveredUntil'] == qualification['window']['purgeEnd'], 'QUALIFICATION')
    _seconds(facts.cleanup_at, facts.policy_at, facts.grant_until, facts.attended_until)
    c.need(q['start'] <= c.timestamp(receipt['checkedAt']) < q['workEnd']
           and c.timestamp(receipt['checkedAt']) <= facts.cleanup_at < q['purgeEnd']
           and facts.cleanup_at <= facts.policy_at, 'ORDER')
    c.need(all(v is True for v in (facts.clear_policy, facts.no_overlap, facts.cleanup_verified,
                                   facts.cost_reviewed)), 'REVIEW')
    c.need(facts.grant_until == w['purgeEnd'] + 60 and facts.attended_until >= w['purgeEnd'] + 300,
           'COVERAGE')
    # Do not borrow from observation, normal/independent cleanup, or purge.
    stop = int(w['cutoff']) - THROUGH_SUBMIT
    c.need(facts.policy_at + LEAD < stop, 'NO_RECORDING_TIME')
    scope = c.digest(dict(planner=c.digest(Path(__file__).read_bytes()), plan=build,
                          qualification=qualification, receipt=receipt, facts=asdict(facts),
                          lead=LEAD, freshness=FRESH, dispatch=DISPATCH, latestExclusive=stop))
    return scope, stop


def interval(build, qualification, receipt, facts, decision):
    scope, stop = review(build, qualification, receipt, facts)
    c.need(decision.owner == build['owner'] and decision.action == 'SIMULATE_ONE_BUILD'
           and decision.review_sha256 == scope, 'DECISION')
    _seconds(decision.approved_at, decision.recorded_at)
    c.need(facts.policy_at <= decision.approved_at <= decision.recorded_at, 'DECISION_ORDER')
    first = max(int(c.timestamp(build['window']['start'])), decision.recorded_at + LEAD)
    stop = min(stop, first + DISPATCH, decision.approved_at + FRESH + 1)
    c.need(first < stop, 'NO_ENTRY_TIME')
    return Interval(first, stop, scope, c.digest(asdict(decision)))


def check_entry(build, qualification, receipt, facts, decision, sealed, now, elapsed):
    """Check a single existing reservation. Never recalculate from arrival time."""
    _seconds(now, elapsed)
    c.need(sealed == interval(build, qualification, receipt, facts, decision), 'SEAL')
    c.need(abs(now - decision.recorded_at - elapsed) <= 2
           and LEAD <= elapsed and decision.recorded_at + elapsed <= decision.approved_at + FRESH,
           'CLOCK')
    c.need(sealed.first <= now and max(now, decision.recorded_at + elapsed) < sealed.stop, 'ENTRY')


def reserve(root, inputs, decision, now):
    """Exclusive local seal per target, even for a second, different decision."""
    slot = interval(*inputs, decision)
    _seconds(now)
    c.need(decision.recorded_at == now, 'RECORD_TIME')
    disk = t.load('p08-key-correction-20261110/correction.py', 'proof_timing_storage')
    path = disk.private_root(root) / (inputs[0]['operationId'] + '.timing.json')
    try:
        disk.reserve(path, asdict(slot))
    except FileExistsError:
        raise c.Stop('ALREADY_RESERVED') from None


def admit(root, inputs, decision, now, elapsed):
    """Recheck the original seal immediately before opening the proof runner."""
    disk = t.load('p08-key-correction-20261110/correction.py', 'proof_timing_storage')
    slot = interval(*inputs, decision)
    path = disk.private_root(root) / (inputs[0]['operationId'] + '.timing.json')
    c.need(c.local_bytes(path) == c.canonical(asdict(slot)).encode(), 'SEAL')
    check_entry(*inputs, decision, slot, now, elapsed)
    try:
        disk.reserve(path.with_suffix('.used'), dict(seal=c.digest(asdict(slot)), entered=now))
    except FileExistsError:
        raise c.Stop('ENTRY_CONSUMED') from None
