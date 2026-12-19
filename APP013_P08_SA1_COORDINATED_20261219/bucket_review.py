"""Offline APP-013 review at the pinned backend. No native operation or decision."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parents[1] / 'signmons-backend-r08-recovery'
SA = BACKEND / 'evidence/APP-013/p08-sa1-release-local-20261129'
REV = '4af20dc23903a3bf9aaf93c53e5c9f4b1cf31ae4'
BASE = 'd881b3c0baccfa07c225a0edfdc51c7cdca5d1f1'


def require(ok, label):
    if not ok:
        raise RuntimeError(label)


def git(repo, *args):
    return subprocess.check_output(['/usr/bin/git', *args], cwd=repo, timeout=10)


def verify():
    require(sys.flags.isolated and sys.dont_write_bytecode, 'run with python3 -I -B')
    require(git(BACKEND, 'rev-parse', 'HEAD').decode().strip() == REV, 'backend revision')
    manifest = SA / 'source-manifest.json'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest() ==
            '06d22029043bb530bc719e99f1603c1556cd58ea666299b3e252058381a70515', 'manifest')
    pins = json.loads(manifest.read_bytes())
    for root, key in ((SA, 'files'), (SA.parent, 'reuse')):
        for name, digest in pins[key].items():
            path = root / name
            require(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == digest, 'source')
    for path in (HERE / 'PROJECT_ACCESS.md', HERE / 'PARENT_RESULT.json',
                 HERE.parent / 'APP013_P08_SA1_QUOTA_REMEDY_20261219/ROLE_CREATED.md'):
        expected = git(HERE.parent, 'show', BASE + ':' + str(path.relative_to(HERE.parent)))
        require(path.read_bytes() == expected, 'review evidence changed')
    require(json.loads((HERE / 'PARENT_RESULT.json').read_bytes())['status'] == 'STANDALONE', 'parent')


def observe(r, scenario):
    case = r.BuildTests()
    case.setUp()
    try:
        ports = case.ports
        driver = case.driver()
        require(driver.p['execution'] == 'PROOF_ONLY' and ports.proof is True, 'fixture only')
        original = ports.call
        external = False
        revision = 0
        removals = []
        edits = []
        resources = ('bucket', 'repository', 'project')

        def call(name, variables, deadline, cleanup):
            nonlocal revision, external
            if name == 'bucket_add' and scenario == 'rejected_then_other_grant':
                # Our request did not apply. A different writer inserted the same member.
                ports.calls.append((name, cleanup))
                ports.members['bucket'] = external = True
                revision += 1
                raise TimeoutError()
            if name == 'bucket_add' and scenario == 'lost_bucket_ack':
                original(name, variables, deadline, cleanup)
                revision += 1
                raise TimeoutError()
            if name == 'repository_add' and scenario == 'lost_repository_ack':
                original(name, variables, deadline, cleanup)
                raise TimeoutError()
            if name == 'project_add' and scenario == 'lost_project_ack':
                original(name, variables, deadline, cleanup)
                raise TimeoutError()
            if name == 'bucket_remove':
                removals.append('other' if external else 'ours')
            if name == 'project_remove' and scenario == 'lost_inverse_ack':
                original(name, variables, deadline, cleanup)
                raise TimeoutError()
            if name == 'principal_permissions' and variables['kind'] == 'project' and scenario == 'quota_missing':
                ports.calls.append((name, cleanup))
                return {'permissions': ['logging.logEntries.create']}
            if name == 'submit' and scenario == 'submission_interruption':
                ports.calls.append((name, cleanup))
                raise KeyboardInterrupt()
            result = original(name, variables, deadline, cleanup)
            if name in ('bucket_add', 'bucket_remove'):
                revision += 1
                return bucket()
            if name == 'bucket_policy':
                return bucket()
            if name in ('project_add', 'project_remove'):
                edits.append([r.b.policy_membership(result, role) for role in (r.b.LOG_WRITER, r.t.QUOTA_ROLE)])
            return result

        def bucket():
            rows = [{'role': dict(r.t.GRANTS)['bucket'], 'members': [r.t.MEMBER]}] if ports.members['bucket'] else []
            return {'kind': 'storage#policy', 'resourceId': 'projects/_/buckets/signmons_cloudbuild',
                    'version': 3, 'etag': r.base64.b64encode(str(revision).encode()).decode(), 'bindings': rows}

        ports.call = call
        if scenario == 'preexisting':
            ports.members['bucket'] = external = True
        if scenario == 'visibility_unknown':
            ports.overrides['quota_explanation'] = {'state': 'UNKNOWN'}
        if scenario in ('restart', 'bucket_replaced', 'repository_replaced', 'project_replaced'):
            # Leave the durable journal as it was immediately before normal cleanup.
            driver.cleanup = lambda: None
        driver.run()
        if scenario == 'bucket_replaced':
            require(ports.members['bucket'], 'expected bucket membership')
            # Delete and recreate the identical entry between workers. Same member, new etag.
            ports.members['bucket'] = False
            ports.members['bucket'] = external = True
            revision += 2
        if scenario == 'repository_replaced':
            ports.set_repository_member(False)
            ports.set_repository_member(True)
        if scenario == 'project_replaced':
            ports.policy['etag'] = 'bmV3'
        if scenario == 'after_absence':
            require(not ports.members['bucket'], 'normal removal')
            ports.members['bucket'] = external = True
            revision += 1
        interrupted = len(ports.calls)
        final = case.driver(mode='closeout').closeout()
        require(final['independent'] is True, 'independent worker')
        names = [n for n, _ in ports.calls]
        writes = [n for n in names if n.endswith(('_add', '_remove'))]
        require(len(writes) == len(set(writes)) and names.count('submit') <= 1, 'repeated write')
        require(all(final['counts'][k] <= v for k, v in driver.p['limits'].items()), 'budget')
        require(not any(n.endswith('_add') or n in ('upload', 'submit')
                        for n, _ in ports.calls[interrupted:]), 'forward action during closeout')
        if scenario in ('preexisting', 'visibility_unknown'):
            require(not writes, 'preflight should have stopped')
        if scenario in ('success', 'restart', 'quota_missing', 'submission_interruption'):
            require(edits == [['EXACT', 'CONDITIONAL'], ['ABSENT', 'ABSENT']], 'joint policy change')
            require(not any(ports.members.values()), 'owned grants left')
        if scenario in ('success', 'restart'):
            require(final['status'] == 'BUILT' and names.count('principal_permissions') == 2 and
                    names.index('upload') > max(i for i, n in enumerate(names) if n == 'principal_permissions'),
                    'successful workflow')
        if scenario == 'quota_missing' or scenario.startswith('lost_') and scenario != 'lost_inverse_ack':
            require('upload' not in names and 'submit' not in names, 'premature upload')
        if scenario in ('repository_replaced', 'project_replaced', 'lost_repository_ack', 'lost_project_ack'):
            resource = 'repository' if 'repository' in scenario else 'project'
            require(resource + '_remove' not in names and ports.members[resource], 'unowned removal')
        return {'scenario': scenario, 'writes': writes, 'status': final['status'],
                'bucketRemovalTargets': removals, 'uploadCount': names.count('upload'),
                'remaining': [k for k in resources if ports.members[k]],
                'cleanup': final['cleanup'], 'residuals': final['residuals']}
    finally:
        case.doCleanups()


def main():
    verify()
    sys.path.insert(0, str(SA))
    import test_release as r
    r.c.verify_local()
    require(r.c.strict_json((SA / 'release-binding.json').read_bytes()) == r.c.DISABLED, 'release')
    require(r.t.IDENTITY in (HERE / 'PROJECT_ACCESS.md').read_text() and
            r.t.QUOTA_PERMISSION in (HERE / 'PROJECT_ACCESS.md').read_text(), 'target')
    cases = ('success', 'restart', 'preexisting', 'visibility_unknown', 'quota_missing', 'submission_interruption',
             'lost_bucket_ack', 'rejected_then_other_grant', 'bucket_replaced', 'after_absence',
             'lost_repository_ack', 'repository_replaced', 'lost_project_ack', 'project_replaced', 'lost_inverse_ack')
    with patch.object(r.t, 'owned_process', side_effect=AssertionError('CLI prohibited')), \
         patch.object(r.t, 'bounded_http', side_effect=AssertionError('HTTP prohibited')), \
         patch.object(r.t.NativeTransport, '__init__', side_effect=AssertionError('native prohibited')):
        r.BuildTests.archive = r.upload_fixture()[0]
        rows = [observe(r, name) for name in cases]
    defects = [row['scenario'] for row in rows if 'other' in row['bucketRemovalTargets'] or
               row['scenario'] == 'lost_bucket_ack' and row['bucketRemovalTargets']]
    baseline = (HERE / 'assignment_results.json').read_bytes()
    require(hashlib.sha256(baseline).hexdigest() ==
            '719c4b1dff5da1bb0a623b1f8dccf3ca18ef34816222bb1f0ff94c9422db1126', 'baseline drift')
    prior = json.loads(baseline)
    changed = {'lost_bucket_ack', 'rejected_then_other_grant', 'bucket_replaced'}
    require(set(prior['bucketOwnershipFailures']) == changed and not defects, 'bucket regression')
    require(len(prior['results']) == len(rows) == 15, 'case inventory')
    for old, new in zip(prior['results'], rows):
        scenario = new['scenario']
        require(old['scenario'] == scenario, 'case order')
        if scenario not in changed:
            require(old == new, 'unrelated change: ' + scenario)
            continue
        require(new['bucketRemovalTargets'] == [] and 'bucket_remove' not in new['writes']
                and new['status'] == 'BUILD_UNCONFIRMED' and new['cleanup']['bucket'] == 'UNKNOWN'
                and 'bucket' in new['residuals'] and new['remaining'] == ['bucket'], scenario)
    print(json.dumps({'source': REV, 'review': BASE, 'proofOnly': True, 'liveAuthorized': False,
                      'bucketOwnershipFailures': defects, 'results': rows}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
