"""Offline comparison with the approved SA1 ownership and request fixtures."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

HERE = Path(__file__).resolve().parent
REV = '6f77aee3afcfe03180ffff0c72667a548a9e9d85'
BASE = '0fb7ad33797e049a0fd09ad00b0f9aca5b640c1e'
MANIFEST = '625ec138eb465df05b4e75b860208b2dc8ea0ef74742c9fa15173f8a16a7496d'
sys.path.insert(0, str(HERE))
import bucket_review as bucket
import request_review as requests
from bucket_review import SA, git, require


def historical(name):
    path = (HERE / name).resolve()
    data = git(HERE.parent, 'show', BASE + ':' + str(path.relative_to(HERE.parent)))
    require(path.read_bytes() == data, 'historical evidence changed')
    if name.endswith('.json'):
        return json.loads(data)


def last_success(r):
    case = r.BuildTests()
    case.setUp()
    try:
        ports = case.ports
        driver = case.driver()
        require(driver.p['execution'] == 'PROOF_ONLY' and ports.proof, 'proof only')
        polls = []
        def poll():
            polls.append(case.elapsed)
            return ports.build('SUCCESS' if len(polls) >= 164 else 'WORKING')
        ports.overrides['poll'] = poll
        result = driver.run()
        require(result['status'] == 'BUILD_AWAITING_INDEPENDENT', 'last success')
        names = [name for name, cleanup in ports.calls if not cleanup]
        require(names.count('owner_permissions') == 4 and names.count('submit') == 1, 'preflight')
        require(names.count('poll') == 164 and polls[163] - polls[0] == 1336, 'observation span')
        def caps(start):
            return 420 + sum(r.t.call_seconds(n, driver.p['inventory'][n])
                             for n in names[start:names.index('poll')])
        require(caps(0) == 1000 and caps(names.index('bucket_add')) == 758, 'deadline model')
        final = case.driver(mode='closeout').closeout()
        require(final['status'] == 'BUILT' and final['grantsAbsent'], 'independent')
        require(final['counts']['https'] == 206, 'last success ledger')
        return dict(status=final['status'], total=final['counts'], forwardPolls=names.count('poll'),
                    nominalThroughSubmit=caps(0), fromFirstWrite=caps(names.index('bucket_add')),
                    observationSpan=polls[163]-polls[0])
    finally:
        case.doCleanups()


def main():
    require(sys.flags.isolated and sys.dont_write_bytecode, 'use python3 -I -B')
    require(git(SA, 'rev-parse', 'HEAD').decode().strip() == REV, 'backend revision')
    historical('request_review.py')
    historical('bucket_review.py')
    old = historical('request_results.json')['cases']
    ownership = historical('bucket_results.json')['results']
    receipt = historical('../APP013_P08_SA1_BQ20_QUALIFICATION_RECEIPT_20261219.json')
    candidate = historical('../APP013_P08_SA1_BQ20_BUILD_PLAN_CANDIDATE_20261219.json')
    require(len(old) == 7 and len(ownership) == 15 and candidate['decision'] is None, 'baseline')
    sys.path.insert(0, str(SA))
    import test_release as r
    r.c.verify_local()
    require(r.c.digest((SA/'source-manifest.json').read_bytes()) == MANIFEST, 'manifest')
    require(json.loads((SA/'release-binding.json').read_bytes()) == r.c.DISABLED, 'disabled')
    times = r.c.validate_stage(candidate)
    r.c.qualification_receipt(candidate, receipt, times)
    try:
        r.c.qualification_receipt(dict(candidate, sourceManifestSha256=MANIFEST), receipt, times)
    except r.c.Stop as exc:
        require(str(exc) == 'QUALIFICATION_BINDING', 'unexpected refusal')
    else:
        raise AssertionError('stale qualification accepted')
    with patch.object(r.t, 'owned_process', side_effect=AssertionError('no CLI')), \
         patch.object(r.t, 'bounded_http', side_effect=AssertionError('no HTTP')), \
         patch.object(r.t.NativeTransport, '__init__', side_effect=AssertionError('no native')):
        r.BuildTests.archive = r.upload_fixture()[0]
        plan = r.plan()
        expected = dict(candidate['inventory'], owner_permissions={'kind':'https','descriptor':'SA1_V2_OWNER_PERMISSIONS'})
        require(plan['inventory'] == expected and plan['limits'] == candidate['limits'], 'inventory drift')
        cases = {'last_success': last_success(r)}
        for name, previous in old.items():
            if name == 'last_success':
                continue
            row = requests.observe(r, name)
            if name == 'working':
                previous['polls'] -= 4
            else:
                previous['calls']['forward']['https'] += 4
                previous['total']['https'] += 4
            require(row == previous, 'unexpected change in ' + name)
            cases[name] = row
        for row in ownership:
            require(bucket.observe(r, row['scenario']) == row, 'ownership drift ' + row['scenario'])
    print(json.dumps(dict(source=REV, manifest=MANIFEST, proofOnly=True, liveAuthorized=False,
                          ownerResources=list(r.t.PERMISSIONS), descriptors=len(expected),
                          priorQualificationRejected=True, reserve=r.t.BUILD_RESERVE, cases=cases,
                          unchangedOwnership=[row['scenario'] for row in ownership]), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
