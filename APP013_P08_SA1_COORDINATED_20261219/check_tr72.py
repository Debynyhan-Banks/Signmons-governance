"""TR72 read-only review check. No schedule, real configuration, SDK invocation or credential access."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Use python3 -I -B with assertions enabled')

HERE = Path(__file__).resolve().parent
BASE = 'da295016cb2eae7ee93bb3cbfc0b909c235defc1'
REVIEW = 'f80505c12416a9d61219f9a98201411e9e4c91049c8cd85ad3af31fbe0f01136'


def guard(event, args):
    if event.startswith('socket.') or event in ('os.system','os.exec','os.posix_spawn','sqlite3.connect'):
        raise AssertionError('Offline only')
    if event == 'subprocess.Popen':
        assert args[0] == '/usr/bin/git' and args[1][1] in ('diff','show','rev-parse','ls-tree')
    if event == 'open':
        name, mode, flags = args
        if name == os.devnull:
            return
        assert not flags & (os.O_CREAT | os.O_WRONLY | os.O_RDWR | os.O_TRUNC)
        if isinstance(name, (str,bytes)):
            assert not any(x in os.fsdecode(name) for x in
                           ('/.config/gcloud','/.aws/','/.netrc','access_tokens.db','credentials.db'))


sys.addaudithook(guard)
sys.path.insert(0, str(HERE))
for name in ('on_demand.py','on_demand_results.json','test_on_demand.py'):
    raw = subprocess.check_output(['/usr/bin/git','show',BASE+':'+HERE.name+'/'+name],cwd=HERE.parent,timeout=10)
    assert not (HERE/name).is_symlink() and (HERE/name).read_bytes() == raw

import on_demand as d
c = d.c


def check_review(raw):
    r = c.strict_json(raw)
    assert c.digest(raw) == c.digest(r) == REVIEW
    assert c.canonical(r) == c.canonical(d._review(r['sessionId']))
    assert r['decision'] is None and r['externalActionAuthorized'] is False
    assert r['leadSeconds'] == 120 and r['attendanceSecondsAfterStart'] == 7200
    assert r['sourceCommit'] == '6f77aee3afcfe03180ffff0c72667a548a9e9d85'
    assert len({r['sessionId'], *r['operations'].values()}) == 5
    return r


def empty(r):
    roots = dict(credential='tr72', renewal='it1-r6', BUILD_QUALIFY='sa1-build-qualify', BUILD='sa1-build')
    for stage, name in roots.items():
        assert not os.path.lexists('/private/tmp/signmons-'+name+'-'+r['operations'][stage])
    assert not os.path.lexists(d.RECORD)
    for pattern in ('APP013_P08_TR72_*','APP013_P08_SA1_IT1_R6_PLAN_*','APP013_P08_SA1_IT1_R6_DECISION_*'):
        assert not any(d.G.glob(pattern))
    assert not d.git(d.G, 'ls-tree', 'HEAD', '--', str(d.RECORD.relative_to(d.G)))


def worker(r, epoch):
    # Only derive in-memory pending source at fictitious times. No decision or call to record().
    scope, template, purge = d._credential(r, epoch, dict(approvedAt=d.stamp(epoch)))
    assert scope['reviewSha256'] == REVIEW and scope['operationId'] == r['operations']['credential']
    assert scope['reservation'] == 'owner-renewal-tr72-'+r['sessionId']
    assert scope['operatorTemplateSha256'] == c.digest(template) and scope['closeoutSha256'] == c.digest(purge)
    assert scope['boundWindow'] == {k:d.stamp(epoch+120+offset) for k,offset in
        dict(start=0,cutoff=60,closeoutEnd=180,purgeEnd=240,validThrough=3060,reachableUntilIfConfirmed=7200).items()}
    assert template.count(b'PENDING_EXACT_TR72_APPROVAL') == 4
    assert b'TR71' not in template+purge and b'tr71' not in template+purge
    assert b"scope['reviewSha256']" in template and b"scope['recordedAt']" in template
    assert b"approvalDeadline" not in template
    compile(purge, 'pending-purge', 'exec')
    return scope,template,purge


def main():
    assert sys.argv[1:] == []
    raw = c.local_bytes(HERE/'TR72_REVIEW.json')
    r = check_review(raw)
    empty(r)
    for change in (dict(start='2026-12-19T23:20:00Z'), dict(decision='old'), dict(externalActionAuthorized=True),
                   dict(operations=dict(r['operations'],credential=d.saved('TR71_SCOPE')['operationId']))):
        try:
            check_review(c.canonical(dict(r,**change)).encode())
        except AssertionError:
            continue
        raise AssertionError('Modified review accepted')
    v = c.strict_json(c.local_bytes(HERE/'on_demand_results.json'))
    assert v['count'] == 55 and v['plannerSha256'] == r['plannerSha256']
    assert v['testSha256'] == c.digest(c.local_bytes(HERE/'test_on_demand.py'))
    scope,template,purge = worker(r, int(c.timestamp('2027-01-01T23:59:37Z')))
    later,second,other = worker(r, int(c.timestamp('2027-03-14T06:59:22Z')))
    assert (template,purge) == (second,other) and later['boundWindow'] != scope['boundWindow']
    orig = d.saved('TR71_SCOPE')
    for field in ('limits','relativeSeconds','sourceCommit','authority','sdkFiles','argv','sdkException',
                  'owner','cacheCategories','configuration','output','automaticRetryAllowed','allowanceUsd'):
        assert scope[field] == orig[field]
    assert c.digest(orig) == r['credentialScopeSha256']
    assert scope['limits'] == dict(cli=1,conditionalCacheReads=1,directHttps=0,providerResourceRequests=0,remoteSql=0,retry=0)
    assert scope['automaticRetryAllowed'] is False and scope['allowanceUsd'] == 0
    env = {'__name__':'pending_source_review'}
    exec(compile(template,'pending-template','exec'),env)
    assert env['COMMIT'] == env['DECISION_SHA256'] == 'PENDING_EXACT_TR72_APPROVAL'
    assert env['G'] == d.G and env['B'] == d.B
    assert env['ARGV'] == scope['argv'] == ['/opt/homebrew/bin/gcloud','config','config-helper',
        '--account=debynyhan@signmons.com','--min-expiry=55m','--format=json','--quiet','--verbosity=none']
    assert (sys.platform,sys.version_info[:3],sqlite3.sqlite_version) == env['acl'].LOCAL_RUNTIME
    assert env['acl'].OWNER == c.OWNER == 'debynyhan@signmons.com'
    policy = env['q'].sdk_environment(os.environ)
    assert policy['CLOUDSDK_CORE_DISABLE_FILE_LOGGING'] == policy['CLOUDSDK_CORE_DISABLE_PROMPTS'] == 'true'
    assert policy['CLOUDSDK_CORE_DISABLE_USAGE_REPORTING'] == 'true'
    env['p'].renewal_tree_check(d.SOURCE)
    assert len(scope['sdkFiles']) == 1326
    for name,pin in scope['sdkFiles'].items():
        assert Path(name).is_relative_to('/opt/homebrew') and c.digest(Path(name).read_bytes()) == pin
    empty(r)
    print(json.dumps(dict(status='UNTIMED_REVIEW_ONLY',reviewSha256=REVIEW,plannerCommit=BASE,
        backend=d.SOURCE,operationId=scope['operationId'],argv=scope['argv'],limits=scope['limits'],
        plannerSha256=r['plannerSha256'],validatorSha256=c.digest(Path(__file__).read_bytes()),
        pendingTemplateSha256=c.digest(template),independentPurgeSha256=c.digest(purge),
        start=None,decision=None,externalActionAuthorized=False,reserved=False,ownerAttendance='UNCONFIRMED',
        liveConfiguration='UNKNOWN',liveCoverage='UNKNOWN',liveAccess='UNKNOWN',release='DISABLED',
        runtimeMatched=True,environmentPolicyMatched=True,sdkFilesVerified=len(scope['sdkFiles']),
        tamperedReviewsRejected=4,approvedSpendUsd=0,providerCalls=0,credentialReads=0,sdkLaunches=0),
        indent=2,sort_keys=True))


if __name__ == '__main__':
    main()
