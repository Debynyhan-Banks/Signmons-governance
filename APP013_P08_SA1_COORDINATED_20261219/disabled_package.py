"""Exercise the disabled package using only pinned sources and fabricated clocks."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))
import disabled_bindings as sources
import disabled_operator as worker
import first_run_timing as rule
import integrated_review as prior
from review_controls import digest, need

OUT = HERE/'disabled_package.json'


def modules():
    paths = [Path(m.__file__) for m in (sources,worker)] + [Path(__file__)]
    need(all(p.parent==HERE and p.resolve()==p for p in paths),'MODULE_PATH')
    return {p.name:digest(p.read_bytes()) for p in paths}


def package():
    binding,args = sources.bind()
    need(binding['mode']=='DISABLED_LOCAL_ONLY' and binding['operationalSourceCommit'] is None
         and binding['toolCommit'] is None and binding['budgetsSha256']==digest(rule.limits())
         and all(binding[k]==v for k,v in rule.HOLD.items()),'DISABLED')
    return dict(inputs=binding,localModules=modules(),timingUse='OFFLINE_REHEARSAL_ONLY',
                liveOperatorInstalled=False,measurementGate='MEASUREMENTS_MISSING'),args


def schedule(args, events):
    """Return modeled intervals at last entry. Publication runs inside each lead."""
    session,q,build = args
    need(tuple(row['field'] for row in events)==rule.ORDER,'ORDER')
    costs = {e['field']:e['elapsedMs'] for e in events}
    need(all(type(n) is int and n>0 and n%1000==0 for n in costs.values()),'FIXTURE_SECONDS')
    values = {k:v//1000 for k,v in costs.items()}
    fit = rule.forecast(values,args)
    need(fit['fullWindow'],'FORECAST')
    times = fit['offsets']
    stage = build['stages']['BUILD']['secondsFromStart']
    entry = build['timing']['entrySeconds']-1
    starts = {
        'credentialPurge':0,
        'renewalPrechecks':times['renewalLast'],
        'renewalVerification':times['writeOffset']+values['renewalWriteResponse']
                              +session['renewal']['settleSeconds'],
        'qualificationWork':times['qualificationStart']+entry,
        'qualificationPurge':times['qualificationPurge']-values['qualificationPurge'],
        'buildResponse':times['buildPrompt'],
        'buildSubmission':stage['start']+entry,
        'buildPurge':times['buildPurgeStart']}
    # No free idle intervals. Only the modeled barriers can move the clock.
    end = -session['credential']['lead']-values['credentialRecord']
    windows = {}
    for field in rule.ORDER:
        start = starts.get(field,end)
        need(start>=end,'OVERLAP')
        windows[field] = (start,start+values[field])
        end = windows[field][1]
    for field,limit in [('credentialPurge','credentialPurge'),('renewalRecord','renewalRecorded'),
                        ('renewalPurge','renewalPurge'),('qualificationPurge','qualificationPurge'),
                        ('buildRecord','buildRecorded'),('buildObservation','buildWorkEnd'),
                        ('buildCleanup','buildCleanup'),('independentCleanup','independentCleanup'),
                        ('buildPurge','buildPurge')]:
        need(windows[field][1]==times[limit],'TIMELINE')
    need(windows['qualificationPurge'][0]>times['qualificationStart']+q['stageOffsets']['cutoff']
         and windows['buildPurge'][0]>stage['cutoff'] and end<stage['purgeEnd'],'PURGE')
    return windows


def drive(args, identity, name, events, windows, pending=None):
    """Only synthetic whole-second fixture schedules enter this wrapper."""
    need(name.startswith('synthetic-'+identity+'-'),'FIXTURE_PACKAGE')
    need(pending is None or pending in rule.ORDER,'UNKNOWN_PENDING_FIELD')
    expected = schedule(args,events)
    need(windows==expected,'UNACCOUNTED_TIME')
    op = worker.Operator(args,identity,name)
    active = 0
    for i,row in enumerate(events):
        key = rule.ORDER[i]
        start,end = windows[key]
        need(op.begin(key,active,active),'BEGIN')
        if key==pending:
            expired = active+rule.LIMITS[key]*1000+1
            need(not op.tick(expired,expired),'PENDING_TIMEOUT')
            need(not op.finish(row,expired,expired),'LATE_COMPLETION')
            break
        midpoint = active+(end-start)*500
        need(op.tick(midpoint,midpoint),'TICK')
        active += (end-start)*1000
        if not op.finish(row,active,active):
            break
    summary = op.summary()
    need(summary['packageSha256']==identity and all(summary[k]==v for k,v in rule.HOLD.items()),'AUTHORITY')
    return summary


def report():
    spec,args = package()
    identity = digest(spec)
    # Rebuild the source and rerun the prior isolated Build and native checks.
    rehearsal = prior.rehearse()
    need(prior.encoded(rehearsal)==prior.OUT.read_bytes()
         and rehearsal['reviewSha256']==spec['inputs']['reviewSha256'],'INTEGRATION')
    proof = rehearsal['proof']
    slow = proof['syntheticBuild'][-1]
    need(slow['case']=='capsLast' and slow['proofStatus']=='BUILT'
         and slow['entryOffset']==59 and slow['residuals']==0
         and proof['privateRootPurged'] is True and proof['providerCalls']==0,'BUILD')
    costs = slow['virtualSeconds']
    changes = {field:costs[k]*1000 for field,k in (
        ('buildSubmission','throughSubmission'),('buildObservation','observation'),
        ('buildCleanup','normalCleanup'),('independentCleanup','independentCleanup'))}
    prefix = 'synthetic-'+identity+'-'
    results = {}
    for label,override in [('allLimits',{}),('projectedBuild',changes)]:
        name = prefix+label
        rows = rule.fixture_events(name,override)
        windows = schedule(args,rows)
        result = drive(args,identity,name,rows,windows)
        need(result['reason']=='SYNTHETIC_COMPLETE' and result['completedFields']==25,'INCOMPLETE')
        results[label] = dict(result=result,intervalsSeconds=windows)
    refusals = {}
    for key in ('credentialPublish','renewalWriteResponse','qualificationWork','policyReview',
                'buildSubmission','buildObservation','buildCleanup','independentCleanup','buildPurge'):
        name = prefix+'timeout-'+key
        rows = rule.fixture_events(name)
        stopped = drive(args,identity,name,rows,schedule(args,rows),pending=key)
        need(stopped['reason']=='TIMEOUT' and stopped['stopped'] and stopped['cleanupStillRequired']
             and stopped['completedFields']==rule.ORDER.index(key),'STOP')
        refusals[key] = stopped['reason']
    # No authorization or cleanup can be inferred from a successful time check.
    for key in ('renewalVerification','policyReview','buildObservation','independentCleanup','buildPurge'):
        name = prefix+'missing-'+key
        rows = rule.fixture_events(name)
        i = rule.ORDER.index(key)
        rows[i]['simulatedChecks'].clear()
        stopped = drive(args,identity,name,rows,schedule(args,rows))
        need(stopped['reason']=='PREFIX_REFUSED' and stopped['stopped']
             and stopped['cleanupStillRequired'] and stopped['completedFields']==i,'UNCERTAIN')
        refusals['missing-'+key] = stopped['reason']
    final,latest = package()
    need(digest(final)==identity and digest(latest)==digest(args),'INPUT_DRIFT')
    return dict(rule.HOLD,package=spec,packageSha256=identity,projectedProofSha256=digest(proof),
                nativeFixtureTests=proof['syntheticNative']['nativeTests'],simulations=results,
                projectedBuildFields=list(changes),sameQualificationTimeline=False,
                refused=refusals,providerCleanupVerified=False)


def main(args):
    need(args in (['--check'],['--review']) and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode,'OFFLINE_ONLY')
    raw = prior.encoded(report())
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('Disabled package verified offline. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
