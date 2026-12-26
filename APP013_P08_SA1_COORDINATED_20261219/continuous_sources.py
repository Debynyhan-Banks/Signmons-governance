"""Compare pinned local runners to the detached proof. Never load a historical operator."""
import json
import sys

from review_controls import APP, HERE, PRIOR, R11, SA1, _reader, digest, need

GOVERNANCE = '697d08717cf0628699f165a88eb38fc70c6d4186'
BACKEND = 'b127e25ae42586da33ac0c5600edb32e1e34499c'
ROOT = HERE.parent.parent/'signmons-backend-r08-recovery'
RECORD = 'c3a6c82f37594db9cd796be3e86d99324c3670466e0c2aa30ac44c433989352c'
PREFIX = HERE.name+'/'
HISTORY = (
    PREFIX+'on_demand_78.py', PREFIX+'qualification_24.py',
    'APP013_P08_TR75_OPERATOR_TEMPLATE_20261220.py.txt', 'APP013_P08_TR75_CLOSEOUT_20261220.py.txt',
    R11+'OPERATOR_TEMPLATE_20261221.py.txt', R11+'CLOSEOUT_20261221.py.txt',
    'APP013_P08_SA1_BQ24_OPERATOR_TEMPLATE_20261221.py.txt',
    'APP013_P08_SA1_BQ24_CLOSEOUT_TEMPLATE_20261221.py.txt',
    'APP013_P08_SA1_BQ22_BUILD_OPERATOR_TEMPLATE_20261221.py.txt',
    'APP013_P08_SA1_BQ22_BUILD_LOCAL_CLOSEOUT_TEMPLATE_20261221.py.txt',
)


def _compare(expected, actual, projection):
    need(all(k in actual and projection.get(k,actual[k])==v for k,v in expected.items()), 'PATH_LINK')
    delta = sorted(k for k,v in expected.items() if v!=actual[k])
    return dict(matched=len(expected)-len(delta), mismatched=len(delta), mismatchedPaths=delta)


def _paths(binding, review, backend):
    actual = {k:digest(backend(k)) for k in binding['backendPins']}
    pins = binding['projectedPins']
    need(binding['backendBase']==BACKEND and actual==binding['backendPins']
         and digest(pins)==binding['projectionSha256']==review['projectionSha256']
         and len(pins)==14 and all(k in actual and v!=actual[k] for k,v in pins.items()),'PATH_DRIFT')
    manifest = SA1+'source-manifest.json'
    source = json.loads(backend(manifest))
    runners = {SA1+k:v for k,v in source['files'].items()}
    runners.update({APP+k:v for k,v in source['reuse'].items()})
    need(all(actual[k]==v for k,v in runners.items()) and
         digest(json.loads(backend(SA1+'release-binding.json')))==digest(dict(status='DISABLED',version=1)),
         'LOCAL_MANIFEST')
    d = review['descriptors']
    iam,q,build = d['renewal'],d['qualification'],d['build']
    need(review['operationalSourceCommit'] is iam['sourceCommit'] is iam['operatorSha256']
         is iam['closeoutSha256'] is q['toolCommit'] is build['toolCommit'] is None
         and review['historicalApprovalReusable'] is False
         and q['sourceManifest']==build['sourceManifest']==pins[manifest],'OPERATIONAL_BINDING')
    renewal = _compare(iam['sourceFiles'],actual,pins)
    deps = _compare({APP+k:v for k,v in build['dependencies'].items()},actual,pins)
    need((renewal['matched'],renewal['mismatched'],deps['matched'],deps['mismatched'])==(26,5,0,2),
         'SOURCE_COUNTS')
    paths = {SA1+k for k in ('launch.py','transport.py','qualification.py','release-binding.json')}
    paths.update(pins)
    return dict(renewalSources=renewal, buildDependencies=deps,
                runnerPaths={k:dict(committedSha256=actual[k],candidateSha256=pins.get(k,actual[k]))
                             for k in sorted(paths)}, backendPathsChecked=len(actual),
                sourceManifest=dict(path=manifest,committedSha256=actual[manifest],
                                    projectedSha256=pins[manifest],matches=False))


def _timeline(pkg, record, proof, args):
    identity = record['packageSha256']
    rule = pkg.rule
    need(digest(args)==pkg.worker.INPUTS and pkg.worker._rules_match()
         and digest(proof)==record['projectedProofSha256']
         and record['sameQualificationTimeline'] is record['providerCleanupVerified'] is False
         and digest({k:record[k] for k in rule.HOLD})==digest(rule.HOLD),'INPUTS')
    slow = proof['syntheticBuild'][-1]
    need(slow['case']=='capsLast' and slow['proofStatus']=='BUILT' and slow['entryOffset']==59
         and slow['residuals']==0 and proof['privateRootPurged'] is True and proof['providerCalls']==0,
         'BUILD_PROOF')
    changes = {field:slow['virtualSeconds'][metric]*1000 for field,metric in (
        ('buildSubmission','throughSubmission'),('buildObservation','observation'),
        ('buildCleanup','normalCleanup'),('independentCleanup','independentCleanup'))}
    name = 'synthetic-'+identity+'-projectedBuild'
    events = rule.fixture_events(name,changes)
    saved = record['simulations']['projectedBuild']
    expected = dict(rule.HOLD,reason='SYNTHETIC_COMPLETE',stopped=False,completedFields=25,
                    pendingField=None,packageSha256=identity,fixture=name,cleanupStillRequired=False,
                    stopForward=True,transcriptSha256=digest([pkg.worker.RULE,identity,name,events]))
    need(record['projectedBuildFields']==list(changes) and digest(saved['result'])==digest(expected)
         and digest(saved['intervalsSeconds'])==digest(pkg.schedule(args,events)),'SIMULATION')
    return saved['intervalsSeconds']


def audit():
    """Return public comparisons and the original private inputs and synthetic intervals."""
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode,'ISOLATION')
    gov = _reader(HERE.parent,GOVERNANCE)
    raw = gov(PREFIX+'disabled_package.json')
    need(digest(raw)==RECORD,'RECORD')
    record = json.loads(raw)
    spec = record['package']
    binding = spec['inputs']
    modules = {PREFIX+k:v for k,v in spec['localModules'].items()}
    need(all(digest(gov(k))==v for k,v in (binding['governancePins']|modules).items()),'MODULE_DRIFT')
    integrated = json.loads(gov(PREFIX+'integrated_review.json'))
    review = integrated['review']
    historical = {k:digest(gov(k)) for k in HISTORY}
    need(json.loads(gov(PREFIX+'TR78_REVIEW.json'))['sourceCommit']==PRIOR
         and all(digest(gov(PREFIX+k))==v for k,v in review['historicalSourceLocks'].items()),'HISTORY')
    comparisons = _paths(binding,review,_reader(ROOT,BACKEND))

    import disabled_package as pkg
    current,args = pkg.package()
    need(digest(current)==digest(spec)==record['packageSha256']
         and digest(review)==binding['reviewSha256'],'PACKAGE')
    windows = _timeline(pkg,record,integrated['proof'],args)
    return dict(pkg.rule.HOLD,**comparisons,governanceBase=GOVERNANCE,backendBase=BACKEND,
                packageSha256=digest(spec),recordSha256=RECORD,projectionSha256=binding['projectionSha256'],
                intervalsSha256=digest(windows),historicalSources=historical,historicalBackend=PRIOR,
                historicalApprovalReusable=False,operationalSourceCommit=None,toolCommit=None,
                operatorSha256=None,liveOperatorInstalled=False,
                activationGaps=['PROJECTED_FILES_NOT_INSTALLED','RELEASE_DISABLED',
                                'NO_BOUND_TOOL_OR_OPERATOR','MEASUREMENTS_MISSING',
                                'NO_CONNECTED_AUTHORITY']),args,windows
