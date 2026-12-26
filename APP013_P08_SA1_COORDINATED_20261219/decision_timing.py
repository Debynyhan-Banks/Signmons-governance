"""Detached handoff estimates in seconds from a hypothetical credential start."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))

import assess_handoff as timing

ASSESSOR = '1e18cf5f0a94bfa4b0612705f9c817d24bfdf3739aa87354f62f664b0236b373'
PROMPT_FLOOR = 50 * 60
RECORDING = 60


def _case(purge, duration, response, policy, entry):
    """Delay only the Build prompt, leaving the reviewed windows untouched."""
    # First resolve the qualification and policy checks. The assessor has no
    # side effects. Ignore its provisional Build result until the prompt is set.
    args = (purge, response, duration, policy)
    result = timing.assess(*args, 0, RECORDING, RECORDING)
    prompt = None
    if 'policyReady' in result:
        ready = result['policyReady']
        prompt = max(ready, PROMPT_FLOOR)
        result = timing.assess(*args, prompt - ready + response, RECORDING, RECORDING)
    full = result['stop'] is None and result.get('buildEntrySeconds') == entry
    return dict(renewalPurge=purge, qualificationDuration=duration, buildPrompt=prompt,
                fullWindow=full, result=result)


def report():
    """Compare assumed delays. No timing estimate can clear the external hold."""
    path = HERE / 'assess_handoff.py'
    if (Path(timing.__file__).resolve() != path or path.is_symlink()
            or hashlib.sha256(path.read_bytes()).hexdigest() != ASSESSOR):
        raise ValueError('Unexpected handoff estimator')
    review, q, package = timing.inputs()
    iam = review['advanceIam']['relativeSeconds']
    rules = package['timing']
    build = package['stages']['BUILD']['secondsFromStart']
    entry = rules['entrySeconds']
    limit = build['cutoff'] - rules['submissionReserve']
    deadlines = dict(renewalCleanupBefore=iam['cleanupEnd'],
                     qualificationRecordThrough=q['latestRecording'],
                     qualificationStartThrough=q['latestStart'],
                     qualificationPurgeBy=q['coverageThrough'],
                     buildPromptNoEarlierThan=PROMPT_FLOOR, buildAnchor=build['start'],
                     buildRecordThroughForFullEntry=limit - entry - rules['decisionLead'],
                     buildEntryEndExclusive=limit, buildEntryLength=entry,
                     buildPurgeBefore=build['purgeEnd'], grantExpiry=rules['grantExpiry'],
                     attendanceEnd=rules['attendanceEnd'])
    historical = {name: timing.assess(909, 863, duration, 120, 1190, 60, 0)
                  for name, duration in [('fast', 61), ('slow', 1079)]}
    profiles = []
    for response, policy in [(120, 120), (120, 300), (300, 300)]:
        cases = [_case(purge, duration, response, policy, entry)
                 for purge in (909, 1235, iam['cleanupEnd'] - 1)
                 for duration in (61, q['stageOffsets']['purgeEnd'] - 1)]
        count = sum(case['fullWindow'] for case in cases)
        profiles.append(dict(responseSeconds=response, policySeconds=policy,
                             recordingSeconds=RECORDING, fullWindows=count,
                             blocked=len(cases) - count, cases=cases))
    return dict(scope='OFFLINE_TIMING_ESTIMATES_ONLY', externalActionAuthorized=False,
                release='DISABLED', measuredEvidenceRequired=True,
                historical=historical, deadlinesSeconds=deadlines, profiles=profiles)


if __name__ == '__main__':
    print(json.dumps(report(), sort_keys=True, indent=2))
