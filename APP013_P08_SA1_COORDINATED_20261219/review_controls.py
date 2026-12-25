"""Read-only review of SA1 controls. Never import an operator or open an SDK path."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess


HERE = Path(__file__).resolve().parent
GOVERNANCE = '165c89dd7ae392b3066e7b641ff2f028e99c0db9'
BACKEND = '572bb3bc1f813c4428f68cda0534e260ca8eb3ef'
PRIOR = '3acf9aeded35a8bf49d26bb547a38c2114140e69'
# Canonical SHA-256 of the 13 proposed backend path -> digest pairs.
PROJECTION = 'f6fdc2cf100cfb574619103495f96a8eaec2f4ac36153fb9ca8e3c229512bc84'
APP = 'evidence/APP-013/'
SA1 = APP + 'p08-sa1-release-local-20261129/'
R11 = 'APP013_P08_SA1_IT1_R11_'


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return hashlib.sha256(value).hexdigest()


def _reader(root, revision):
    """Check local files against the exact Git snapshot, independent of HEAD and index."""
    env = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
           'GIT_NO_LAZY_FETCH': '1', 'GIT_ALLOW_PROTOCOL': '', 'GIT_TERMINAL_PROMPT': '0'}
    tree = subprocess.run(['/usr/bin/git', '--no-replace-objects', 'ls-tree', '-rz', revision],
                          cwd=root, env=env, check=True, capture_output=True, timeout=30).stdout
    files = {}
    for row in tree.split(b'\0')[:-1]:
        meta, name = row.split(b'\t', 1)
        mode, kind, oid = meta.split()
        if kind == b'blob' and mode in (b'100644', b'100755'):
            files[name.decode()] = mode, oid

    def read(name):
        path = root / name
        need(name in files and path.resolve(strict=True) == path, 'CONTROL_PATH')
        info = path.stat()
        need(stat.S_ISREG(info.st_mode) and info.st_size <= 1048576, 'CONTROL_TYPE')
        with path.open('rb') as stream:
            need(os.path.samestat(info, os.fstat(stream.fileno())), 'CONTROL_CHANGED')
            raw = stream.read(info.st_size + 1)
        mode = b'100755' if info.st_mode & stat.S_IXUSR else b'100644'
        oid = hashlib.sha1(b'blob %d\0' % len(raw) + raw, usedforsecurity=False).hexdigest().encode()
        need(len(raw) == info.st_size and files[name] == (mode, oid), 'CONTROL_DRIFT')
        return raw
    return read


def _unreserved():
    # Mirror the repository-only reservation guards in on_demand_78._reserve.
    for name in ('TR78_schedule.json', 'TR78_PLAN.json', 'BQ24_schedule.json', 'BQ24_admission.json'):
        need(not os.path.lexists(HERE / name), 'PRIOR_RESERVATION')
    for pattern in ('APP013_P08_TR78_*', 'APP013_P08_SA1_BQ24_OWNER_*', 'APP013_P08_SA1_BQ24_FINAL_*',
                    R11 + 'PLAN_*', R11 + 'DECISION_*', R11 + 'RESULT_*', R11 + 'LOCAL_CLOSEOUT_*'):
        need(not any(HERE.parent.glob(pattern)), 'PRIOR_OPERATION')


def _sdk(credential, renewal, qualification, stages):
    """Compare declarations only. Qualified host and installed files remain unverified."""
    files = {}
    for inventory in (credential, renewal, qualification['files']):
        for name, pin in inventory.items():
            path = Path(name)
            need(path.is_relative_to('/opt/homebrew') and '..' not in path.parts and str(path) == name
                 and re.fullmatch('[0-9a-f]{64}', pin) and files.setdefault(name, pin) == pin, 'SDK_LOCK')
    build = dict(files=files, exception='EXACT_REVIEWED_SDK_REFRESH_CACHE_INTERNAL_RETRIES_ONLY')
    for name, review in [('BUILD', build), ('BUILD_QUALIFY', qualification)]:
        stage = stages[name]
        need(len(review['files']) == stage['sdkFiles'] and digest(review) == stage['sdkSha256'], 'SDK_REVIEW')
    return dict(distinctPins=len(files), inventorySha256=digest(files), installedFilesVerified=False)


def _hold(review, package, terms, session, renewal):
    for record in (review, package, terms, session, renewal, session['renewal']):
        need(record['externalActionAuthorized'] is False, 'EXTERNAL_AUTHORITY')
    for record in (package, terms, session, session['renewal']):
        need(type(record['approvedSpendUsd']) is int and record['approvedSpendUsd'] == 0, 'SPEND')
    for record in (review, review['qualificationEnvelope'], terms, session, session['credential'],
                   session['renewal'], session['qualification'], session['build']):
        need(record['decision'] is None, 'DECISION')
    need(package['release'] == terms['release'] == session['release'] == 'DISABLED'
         and session['reservation'] is session['start'] is terms['start'] is terms['target'] is None
         and terms['retry'] is False and len(package['pending']) == 11
         and all(v is None for v in package['pending'].values()), 'BOUND')
    need(review['reviewAfterQualificationPurge'] is True and session['renewal']['requiresVerifiedCredentialPurge'] is True
         and session['build']['requiresCleanupAuthority'] is True
         and session['build']['requiresSeparatePolicyReview'] is True
         and package['reviewRequirements']['cleanup'] == 'REQUIRE_VERIFICATION_BEFORE_GRANTS'
         and package['reviewRequirements']['cleanupAuthorityReviewed'] is None
         and package['cleanupReserve'] == dict(cache=1, cli=12, https=28), 'CLEANUP')


def _verify(backend, changes):
    need(type(changes) is dict and len(changes) == 13 and digest(changes) == PROJECTION, 'PROJECTION')
    _unreserved()
    gov = _reader(HERE.parent, GOVERNANCE)
    source = _reader(backend.resolve(strict=True), BACKEND)

    def local(name):
        return gov(HERE.name + '/' + name)

    raw = local('TR78_REVIEW.json')
    need(raw == gov('APP013_P08_SA1_TR78_ADVANCE_20261221.json'), 'ADVANCE_REVIEW')
    review = json.loads(raw)
    package = json.loads(local('build_package.json'))
    terms = json.loads(local('qualification_terms.json'))
    session = json.loads(local('qualification_session.json'))
    renewal = json.loads(gov(R11 + 'EXECUTION_PACKAGE_20261221.json'))
    credential = json.loads(gov('APP013_P08_TR75_SCOPE_20261220.json'))
    retired = json.loads(gov('APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.json'))
    previous = json.loads(gov('APP013_P08_SA1_BQ23_PLAN_CANDIDATE_20261221.json'))
    _hold(review, package, terms, session, renewal)
    need(retired['reusable'] is False and retired['status'] == 'BQ23_EXPIRED_UNEXECUTED'
         and digest(retired) == terms['expiryRecordSha256'] and previous['decision'] is None, 'RETIREMENT')
    need(review['sourceCommit'] == renewal['sourceCommit'] == session['backend'] == package['backend']
         == terms['backend'] == previous['toolCommit'] == PRIOR and PRIOR != BACKEND, 'PRIOR_SOURCE')
    need(digest(package) == terms['buildPackageSha256'] == session['buildPackageSha256'] == review['buildPackageSha256']
         and digest(terms) == session['qualificationTermsSha256'] == review['qualificationTermsSha256']
         and digest(session) == review['proposalSha256'] and session['renewal'] == review['advanceIam']
         and digest(renewal) == review['renewalPackageSha256'] and digest(credential) == review['credentialScopeSha256'],
         'REVIEW_CHAIN')
    for name, key in [('on_demand_78.py', 'plannerSha256'), ('qualification_24.py', 'qualificationPackageSha256'),
                      ('build_timing.py', 'timingSha256')]:
        need(digest(local(name)) == review[key], 'PLANNER')
    for name in ('OPERATOR_TEMPLATE', 'CLOSEOUT_TEMPLATE'):
        gov('APP013_P08_SA1_BQ24_' + name + '_20261221.py.txt')
    for prefix, day, spec in [('APP013_P08_TR75_', '20261220', credential), (R11, '20261221', renewal)]:
        for kind, key in [('OPERATOR_TEMPLATE', 'operatorTemplateSha256'), ('CLOSEOUT', 'closeoutSha256')]:
            need(digest(gov(prefix + kind + '_' + day + '.py.txt')) == spec[key], 'OPERATOR')
    for name, pin in session['sources'].items():
        need(digest(local(name)) == pin, 'SESSION_SOURCE')
    for name, pin in renewal['sourceFiles'].items():
        need(digest(source(name)) == pin, 'RENEWAL_SOURCE')
    need(json.loads(source(SA1 + 'release-binding.json')) == dict(status='DISABLED', version=1), 'RELEASE')
    need(digest(source(SA1 + 'source-manifest.json')) == terms['sourceManifest'] == package['sourceManifest']
         == previous['sourceManifestSha256'] and previous['dependencyManifests'] == package['dependencies'],
         'BUILD_SOURCE')
    for name, pin in package['dependencies'].items():
        need(digest(source(APP + name)) == pin, 'DEPENDENCY')
    sdk = _sdk(credential['sdkFiles'], renewal['sdkFiles'], previous['sdkReview'], package['stages'])
    need(all(digest(source(name)) != pin for name, pin in changes.items()), 'UNCHANGED_PROJECTION')
    affected = sorted(changes.keys() & renewal['sourceFiles'].keys())
    dependencies = sorted(name for name in package['dependencies'] if APP + name in changes)
    need(len(affected) == 4 and len(dependencies) == 2, 'IMPACT')
    return dict(priorBackend=PRIOR, priorReviewSha256=digest(raw), sdk=sdk, release='DISABLED',
                approvedSpendUsd=0, externalActionAuthorized=False, priorSessionLocks=len(session['sources']),
                priorRenewalLocks=len(renewal['sourceFiles']), renewalPinsToReview=affected,
                buildDependenciesToReview=dependencies, cleanupAuthorityVerified=False,
                pendingBuildFields=len(package['pending']), historicalApprovalReusable=False)


def check(backend: Path, changes: dict[str, str]) -> dict:
    """Verify the existing hold and report the impact of the exact detached proposal."""
    try:
        return _verify(backend, changes)
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, RuntimeError) as exc:
        raise ValueError('CONTROL_INPUT') from exc
