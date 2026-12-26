"""Detached first-run timing review. No live input, decision, clock or dispatch."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
import integrated_review as integrated
import integrated_timing as fixed
from review_controls import _reader, digest, need

BASE = 'ddedb68024237ad971e54dd54e6485ff91e18bcb'
REVIEW = '2ac5cbd17dd4d6ee2ee2dcb3000d4e62a4f7de115c2c9f5eb0eab63ecbfcf857'
OUT = HERE/'first_run_results.json'
# Explicit chronology. These are proposed stop budgets in whole seconds.
# A response includes delivery and review. Publication overlaps the lead time.
LIMITS = dict(
    credentialRecord=120, credentialPublish=119, credentialPurge=239,
    renewalResponse=120, renewalRecord=120, renewalPublish=119,
    renewalPrechecks=150, renewalWriteResponse=10, renewalVerification=60, renewalPurge=60,
    qualificationResponse=180, qualificationRecord=120, qualificationPublish=119,
    qualificationWork=840, qualificationCleanup=120, qualificationPurge=60,
    policyReview=180, buildResponse=120, buildRecord=120, buildPublish=119,
    buildSubmission=1100, buildObservation=1500, buildCleanup=360,
    independentCleanup=360, buildPurge=60)
ORDER = tuple(LIMITS)
HANDOFF = tuple(k for k in ORDER if k.endswith(('Record','Publish','Response'))
                and k!='renewalWriteResponse') + ('policyReview',)
HOLD = dict(status='HOLD',release='DISABLED',externalActionAuthorized=False,session=None,
            decision=None,approvedSpendUsd=0,providerCalls=0,automaticRetryAllowed=False,
            liveMeasurements=None,authentication='AUTH_OUTCOME_UNKNOWN')


def inputs():
    read = _reader(HERE.parent,BASE)
    def local(name):
        return read(HERE.name+'/'+name)
    for name in ('integrated_review.py','integrated_timing.py','diagnostic_timing.py',
                 'build_package.py','qualification_timing.py','build_timing.py',
                 'qualification_integration.py','qualification_24.py','on_demand_78.py','review_controls.py','assess_handoff.py'):
        local(name)
    read('APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt')
    saved = json.loads(local('integrated_review.json'))
    record,_,_,_,_,_,poll = integrated.assemble()
    need(digest(record)==saved['reviewSha256']==REVIEW and saved['review']==record
         and record['status']=='HOLD' and record['operationalSourceCommit'] is None,'REVIEW')
    evidence = record['timingEvidence']
    need(evidence['measuredResult']['reason']=='MEASUREMENTS_MISSING'
         and set(ORDER)==evidence['observations'].keys() and len(ORDER)==25
         and all(row['measuredSeconds'] is None for row in evidence['observations'].values()),'EVIDENCE')
    bundle = record['descriptors']
    session = json.loads(local('qualification_session.json'))
    q,build = bundle['qualification'],bundle['build']
    need(digest(session)==record['historicalSessionSha256']
         and build['timing']['submissionReserve']==1000 and build['timing']['entrySeconds']==60
         and build['cleanupReserve']==dict(cli=12,https=28,cache=1)
         and q['stageOffsets']['workEnd']==900 and q['stageOffsets']['purgeEnd']==1080
         and session['renewal']['settleSeconds']==420
         and poll['mixedLatencyObservationSeconds']==1396,'SOURCE')
    return session,q,build


def forecast(values, args):
    """A model fit never changes HOLD. The original measurement gate is separate."""
    result = fixed.assess(values,*args)
    if not result['fullWindow']:
        return result
    offsets = fixed.timing.model(values,*args)['offsetsSeconds']
    # Prevent counting slack independently in consecutive phases.
    stage = args[2]['stages']['BUILD']['secondsFromStart']
    # Only publish recording margins for the enforceable fixed minute.
    offsets.pop('latestBuildRecordByDurations')
    offsets.pop('buildRecordSlack')
    slack = offsets['buildExtraWholeSeconds']
    need(min(slack.values())>=0 and offsets['buildPurge']<stage['purgeEnd'],'RESERVE')
    return dict(result,renewalRecordSlack=args[0]['renewal']['relativeSeconds']['recordFullThrough']
                -offsets['renewalRecorded'],
                qualificationRecordSlack=args[1]['latestRecording']-offsets['renewalPurge']
                -values['qualificationResponse']-values['qualificationRecord'],
                remainingWholeSeconds=slack,offsets=offsets)


def limits():
    need(tuple(LIMITS)==ORDER and fixed.timing.valid(LIMITS),'INVALID_BUDGET')
    # Independent of any observed prefix. Success-path fixture costs are too
    # small for cleanup. Reserve both entire 360s windows and the 60s tail.
    minimum = dict(renewalPrechecks=2*8+2*30+5*10,renewalWriteResponse=10,
                   renewalVerification=3*10+8,buildSubmission=1000,
                   buildObservation=1336+10+10+40,buildCleanup=360,
                   independentCleanup=360,buildPurge=60)
    need(all(LIMITS[k]>=v for k,v in minimum.items()),'UNDER_RESERVED')
    return {k:dict(stopSeconds=LIMITS[k],kind='HANDOFF_STOP' if k in HANDOFF else 'WORK_RESERVE',
                   sourceAllowanceSeconds=minimum.get(k)) for k in ORDER}


# Fixture prerequisites refer to existing evidence checks. Never infer a
# successful result or identity from an elapsed interval.
REQUIRED = dict(
    credentialRecord=('separateDecision','attendanceThroughCleanup','noOverlap'),
    credentialPurge=('credentialCoverage','workerExited','rootAbsent'),
    renewalRecord=('separateDecision','noOverlap'),
    renewalPrechecks=('predecessorMatches','roleUnchanged','policyFresh'),
    renewalWriteResponse=('writeAcknowledged',),
    renewalVerification=('settleComplete','deltaVerified','permissionsVerified'),
    renewalPurge=('workerExited','rootAbsent'),
    qualificationRecord=('separateDecision','noOverlap'),
    qualificationWork=('targetMatches','qualified','coverageThroughPurge'),
    qualificationCleanup=('workerExited','noResiduals'),
    qualificationPurge=('rootAbsent',),
    policyReview=('separateDecision','visibility','cleanupAccess','noOverlap'),
    buildRecord=('separateDecision','costReviewed','noOverlap'),
    buildSubmission=('coverageBeyondPurge','ownerPermissions','ownedSubmission'),
    buildObservation=('terminalSuccess','sourceVerified','registryVerified'),
    buildCleanup=('ownedChangesAbsent','workerExited'),
    independentCleanup=('independentReadback','noResiduals','workerExited'),
    buildPurge=('rootAbsent',))


def seal(index, elapsed_ms, previous, fixture):
    # Fixture correlation only. This is neither a signature nor an approval.
    return dict(kind='SYNTHETIC_ONLY',review=REVIEW,fixture=fixture,field=ORDER[index],
                elapsedMs=elapsed_ms,previous=previous,outcome='FIXTURE_VERIFIED',
                simulatedChecks=dict.fromkeys(REQUIRED.get(ORDER[index],()),True))


def replay(args, events, through, fixture):
    """Re-evaluate the remaining full path after every contiguous fixture event.

    No real receipts are accepted. Each elapsed interval covers its entire
    defined phase including local overhead. The model retains entry waits,
    propagation and the earliest purge barrier separately.
    """
    def stop(reason,field=None):
        return dict(HOLD,reason=reason,field=field,stopForward=True,cleanupStillRequired=True)
    if tuple(LIMITS)!=ORDER or not fixed.timing.valid(LIMITS):
        return stop('INVALID_BUDGET')
    if type(through) is not int or not 0<=through<=len(ORDER) or type(events) is not list or len(events)!=through:
        return stop('INCOMPLETE_PREFIX')
    if type(fixture) is not str or not fixture.startswith('synthetic-') or not fixture[10:]:
        return stop('FIXTURE')
    values = LIMITS.copy()
    elapsed = {}
    prior = REVIEW
    fit = forecast(values,args)
    if not fit['fullWindow']:
        return stop(fit['reason'])
    for i,event in enumerate(events):
        key = ORDER[i]
        if type(event) is not dict:
            return stop('INVALID_EVENT',key)
        ms = event.get('elapsedMs')
        if type(ms) is not int or ms<=0:
            return stop('INVALID_INTERVAL',key)
        checks = event.get('simulatedChecks')
        if (type(checks) is not dict or any(v is not True for v in checks.values())
                or event!=seal(i,ms,prior,fixture)):
            return stop('UNVERIFIED_EVENT',key)
        seconds = (ms+999)//1000
        if seconds>LIMITS[key]:
            return stop('BUDGET_EXCEEDED',key)
        # An entry minute must elapse before credential purge. A shorter
        # actual path cannot erase the last-entry forecast or submit reserve.
        if key=='credentialPurge' and ms<60000:
            return stop('EARLY_PURGE',key)
        elapsed[key] = ms
        values[key] = seconds
        if key=='credentialPurge':
            values[key] = max(seconds,fit['offsets']['credentialWorkEnd']+1)
        prior = digest(event)
        fit = forecast(values,args)
        if not fit['fullWindow']:
            return stop(fit['reason'],key)
    return dict(HOLD,reason='SYNTHETIC_FIT_ONLY',syntheticElapsedMs=elapsed,
                remainingFields=list(ORDER[through:]),projection=fit,stopForward=True)


def fixture_events(name,changes=None):
    rows = []
    for i,key in enumerate(ORDER):
        ms = (changes or {}).get(key,LIMITS[key]*1000)
        rows.append(seal(i,ms,digest(rows[-1]) if rows else REVIEW,name))
    return rows


def report():
    args = inputs()
    budget = limits()
    initial = replay(args,[],0,'synthetic-empty')
    need(initial['reason']=='SYNTHETIC_FIT_ONLY','BUDGET')
    slow = fixture_events('synthetic-caps')
    for n in range(1,len(ORDER)+1):
        result = replay(args,slow[:n],n,'synthetic-caps')
        need(result['reason']=='SYNTHETIC_FIT_ONLY' and result['projection']==initial['projection'],'PREFIX')
    failures = {}
    for i,key in enumerate(ORDER):
        rows = fixture_events('synthetic-over',{key:LIMITS[key]*1000+1})
        refused = replay(args,rows[:i+1],i+1,'synthetic-over')
        need(refused['reason']=='BUDGET_EXCEEDED' and refused['field']==key,'BOUNDARY')
        failures[key] = refused['reason']
    partial = fixture_events('synthetic-partial',{'credentialPurge':60000,'renewalRecord':57001})
    checkpoint = replay(args,partial[:5],5,'synthetic-partial')
    need(checkpoint['reason']=='SYNTHETIC_FIT_ONLY','PARTIAL')
    return dict(HOLD,scope='APP-013 / 3A / P08 / SA1',governanceBase=BASE,
                backendReview=integrated.poll.BACKEND,reviewSha256=REVIEW,
                ruleSha256=digest(Path(__file__).read_bytes()),mode='OFFLINE_PROPOSAL_ONLY',
                measurementGate='MEASUREMENTS_MISSING',adopted=False,
                budgets=budget,order=list(ORDER),fixturePrerequisites=REQUIRED,
                allCapsForecast=initial['projection'],
                prefixesChecked=len(ORDER)+1,oneMillisecondOver=failures,
                syntheticPartialExample=checkpoint)


def main(args):
    need(args in (['--check'],['--review']),'OFFLINE_ONLY')
    raw = integrated.encoded(report())
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('First-run timing proposal verified offline. HOLD. No live measurements.')


if __name__=='__main__':
    main(sys.argv[1:])
