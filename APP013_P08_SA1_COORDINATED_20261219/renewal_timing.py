"""SA1 renewal proof only. No scheduler, real decision reader or provider entry point."""
from dataclasses import asdict, dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import on_demand_74 as d
from build_timing import LEAD, FRESH, DISPATCH, Interval, _seconds

c = d.c
BASE = '8c3083a52ec27095640a1f5d40e41f11872c3a8a'
RETIRED = 'APP013_P08_SA1_IT1_R7_EXPIRED_UNEXECUTED_20261220.json'
# Preserve the full preliminary budget per entrant, including two 8s checks,
# two 30s CLI calls and five 10s reads. The remaining 114s is headroom.
PREWRITE = 240
SETTLE = 420
disk = d.t.load('p08-key-correction-20261110/correction.py', 'renewal_proof_storage')


@dataclass(frozen=True)
class Decision:
    review_sha256: str
    approved_at: int
    recorded_at: int
    owner: str
    no_overlap: bool
    attend_until: int
    action: str


def _second(value):
    return int(c.timestamp(value))


def _history():
    raw = c.local_bytes(d.G / RETIRED)
    c.need(raw == d.git(d.G, 'show', BASE + ':' + RETIRED), 'HISTORY')
    prior = c.strict_json(raw)
    c.need(prior['status'] == 'IT1_R7_EXPIRED_UNEXECUTED' and prior['reusable'] is False, 'HISTORY')
    return prior


def _proof(plan, result, closed):
    prior = _history()
    review = plan['review']
    ids = {review['sessionId'], *review['operations'].values()}
    retired = {prior['sessionId'], prior['credentialOperationId'], prior['operationId'],
               *prior['blockedTargets'].values()}
    c.need(ids.isdisjoint(retired) and len(ids) == 5, 'RETIRED')
    c.need(_second(plan['consent']['approvedAt']) >= _second(prior['sessionEnd']), 'OVERLAP')
    rebuilt = d._timeline(review, plan['consent'], _second(plan['recordedAt']))
    c.need(plan['externalActionAuthorized'] is False and c.canonical(rebuilt) == c.canonical(plan), 'TIMELINE')
    scope = plan['credential']
    w = scope['boundWindow']
    start = _second(w['start'])
    done = _second(closed['completedAt'])
    c.need(result['execution'] == closed['execution'] == 'PROOF_ONLY'
           and result['operationId'] == closed['operationId'] == scope['operationId']
           and result['scopeSha256'] == c.digest(scope)
           and result['validThrough'] == w['validThrough'] == plan['BUILD_QUALIFY']['purgeEnd']
           and result['status'] == 'VALID_THROUGH_CUTOFF' and result['outputDisposition'] == 'OS_DEVNULL'
           and result['localResiduals'] == []
           and all(type(result[k]) is int and result[k] == v
                   for k, v in dict(cliReserved=1, cacheReserved=1, exitCode=0).items())
           and all(result[k] is True for k in ('leaderReaped','groupAbsent','onTime','configurationUnchanged'))
           and start <= _second(result['completedAt']) <= done
           and _second(result['completedAt']) < _second(w['closeoutEnd']), 'CREDENTIAL')
    c.need(closed['status'] == d.PURGED and closed['retry'] is False
           and type(closed['providerCleanupCalls']) is int and closed['providerCleanupCalls'] == 0
           and all(closed[k] is True for k in ('sdkCachePreserved','workerExitConfirmed','rootAbsent','beforePurgeEnd'))
           and _second(w['cutoff']) <= done < _second(w['purgeEnd']), 'CLEANUP')
    return done


def review(plan, result, closed):
    done = _proof(plan, result, closed)
    anchor = _second(plan['renewal']['start'])
    pkg = c.strict_json(d.pinned(d.R7 + 'EXECUTION_PACKAGE' + d.DAY + '.json'), 1048576)
    times = pkg['relativeSeconds']
    write = anchor + times['policyWriteDispatchCutoff']
    check = anchor + times['propagationCheckCutoff']
    close = anchor + times['cleanupEnd']
    purge = anchor + times['purgeEnd']
    c.need(PREWRITE == times['roleWriteDispatchCutoff'] >= 2*8 + 2*30 + 5*10
           and DISPATCH == times['launchCutoff'] and write + 10 + SETTLE + 3*10 < check
           and check + 60 == close == purge - 60
           and purge + 360 == _second(plan['BUILD_QUALIFY']['start'])
           and _second(plan['BUILD_QUALIFY']['purgeEnd']) + 360 == _second(plan['BUILD']['start'])
           and _second(plan['BUILD']['purgeEnd']) + 60 == _second(plan['renewal']['expiry'])
           and _second(plan['renewal']['expiry']) + 240 == _second(plan['sessionEnd']), 'HORIZONS')
    scope = c.digest(dict(planner=c.digest(c.local_bytes(__file__)), base=BASE, plan=plan,
                          result=result, closed=closed, prewrite=PREWRITE, settle=SETTLE,
                          lead=LEAD, freshness=FRESH, dispatch=DISPATCH))
    return scope, done, anchor, write - PREWRITE


def interval(plan, result, closed, decision):
    scope, done, anchor, latest = review(plan, result, closed)
    _seconds(decision.approved_at, decision.recorded_at, decision.attend_until)
    c.need(decision.owner == d.OWNER and decision.action == 'SIMULATE_ONE_RENEWAL'
           and decision.no_overlap is True and decision.attend_until == _second(plan['sessionEnd'])
           and decision.review_sha256 == scope, 'DECISION')
    c.need(done < decision.approved_at <= decision.recorded_at, 'ORDER')
    first = max(anchor, decision.recorded_at + LEAD)
    stop = min(first + DISPATCH, latest, decision.approved_at + FRESH + 1)
    c.need(first < stop, 'NO_ENTRY_TIME')
    return Interval(first, stop, scope, c.digest(asdict(decision)))


def _seal(root, inputs):
    return disk.private_root(root) / (inputs[0]['renewal']['operationId'] + '.renewal.json')


def reserve(root, inputs, decision, now):
    _seconds(now)
    c.need(now == decision.recorded_at, 'RECORD_TIME')
    slot = interval(*inputs, decision)
    try:
        disk.reserve(_seal(root, inputs), asdict(slot))
    except FileExistsError:
        raise c.Stop('ALREADY_RESERVED') from None
    return slot


def admit(root, inputs, decision, now, elapsed):
    """Consume once, including on interruption. Leave the absolute downstream clock intact."""
    _seconds(now, elapsed)
    slot = interval(*inputs, decision)
    path = _seal(root, inputs)
    c.need(c.local_bytes(path) == c.canonical(asdict(slot)).encode(), 'SEAL')
    projected = decision.recorded_at + elapsed
    c.need(abs(projected - now) <= 2 and elapsed >= LEAD, 'CLOCK')
    c.need(slot.first <= min(now, projected) and max(now, projected) < slot.stop, 'ENTRY')
    try:
        disk.reserve(path.with_suffix('.used'), dict(seal=c.digest(asdict(slot)), entered=now))
    except FileExistsError:
        raise c.Stop('ENTRY_CONSUMED') from None
    # Only the preliminary CLI/configuration guard follows admission. The five
    # initial policy reads must still fit before the original write deadline.
    anchor = _second(inputs[0]['renewal']['start'])
    pkg = c.strict_json(d.pinned(d.R7 + 'EXECUTION_PACKAGE' + d.DAY + '.json'), 1048576)
    times = pkg['relativeSeconds']
    write = anchor + times['policyWriteDispatchCutoff']
    return dict(execution='PROOF_ONLY', entered=now,
                preliminaryStop=min(slot.first + PREWRITE, write - 5*10), writeStop=write,
                propagationStop=anchor + times['propagationCheckCutoff'],
                cleanupEnd=anchor + times['cleanupEnd'], purgeEnd=anchor + times['purgeEnd'],
                externalActionAuthorized=False)


def preliminary(bounds, now, elapsed):
    """Recheck before each simulated CLI call and before entering the exchange."""
    _seconds(now, elapsed)
    projected = bounds['entered'] + elapsed
    c.need(bounds['execution'] == 'PROOF_ONLY' and bounds['externalActionAuthorized'] is False
           and abs(projected - now) <= 2 and bounds['entered'] <= now
           and max(projected, now) < bounds['preliminaryStop'], 'PRELIMINARY')
