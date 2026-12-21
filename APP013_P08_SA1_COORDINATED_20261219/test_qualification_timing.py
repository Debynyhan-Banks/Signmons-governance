"""Exercise on-demand qualification with synthetic evidence and no native transport."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import fcntl
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qualification_timing as gate
from qualification_timing import c, launch, package, stamp, t, Q, BUILD, PROOF
from test_qualification import Ports

terms = gate.advance()
assert (HERE/'qualification_terms.json').read_bytes() == (json.dumps(terms, sort_keys=True, indent=2)+'\n').encode()
T = int(c.timestamp('2027-01-01T23:59:37Z'))
prior = gate.saved(HERE.name+'/TR77_PLAN.json')
expired = gate.saved(gate.RETIRED)
old_start = int(c.timestamp(prior['credential']['boundWindow']['start']))
old_purge = gate.saved('APP013_P08_SA1_IT1_R10_LOCAL_CLOSEOUT_20261221.json')['completedAt']
purged = int(c.timestamp(old_purge)) - old_start
commit = int(gate.git(gate.G, 'show', '-s', '--format=%ct', expired['reviewCommit']))
delay = int(c.timestamp(expired['approvalFirstObservedAt'])) - commit
assert (purged, delay) == (769, 863)
checks = []


def refuse(label, reason, fn, *args):
    try:
        fn(*args)
    except c.Stop as exc:
        assert str(exc) == reason, (label, exc)
        checks.append(label)
    else:
        raise AssertionError(label)


def fixture(number=1):
    session = f'aaaaaaaa-aaaa-4aaa-8aaa-{number:012d}'
    ids = gate.operations(session)
    common = dict(execution=PROOF, source=gate.SOURCE, owner=c.OWNER, separateDecision=True,
                  onTime=True, workerExited=True, rootAbsent=True, retry=False, configurationUnchanged=True)
    cred = dict(common, operationId=ids['credential'], status='VALID_THROUGH_CUTOFF',
                completed=T+1, purged=T+60, through=T+3060, groupAbsent=True)
    iam = dict(common, operationId=ids['renewal'], credentialSha256=c.digest(cred),
               status='REPAIR_VERIFIED', policyWrite='ACKNOWLEDGED', roleWrite='NOT_DISPATCHED',
               finalRoleMatches=True, policyDeltaVerified=True, permissions=dict.fromkeys(t.PERMISSIONS['identity'], True),
               entered=T+334, written=T+339, verified=T+759, purged=T+purged, expires=T+6960)
    return gate.Evidence(PROOF, session, T, ids, c.digest(terms), cred, iam, T+7200, True)


def decision(facts, approved, recorded):
    return gate.Decision(gate.review(terms, facts), gate.OWNER, 'SIMULATE_ONE_QUALIFICATION',
                         T+approved, T+recorded, T+7200, True)


def boundary():
    f = fixture()
    d = decision(f, 800, 850)
    for name, patch_fields, code in [
        ('external', dict(execution='EXTERNAL'), 'LOCAL_ONLY'),
        ('unreviewed', dict(terms_sha256='0'*64), 'LOCAL_ONLY'),
        ('other target', dict(operations=dict(f.operations, BUILD=expired['targetOperationId'])), 'RETIRED'),
        ('retired session', dict(session=prior['review']['sessionId'], operations=prior['review']['operations']), 'RETIRED'),
        ('previous reservation', dict(origin=int(c.timestamp(terms['predecessorEnd']))+119), 'ATTENDANCE'),
        ('overlap', dict(no_overlap=False), 'ATTENDANCE'),
        ('attendance', dict(attended_until=T+7199), 'ATTENDANCE')]:
        refuse(name, code, gate.review, terms, replace(f, **patch_fields))
    earlier = gate.saved(HERE.name+'/TR76_PLAN.json')['review']
    refuse('retired BQ22', 'RETIRED', gate.review, terms,
           replace(f, session=earlier['sessionId'], operations=earlier['operations']))
    for key, values in [('credential', dict(through=T+3059, groupAbsent=False, status='UNKNOWN', purged=T+240)),
                        ('renewal', dict(entered=T+660, written=T+340, verified=T+753, expires=T+6961, purged=T+1560,
                                         credentialSha256='a'*64, policyDeltaVerified=False, roleWrite='UNKNOWN',
                                         policyWrite='UNKNOWN', finalRoleMatches=False, permissions={}, status='UNKNOWN'))]:
        row = getattr(f, key)
        for k, v in dict(values, execution='EXTERNAL', operationId=expired['operationId'], retry=True, owner='other',
                         source='0'*40, separateDecision=False, rootAbsent=False, workerExited=False,
                         onTime=False, configurationUnchanged=False).items():
            bad = replace(f, **{key:dict(row, **{k:v})})
            refuse(key+' '+k, key.upper() if k in values else 'CLOSEOUT', gate.review, terms, bad)
    for k, v in dict(decision={}, start=T, externalActionAuthorized=True, approvedSpendUsd=1,
                     coverageThrough=3061, limits=dict(terms['limits'], sql=1)).items():
        refuse('scope '+k, 'LOCAL_ONLY', gate.review, dict(terms, **{k:v}), f)
    for k, v in dict(owner='other', action='proceed', no_overlap=1, attend_until=T+7199,
                     review_sha256=expired['candidateScopeSha256']).items():
        refuse('decision '+k, 'DECISION', gate.derive, terms, f, replace(d, **{k:v}))
    refuse('other session', 'DECISION', gate.derive, terms, fixture(2), d)
    changed = replace(f, renewal=dict(f.renewal, purged=T+770))
    refuse('changed cleanup', 'DECISION', gate.derive, terms, changed, d)
    refuse('boolean time', 'TIME', gate.derive, terms, f, replace(d, recorded_at=True))
    for label, first, record, code in [
        ('at purge', purged, 850, 'ORDER'), ('future approval', 851, 850, 'ORDER'),
        ('one second too late', 1861, 1861, 'COVERAGE'), ('original BQ23 observation', 2656, 2656, 'COVERAGE'),
        ('stale at last entry', 900, 1322, 'STALE')]:
        refuse(label, code, gate.derive, terms, f, decision(f, first, record))
    gate.derive(terms, f, decision(f, 900, 1321))
    refuse('backdated record', 'RECORD_TIME', gate.reserve, None, terms, f, d, T+851)


def race(fn, code, *args):
    def call(_):
        try:
            fn(*args)
            return 'ok'
        except c.Stop as exc:
            return str(exc)
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(call, range(2))) == sorted(['ok', code])


def concurrent():
    f = fixture()
    d = decision(f, 800, 850)
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        args = root, terms, f, d
        race(gate.reserve, 'ALREADY_RESERVED', *args, T+850)
        refuse('second decision', 'ALREADY_RESERVED', gate.reserve, root, terms, f, decision(f, 870, 870), T+870)
        refuse('substitution', 'SEAL', gate.admit, root, terms, f, decision(f, 870, 870), T+1129, 259)
        for label, now, elapsed, code in [
            ('early',1128,278,'ENTRY'), ('cutoff',1189,339,'ENTRY'), ('clock jump',1130,270,'CLOCK'),
            ('rollback',1130,290,'CLOCK'), ('elapsed early',1129,278,'ENTRY'), ('elapsed late',1188,339,'ENTRY')]:
            refuse(label, code, gate.admit, *args, T+now, elapsed)
        race(gate.admit, 'ENTRY_CONSUMED', *args, T+1188, 338)
        refuse('interrupted retry', 'ENTRY_CONSUMED', gate.admit, *args, T+1188, 338)
        path, = root.glob('*.json')
        path.write_bytes(b'{')
        refuse('partial seal', 'SEAL', gate.admit, *args, T+1188, 338)
        refuse('occupied root', 'ALREADY_RESERVED', gate.reserve, *args, T+850)


def handoff(args, p, result, start):
    receipt = result['receipt']
    # Validate a copy in memory only. Never issue or retain an external receipt.
    assert receipt['execution'] == PROOF and receipt['operationId'] == p['operationId']
    assert receipt['stageScopeSha256'] == c.digest({k:v for k,v in p.items() if k != 'decision'})
    assert receipt['checkedAt'] == stamp(start) and receipt['qualifiedUntil'] == stamp(T+6900)
    obs = receipt['observations']
    assert obs['credentialCoveredUntil'] == p['window']['purgeEnd']
    assert obs['credentialCoverageScope'] == 'THIS_QUALIFICATION_ONLY'
    assert obs['buildPrincipalAccess'] == 'PENDING_POST_GRANT'
    _, hashes = package.artifact.prepared_upload(receipt['targetOperationId'], obs['resolvedInputs'], archive)
    resources = dict(projectNumberSha256=obs['projectNumberSha256'], billingAccountSha256=obs['billingAccountSha256'],
                     upload=hashes, resolvedInputs=obs['resolvedInputs'], qualificationResourcesSha256=receipt['resourcesSha256'])
    spec = gate.saved(HERE.name+'/build_package.json')
    b = package.stage(spec, BUILD, receipt['targetOperationId'], T, resources)
    assert b['operationId'] == p['resources']['targetOperationId']
    times, _ = launch.validate(b, BUILD)
    assert times['start'] == T+3420 and times['purgeEnd'] == T+6900
    cleanup = dict(at=start+61, workerExited=True, rootAbsent=True, operationId=p['operationId'],
                   resultSha256=c.digest(result), execution=PROOF)
    verify = gate.verify_handoff
    assert verify(*args, result, cleanup, b) == 'PROOF_ONLY_PENDING_SEPARATE_REVIEW'
    if start == T+1129:
        for k,v in dict(rootAbsent=False, workerExited=False, resultSha256='f'*64, at=start+1080).items():
            refuse('purge '+k, 'CLEANUP', verify, *args, result, dict(cleanup, **{k:v}), b)
        for k,v in dict(checkedAt=stamp(start-1), stageScopeSha256='a'*64,
                        targetOperationId=expired['targetOperationId'], execution='EXTERNAL').items():
            bad = dict(result, receipt=dict(receipt, **{k:v}))
            refuse('receipt '+k, 'HANDOFF', verify, *args, bad, dict(cleanup,resultSha256=c.digest(bad)), b)
        refuse('external target', 'CLEANUP', verify, *args, result, cleanup, dict(b, execution='EXTERNAL'))
        shifted = package.stage(spec, BUILD, b['operationId'], T-1, resources)
        refuse('moved Build anchor', 'HANDOFF', verify, *args, result, cleanup, shifted)
    sample = dict(receipt, execution='EXTERNAL')
    c.qualification_receipt(b, sample, times)
    refuse('wrong receipt target '+str(start-T), 'QUALIFICATION_BINDING', c.qualification_receipt, b,
           dict(sample, targetOperationId=expired['targetOperationId']), times)
    facts = package.timing.Review(start+61,T+3000,T+6960,T+7200,True,True,True,True)
    if start == T+1980:
        package.timing.review(b, p, receipt, facts)
    else:
        refuse('archived fixed gap '+str(start-T), 'STAGE', package.timing.review, b, p, receipt, facts)


def exercise(number, kind, approved, recorded, expected):
    f = fixture(number)
    d = decision(f, approved, recorded)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        args = folder, terms, f, d
        proposed = gate.reserve(*args, T+recorded)
        start = T+expected
        p = gate.admit(*args, start, expected-recorded)
        assert p == proposed and p['execution'] == PROOF and p['decision'] is None
        assert p['window'] == {k:stamp(start+s) for k,s in terms['stageOffsets'].items()}
        root = folder/'proof'
        root.mkdir(mode=0o700)
        ports = Ports(p)
        overrides = {'short cache':('cache', {'horizonVerified':False}),
                     'interrupt':('project', KeyboardInterrupt()), 'object exists':('object_absence', {'absent':False}),
                     'malformed permissions':('owner_permissions', {'permissions':None}),
                     'identity':('identity', c.Stop('INERT_FAILURE'))}
        if kind in overrides:
            key, value = overrides[kind]
            ports.overrides[key] = value
        def collect():
            return launch.execute(p, Q, ports=ports, root=root, clock=lambda:start,
                                  monotonic=lambda:0, pause=lambda _:None)
        result = collect()
        assert ports.closed and result['execution'] == PROOF
        if kind in overrides:
            assert result['status'] == 'QUALIFICATION_UNKNOWN' and result['receipt'] is None
        else:
            assert result['status'] == 'BUILD_PREREQUISITES_QUALIFIED' and not result['residuals']
            assert result['counts'] == dict(cli=10, https=15, cache=1, sql=0)
        assert c.strict_json(c.local_bytes(root/'result.json')) == result
        count = len(ports.calls)
        try:
            collect()
        except (c.Stop, FileExistsError):
            pass
        else:
            raise AssertionError('Replay')
        assert len(ports.calls) == count
        with patch.object(launch, 'canonical_root', return_value=root):
            for offset in (60,1080):
                try:
                    launch.purge(p, root, lambda:start+offset)
                except c.Stop as exc:
                    assert str(exc) == 'PURGE_WINDOW'
                else:
                    raise AssertionError('Purge timing')
            with (root/'entry.lock').open('r+') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
                try:
                    launch.purge(p, root, lambda:start+61)
                except BlockingIOError:
                    pass
                else:
                    raise AssertionError('Active worker')
            launch.purge(p, root, lambda:start+61)
        assert not root.exists()
        if result['receipt']:
            handoff(args, p, result, start)
    assert not folder.exists()
    return dict(start=expected, purgeDeadline=expected+1080, status=result['status'], purged=True, replayRejected=True)


def main():
    boundary()
    concurrent()
    scenarios = [('early',800,850,1129), ('same review delay',purged+delay,purged+delay+60,1812),
                 ('last recording',1859,1860,1980)]
    cases = {name:exercise(i, name, a, r, expected) for i,(name,a,r,expected) in enumerate(scenarios,1)}
    for i, label in enumerate(('short cache','interrupt','object exists','malformed permissions','identity'),4):
        cases[label] = exercise(i, label, 1000, 1050, 1170)
    print(json.dumps(dict(status='OFFLINE_ONLY', termsSha256=c.digest(terms),
          testSha256=c.digest(c.local_bytes(__file__)), refusals=checks, refusalCount=len(checks),
          previousCleanupOffset=purged, previousCommitToObservationSeconds=delay,
          assumedRecordingSeconds=60, recordingMarginSeconds=1860-(purged+delay+60),
          cases=cases, concurrentReservationsAccepted=1, concurrentAdmissionsAccepted=1,
          earlierProofHandoff='PENDING_SEPARATE_REVIEW', nativeReceiptSchemaPassed=True, archivedEarlierBuildHandoff='REFUSED_FIXED_GAP',
          realCredentialReads=0, providerCalls=0, buildCalls=0, liveQualification='UNKNOWN',
          externalActionAuthorized=False, release='DISABLED'), sort_keys=True, indent=2))


if __name__ == '__main__':
    archive = package.artifact.reconstruct()
    with patch.object(t, 'NativeTransport', side_effect=AssertionError('NO_NATIVE_TRANSPORT')):
        main()
