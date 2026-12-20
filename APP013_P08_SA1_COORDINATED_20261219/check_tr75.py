"""TR75 read-only review check. No schedule, real configuration, SDK invocation or credential access."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise RuntimeError('Use python3 -I -B with assertions enabled')

HERE = Path(__file__).resolve().parent
BASE = 'fbc184bd0ed6c2bcc4ed932c9b55f61975a7998b'
REVIEW = '4d1bc6c84af17c60102e45a9652c63efb5571f67740e22e54b16ff0b042c3d98'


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
import on_demand_75 as d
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
    roots = dict(credential='tr75', renewal='it1-r8', BUILD_QUALIFY='sa1-build-qualify', BUILD='sa1-build')
    for stage, name in roots.items():
        assert not os.path.lexists('/private/tmp/signmons-'+name+'-'+r['operations'][stage])
    assert not os.path.lexists(d.RECORD)
    for pattern in (d.TR+'*',d.R8+'PLAN_*',d.R8+'DECISION_*',d.R8+'RESULT_*',d.R8+'LOCAL_CLOSEOUT_*'):
        assert not any(d.G.glob(pattern))
    assert not d.git(d.G, 'ls-tree', 'HEAD', '--', str(d.RECORD.relative_to(d.G)))


def worker(r, epoch):
    # Only derive in-memory pending source at fictitious times. No decision or call to record().
    scope, template, purge = d._credential(r, epoch, dict(approvedAt=d.stamp(epoch)))
    assert scope['reviewSha256'] == REVIEW and scope['operationId'] == r['operations']['credential']
    assert b'_20261219' not in template and b'_20261220' in template
    assert scope['reservation'] == 'owner-renewal-tr75-'+r['sessionId']
    assert scope['operatorTemplateSha256'] == c.digest(template) and scope['closeoutSha256'] == c.digest(purge)
    assert scope['boundWindow'] == {k:d.stamp(epoch+120+offset) for k,offset in
        dict(start=0,cutoff=60,closeoutEnd=180,purgeEnd=240,validThrough=3060,reachableUntilIfConfirmed=7200).items()}
    assert template.count(b'PENDING_EXACT_TR75_APPROVAL') == 4
    for tag in (b'TR74',b'tr74',b'TR72',b'tr72'):
        assert tag not in template+purge
    for kind,derived in [('OPERATOR_TEMPLATE',template),('CLOSEOUT',purge)]:
        source=d.pinned(d.prior.TR+kind+d.DAY+'.py.txt')
        assert derived==source.replace(b'TR74',b'TR75').replace(b'tr74',b'tr75')
    assert b"scope['reviewSha256']" in template and b"scope['recordedAt']" in template
    assert b"approvalDeadline" not in template
    compile(purge, 'pending-purge', 'exec')
    return scope,template,purge


def main():
    assert sys.argv[1:] == []
    raw = c.local_bytes(HERE/'TR75_REVIEW.json')
    r = check_review(raw)
    empty(r)
    for change in (dict(start='2026-12-19T23:20:00Z'), dict(decision='old'), dict(externalActionAuthorized=True),
                   dict(operations=dict(r['operations'],credential=d.prior.saved('TR72_SCOPE')['operationId']))):
        try:
            check_review(c.canonical(dict(r,**change)).encode())
        except AssertionError:
            continue
        raise AssertionError('Modified review accepted')
    v = c.strict_json(c.local_bytes(HERE/'tr75_results.json'))
    assert v['reviewSha256']==REVIEW and v['renewalPackageSha256']==d.PACKAGE
    assert v['governanceBase']==BASE==d.BASE and v['externalActionAuthorized'] is False
    assert v['count'] == len(set(v['cases'])) == 65 and v['plannerSha256'] == r['plannerSha256']
    assert v['testSha256'] == c.digest(c.local_bytes(HERE/'test_tr75.py'))
    scope,template,purge = worker(r, int(c.timestamp('2027-01-01T23:59:37Z')))
    later,second,other = worker(r, int(c.timestamp('2027-03-14T06:59:22Z')))
    assert (template,purge) == (second,other) and later['boundWindow'] != scope['boundWindow']
    orig = c.strict_json(d.pinned(d.prior.TR+'SCOPE'+d.DAY+'.json'),1048576)
    for field in ('limits','relativeSeconds','sourceCommit','authority','sdkFiles','argv','sdkException',
                  'owner','cacheCategories','configuration','output','automaticRetryAllowed','allowanceUsd'):
        assert scope[field] == orig[field]
    assert c.digest(orig) == r['credentialScopeSha256']
    assert scope['limits'] == dict(cli=1,conditionalCacheReads=1,directHttps=0,providerResourceRequests=0,remoteSql=0,retry=0)
    assert scope['automaticRetryAllowed'] is False and scope['allowanceUsd'] == 0
    env = {'__name__':'pending_source_review'}
    exec(compile(template,'pending-template','exec'),env)
    assert env['COMMIT'] == env['DECISION_SHA256'] == 'PENDING_EXACT_TR75_APPROVAL'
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
    assert r['earliestApproval'] == d.PREVIOUS_END == '2026-12-20T17:28:18Z'
    assert r['reviewAfterQualificationPurge'] is True
    assert r['timingSha256'] == c.digest(d.pinned(HERE.name+'/build_timing.py'))
    package = d.pinned(d.R8+'EXECUTION_PACKAGE'+d.DAY+'.json')
    assert c.digest(package) == r['renewalPackageSha256']
    evidence = c.strict_json(d.pinned(d.R8+'RESULTS'+d.DAY+'.json'))
    assert evidence['packageSha256'] == c.digest(package) == d.PACKAGE
    assert 'unbound operator' in evidence['refusals'] and evidence['providerCalls']==0
    base = c.strict_json(d.pinned(d.prior.R7+'RENEWAL_PROPOSAL'+d.DAY+'.json'))
    for name,pin in base['historicalInputs'].items():
        assert c.digest(c.local_bytes(d.G/name)) == pin
    pins = dict(scope['sdkFiles'])
    renewal = c.strict_json(package,1048576)
    for name,pin in renewal['sourceFiles'].items():
        assert c.digest(c.local_bytes(d.B/name)) == pin == c.digest(d.git(d.B,'show',d.SOURCE+':'+name))
    for group in (renewal['sdkFiles'],d.prior.saved('SA1_BQ20_BUILD_PLAN_CANDIDATE')['sdkReview']['files']):
        for name,pin in group.items():
            assert Path(name).is_relative_to('/opt/homebrew') and pins.setdefault(name,pin)==pin==c.digest(Path(name).read_bytes())
    assert len(pins)==1330
    print(json.dumps(dict(status='UNTIMED_REVIEW_ONLY',reviewSha256=REVIEW,governanceBase=BASE,
        earliestApproval=d.PREVIOUS_END, renewalPackageSha256=c.digest(package),
        coordinatedSdkPins=len(pins), renewalHistoryPins=len(base['historicalInputs']), earlierBuildReview=True,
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
