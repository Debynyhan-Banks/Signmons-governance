"""Compare two committed December 21 histories with the revised timing limits.
No operator imports, approval writer, or automatic completion of missing fields.
"""
from datetime import datetime
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
import diagnostic_timing as timing
from review_controls import _reader, digest, need

HISTORY = 'e0be2ec798589fe7ce52be5050fcd03eddb48b03'
OUT = HERE/'timing_margins.json'


def stamp(s):
    t = datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')
    need(t.strftime('%Y-%m-%dT%H:%M:%SZ') == s and s.startswith('2026-12-21T'), 'STAMP')
    return (t.hour*60+t.minute)*60+t.second


def scope(plan):
    return digest({k:v for k,v in plan.items() if k != 'decision'})


def check_ids(expected, *rows):
    need(all(row['operationId'] == expected for row in rows), 'WRONG_OPERATION')


def chain(read, number, deadlines):
    need(number in (76, 77), 'HISTORY')
    day = 20 if number == 76 else 21
    plan = json.loads(read(f'{HERE.name}/TR{number}_PLAN.json'))
    ids = plan['review']['operations']
    need(len(set(ids.values())) == 4, 'REPLAY')

    def load(label, date=day, ext='json'):
        raw = read(f'APP013_P08_{label}_202612{date}.{ext}')
        return json.loads(raw) if ext == 'json' else raw.decode()

    def stage(prefix, key):
        d, r, c = [load(prefix+'_'+suffix) for suffix in ('DECISION','RESULT','LOCAL_CLOSEOUT')]
        check_ids(ids[key], d, r, c)
        need(d['scopeSha256'] == r['scopeSha256'] and r['onTime'] is True and
             c['status'] == 'LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED' and
             all(c[k] is True for k in ('workerExitConfirmed','beforePurgeEnd','rootAbsent')), 'CLOSEOUT')
        return d, r, c

    cd, cr, cc = stage(f'TR{number}', 'credential')
    rd, rr, rc = stage(f'SA1_IT1_R{number-67}', 'renewal')
    need(cr['status'] == 'VALID_THROUGH_CUTOFF' and digest(plan['credential']) == cr['scopeSha256']
         and rd['credentialProofSha256'] == digest(cr) and rd['credentialCloseoutSha256'] == digest(cc)
         and rr['decisionSha256'] == rc['decisionSha256'] == digest(rd)
         and rr['observation']['outcome'] == 'REPAIR_VERIFIED' and rd['entry'] == rr['entry'], 'BINDING')
    origin = stamp(cd['start'])
    answer, record, result, purge = map(stamp, [cd['approvedAt'],cd['approvalRecordedAt'],
                                                cr['completedAt'],cc['completedAt']])
    consent, saved, first, verified, done = map(stamp, [rd['approvedAt'],rd['approvalRecordedAt'],
        rd['entry']['first'],rr['completedAt'],rc['completedAt']])
    need(answer <= record < origin <= result <= purge < consent <= saved < first
         and first+420 <= verified <= done, 'ORDER')
    row = dict(credentialRecord=record-answer, startToCredentialResult=result-origin,
               startToCredentialPurge=purge-origin, renewalResponse=consent-purge, renewalRecord=saved-consent,
               renewalFirstToResult=verified-first, renewalPurge=done-verified, startToRenewalPurge=done-origin)
    prefix = f'SA1_BQ{number-54}_'
    def q(name, ext='json'):
        return load(prefix+name, 21, ext)
    candidate = q('FINAL_PLAN' if number == 76 else 'PLAN_CANDIDATE')
    check_ids(ids['BUILD_QUALIFY'], candidate)
    window = candidate['window']
    need(window == plan['BUILD_QUALIFY'] and candidate['resources']['targetOperationId'] == ids['BUILD'],
         'TARGET')
    start, cutoff = stamp(window['start']), stamp(window['cutoff'])
    if number == 77:
        expired = q('EXPIRED_UNEXECUTED')
        check_ids(ids['BUILD_QUALIFY'], expired)
        seen = stamp(expired['approvalFirstObservedAt'])
        need(expired['candidateSha256'] == digest(candidate) and expired['candidateScopeSha256'] == scope(candidate)
             and expired['status'] == 'BQ23_EXPIRED_UNEXECUTED' and expired['targetOperationId'] == ids['BUILD']
             and stamp(expired['launchCutoff']) == cutoff < seen
             and expired['qualificationCallsDispatchedByThisOperator'] == expired['buildCallsDispatchedByThisOperator'] == 0,
             'EXPIRED')
        row.update(qualificationObservedAfterCutoff=seen-cutoff, qualificationDispatched=False)
    else:
        approval, receipt, closed = [q(k) for k in ('APPROVAL_RECEIPT','QUALIFICATION_RECEIPT','LOCAL_CLOSEOUT')]
        check_ids(ids['BUILD_QUALIFY'], approval, receipt, closed)
        need(receipt['targetOperationId'] == ids['BUILD'] and scope(candidate) == approval['scopeSha256']
             == receipt['stageScopeSha256'] and receipt['status'] == 'BUILD_PREREQUISITES_QUALIFIED'
             and closed['rootAbsent'] is True and closed['workerExitConfirmedByTool'] is True, 'QUALIFICATION')
        seen, checked, cleared = map(stamp,[approval['approvedAt'],receipt['checkedAt'],closed['completedAt']])
        build, approved = q('BUILD_PLAN_CANDIDATE'), q('BUILD_APPROVAL_RECEIPT')
        check_ids(ids['BUILD'], build, approved)
        held = q('BUILD_HELD_UNEXECUTED', 'md')
        need(scope(build) == approved['scopeSha256'] and build['window'] == plan['BUILD']
             and ids['BUILD'] in held and 'retired without execution' in held, 'HELD')
        observed = re.findall(r'(\d\d:\d\d:\d\d) UTC', q('POLICY_VERIFICATION', 'md'))
        policy, refreshed, visible = [stamp('2026-12-21T'+x+'Z') for x in observed]
        decision, recorded = stamp(approved['approvedAt']), stamp(approved['recordedAt'])
        need(done < seen < start <= checked <= cleared and cutoff < cleared < policy < refreshed <= visible
             < decision <= recorded < stamp(build['window']['start']), 'SEQUENCE')
        row.update(qualificationDispatched=True, qualificationStartToReceipt=checked-start,
                   qualificationStartToPurge=cleared-start, qualificationPurgeToPolicyConsent=policy-cleared,
                   policyConsentToVisible=visible-policy, policyRefreshToVisible=visible-refreshed,
                   qualificationPurgeToBuildRecord=recorded-cleared, buildRecord=recorded-decision,
                   startToBuildRecord=recorded-origin)
    row.update(renewalPurgeToQualificationConsent=seen-done, startToQualificationConsent=seen-origin,
               remainingToRevisedQualificationRecord=origin+deadlines['qualificationRecordThrough']-seen,
               buildDispatched=False)
    return row


def report():
    review = timing.report()
    limits = review['deadlinesSeconds']
    need(review['reason'] == 'MEASUREMENTS_MISSING' and not review['fullWindow'], 'MEASUREMENTS')
    history = _reader(HERE.parent, HISTORY)
    rows = {f'TR{n}':chain(history,n,limits) for n in (76,77)}
    example = review['simulated']['complete']['offsetsSeconds']
    # How long can the complete qualification handoff take with the sample
    # renewal cleanup? Include all publication, response and recording delays.
    available = limits['qualificationRecordThrough'] - example['renewalPurge']
    last = example['latestBuildRecordByDurations']
    row = rows['TR76']
    # Retain the historical composite delay as one interval. No inference of
    # prompt time, publication, policy completion, or production performance.
    return dict(history=HISTORY, historicalSeconds=rows, scope='APP-013 / 3A / P08 / SA1',
                timingSourceSha256=digest((HERE/'diagnostic_timing.py').read_bytes()),
                status='HOLD', release='DISABLED', externalActionAuthorized=False,
                approvedSpendUsd=0, session=None, historicalApprovalReusable=False,
                authentication='AUTH_OUTCOME_UNKNOWN', measurements=None,
                missingBuildDurations=['buildSubmission','buildObservation','buildCleanup',
                                       'independentCleanup','buildPurge'],
                sensitivityOnlySeconds=dict(
                    sampleQualificationRecordBudget=available,
                    historicalConsentDelayBeyondSampleBudget={
                        name: values['renewalPurgeToQualificationConsent']-available
                        for name, values in rows.items()},
                    entryOnlyRecordThrough=limits['buildRecordThroughForFullEntry'],
                    sampleRecordThrough=last, samplePurgeExtraSeconds=example['buildExtraWholeSeconds']['purgeEnd'],
                    observedRecordMinusSampleLimit=row['startToBuildRecord']-last,
                    observedPurgeToRecordMinusSampleBudget=row['qualificationPurgeToBuildRecord']-
                        (last-example['qualificationPurge']),
                    sampleMaximumAfterPrompt=last-limits['buildPromptNoEarlierThan']))


def main(args):
    need(args in (['--check'], ['--report']), 'ARGS')
    raw = (json.dumps(report(), indent=2, sort_keys=True)+'\n').encode()
    if args == ['--check']:
        need(not OUT.is_symlink() and OUT.is_file() and OUT.read_bytes() == raw, 'DRIFT')
        print('Historical intervals verified. HOLD. No session.')
    else:
        sys.stdout.buffer.write(raw)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Exception:
        raise SystemExit('Timing comparison refused. HOLD.') from None
