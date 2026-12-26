"""Private proof only. The fixed Build minute accepts the reviewed minimum gap."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

import contract as c
import launch
import transport as t
from build_timing import Decision, Review, Interval, LEAD, FRESH, DISPATCH, THROUGH_SUBMIT, _seconds


def gap(start, deadline):
    _seconds(start,deadline)
    c.need(start-deadline>=360,'MINIMUM_GAP')
    return start-deadline


def review(build, qualification, receipt, facts):
    """Return a review digest and the absolute latest safe dispatch boundary."""
    c.need(all(p['execution'] == 'PROOF_ONLY' and p['decision'] is None
               for p in (build, qualification)) and receipt['execution'] == 'PROOF_ONLY', 'LOCAL_ONLY')
    w, _ = launch.validate(build, 'BUILD')
    q, _ = launch.validate(qualification, 'BUILD_QUALIFY')
    # The gap is measured from the qualification deadline, never its faster actual purge.
    gap(int(w['start']),int(q['purgeEnd']))
    c.need(build['limits']==c.LIMITS['BUILD'] and qualification['limits']==c.LIMITS['BUILD_QUALIFY']
           and build['allowanceUsd']==1 and qualification['allowanceUsd']==0
           and build['qualification'] is None and build['toolCommit']==qualification['toolCommit']=='0'*40
           and build['dependencyManifests']==qualification['dependencyManifests']
           and build['sourceManifestSha256']==qualification['sourceManifestSha256'],'STAGE')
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
           and q['cutoff'] < facts.cleanup_at < facts.policy_at, 'ORDER')
    c.need(all(v is True for v in (facts.clear_policy, facts.no_overlap, facts.cleanup_verified,
                                   facts.cost_reviewed)), 'REVIEW')
    c.need(facts.grant_until == w['purgeEnd'] + 60 and facts.attended_until >= w['purgeEnd'] + 300,
           'COVERAGE')
    # Do not borrow from observation, normal/independent cleanup, or purge.
    stop = min(int(w['cutoff'])-THROUGH_SUBMIT,int(w['start'])+DISPATCH)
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
    anchor = int(c.timestamp(build['window']['start']))
    c.need(max(facts.policy_at,anchor-420) <= decision.approved_at <= decision.recorded_at, 'DECISION_ORDER')
    first = max(int(c.timestamp(build['window']['start'])), decision.recorded_at + LEAD)
    stop = min(stop, first + DISPATCH, decision.approved_at + FRESH + 1)
    c.need(first==anchor and stop==anchor+DISPATCH, 'FULL_MINUTE')
    return Interval(first, stop, scope, c.digest(asdict(decision)))


def check_entry(build, qualification, receipt, facts, decision, sealed, now, elapsed):
    """Check a single existing reservation. Never recalculate from arrival time."""
    _seconds(now, elapsed)
    c.need(sealed == interval(build, qualification, receipt, facts, decision), 'SEAL')
    c.need(abs(now - decision.recorded_at - elapsed) <= 2
           and LEAD <= elapsed and decision.recorded_at + elapsed <= decision.approved_at + FRESH,
           'CLOCK')
    c.need(sealed.first <= min(now, decision.recorded_at + elapsed)
           and max(now, decision.recorded_at + elapsed) < sealed.stop, 'ENTRY')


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


def probe(inputs, decision, root):
    """Check tampering and one-use behavior apart from the actual fixture seal."""
    def refused(expected,fn,*args):
        try:
            fn(*args)
        except c.Stop as exc:
            c.need(str(exc)==expected,'UNEXPECTED_REFUSAL')
            return
        raise AssertionError('ACCEPTED_INVALID')

    build,qual,receipt,facts = inputs
    slot = interval(*inputs,decision)
    anchor = slot.first
    c.need(gap(anchor,anchor-360)==360,'EDGE')
    refused('MINIMUM_GAP',gap,anchor,anchor-359)
    refused('ORDER',review,build,qual,receipt,replace(facts,policy_at=facts.cleanup_at))
    refused('REVIEW',review,build,qual,receipt,replace(facts,no_overlap=False))
    refused('COVERAGE',review,build,qual,receipt,replace(facts,grant_until=facts.grant_until-1))
    refused('DECISION',interval,*inputs,replace(decision,review_sha256='0'*64))
    refused('FULL_MINUTE',interval,*inputs,replace(decision,recorded_at=anchor-119))
    refused('CLOCK',check_entry,*inputs,decision,slot,anchor,anchor-decision.recorded_at-3)
    refused('ENTRY',check_entry,*inputs,decision,slot,anchor,anchor-decision.recorded_at-1)
    refused('ENTRY',check_entry,*inputs,decision,slot,slot.stop-1,slot.stop-decision.recorded_at)
    refused('QUALIFICATION_BINDING',review,build,qual,dict(receipt,resourcesSha256='0'*64),facts)
    refused('LOCAL_ONLY',review,build,qual,dict(receipt,execution='EXTERNAL'),facts)
    with TemporaryDirectory(dir=root,prefix='gate-probe-') as tmp:
        folder = Path(tmp)
        def race(action,reason,*args):
            def contender(_):
                try:
                    action(folder,inputs,decision,*args)
                except c.Stop as exc:
                    c.need(str(exc)==reason,'RACE_REFUSAL')
                    return False
                return True
            with ThreadPoolExecutor(max_workers=2) as pool:
                c.need(sorted(pool.map(contender,range(2)))==[False,True],'MULTIPLE_WINNERS')
        race(reserve,'ALREADY_RESERVED',decision.recorded_at)
        race(admit,'ENTRY_CONSUMED',anchor,anchor-decision.recorded_at)
    c.need(not folder.exists(),'RESIDUAL')
