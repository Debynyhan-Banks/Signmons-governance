"""One-use attended activation review. No inputs for a session, key, approval or action."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))

import reviewed_sources as sources
import activation_recovery as recovery
import activation_timing as timing
import operational_access as access
import integrated_access as adapter
from operational_access import a, supervisor, digest, need, _reader

BASE = '6e276b3f865b995dda3cc6dfd8215e1cf09e19d0'
PRIOR = 'e3dd12d1d05b486fa45ad403c7b777c801e7c1f9553841d575cfde007f3f8b4b'
OUTPUT = HERE/'activation_results.json'
FILES = ('activation_package.py','activation_timing.py','activation_recovery.py')
ORDER = ('credential','renewal','BUILD_QUALIFY','policy','BUILD')
MODES = (('forward','purge'),('forward','purge'),('forward','purge'),
         ('forward',),('forward','closeout','purge'))
FINAL = (('RESULT','PURGE'),('RESULT','PURGE'),('RESULT','PURGE','RECEIPT'),
         ('RESULT',),('RESULT','INDEPENDENT','PURGE'))
ROUTES = ('DISABLED_CREDENTIAL','DISABLED_RENEWAL','NATIVE_INSPECTION_ONLY',
          'HUMAN_OBSERVATION_REQUIRED','NATIVE_INSPECTION_ONLY')


def handoff_limits(stages,policy_to_record,primary_to_closeout):
    """Latest whole seconds given total handoff delays. Never assert a measured duration."""
    p,b = stages['policy'],stages['BUILD']
    need(all(type(n) is int and n>0 for n in (policy_to_record,primary_to_closeout)),'DURATION')
    # Policy result publication, separate human approval and record preparation
    # share the first delay. Supervisor capture, sealing and entry share the second.
    last_policy = min(p['lastSuccess'],b['latestRecord']-policy_to_record)
    last_primary = min(b['normalEndExclusive']-1,b['closeoutStopExclusive']-1-primary_to_closeout)
    return dict(lastPolicyFinish=last_policy,lastPrimaryFinish=last_primary,
                policySecondsFromLatestEntry=last_policy-p['latestStart'],
                primarySecondsFromLatestEntry=last_primary-(b['entryStopExclusive']-1),
                policyToRecordSeconds=policy_to_record,primaryToCloseoutSeconds=primary_to_closeout)


def inventories(files,required):
    seen,rows = {},{}
    need(set(files)==set(ORDER)-{'policy'},'SDK_STAGES')
    for stage,entries in files.items():
        need(required<=entries.keys(),'SDK_EXECUTABLE')
        for path,pin in entries.items():
            need(Path(path).is_absolute() and seen.setdefault(path,pin)==pin,'SDK_CONFLICT')
        rows[stage] = dict(files=len(entries),sha256=digest(entries))
    return dict(stages=rows,distinctPaths=len(seen),publishedOnly=True,installedVerified=False)


def controls(plans,summary,clock,interrupt):
    writer = supervisor.writer
    need(a.ORDER==ORDER==tuple(summary['decisionOrder'])==tuple(interrupt['stageOrder'])
         and set(clock['stages'])==set(ORDER) and tuple(supervisor.worker.MODES)==ORDER
         and writer.TRIPLE==('DECISION','APPROVAL','RESPONSE'),'ORDER')
    for report in (summary,clock,interrupt):
        need(report['status']=='HOLD' and report['externalActionAuthorized'] is False,'HOLD')
    need(summary['session'] is None and summary['approvedSpendUsd']==0
         and summary['liveOperatorInstalled'] is False and clock['actualDurationsKnown'] is False
         and all(interrupt[k] is False for k in ('automaticRetry','forwardReplay','cleanupReplay',
             'automaticRollback','automaticProgression')),'NO_AUTHORITY')
    f = {name:plans[name]['forward'] for name in ORDER if name!='policy'}
    limits = {name:f[name]['limits'] for name in ('credential',*a.NATIVE)}
    limits['renewal'] = {k:f['renewal'][k] for k in ('ownerCliCalls','directHttps','policyWrites',
                                                  'roleWrites','serviceAccountTokens','settleSeconds')}
    limits['policy'] = dict(readOnly=True,permission='serviceusage.services.use',
                            requirements=f['BUILD']['policy']['requirements'])
    need(f['BUILD']['proposedAllowanceUsd']==1 and f['BUILD']['policy']['verified'] is None
         and f['renewal']['settleSeconds']==420 and all(
            f[k]['nativeInputs']['limits']==limits[k] for k in a.NATIVE),'LIMITS')
    gates = []
    for i,name in enumerate(ORDER):
        review = summary['reviews'][name]
        markers = ['FORWARD']
        if name=='BUILD':
            markers.extend(('BUILD_CLOSEOUT.ready','BUILD_CLOSEOUT'))
        if name!='policy':
            markers.extend(('PURGE.ready','PURGE'))
        need(supervisor.worker.MODES[name]==MODES[i] and writer.FINAL[name]==FINAL[i]
             and interrupt['stages'][name]['markers']==markers,'PHASE_ORDER')
        gates.append(dict(stage=name,requestSha256=review['requestSha256'],required=review['requiredEvidence'],
            action=a.ACTIONS[name],oneUse=True,retry=False,approval=None,decision=None,
            priorStage=ORDER[i-1] if i else None,decisionGroup=list(writer.TRIPLE),
            completionGroup=list(FINAL[i]),modes=list(MODES[i]),route=ROUTES[i],limits=limits[name],
            proposedAllowanceUsd=1 if name=='BUILD' else 0,dispatchAvailable=False))
    return gates


def policy_review(read,build,transport):
    policy = 'APP013_P08_SA1_BQ22_POLICY_VERIFICATION_20261221.md'
    terms = read(HERE.name+'/integrated_review.json')
    need(digest(terms)==adapter.TERMS and digest(read(policy))==adapter.POLICY,'POLICY_SOURCE')
    d = json.loads(terms)['review']['descriptors']
    need(d['policy']==build['policy'] and d['build']['principal']==build['principal']
         and d['build']['ownerPermissions']==build['ownerPermissions']==transport.PERMISSIONS
         and d['build']['proposedRoles']==build['roles'],'POLICY_TERMS')
    return dict(procedureSha256=adapter.POLICY,termsSha256=digest(terms),
                priorObservationReusable=False,principal=build['principal'],
                resource='//cloudresourcemanager.googleapis.com/projects/signmons',
                permission=transport.QUOTA_PERMISSION,requiredOwnerPermissions=build['ownerPermissions'],
                proposedRoles=build['roles'],cloudArtifacts=build['nativeInputs']['retention']['cloudArtifacts'])


def manifest():
    # Read published inputs only. All reviewed files must still match the base commit.
    records = a.Records(BASE)
    read = _reader(HERE.parent,BASE)
    def source(name):
        if name in (access.FILES[0],'operational_renewal.py'):
            return sources.historical(name)
        return read(HERE.name+'/'+name)
    prior = source(access.OUTPUT.name)
    encode = a.prior.op.planner.encode
    need(digest(prior)==PRIOR and prior==encode(access.manifest()),'ACCESS_REVIEW')
    paths = (*a.modules(),*supervisor.FILES,*access.previous.FILES,*access.FILES,
             'operation_state.py','review_controls.py','stage_native.py')
    controls_sha = {name:digest(source(name)) for name in paths}
    plans,summary,sdk,_,_ = a.load_inputs()
    native = access.NATIVE
    stage = source('stage_results.json')
    need(digest(stage)==summary['stageSha256'] and summary['toolCommit']==native.COMMIT,'STAGE')
    verified = native.verify(native.ROOT,native.COMMIT)
    need(verified['status']=='VERIFIED' and verified==json.loads(stage)['nativeSources'],'NATIVE_SOURCES')
    t = sys.modules['transport']
    f = plans['BUILD']['forward']
    need(f['principal']==t.MEMBER and f['accountIdSha256']==t.ACCOUNT_PIN and
         f['roles']['conditionalProject']==t.QUOTA_ROLE and t.QUOTA_PERMISSION=='serviceusage.services.use',
         'POLICY_TARGET')
    published = {k:access._inventory(k,plans[k]['forward']) for k in access.STAGES}
    published.update({name:sdk[name]['files'] for name in a.NATIVE})
    inventory = inventories(published,{t.GCLOUD,t.PYTHON})
    clock,interrupt = timing.review(),recovery.review()
    gates = controls(plans,summary,clock,interrupt)
    need(a.git('rev-parse','HEAD').decode().strip()==records.head,'HEAD_DRIFT')
    return dict(base=BASE,priorSha256=PRIOR,reviewSha256=summary['reviewSha256'],
        applicationSource=summary['applicationSource'],toolCommit=native.COMMIT,
        nativeSources=verified,publishedInventory=inventory,reviewedSourceSha256=controls_sha,
        modules={name:digest(sources.historical(name) if name==FILES[0] else (HERE/name).read_bytes()) for name in FILES},
        policyReview=policy_review(read,f,t),stages=gates,timing=clock,interruption=interrupt,
        handoffSensitivity=[handoff_limits(clock['stages'],delay,delay) for delay in (1,30,60,120)],
        handoffDelaysMeasured=False,status='HOLD',release='DISABLED',authentication='AUTH_OUTCOME_UNKNOWN',
        providerCalls=0,approvedSpendUsd=0,session=None,externalActionAuthorized=False,
        readyForAttendance=False,blockers=['ACCESS_DISPATCH_DISABLED','NATIVE_SUPERVISION_MISSING',
            'POLICY_OBSERVATION_REQUIRED','HANDOFF_DURATIONS_UNVERIFIED'])


def main(args):
    need(args in (['--review'],['--check']),'REVIEW_ONLY')
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    data = a.prior.op.planner.encode(manifest())
    if args==['--review']:
        sys.stdout.buffer.write(data)
    else:
        need(OUTPUT.read_bytes()==data,'PACKAGE_DRIFT')
        print('Historical decision package and replacement pins verified. HOLD. No session.')


if __name__=='__main__':
    main(sys.argv[1:])
