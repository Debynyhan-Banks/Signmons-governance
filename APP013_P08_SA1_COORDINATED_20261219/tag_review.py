"""Recheck the owner permission change using the prior offline probes and pinned evidence."""
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REV = '4736bd99b1c19811c71fba9f7c9ef09b345df0b4'
BASE = '8af628008468efbae5a177ecdf67b319adaaf18f'
MANIFEST = 'a006c7853be03883cd3f8a53320a257637e1ab4c54e0e4e4d68c2046f223a6c8'
sys.path.insert(0, str(HERE))
import bucket_review as bucket
import request_review as requests
from bucket_review import BACKEND, SA, git, require


def qualification(r, q, expected, omit):
    original = q.Ports.call
    queries = []

    def boundary(ports, name, variables, end, cleanup):
        if name != 'owner_permissions' or variables['kind'] != 'repository':
            return original(ports, name, variables, end, cleanup)
        ports.calls.append((name, variables, cleanup))
        native = object.__new__(r.t.NativeTransport)
        native.active, native.p, native.closed = (name, variables), ports.p, False
        native.owner_token = 'FIXTURE'

        def respond(method, url, body, headers, deadline):
            queries.append((method, url, json.loads(body)))
            allowed = [p for p in expected if p != omit]
            return 200, {}, json.dumps({'permissions': allowed[::-1]}).encode()

        with patch.object(r.t, 'bounded_http', side_effect=respond):
            return native.http_call(name, variables, 0)

    with patch.object(q.Ports, 'call', new=boundary):
        result, ports = q.CollectorTests().run_case()
    require(queries == [('POST', 'https://artifactregistry.googleapis.com/v1/' +
                         r.t.REPOSITORY + ':testIamPermissions', {'permissions': expected})], 'request')
    names = [name for name, _, _ in ports.calls]
    require(not any(n.endswith('_add') or n in ('upload', 'submit') for n in names), 'forward action')
    receipt = result['receipt']
    if omit:
        require(result['status'] == 'QUALIFICATION_UNKNOWN' and receipt is None and
                'registry_metadata' not in names and names[-1] == 'owner_permissions', 'missing permission')
    else:
        require(result['status'] == 'BUILD_PREREQUISITES_QUALIFIED' and
                receipt['checks']['ownerEffectiveAccess'] and receipt['sourceManifestSha256'] == MANIFEST,
                'complete permission set')
    return dict(status=result['status'], receipt=receipt is not None, counts=result['counts'],
                repositoryRequests=len(queries), registryMetadata=names.count('registry_metadata'))


def main():
    require(sys.flags.isolated and sys.dont_write_bytecode, 'use python3 -I -B')
    require(git(BACKEND, 'rev-parse', 'HEAD').decode().strip() == REV, 'revision')
    require(hashlib.sha256((SA / 'source-manifest.json').read_bytes()).hexdigest() == MANIFEST, 'manifest')
    for name in ('request_review.py', 'request_results.json', 'bucket_review.py', 'bucket_results.json'):
        require((HERE / name).read_bytes() == git(HERE.parent, 'show', BASE + ':' + HERE.name + '/' + name),
                'prior evidence drift')
    before = json.loads((HERE / 'request_results.json').read_bytes())
    old = json.loads((HERE / 'bucket_results.json').read_bytes())['results']
    expected = before['qualification']['tested'] + [requests.TAG_READ]
    require(len(set(expected)) == len(expected) == 6 and len(old) == 15 and len(before['cases']) == 7,
            'baseline')
    sys.path.insert(0, str(SA))
    import test_release as r
    import test_qualification as q
    r.c.verify_local()
    require(json.loads((SA / 'release-binding.json').read_bytes()) == r.c.DISABLED, 'release')
    with patch.object(r.t, 'owned_process', side_effect=AssertionError('no CLI')), \
         patch.object(r.t, 'bounded_http', side_effect=AssertionError('no HTTP')), \
         patch.object(r.t.NativeTransport, '__init__', side_effect=AssertionError('no native')):
        r.BuildTests.archive = r.upload_fixture()[0]
        complete = qualification(r, q, expected, None)
        require(complete['counts'] == before['qualification']['counts'], 'request count')
        missing = {p: qualification(r, q, expected, p) for p in expected}
        for name, row in before['cases'].items():
            require(requests.observe(r, name) == row, 'Build drift ' + name)
        for row in old:
            require(bucket.observe(r, row['scenario']) == row, 'ownership drift ' + row['scenario'])
    print(json.dumps(dict(source=REV, governanceBase=BASE, manifest=MANIFEST, proofOnly=True,
                          liveAuthorized=False, previousMissingTagStatus=before['qualification']['status'],
                          complete=complete, missingOne=missing, unchangedBuildCases=sorted(before['cases']),
                          unchangedOwnershipCases=[row['scenario'] for row in old]), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
