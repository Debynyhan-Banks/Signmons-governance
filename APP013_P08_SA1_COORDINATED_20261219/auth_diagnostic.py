"""Reproduce a local diagnostic from fixed reviews. No connected mode or launcher."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
import review_controls as controls
from review_controls import digest, need

BACKEND = Path('/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery')
NODE = '/Users/debynyhanbanks/.nvm/versions/node/v24.12.0/bin/node'
GOVERNANCE = '46870c0808e48baf09a09e9bb841bb9b6326dad5'
DIAGNOSTIC = 'a7e49284f603c2feddf81751df8c18d01ec43735'
PREFIX = 'evidence/APP-013/p08-auth-diagnostic-20261226/'
FILES = ["admission.py","mirror.py","correlate.mjs","correlate.test.mjs","exercise.mjs","exercise.test.mjs","diagnostic.mjs","diagnostic.test.mjs"]
TIMING = '856c9b8a056b6f294f5bfca70a86a8e5c063a467c1c40b66ae65f253e9333b25'
OUT = HERE/'auth_diagnostic_results.json'


def sources():
    gov = controls._reader(HERE.parent, GOVERNANCE)
    for name in ('operational_proposal.py', 'operational_proposal.json', 'decision_timing.py',
                 'verify_diagnostic.py', 'review_controls.py', 'assess_handoff.py'):
        gov(HERE.name + '/' + name)
    timing = HERE/'diagnostic_timing.py'
    need(not timing.is_symlink() and digest(timing.read_bytes()) == TIMING, 'TIMING')
    read = controls._reader(BACKEND, DIAGNOSTIC)
    for name in FILES:
        read(PREFIX + name)
    base = controls._reader(BACKEND, controls.BACKEND)
    transport = controls.APP + 'p08-native-entry-local-20261101/source/'
    for name in ('src/auth/auth-diagnostic.ts', 'src/auth/request-auth.guard.ts',
                 'src/common/context/request-context.ts', 'package.json', 'package-lock.json',
                 transport+'transports.mjs', transport+'authority_bridge.mjs'):
        base(name)


def isolated(command, directory):
    process = subprocess.run(command, cwd=BACKEND, capture_output=True, timeout=110,
                             env=dict(HOME=directory, TMPDIR=directory, PATH='/usr/bin:/bin'),
                             stdin=subprocess.DEVNULL)
    need(process.returncode == 0 and not process.stderr and len(process.stdout) <= 4096, 'WORKER')
    return json.loads(process.stdout)


def validate(native, guard):
    expected = dict(authOnly=True, nativeTests=6, openingVerified=False, release='DISABLED',
                    authSetup=780, settle=420, postSettle=600, simulatedStartOffset=480,
                    latestAdmissionExclusive=660, cleanupReserve=660, purgeReserve=120,
                    disposableMirrorPurged=True,
                    manifestSha256='25e77ece199ae0f5029682b7c9a620c6397142309ba2e451725879f3cdd873ad')
    need(digest(native) == digest(expected), 'NATIVE')
    unknown = dict(outcome='AUTH_OUTCOME_UNKNOWN')
    results = dict(accepted=dict(outcome='GUARD_ACCEPTED', category='ACCEPTED', elapsedMs=6740, httpStatus=200),
                   refused=dict(outcome='GUARD_REFUSED', category='TOKEN_REVOKED', elapsedMs=6740, httpStatus=401),
                   postGuard=dict(outcome='POST_GUARD_FAILURE', category='ACCEPTED', elapsedMs=6740, httpStatus=500),
                   timeout=unknown, missing=unknown)
    need(digest(guard) == digest(dict(mode='SYNTHETIC_ONLY', authentication='AUTH_OUTCOME_UNKNOWN',
         release='DISABLED', externalActionAuthorized=False, providerCalls=0,
         workerRootsPurged=5, results=results)), 'GUARD')


def rehearse():
    sources()
    import diagnostic_timing
    import operational_proposal
    review = operational_proposal.proposal(BACKEND)
    operational_proposal.compare(review, operational_proposal.OUT.read_bytes())
    timing = diagnostic_timing.report()
    need(timing['reason'] == 'MEASUREMENTS_MISSING' and timing['fullWindow'] is False and
         timing['externalActionAuthorized'] is False and timing['status'] == 'HOLD', 'TIMING')
    with tempfile.TemporaryDirectory(prefix='signmons-auth-offline-') as tmp:
        native = isolated([sys.executable, '-I', '-B', PREFIX+'mirror.py'], tmp)
        guard = isolated([NODE, PREFIX+'diagnostic.mjs', '--rehearse'], tmp)
        validate(native, guard)
        need(not any(Path(tmp).iterdir()), 'RESIDUALS')
    need(not os.path.lexists(tmp), 'PURGE')
    sources()
    return dict(scope=review['scope'], backendDiagnostic=DIAGNOSTIC, governanceInputs=GOVERNANCE,
                candidateSource=review['candidateSource'], projectionSha256=review['projectionSha256'],
                installation=review['installation'], timingSourceSha256=TIMING, timing=timing,
                syntheticNative=native, syntheticGuard=guard, privateRootPurged=True,
                execution='LOCAL_ONLY', status='HOLD', release='DISABLED', approvedSpendUsd=0,
                decision=None, start=None, session=None, automaticRetryAllowed=False,
                externalActionAuthorized=False, authentication='AUTH_OUTCOME_UNKNOWN',
                connectedReadObserved=False, providerCleanupVerified=False,
                operationalBindingPrepared=False, historicalApprovalReusable=False)


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__, 'ISOLATION')
    need(args in (['--check'], ['--rehearse']), 'ARGUMENTS')
    record = json.dumps(rehearse(), sort_keys=True, indent=2) + '\n'
    if args == ['--check']:
        need(not OUT.is_symlink() and OUT.is_file() and OUT.read_bytes() == record.encode(), 'DRIFT')
        print('Offline diagnostic verified. HOLD. AUTH_OUTCOME_UNKNOWN.')
    else:
        print(record, end='')


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Exception as exc:
        code = str(exc) if type(exc) is ValueError and str(exc) in {
            'ISOLATION','ARGUMENTS','NATIVE','GUARD','WORKER','TIMING','RESIDUALS','PURGE','DRIFT'
        } else 'UNCONFIRMED'
        raise SystemExit('Offline diagnostic stopped. HOLD. ' + code) from None
