"""Read-only timing preflight. Use -I -B and optional --measurements FILE.json.

Supply one flat JSON object of positive whole seconds, rounded up. Use the
exact fields listed in requiredDurationFields. Response includes evidence
publication, delivery and owner review. Record ends at the recorded decision.
Publish runs from recording through committed preparation. CredentialPurge
is elapsed from credential start, policyReview includes the separate policy
and cleanup access decision and verification. All other work, cleanup and
purge durations are sequential increments from the last allowed entry.
Use renewalWriteResponse for the single bounded HTTP call. Exclude the fixed 420s settlement wait from renewalVerification. Timing fit
never proves the origin of observations or grants permission.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))

import decision_timing as decision
import operational_proposal as proposal

PINS = {
    'qualification_session.json': '43df573d02d96395d13629206b5fe080caf0ebe5c4dda376d98da777453bc00b',
    'operational_proposal.json': 'c930b21711dd29edb88a8223c0758745d8ce4d9d16e135e076a5810031ce837b',
    'operational_proposal.py': 'a942c72d76e1e191e210514ca57d92fcd62a4a07bf8d291f0384849d8209c86f',
    'decision_timing.py': '26da2452b1d8c25e93fd60b7d0f2fc5ee6c63aa0ddcf653a2e30c345387250d2',
}

# These assumptions extend the archived walkthrough. Never fill in a missing
# observation from this fixture. The last Build purge is one second early.
EXAMPLE = dict(
    credentialRecord=60, credentialPublish=60, credentialPurge=239,
    renewalResponse=120, renewalRecord=60, renewalPublish=60,
    renewalPrechecks=90, renewalWriteResponse=10, renewalVerification=60, renewalPurge=45,
    qualificationResponse=120, qualificationRecord=60, qualificationPublish=60,
    qualificationWork=840, qualificationCleanup=120, qualificationPurge=60,
    policyReview=120, buildResponse=120, buildRecord=60, buildPublish=60,
    buildSubmission=1000, buildObservation=1640, buildCleanup=360,
    independentCleanup=360, buildPurge=60,
)


def inputs():
    for name, pin in PINS.items():
        path = HERE / name
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError('TIMING_SOURCE_DRIFT')
    session = json.loads((HERE / 'qualification_session.json').read_bytes())
    prior = json.loads((HERE / 'operational_proposal.json').read_bytes())
    _, terms, package = decision.timing.inputs()
    checked = decision.report()
    checked['credentialThroughCleanup'] = [
        proposal.walkthrough(session, package, item['responseSeconds'], item['policySeconds'])
        for item in checked['profiles']]
    if checked != prior['timing'] or prior['externalActionAuthorized'] is not False:
        raise ValueError('PROPOSAL_DRIFT')
    return session, terms, package, checked


def valid(data):
    return (type(data) is dict and data.keys() == EXAMPLE.keys()
            and all(type(value) is int and 0 < value <= 7200 for value in data.values()))


def load_measurements(path):
    """Reject aliases, special files, oversized input, duplicate keys and extra fields."""
    def unique(items):
        result = dict(items)
        if len(items) != len(result):
            raise ValueError('DUPLICATE_FIELD')
        return result

    path = Path(path).absolute()
    if path.suffix != '.json' or path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('MEASUREMENT_PATH')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 4096:
            raise ValueError('MEASUREMENT_FILE')
        raw = stream.read(4097)
    if len(raw) != info.st_size:
        raise ValueError('MEASUREMENT_LENGTH')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    if not valid(data):
        raise ValueError('MEASUREMENT_FIELDS')
    return data


def model(m, session, terms, package):
    offsets = {}

    def finish(reason):
        return dict(reason=reason, fullWindow=reason == 'MODEL_FIT_ONLY', offsetsSeconds=offsets)

    if m is None:
        return finish('MEASUREMENTS_MISSING')
    if not valid(m):
        return finish('MEASUREMENTS_INVALID')
    rules = package['timing']
    entry = rules['entrySeconds']
    cred = session['credential']
    limits = cred['offsets']
    work = entry - 1 + sum(limits[k] for k in ('sdkRuntime', 'groupCleanup', 'cacheCheck'))
    purge = m['credentialPurge']
    offsets.update(credentialWorkEnd=work, credentialPurge=purge)
    if (m['credentialRecord'] + cred['lead'] > rules['maxDecisionAge']
            or m['credentialPublish'] >= cred['lead'] or entry > limits['cutoff']):
        return finish('CREDENTIAL_DECISION')
    if not (work < limits['closeoutEnd'] and work < purge < limits['purgeEnd']):
        return finish('CREDENTIAL_CLEANUP')

    renewal = session['renewal']
    iam = renewal['relativeSeconds']
    approved = purge + m['renewalResponse']
    recorded = approved + m['renewalRecord']
    first = max(iam['anchor'], recorded + renewal['leadSeconds'])
    last = first + entry - 1
    offsets.update(renewalRecorded=recorded, renewalFirst=first, renewalLast=last)
    if (recorded > iam['recordFullThrough'] or last >= iam['entryBefore']
            or recorded + m['renewalPublish'] >= first or last > approved + rules['maxDecisionAge']):
        return finish('RENEWAL_DECISION')
    write = last + m['renewalPrechecks']
    # R11 operator template, HTTP deadline and propagation reserve.
    settled = write + m['renewalWriteResponse'] + renewal['settleSeconds']
    if m['renewalWriteResponse'] > 10 or settled + 30 >= iam['verifyBefore']:
        return finish('RENEWAL_WRITE_WINDOW')
    verified = settled + m['renewalVerification']
    done = verified + m['renewalPurge']
    offsets.update(writeOffset=write, verificationEnd=verified, renewalPurge=done)
    if (write >= min(first + 240, iam['writeBefore'] - 50)
            or verified >= iam['verifyBefore'] or done >= iam['cleanupEnd']):
        return finish('RENEWAL_CLEANUP')

    q = terms['stageOffsets']
    q_work = entry - 1 + m['qualificationWork']
    q_cleanup = q_work + m['qualificationCleanup']
    # Native launch.purge requires strictly after cutoff, including fast workers.
    duration = max(q_cleanup, q['cutoff'] + 1) + m['qualificationPurge']
    if not (entry == q['cutoff'] and q_work < q['workEnd'] and q_cleanup < q['cleanupEnd']
            and q['cutoff'] < duration < q['purgeEnd']):
        return finish('QUALIFICATION_CLEANUP')
    # Reuse both reviewed age and eligibility checks. The provisional assessment
    # supplies policy completion only. Build cannot be requested before minute 50.
    args = (done, m['qualificationResponse'], duration, m['policyReview'])
    records = (m['qualificationRecord'], m['buildRecord'])
    initial = decision.timing.assess(*args, 0, *records)
    if 'policyReady' not in initial:
        return finish(initial['stop'])
    start = initial['qualificationStart']
    horizon = start + q['purgeEnd']
    stage = package['stages']['BUILD']['secondsFromStart']
    bound = done + m['qualificationResponse'] + m['qualificationRecord'] + m['qualificationPublish']
    offsets.update(qualificationStart=start, qualificationPurge=start + duration,
                   qualificationPurgeDeadline=horizon, policyReady=initial['policyReady'])
    if (bound >= start or done + terms['minimumGap'] > start or horizon > limits['validThrough']
            or horizon + session['build']['minimumGap'] > stage['start']):
        return finish('QUALIFICATION_COVERAGE')

    ready = initial['policyReady']
    prompt = max(ready, decision.PROMPT_FLOOR)
    recorded = prompt + m['buildResponse'] + m['buildRecord']
    first = max(stage['start'], recorded + rules['decisionLead'])
    last = first + entry - 1
    # Latest possible record given the submitted durations, before freshness
    # and publication checks. Every stage must finish strictly before its end.
    totals = {}
    elapsed = 0
    for key, seconds in [('cutoff', max(m['buildSubmission'], rules['submissionReserve'])),
                         ('workEnd', m['buildObservation']), ('normalEnd', m['buildCleanup']),
                         ('cleanupEnd', m['independentCleanup']), ('purgeEnd', m['buildPurge'])]:
        elapsed += seconds
        totals[key] = stage[key] - elapsed - entry - rules['decisionLead']
    latest = min(totals.values())
    feasible = (latest + rules['decisionLead'] >= stage['start']
                and stage['cutoff'] + 1 + m['buildPurge'] < stage['purgeEnd'])
    offsets.update(latestBuildRecordByDurations=latest if feasible else None,
                   buildRecordSlack=latest-recorded if feasible else None)
    result = decision.timing.assess(*args, prompt - ready + m['buildResponse'], *records)
    offsets.update(buildPrompt=prompt, buildRecorded=recorded, lastBuildEntry=last)
    if result['stop'] is not None:
        return finish(result['stop'])
    if result['buildEntrySeconds'] != entry or recorded + m['buildPublish'] >= first:
        return finish('BUILD_ENTRY')
    # Preserve the submission reserve even if observed submission is faster.
    submitted = last + max(m['buildSubmission'], rules['submissionReserve'])
    observed = submitted + m['buildObservation']
    normal = observed + m['buildCleanup']
    independent = normal + m['independentCleanup']
    purge_start = max(independent, stage['cutoff'] + 1)
    purged = purge_start + m['buildPurge']
    offsets.update(buildPurgeStart=purge_start, buildPurgeWait=purge_start-independent)
    offsets.update(submitReserveEnd=submitted, buildWorkEnd=observed, buildCleanup=normal,
                   independentCleanup=independent, buildPurge=purged)
    ends = dict(cutoff=submitted, workEnd=observed, normalEnd=normal, cleanupEnd=independent, purgeEnd=purged)
    offsets['buildExtraWholeSeconds'] = {key: stage[key] - value - 1 for key, value in ends.items()}
    for key, actual in ends.items():
        if actual >= stage[key]:
            return finish('BUILD_DEADLINE_' + key)
    if not (stage['purgeEnd'] < iam['expiry'] == rules['grantExpiry']
            < rules['attendanceEnd'] == cred['attendanceFromRecording'] - cred['lead']):
        return finish('COVERAGE')
    return finish('MODEL_FIT_ONLY')


def report(measurements=None):
    session, terms, package, checked = inputs()
    args = session, terms, package
    simulations = dict(complete={}, lateRenewal=dict(renewalResponse=182),
                       partialBuild=dict(policyReview=599), latePurge=dict(buildPurge=61))
    return dict(status='HOLD', externalActionAuthorized=False, release='DISABLED', approvedSpendUsd=0,
                measuredEvidenceRequired=True, observationsVerified=False,
                requiredDurationFields=sorted(EXAMPLE), deadlinesSeconds=checked['deadlinesSeconds'],
                simulated={k: model(dict(EXAMPLE, **changes), *args) for k, changes in simulations.items()},
                **model(measurements, *args))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--measurements', type=Path)
    args = parser.parse_args()
    try:
        output = report(load_measurements(args.measurements) if args.measurements else None)
    except (OSError, ValueError, RecursionError, KeyError, TypeError):
        print(json.dumps(dict(status='HOLD', reason='INPUT_REFUSED', externalActionAuthorized=False)))
        raise SystemExit(2)
    print(json.dumps(output, sort_keys=True, indent=2))
    raise SystemExit(0 if output['fullWindow'] else 2)
