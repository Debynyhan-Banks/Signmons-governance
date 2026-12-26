"""Print a detached review record. No operator, session, clock or decision writer."""
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_timing
import verify_diagnostic as diagnostic
import review_controls as controls
from review_controls import HERE, digest, need

REVIEW = '465bae3d2cb4e3e97c479a054d7aa9319a35a0ff'
INPUT = 'f7ebc6ebea8446b7830948fca525efd5d1889afa105b92bf206da73d3d8e2b7f'
OUT = HERE / 'operational_proposal.json'


def replacement(mapping, changes, names, prefix=''):
    """Specify the complete resulting map by digest and show only the exact edits."""
    affected = sorted(key for key in mapping if prefix + key in changes)
    need(affected == names and len(names) > 0, 'PIN_SET')
    edits = {}
    after = dict(mapping)
    for name in names:
        after[name] = changes[prefix + name]
        need(mapping[name] != after[name], 'STALE')
        edits[name] = dict(before=mapping[name], proposed=after[name])
    return dict(count=len(mapping), originalSha256=digest(mapping),
                proposedSha256=digest(after), replacements=edits)


def walkthrough(session, build, response, policy, credential_purge=239, duration=1079):
    """Stress the first two gates as well. Times are assumed offsets, never wall time."""
    cred = session['credential']
    iam = session['renewal']
    limits = iam['relativeSeconds']
    stage = build['stages']['BUILD']['secondsFromStart']
    rules = build['timing']
    record = decision_timing.RECORDING
    entry = rules['entrySeconds']
    need(all(type(x) is int and x > 0 for x in (response, policy, credential_purge, duration)),
         'ASSUMPTIONS')
    row = dict(responseSeconds=response, policySeconds=policy, credentialPurge=credential_purge,
               qualificationDuration=duration, recordingSeconds=record, renewalPrechecks=90,
               writeResponse=10, verificationSeconds=60, independentPurgeSeconds=45,
               credentialStartLead=cred['lead'], credentialEntry=entry - 1,
               credentialWorkEnd=entry - 1 + sum(cred['offsets'][k] for k in
                   ('sdkRuntime', 'groupCleanup', 'cacheCheck')), simulatedOnly=True)
    if not (row['credentialEntry'] < cred['offsets']['cutoff']
            and row['credentialWorkEnd'] < cred['offsets']['closeoutEnd']
            and row['credentialWorkEnd'] < credential_purge < cred['offsets']['purgeEnd']):
        return dict(row, stop='credential cleanup')
    approved = credential_purge + response
    recorded = approved + record
    first = max(limits['anchor'], recorded + iam['leadSeconds'])
    last = first + entry - 1
    row.update(renewalRecorded=recorded, renewalFirst=first, renewalLast=last)
    if (recorded > limits['recordFullThrough'] or last >= limits['entryBefore']
            or last > approved + rules['maxDecisionAge']):
        return dict(row, stop='renewal decision')
    write = last + row['renewalPrechecks']
    readback = write + row['writeResponse'] + iam['settleSeconds'] + row['verificationSeconds']
    purge = readback + row['independentPurgeSeconds']
    row.update(writeOffset=write, verificationEnd=readback, renewalPurge=purge)
    if (write >= min(first + 240, limits['writeBefore'] - 50)
            or readback >= limits['verifyBefore'] or purge >= limits['cleanupEnd']):
        return dict(row, stop='renewal cleanup')
    case = decision_timing._case(purge, duration, response, policy, entry)
    row['handoff'] = case
    if not case['fullWindow']:
        return dict(row, stop=case['result']['stop'])
    # Deadline reservation only. Success of work and cleanup is never assumed.
    result = case['result']
    q = build['stages']['BUILD_QUALIFY']['secondsFromStart']
    horizon = result['qualificationStart'] + q['purgeEnd'] - q['start']
    recorded = case['buildPrompt'] + response + record
    latest = max(stage['start'], recorded + rules['decisionLead']) + entry - 1
    row.update(qualificationPurgeDeadline=horizon, buildRecorded=recorded, lastBuildEntry=latest,
               submitReserveEnd=latest + rules['submissionReserve'], buildPurgeDeadline=stage['purgeEnd'])
    if not (horizon <= cred['offsets']['validThrough']
            and horizon + session['build']['minimumGap'] <= stage['start']
            and row['submitReserveEnd'] < stage['cutoff'] <= stage['workEnd']
            < stage['cleanupEnd'] < stage['purgeEnd'] < limits['expiry'] == rules['grantExpiry']
            < rules['attendanceEnd'] == cred['attendanceFromRecording'] - cred['lead']):
        return dict(row, stop='insufficient coverage or cleanup')
    return dict(row, stop=None)


def proposal(backend):
    # Pin the independent Dec 25 control checks and their results to Git.
    gov = controls._reader(HERE.parent, REVIEW)
    for name in ('verify_diagnostic.py', 'assess_handoff.py', 'review_controls.py'):
        gov(HERE.name + '/' + name)
    raw = gov(HERE.name + '/diagnostic_results.json')
    need(digest(raw) == INPUT, 'REVIEW')
    prior = json.loads(raw)
    installation = diagnostic.verify(backend, mac=True)
    need(installation == dict(reviewSha256=INPUT, installedMacFilesChecked=True,
                              macRuntimeFiles=20, macSdkFiles=1330, release='DISABLED',
                              externalActionAuthorized=False), 'INSTALLATION')
    authority = prior['authority']
    build = json.loads(gov(HERE.name + '/build_package.json'))
    renewal = json.loads(gov(controls.R11 + 'EXECUTION_PACKAGE_20261221.json'))
    package = controls._reader(backend, diagnostic.PACKAGE)
    candidate = json.loads(package(diagnostic.PREFIX + 'review.json'))
    changes = candidate['candidateSha256']
    need(digest(changes) == controls.PROJECTION == prior['proposalSha256']
         and candidate['sourceCommit'] == controls.BACKEND != authority['priorBackend']
         and prior['archive'] == candidate['archive'] and prior['archive']['fileCount'] == 417,
         'CANDIDATE')
    renew = replacement(renewal['sourceFiles'], changes, authority['renewalPinsToReview'])
    deps = replacement(build['dependencies'], changes, authority['buildDependenciesToReview'], controls.APP)
    need(len(renew['replacements']) == 4 and len(deps['replacements']) == 2, 'IMPACT')
    session = json.loads(gov(HERE.name + '/qualification_session.json'))
    timings = decision_timing.report()
    timings['credentialThroughCleanup'] = [
        walkthrough(session, build, item['responseSeconds'], item['policySeconds'])
        for item in timings['profiles']]
    need(timings['externalActionAuthorized'] is False and timings['measuredEvidenceRequired'] is True
         and [timings['historical'][n] for n in ('fast', 'slow')] ==
             [x['result'] for x in prior['timingEstimates']], 'TIMING')
    need(build['approvedSpendUsd'] == 0 and len(build['pending']) == 11
         and all(value is None for value in build['pending'].values())
         and authority['historicalApprovalReusable'] is False, 'HOLD')
    return dict(
        scope='APP-013 / 3A / P08 / SA1', status='LOCAL_PROPOSAL_ONLY', externalActionAuthorized=False,
        release='DISABLED', decision=None, start=None, session=None, image=None, upload=None,
        automaticRetryAllowed=False, historicalApprovalReusable=False, approvedSpendUsd=0,
        authentication='AUTH_OUTCOME_UNKNOWN', installation=installation,
        governanceReview=REVIEW, backendReview=diagnostic.PACKAGE, candidateSource=controls.BACKEND,
        sourceTree=candidate['sourceTree'], projectionSha256=digest(changes),
        projectionRecords=prior['evidenceSha256'], sourceArchive=prior['archive'],
        renewalSources=renew, buildDependencies=deps,
        proposedSourceManifest=changes[controls.SA1 + 'source-manifest.json'],
        reviewedControls=dict(priorBuildSha256=digest(build), priorRenewalSha256=digest(renewal),
                              requirements=build['reviewRequirements'], cleanupReserve=build['cleanupReserve'],
                              limits={k: v['limits'] for k,v in build['stages'].items()},
                              clocks=build['timing'], pending=build['pending']),
        timing=timings, measuredDurations=None, cleanupAuthorityVerified=False,
        requires=['new committed operational bindings and fresh identifiers',
                  'measured decision and cleanup margins through full entry',
                  'separate owner decisions for every connected step'],
        localSources={n: digest((HERE/n).read_bytes()) for n in
                      ('decision_timing.py', 'operational_proposal.py')})


def compare(expected, raw):
    need(raw == (json.dumps(expected, sort_keys=True, indent=2) + '\n').encode(), 'PROPOSAL_DRIFT')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('backend', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        result = proposal(args.backend.resolve(strict=True))
        if args.check:
            need(not OUT.is_symlink() and OUT.is_file(), 'PROPOSAL_FILE')
            compare(result, OUT.read_bytes())
            print('Verified offline proposal. All external actions remain on hold.')
        else:
            print(json.dumps(result, sort_keys=True, indent=2))
    except (OSError, ValueError, KeyError, StopIteration) as error:
        raise SystemExit('Offline proposal refused: ' + type(error).__name__) from None
