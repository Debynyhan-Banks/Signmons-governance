"""Verify the paired review and timing evidence offline. No operational imports."""
import argparse
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_controls as controls
from review_controls import HERE, digest, need

PACKAGE = '9fb796f7ece584e20309c110b1344b731792ab21'
PREFIX = 'evidence/APP-013/p08-sa1-diagnostic-review-20261225/'
RESTORE = controls.APP + 'p08-restoration-local-20261028/source/auth/'
RESULTS = HERE / 'diagnostic_results.json'


def evidence(backend):
    """Independently replay proposed edits, without executing any backend code."""
    checkout = controls._reader(backend, PACKAGE)
    base = controls._reader(backend, controls.BACKEND)
    gov = controls._reader(HERE.parent, controls.GOVERNANCE)
    records = {name: checkout(PREFIX + name) for name in (
        'review.json', 'line-replacements.json', 'build-inputs.json')}
    # Require the committed verifier, tests and review notes as well as the records.
    for name in ('README.md', 'application.py', 'native.py', 'review_lib.py', 'verify.py',
                 'test_application.py', 'test_native.py', 'test_rehearsal.py', 'test_review.py'):
        checkout(PREFIX + name)
    review = json.loads(records['review.json'])
    changes = review['candidateSha256']
    report = controls.check(backend, changes)
    need(review['inputHashesSha256'] == digest(changes) and review['sourceCommit'] == controls.BACKEND
         and review['decision'] is review['session'] is review['upload'] is review['image'] is None
         and review['externalActionAuthorized'] is review['automaticRetryAllowed'] is False
         and review['approvedSpendUsd'] == 0 and review['releaseBinding']['status'] == 'DISABLED',
         'REVIEW_HOLD')
    transport = review['transport']
    need(digest(base(transport['path'])) == transport['candidateSha256'], 'TRANSPORT')
    replacements = json.loads(records['line-replacements.json'])
    replay = {controls.SA1 + 'build-inputs.json': digest(records['build-inputs.json'])}
    for path, edits in replacements.items():
        raw = base(path)
        need(digest(raw) == review['originalSha256'][path], 'ORIGINAL')
        lines = raw.decode().splitlines()
        for edit in edits:
            index = edit['line'] - 1
            need(0 <= index < len(lines) and lines[index] == edit['before'], 'REPLAY_LINE')
            lines[index] = edit['after']
        replay[path] = digest(('\n'.join(lines) + '\n').encode())
    need(replay == changes, 'REPLAY')
    gov(HERE.name + '/assess_handoff.py')
    from assess_handoff import assess
    timing = [dict(renewal_purge=909, qualification_wait=863, qualification_duration=seconds,
                   policy_duration=120, build_wait=1190, qualification_record=60, build_record=0)
              for seconds in (61, 1079)]
    cases = [dict(assumptionsSeconds=item, result=assess(**item)) for item in timing]
    need([case['result']['buildEntrySeconds'] for case in cases] == [60, 0], 'TIMING')
    return dict(packageCommit=PACKAGE, governanceSource=controls.GOVERNANCE, authority=report,
                archive=review['archive'], evidenceSha256={k: digest(v) for k, v in records.items()},
                proposedPaths=len(replay), proposalSha256=digest(replay), timingEstimates=cases,
                scope='OFFLINE_REVIEW_ONLY', authentication='AUTH_OUTCOME_UNKNOWN')


def installed_file(path, root, expected):
    resolved = path.resolve(strict=True)
    need(resolved.is_relative_to(root) and resolved.is_file(), 'INSTALL_PATH')
    need(digest(resolved.read_bytes()) == expected, 'INSTALLED_FILE_DRIFT')


def check_mac(backend, report):
    """Hash only the reviewed installations. Never call the SDK or read its config/cache."""
    need(sys.platform == 'darwin' and sys.version_info[:3] == (3, 14, 2), 'MAC_PYTHON_REQUIRED')
    base = controls._reader(backend, controls.BACKEND)
    gov = controls._reader(HERE.parent, controls.GOVERNANCE)
    paths = json.loads(base(RESTORE + 'local-plan.json'))
    need(backend == Path(paths['backend']) and HERE.parent == Path(paths['governance']), 'MAC_CHECKOUT')
    locks = json.loads(base(RESTORE + 'reuse/backend-lock.json'))
    need(len(locks) == 20, 'RUNTIME_COUNT')
    for name, pin in locks.items():
        installed_file(backend / name, backend, pin)
    sdk = {}
    for filename, keys in (
        ('APP013_P08_TR75_SCOPE_20261220.json', ['sdkFiles']),
        (controls.R11 + 'EXECUTION_PACKAGE_20261221.json', ['sdkFiles']),
        ('APP013_P08_SA1_BQ23_PLAN_CANDIDATE_20261221.json', ['sdkReview', 'files']),
    ):
        data = json.loads(gov(filename))
        for key in keys:
            data = data[key]
        sdk.update(data)
    need(digest(sdk) == report['authority']['sdk']['inventorySha256'] and len(sdk) == 1330,
         'SDK_INVENTORY')
    interpreter = next(path for path in sdk if path.endswith('/bin/python3.14'))
    need(Path(sys.executable).samefile(interpreter), 'MAC_INTERPRETER')
    for name, pin in sdk.items():
        installed_file(Path(name), Path('/opt/homebrew'), pin)
    return dict(macRuntimeFiles=len(locks), macSdkFiles=len(sdk), externalActionAuthorized=False)


def verify(backend, mac=False):
    report = evidence(backend)
    expected = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    need(not RESULTS.is_symlink() and RESULTS.is_file() and RESULTS.read_bytes() == expected,
         'EVIDENCE_DRIFT')
    result = dict(reviewSha256=digest(expected), release='DISABLED',
                  externalActionAuthorized=False, installedMacFilesChecked=False)
    if mac:
        result.update(check_mac(backend, report), installedMacFilesChecked=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('backend', type=Path)
    parser.add_argument('--check-mac', action='store_true', help='Also verify local Mac installation hashes')
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.backend.resolve(strict=True), args.check_mac), sort_keys=True))
    except (OSError, ValueError, KeyError, StopIteration) as exc:
        raise SystemExit('Review stopped: ' + (str(exc) if type(exc) is ValueError else type(exc).__name__)) from None
