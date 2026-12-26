"""Read-only binding of the disabled rehearsal to committed inputs and detached bytes."""
import json
import sys

from review_controls import APP, HERE, R11, SA1, _reader, digest, need

GOVERNANCE = 'cc49474af4edc2606fcd235dea47c5f81bfe402c'
BACKEND = 'b127e25ae42586da33ac0c5600edb32e1e34499c'
ROOT = HERE.parent.parent/'signmons-backend-r08-recovery'
RECEIPTS = ('first_run_results.json', 'integrated_review.json', 'polling_results.json')
SOURCES = (
    'first_run_timing.py', 'integrated_review.py', 'integrated_timing.py', 'review_controls.py',
    'diagnostic_timing.py', 'decision_timing.py', 'assess_handoff.py', 'timing_margins.py',
    'operational_proposal.py', 'verify_diagnostic.py', 'auth_diagnostic.py',
    'poll_rehearsal.py', 'poll_worker.py', 'advance_review.py', 'handoff_worker.py',
    'build_package.py', 'build_timing.py', 'qualification_timing.py', 'qualification_24.py',
    'qualification_integration.py', 'on_demand_78.py',
    'build_package.json', 'qualification_terms.json', 'qualification_session.json',
    'TR78_REVIEW.json', 'advance_review.json', 'operational_proposal.json', 'timing_margins.json',
    'diagnostic_results.json', 'auth_diagnostic_results.json', 'handoff_samples.json',
)


def verify_evidence(rule, args, first, integrated, polling):
    record = integrated['review']
    proof = integrated['proof']
    need(digest(record)==integrated['reviewSha256']==first['reviewSha256']==rule.REVIEW
         and record['backendReview']==first['backendReview']==polling['backend']
         and record['projectionSha256']==polling['projectionSha256'], 'REVIEW_LINK')
    need(proof['sameProjection'] is proof['privateRootPurged'] is True
         and proof['providerCleanupVerified'] is False and proof['providerCalls']==0
         and proof['syntheticBuild']==polling['cases']
         and proof['syntheticNative']['manifestSha256']==record['descriptors']['authentication']['runtimeSha256'],
         'PROOF_LINK')
    need(digest(args[0])==record['historicalSessionSha256']
         and all(digest(arg)==record['descriptorSha256'][key]
                 for arg,key in zip(args[1:], ('qualification','build'), strict=True)), 'ARGUMENTS')
    need(first['adopted'] is False and first['measurementGate']=='MEASUREMENTS_MISSING'
         and all(first[k]==v for k,v in rule.HOLD.items())
         and first['budgets']==rule.limits() and first['order']==list(rule.ORDER)
         and digest(first['fixturePrerequisites'])==digest(rule.REQUIRED)
         and digest(first['allCapsForecast'])==digest(rule.forecast(rule.LIMITS,args)), 'TIMING_RULE')


def bind():
    """Return a deterministic local review and the timing calculator's private inputs."""
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode, 'ISOLATION')
    gov = _reader(HERE.parent,GOVERNANCE)
    files = {name:gov(HERE.name+'/'+name) for name in (*SOURCES,*RECEIPTS)}
    governance = {HERE.name+'/'+k:digest(v) for k,v in files.items()}
    for suffix in ('EXECUTION_PACKAGE_20261221.json','OPERATOR_TEMPLATE_20261221.py.txt',
                   'CLOSEOUT_20261221.py.txt','PREDECESSOR_20261221.json'):
        governance[R11+suffix] = digest(gov(R11+suffix))
    first, integrated, polling = (json.loads(files[name]) for name in RECEIPTS)
    need(first['ruleSha256']==digest(files['first_run_timing.py'])
         and polling['workerSha256']==digest(files['poll_worker.py']), 'REVIEWERS')

    import first_run_timing as rule
    check = rule.integrated
    backend = _reader(ROOT,BACKEND)
    need(check.ROOT==ROOT and check.poll.BACKEND==polling['backend'], 'BACKEND')
    paths = {check.auth.PREFIX+n for n in check.auth.FILES}
    paths.update(check.poll.POLL+n for n in ('poll_projection.py','poll_projection.json','poll_cases.py'))
    paths.update(APP+'p08-sa1-diagnostic-review-20261225/'+n for n in
                 ('application.py','native.py','review_lib.py','verify.py','review.json'))
    paths.update(('src/auth/auth-diagnostic.ts','src/auth/request-auth.guard.ts',
                  'src/common/context/request-context.ts','package.json','package-lock.json',
                  APP+'p08-native-entry-local-20261101/source/transports.mjs'))
    actual = {name:digest(backend(name)) for name in sorted(paths)}

    args = rule.inputs()
    verify_evidence(rule,args,first,integrated,polling)
    # Recreate the projected bytes in memory only. Never import a projected runner.
    import poll_projection as projection
    need(projection.HERE==ROOT/check.poll.POLL, 'PROJECTION_PATH')
    changes,meta = projection.project(projection.verify.project())
    pins = {k:digest(v) for k,v in changes.items()}
    need(projection.dump(meta)==backend(check.poll.POLL+'poll_projection.json')
         and pins==meta['candidateSha256'] and digest(pins)==polling['projectionSha256'], 'PROJECTION')
    record = integrated['review']
    bundle = record['descriptors']
    sources = bundle['renewal']['sourceFiles']
    deps = {APP+k:v for k,v in bundle['build']['dependencies'].items()}
    for name in sorted(set(sources)|set(deps)|set(pins)):
        actual[name] = digest(backend(name))
    need(all(actual[k]!=v for k,v in pins.items()) and len(pins)==14
         and all(pins.get(k,actual[k])==v for group in (sources,deps) for k,v in group.items())
         and len(set(sources)&set(pins))==5 and len(set(deps)&set(pins))==2, 'SOURCE_MAP')
    need(json.loads(backend(SA1+'release-binding.json'))==dict(status='DISABLED',version=1), 'RELEASE')
    return dict(rule.HOLD,mode='DISABLED_LOCAL_ONLY',governanceBase=GOVERNANCE,backendBase=BACKEND,
                backendReview=record['backendReview'],reviewSha256=rule.REVIEW,
                descriptorSha256=record['descriptorSha256'],projectionSha256=digest(pins),
                budgetsSha256=digest(first['budgets']),
                evidenceSha256=digest({n:digest(files[n]) for n in RECEIPTS}),
                governancePins=governance,backendPins=actual,projectedPins=pins,
                operationalSourceCommit=None,toolCommit=None),args
