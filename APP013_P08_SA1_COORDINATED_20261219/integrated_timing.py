"""Apply the packaged operator's original entry minute to the offline timing model."""
import diagnostic_timing as timing
from review_controls import digest, need

# Historical comparisons have different start events or incomplete stage coverage.
HISTORY = dict(credentialRecord='credentialRecord', credentialPurge='startToCredentialPurge',
               renewalResponse='renewalResponse', renewalRecord='renewalRecord',
               renewalPurge='renewalPurge', qualificationResponse='renewalPurgeToQualificationConsent',
               buildRecord='buildRecord')
PARTIAL = dict.fromkeys(('renewalPrechecks','renewalWriteResponse','renewalVerification'),
                        'renewalFirstToResult')
PARTIAL.update(qualificationWork='qualificationStartToReceipt',policyReview='policyConsentToVisible')
UNSPLIT = ('credentialPublish','renewalPublish','qualificationPublish','buildPublish',
           'qualificationRecord','qualificationCleanup','qualificationPurge','buildResponse')


def assess(values, session, terms, build):
    result = timing.model(values,session,terms,build)
    if not result['fullWindow']:
        return result
    # build_package.admission intersects build_timing.interval with [start,start+60).
    stage = build['stages']['BUILD']['secondsFromStart']
    rules = build['timing']
    start = stage['start']
    offsets = result['offsetsSeconds']
    recorded = offsets['buildRecorded']
    first = max(start,recorded+rules['decisionLead'])
    end = start+rules['entrySeconds']
    limit = min(start-rules['decisionLead'],offsets['latestBuildRecordByDurations'])
    available = max(0,end-first)
    full = available==rules['entrySeconds'] and recorded<=limit
    # A truncated slot has no admissible full-minute cleanup forecast.
    boundary = dict(operatorEntrySeconds=available,latestFullMinuteRecord=limit,recordSlack=limit-recorded)
    if not full:
        return dict(reason='FIXED_ENTRY_TRUNCATED',fullWindow=False,**boundary)
    return dict(reason='MODEL_FIT_ONLY',fullWindow=True,**boundary,
                postQualificationBudget=limit-offsets['qualificationPurge'],
                submissionExtraSeconds=offsets['buildExtraWholeSeconds']['cutoff'],
                verificationExtraSeconds=offsets['buildExtraWholeSeconds']['workEnd'],
                purgeOffset=offsets['buildPurge'])


def report(history, polling, session, terms, build):
    fields = {}
    for label, mapping in [('historicalComparison',HISTORY),('partialInterval',PARTIAL),
                           ('noSeparateInterval',dict.fromkeys(UNSPLIT)),
                           ('buildNeverDispatched',dict.fromkeys(history['missingBuildDurations']))]:
        for name, key in mapping.items():
            examples = {run:row[key] for run,row in history['historicalSeconds'].items() if key in row}
            need(name not in fields and bool(examples)==bool(key),'HISTORY')
            fields[name] = dict(category=label,historicalMetric=key,historicalSeconds=examples,
                                measuredSeconds=None)
    need(len(fields)==25 and fields.keys()==timing.EXAMPLE.keys(),'FIELDS')
    args = session,terms,build
    stop = assess(None,*args)
    need(stop['reason']=='MEASUREMENTS_MISSING' and not stop['fullWindow'],'HOLD')
    slow = polling['cases'][-1]['virtualSeconds']
    example = dict(timing.EXAMPLE,buildObservation=polling['mixedLatencyObservationSeconds'],
                   buildSubmission=slow['throughSubmission'],buildCleanup=slow['normalCleanup'],
                   independentCleanup=slow['independentCleanup'])
    fit = assess(example,*args)
    need(fit['fullWindow'] and fit['recordSlack']==120,'EXAMPLE')
    last = example['buildResponse']+fit['recordSlack']
    edges = [assess(dict(example,buildResponse=last+i),*args) for i in (0,1,60)]
    need([x['operatorEntrySeconds'] for x in edges]==[60,59,0]
         and [x['fullWindow'] for x in edges]==[True,False,False],'ENTRY')
    legacy = history['historicalSeconds']['TR76']['qualificationPurgeToBuildRecord']
    return dict(status='HOLD',observations=fields,historySha256=digest(history),
                measuredResult=stop,assumptionsOnlySeconds=example,example=fit,
                boundaryExamples=edges,priorPurgeToRecordSeconds=legacy,
                priorExcessAgainstExample=legacy-fit['postQualificationBudget'])
