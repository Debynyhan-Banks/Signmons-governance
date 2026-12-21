"""Offline SA1 qualification timing. No live clock, decision writer, SDK or dispatch."""
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_package as package  # installs the isolated, offline audit hook
from build_package import B, G, Q, BUILD, SOURCE, c, git, launch, stamp, t
from build_timing import LEAD, DISPATCH, FRESH, _seconds

BASE = '5a001603abd685991d3d6653b7ab96156ddc6033'
RETIRED = 'APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.json'
GAP = 360
OWNER = 'Debynyhan Banks'
PROOF = 'PROOF_ONLY'
disk = t.load('p08-key-correction-20261110/correction.py', 'qualification_proof_storage')


def pinned(name):
    raw = c.local_bytes(G / name)
    c.need(raw == git(G, 'show', BASE + ':' + name), 'ARCHIVE_DRIFT')
    return raw


def saved(name):
    return c.strict_json(pinned(name), 1048576)


def advance():
    """Untimed terms from verified history. Never invoke a historical operator."""
    for name in ('build_package.py', 'build_timing.py', 'preflight_review.py'):
        pinned(HERE.name + '/' + name)
    spec = saved(HERE.name + '/build_package.json')
    c.need(git(B, 'rev-parse', 'HEAD').decode().strip() == spec['backend'] == SOURCE
           and c.verify_local() and c.strict_json(c.local_bytes(c.HERE / 'release-binding.json')) == c.DISABLED
           and c.digest(c.local_bytes(c.HERE / 'source-manifest.json')) == spec['sourceManifest']
           and all(c.digest(c.local_bytes(c.APP / k)) == v for k, v in spec['dependencies'].items())
           and spec['externalActionAuthorized'] is False and spec['approvedSpendUsd'] == 0, 'SOURCE')
    prior = saved(HERE.name + '/TR77_PLAN.json')
    seal = saved(HERE.name + '/TR77_schedule.json')
    expired = saved(RETIRED)
    ids = prior['review']['operations']
    old = saved('APP013_P08_SA1_BQ23_PLAN_CANDIDATE_20261221.json')
    c.need(c.digest(prior) == seal['planSha256'] and prior['review']['sessionId'] == seal['sessionId']
           and prior['review']['buildPackageSha256'] == c.digest(spec)
           and expired['status'] == 'BQ23_EXPIRED_UNEXECUTED' and expired['reusable'] is False
           and expired['decisionBound'] is False and expired['operatorAttemptPresent'] is False
           and expired['operationId'] == old['operationId'] == ids[Q]
           and expired['targetOperationId'] == old['resources']['targetOperationId'] == ids[BUILD]
           and expired['candidateSha256'] == c.digest(old)
           and expired['launchCutoff'] == prior[Q]['cutoff'] < expired['approvalFirstObservedAt'], 'RETIREMENT')
    renewal = 'APP013_P08_SA1_IT1_R10_'
    result = saved(renewal + 'RESULT_20261221.json')
    cleanup = saved(renewal + 'LOCAL_CLOSEOUT_20261221.json')
    obs = result['observation']
    c.need(prior['renewal'] == saved(renewal + 'PLAN_20261221.json')
           and result['operationId'] == cleanup['operationId'] == ids['renewal']
           and result['scopeSha256'] == c.digest(prior['renewal'])
           and result['decisionSha256'] == cleanup['decisionSha256']
           and obs['outcome'] == 'REPAIR_VERIFIED' and obs['policyDeltaVerified'] is True
           and obs['roleWrite'] == 'NOT_DISPATCHED' and cleanup['workerExitConfirmed'] is True
           and cleanup['rootAbsent'] is True and cleanup['retry'] is False
           and result['completedAt'] <= cleanup['completedAt'] < prior[Q]['start'], 'HISTORY')
    stage = spec['stages'][Q]
    sdk = old['sdkReview']
    c.need(stage['sdkSha256'] == c.digest(sdk) and len(sdk['files']) == stage['sdkFiles'] == 878
           and all(Path(n).is_relative_to('/opt/homebrew') and c.digest(Path(n).read_bytes()) == h
                   for n, h in sdk['files'].items()), 'SDK')
    q = stage['secondsFromStart']
    b = spec['stages'][BUILD]['secondsFromStart']
    c.need(q['start'] == 1980 and q['purgeEnd'] == 3060 == b['start'] - GAP
           and b['purgeEnd'] == 6900 and spec['timing']['grantExpiry'] == 6960
           and spec['timing']['attendanceEnd'] == 7200 and (LEAD, DISPATCH, FRESH) == (120, 60, 600)
           and stage['limits'] == c.LIMITS[Q] and stage['inventorySha256'] == c.digest(t.vectors(old))
           and stage['descriptors'] == len(old['inventory']) == 18, 'TERMS')
    retired = set()
    for number in range(72, 78):
        historical = saved(HERE.name + f'/TR{number}_PLAN.json')
        earlier = historical['review']
        retired.update([earlier['sessionId'], *earlier['operations'].values()])
    c.need(len(retired) == 30, 'HISTORY')
    return dict(status='OFFLINE_REVIEW_ONLY', governanceBase=BASE, backend=SOURCE,
                plannerSha256=c.digest(c.local_bytes(__file__)), buildPackageSha256=c.digest(spec),
                expiryRecordSha256=c.digest(expired), predecessorEnd=prior['sessionEnd'],
                previousGrantExpiry=prior['renewal']['expiry'], retiredIds=sorted(retired),
                projectPin=spec['projectNumberSha256'], billingPin=spec['billingAccountSha256'],
                sourceManifest=spec['sourceManifest'], owner=OWNER, principal=c.OWNER, stage=Q,
                inventorySha256=stage['inventorySha256'], descriptors=stage['descriptors'],
                sdkSha256=stage['sdkSha256'], sdkFiles=stage['sdkFiles'], limits=stage['limits'],
                stageOffsets=dict(zip(c.WINDOW_KEYS, c.OFFSETS[Q], strict=True)),
                decisionLead=LEAD, maxAgeAtEntry=FRESH, minimumGap=GAP,
                latestRecording=q['start'] - LEAD, latestStart=q['start'], coverageThrough=q['purgeEnd'],
                buildAnchor=b['start'], targetHorizon=b['purgeEnd'], grantExpiry=6960, attendanceEnd=7200,
                session=None, target=None, start=None, decision=None, retry=False, approvedSpendUsd=0,
                externalActionAuthorized=False, release='DISABLED')


@dataclass(frozen=True)
class Evidence:
    execution: str
    session: str
    origin: int
    operations: dict
    terms_sha256: str
    credential: dict
    renewal: dict
    attended_until: int
    no_overlap: bool


@dataclass(frozen=True)
class Decision:
    review_sha256: str
    owner: str
    action: str
    approved_at: int
    recorded_at: int
    attend_until: int
    no_overlap: bool


def operations(session):
    c.need(c.matches(c.UUID, session) and uuid.UUID(session).version == 4, 'SESSION')
    return {k: str(uuid.uuid5(uuid.UUID(session), 'SA1/' + k)) for k in ('credential', 'renewal', Q, BUILD)}


def review(terms, facts):
    """Check simulated handoffs, each tied to this review, before accepting any timing input."""
    c.need(facts.execution == PROOF and terms['externalActionAuthorized'] is False
           and terms['decision'] is None and terms['status'] == 'OFFLINE_REVIEW_ONLY'
           and terms['approvedSpendUsd'] == 0 and terms['release'] == 'DISABLED'
           and c.digest(terms) == facts.terms_sha256 == c.digest(c.strict_json(
               c.local_bytes(HERE / 'qualification_terms.json'))), 'LOCAL_ONLY')
    ids = operations(facts.session)
    s = facts.origin
    cred, iam = facts.credential, facts.renewal
    _seconds(s, facts.attended_until, cred['completed'], cred['purged'], cred['through'],
             iam['entered'], iam['written'], iam['verified'], iam['purged'], iam['expires'])
    c.need(ids == facts.operations and len({facts.session, *ids.values()}) == 5
           and set(terms['retiredIds']).isdisjoint([facts.session, *ids.values()]), 'RETIRED')
    c.need(s - LEAD >= c.timestamp(terms['predecessorEnd']) and facts.no_overlap is True
           and facts.attended_until == s + terms['attendanceEnd'], 'ATTENDANCE')
    for key, row in [('credential', cred), ('renewal', iam)]:
        c.need(row['execution'] == PROOF and row['operationId'] == ids[key]
               and row['source'] == SOURCE and row['owner'] == c.OWNER
               and row['retry'] is False and all(row[k] is True for k in
                   ('separateDecision', 'workerExited', 'rootAbsent', 'onTime', 'configurationUnchanged')),
               'CLOSEOUT')
    c.need(cred['status'] == 'VALID_THROUGH_CUTOFF' and cred['groupAbsent'] is True
           and s <= cred['completed'] < s+180 and max(s+60, cred['completed']) <= cred['purged'] < s+240
           and cred['through'] == s + terms['coverageThrough'], 'CREDENTIAL')
    c.need(iam['credentialSha256'] == c.digest(cred) and iam['status'] == 'REPAIR_VERIFIED'
           and iam['roleWrite'] == 'NOT_DISPATCHED' and iam['policyDeltaVerified'] is True
           and iam['finalRoleMatches'] is True and iam['policyWrite'] == 'ACKNOWLEDGED'
           and c.canonical(iam['permissions']) == c.canonical(dict.fromkeys(t.PERMISSIONS['identity'], True))
           and cred['purged'] < iam['entered'] and s+300 <= iam['entered'] < s+660
           and iam['entered'] <= iam['written'] < s+900
           and iam['written']+420 <= iam['verified'] < s+1500
           and iam['verified'] <= iam['purged'] < s+1560
           and iam['expires'] == s + terms['grantExpiry'], 'RENEWAL')
    return c.digest(asdict(facts))


def derive(terms, facts, choice):
    scope = review(terms, facts)
    _seconds(choice.approved_at, choice.recorded_at, choice.attend_until)
    done = facts.renewal['purged']
    c.need(choice.review_sha256 == scope and choice.owner == OWNER and choice.no_overlap is True
           and choice.action == 'SIMULATE_ONE_QUALIFICATION' and choice.attend_until == facts.attended_until,
           'DECISION')
    c.need(done < choice.approved_at <= choice.recorded_at, 'ORDER')
    start = max(done + GAP, choice.recorded_at + LEAD)
    s = facts.origin
    c.need(start <= s+terms['latestStart'], 'COVERAGE')
    # Keep the native minute intact. Even its last possible entrant must be fresh.
    c.need(start+DISPATCH-1 <= choice.approved_at+FRESH, 'STALE')
    spec = saved(HERE.name + '/build_package.json')
    c.need(c.digest(spec) == terms['buildPackageSha256']
           and c.digest(c.local_bytes(__file__)) == terms['plannerSha256'], 'PACKAGE')
    resources = dict(projectNumberSha256=c.digest('123456789012'),
                     billingAccountSha256=t.billing_digest('billingAccounts/ABCDEF-123456-ABCDEF'),
                     targetOperationId=facts.operations[BUILD], qualifiedUntil=stamp(s+terms['targetHorizon']))
    plan = package.stage(spec, Q, facts.operations[Q], start-package.START[Q], resources)
    times, _ = launch.validate(plan, Q)
    c.need(times['start'] == start and times['purgeEnd'] <= facts.credential['through']
           and times['purgeEnd']+GAP <= s+terms['buildAnchor']
           and s+terms['targetHorizon']+60 == facts.renewal['expires'] == facts.attended_until-240
           and plan['limits'] == terms['limits'] and plan['allowanceUsd'] == 0
           and plan['execution'] == PROOF and plan['decision'] is None, 'HORIZONS')
    seal = dict(review=scope, decision=c.digest(asdict(choice)), plan=c.digest(plan))
    return plan, seal


def once(path, payload, code):
    try:
        disk.reserve(path, payload)
    except FileExistsError:
        raise c.Stop(code) from None


def reserve(root, terms, facts, choice, now):
    _seconds(now)
    c.need(choice.recorded_at == now, 'RECORD_TIME')
    plan, seal = derive(terms, facts, choice)
    path = disk.private_root(root) / (facts.session + '.qualification.json')
    once(path, seal, 'ALREADY_RESERVED')
    return plan


def admit(root, terms, facts, choice, now, elapsed):
    _seconds(now, elapsed)
    plan, seal = derive(terms, facts, choice)
    path = disk.private_root(root) / (facts.session + '.qualification.json')
    c.need(c.local_bytes(path) == c.canonical(seal).encode(), 'SEAL')
    monotonic_now = choice.recorded_at + elapsed
    c.need(abs(now-monotonic_now) <= 2 and elapsed >= LEAD, 'CLOCK')
    w = plan['window']
    c.need(c.timestamp(w['start']) <= min(now, monotonic_now)
           and max(now, monotonic_now) < c.timestamp(w['cutoff']), 'ENTRY')
    once(path.with_suffix('.used'), dict(seal=c.digest(seal), entered=now), 'ENTRY_CONSUMED')
    return plan


def verify_handoff(root, terms, facts, choice, result, cleanup, build):
    """Check only qualification evidence for the original target. No policy or Build approval."""
    plan, seal = derive(terms, facts, choice)
    path = disk.private_root(root) / (facts.session + '.qualification.json')
    c.need(c.local_bytes(path) == c.canonical(seal).encode(), 'SEAL')
    entry = c.strict_json(c.local_bytes(path.with_suffix('.used')))
    q, _ = launch.validate(plan, Q)
    w, _ = launch.validate(build, BUILD)
    _seconds(entry['entered'], cleanup['at'])
    c.need(entry['seal'] == c.digest(seal) and q['start'] <= entry['entered'] < q['cutoff']
           and result['execution'] == cleanup['execution'] == build['execution'] == PROOF
           and result['operationId'] == cleanup['operationId'] == plan['operationId']
           and result['status'] == 'BUILD_PREREQUISITES_QUALIFIED' and result['residuals'] == []
           and cleanup['resultSha256'] == c.digest(result) and cleanup['workerExited'] is True
           and cleanup['rootAbsent'] is True and q['cutoff'] < cleanup['at'] < q['purgeEnd'], 'CLEANUP')
    receipt = result['receipt']
    obs = receipt['observations']
    c.need(receipt['execution'] == PROOF and receipt['operationId'] == plan['operationId']
           and receipt['targetOperationId'] == build['operationId'] == facts.operations[BUILD]
           and build['decision'] is None and build['qualification'] is None
           and build['toolCommit'] == SOURCE and build['sourceManifestSha256'] == plan['sourceManifestSha256']
           and build['dependencyManifests'] == plan['dependencyManifests']
           and w['start'] == facts.origin+terms['buildAnchor'] and q['purgeEnd']+GAP <= w['start']
           and receipt['qualifiedUntil'] == plan['resources']['qualifiedUntil'] == build['window']['purgeEnd']
           and entry['entered'] <= c.timestamp(receipt['checkedAt']) < q['workEnd']
           and c.timestamp(receipt['checkedAt']) <= cleanup['at']
           and receipt['inventorySha256'] == terms['inventorySha256']
           and receipt['stageScopeSha256'] == c.digest({k:v for k,v in plan.items() if k != 'decision'})
           and obs['credentialCoveredUntil'] == plan['window']['purgeEnd']
           and obs['credentialCoverageScope'] == 'THIS_QUALIFICATION_ONLY'
           and all(obs[k] == plan['resources'][k] for k in ('projectNumberSha256','billingAccountSha256')),
           'HANDOFF')
    # Validate the native receipt schema on an in-memory copy only, as in build_timing.
    c.qualification_receipt(build, dict(receipt, execution='EXTERNAL'), w)
    return 'PROOF_ONLY_PENDING_SEPARATE_REVIEW'


if __name__ == '__main__':
    print(json.dumps(advance(), sort_keys=True, indent=2))
