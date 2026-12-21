"""Untimed, offline-only review. No reservation, dispatch or live decision writer."""
from pathlib import Path
import json
import sys
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_tr77 as credential  # isolated Python audit guard, including private paths
from test_tr77 import c, d, stamp

BASE = 'd4d60f667352be565e8a5f6dbb95a43b8fca0a98'
KEY = '83d30eac-206b-445c-8d78-35c9aac7d771'
R10 = d.R10
PROOF = 'PROOF_ONLY'
Q = 'BUILD_QUALIFY'
BUILD = 'BUILD'


def pin(name):
    raw = c.local_bytes(d.G / name)
    c.need(raw == d.git(d.G, 'show', BASE+':'+name), 'INTEGRATION_SOURCE')
    return raw


def local(name):
    return pin(HERE.name+'/'+name)


def read(name):
    return c.strict_json(pin(name), 1048576)


def operations(key):
    c.need(c.matches(c.UUID, key) and uuid.UUID(key).version == 4, 'SESSION')
    return {k:str(uuid.uuid5(uuid.UUID(key), 'SA1/'+k)) for k in d.ROOTS}


def review():
    pins = {name:c.digest(local(name)) for name in (
        'test_tr77.py', 'on_demand_77.py', 'qualification_timing.py', 'qualification_terms.json',
        'build_package.py', 'build_timing.py', 'test_build_timing.py', 'test_build_package.py',
        'preflight_review.py', 'build_package.json', 'bq23_candidate.py')}
    terms = c.strict_json(local('qualification_terms.json'))
    plan = c.strict_json(local('TR77_PLAN.json'), 1048576)
    c.need(terms['plannerSha256'] == pins['qualification_timing.py']
           and terms['externalActionAuthorized'] is False and terms['start'] is None
           and terms['predecessorEnd'] == plan['sessionEnd']
           and terms['backend'] == d.SOURCE and d.git(d.B,'rev-parse','HEAD').decode().strip() == d.SOURCE
           and c.verify_local() and c.strict_json(c.local_bytes(c.HERE/'release-binding.json')) == c.DISABLED,
           'SOURCE')
    import bq23_candidate as old
    decision, result, purge = [read(R10+k+d.DAY+'.json') for k in ('DECISION','RESULT','LOCAL_CLOSEOUT')]
    old.verify_renewal(d.pending(plan), decision, result, purge)
    expired = read('APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.json')
    c.need(expired['status'] == 'BQ23_EXPIRED_UNEXECUTED' and expired['reusable'] is False
           and expired['operationId'] == plan['review']['operations'][Q]
           and expired['targetOperationId'] == plan['review']['operations'][BUILD]
           and c.digest(expired) == terms['expiryRecordSha256'], 'EXPIRED')
    op = d.operator()
    ids = operations(KEY)
    retired = set(terms['retiredIds']) | d.history() | set(op['USED_IDS'])
    c.need(len({KEY,*ids.values()}) == 5 and retired.isdisjoint([KEY,*ids.values()]), 'RETIRED')
    iam = op['advance_terms'](ids['renewal'])
    iam.update(replaceOnly=op['binding'](decision['operationId'],decision['expiry'],'IT1-R10-'),
               newTitle='IT1-R11-'+ids['renewal'])
    c.need(decision['expiry'] == terms['previousGrantExpiry'] < terms['predecessorEnd']
           and iam['permissions'] == ['iam.serviceAccounts.getAccessToken']
           and iam['roleWrites'] == 0 and iam['policyWrites'] == 1, 'PREDECESSOR')
    package = read(R10+'EXECUTION_PACKAGE'+d.DAY+'.json')
    for name, h in package['sourceFiles'].items():
        c.need(c.digest(c.local_bytes(d.B/name)) == h == c.digest(d.git(d.B,'show',d.SOURCE+':'+name)), 'SOURCE')
    scope = read(d.TR+'SCOPE'+d.DAY+'.json')
    c.need(scope == plan['credential'] and scope['relativeSeconds']['validThrough'] == terms['coverageThrough']
           and package['sourceCommit'] == scope['sourceCommit'] == d.SOURCE, 'SCOPE')
    sdk = {}
    for files in (scope['sdkFiles'], package['sdkFiles']):
        for path, h in files.items():
            c.need(Path(path).is_relative_to('/opt/homebrew') and sdk.setdefault(path,h) == h
                   and c.digest(Path(path).read_bytes()) == h, 'SDK')
    return dict(status='UNBOUND_OFFLINE_REVIEW', sessionId=KEY, operations=ids, backend=d.SOURCE,
                governanceBase=BASE, sources=pins, plannerSha256=c.digest(c.local_bytes(__file__)),
                integrationSha256=c.digest(c.local_bytes(HERE/'qualification_integration.py')),
                sdkFiles=len(sdk), owner=d.OWNER, principal=c.OWNER, earliestDecision=plan['sessionEnd'],
                credential=dict(lead=120, attendanceFromRecording=7320, limits=scope['limits'],
                                argv=scope['argv'], offsets=scope['relativeSeconds'], decision=None),
                renewal=iam, predecessor=dict(result=c.digest(result), closeout=c.digest(purge),
                                              expiry=decision['expiry'], operationId=decision['operationId']),
                qualificationTermsSha256=c.digest(terms), buildPackageSha256=terms['buildPackageSha256'],
                qualification=dict(afterVerifiedPurge=360, afterRecording=120, latestRecording=1860,
                                   latestStart=1980, limits=terms['limits'], decision=None),
                build=dict(anchor=3420, throughSubmit=1000, targetHorizon=6900, minimumGap=360,
                           requiresSeparatePolicyReview=True, requiresCleanupAuthority=True, decision=None),
                start=None, reservation=None, decision=None, approvedSpendUsd=0,
                externalActionAuthorized=False, release='DISABLED')


if __name__ == '__main__':
    print(json.dumps(review(), sort_keys=True, indent=2))
