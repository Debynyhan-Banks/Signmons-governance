"""Source-bound planning for the disabled qualification and Build routes only."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import stage_native as native
from review_controls import digest, need, _reader

STAGE = '8d4aa242b83dff828aa880ccdf1573b95920b0fe5291c84266dc6ed614185c46'
DESCRIPTORS = '82d52d1c689893c4f268a580deb96d0f130c567e04ffbda3ea5bf79908b8fd7f'
NAMES = ('BUILD_QUALIFY','BUILD')


def _checked(stage, descriptors):
    need(type(stage) is type(descriptors) is dict and digest(stage)==STAGE
         and digest(descriptors)==DESCRIPTORS, 'REVIEW_DRIFT')
    q,b = descriptors['qualification'],descriptors['build']
    need(stage['revision']['commit']==native.COMMIT and stage['revision']['tree']==native.TREE
         and stage['nativeSources']['status']=='VERIFIED' and q['toolCommit'] is b['toolCommit'] is None
         and q['buildPackageSha256']==digest(b) and descriptors['policy']['qualificationTermsSha256']==digest(q)
         and q['projectPin']==b['projectNumberSha256'] and q['billingPin']==b['billingAccountSha256']
         and q['latestStart']+q['stageOffsets']['purgeEnd']+q['minimumGap']==q['buildAnchor']
         and q['targetHorizon']==b['stages']['BUILD']['secondsFromStart']['purgeEnd'], 'LINKS')


def _derive(stage, descriptors):
    # Isolated import of the checked native checkout. No native execution object.
    sys.path.insert(0,str(native.ROOT/native.SA1))
    import contract as c
    import transport as t
    q,b = descriptors['qualification'],descriptors['build']
    c.verify_local()
    need(c.BACKEND==native.ROOT and t.c is c and c.OWNER==q['principal']
         and c.APPLICATION_SOURCE==b['application'] and c.APPLICATION_ARCHIVE==b['archiveSha256']
         and t.artifact.SIZE==stage['archive']['archiveBytes']
         and t.PROJECT_PIN==q['projectPin'] and t.ACCOUNT_PIN==b['accountIdSha256']
         and t.PERMISSIONS==b['ownerPermissions'] and t.BUILD_RESERVE==b['cleanupReserve']
         and t.BUILD_POLLS==b['maxForwardPolls'] and t.MEMBER==b['principal']
         and dict(t.GRANTS,conditionalProject=t.QUOTA_ROLE)==b['proposedRoles']
         and t.BUCKET==b['request']['bucket'] and t.REPOSITORY==b['request']['repository'], 'NATIVE')
    def receipt_check(request):
        try:
            c.receipt_reference(request['decision'])
        except c.Stop as exc:
            need(str(exc)=='RECEIPT_REFERENCE','RECEIPT_VALIDATION')
            return str(exc)
        raise ValueError('UNEXPECTED_AUTHORITY')

    out = {}
    for name in NAMES:
        qual = name=='BUILD_QUALIFY'
        source = stage['sourceInputs'][name]
        review = b['stages'][name]
        inventory = t.vectors(dict(stage=name))
        offsets = dict(zip(c.WINDOW_KEYS,c.OFFSETS[name],strict=True))
        anchor = q['latestStart'] if qual else q['buildAnchor']
        need(review['secondsFromStart']=={k:anchor+v for k,v in offsets.items()}
             and c.LIMITS[name]==review['limits'] and len(inventory)==review['descriptors']
             and c.digest(inventory)==review['inventorySha256']==source['inventorySha256']
             and set(c.DEPENDENCY_MANIFESTS)==source['dependencyManifests'].keys()
             and source['dependencyManifests']==b['dependencies']
             and source['sourceManifestSha256']==b['sourceManifest']==q['sourceManifest'], 'STAGE_LINKS')
        resources = dict(projectNumberSha256=q['projectPin'],billingAccountSha256=q['billingPin'])
        if qual:
            need(q['stageOffsets']==offsets and q['limits']==review['limits']
                 and q['sdkSha256']==review['sdkSha256'],'QUALIFICATION')
            resources.update(targetOperationId=None,qualifiedUntil=None)
        else:
            resources.update(resolvedInputs=None,upload=None,qualificationResourcesSha256=None)
        # Keep native stage fields unbound. Check the actual validator refuses
        # before any executable input, absolute timestamp or ID is constructed.
        inputs = dict(version=2,stage=name,execution=None,owner=q['owner'],ownerPrincipal=c.OWNER,
                      operationId=None,resources=resources,inventory=inventory,limits=c.LIMITS[name],
                      window=dict.fromkeys(c.WINDOW_KEYS),allowanceUsd=0,decision=None,
                      retention=dict(cloudArtifacts='RETAIN_REVIEWED_EXISTING_POLICY',privatePurge=None),
                      qualification=None,sdkReview=None,**{k:v for k,v in source.items() if k!='inventorySha256'})
        try:
            t.validate_plan(inputs)
        except c.Stop as exc:
            need(str(exc)=='STAGE_IDENTITY','UNBOUND_SHAPE')
        else:
            raise ValueError('UNBOUND_ACCEPTED')
        common = dict(source,stage=name,session=None,operationId=None,decision=None,
                      externalActionAuthorized=False,approvedSpendUsd=0,release='DISABLED',
                      offsets=offsets,limits=review['limits'],sdkSha256=review['sdkSha256'],
                      sdkFiles=review['sdkFiles'],sdkVerified=False,retry=False)
        forward = dict(common,mode='forward',nativeInputs=inputs,ownerPermissions=t.PERMISSIONS,
                       callSeconds={k:t.call_seconds(k,v) for k,v in inventory.items()})
        if qual:
            forward.update(renewalReviewSha256=digest(descriptors['renewal']),
                           timing={k:q[k] for k in ('latestRecording','latestStart','minimumGap','buildAnchor',
                                'targetHorizon','decisionLead','maxAgeAtEntry','attendanceEnd','grantExpiry')},
                           retiredIdsSha256=digest(q['retiredIds']))
        else:
            forward.update(request=b['request'],archive=stage['archive'],pending=b['pending'],
                           qualificationPlanSha256=digest(out['BUILD_QUALIFY']),policy=descriptors['policy'],
                           proposedAllowanceUsd=b['proposedAllowanceUsd'],roles=b['proposedRoles'],
                           principal=t.MEMBER,accountIdSha256=t.ACCOUNT_PIN,timing=b['timing'],
                           maxForwardPolls=t.BUILD_POLLS,pollSpan=t.BUILD_POLL_SPAN,settleSeconds=t.BUILD_SETTLE)
        forward['authorityCheck'] = receipt_check(forward)
        cleanup = dict(common,mode='cleanup',forwardSha256=digest(forward),attemptSha256=None,
                       requireWorkerExit=True,requireOwnedRoot=True,purgeAfterExclusive=offsets['cutoff'],
                       purgeBeforeExclusive=offsets['purgeEnd'],requireRootAbsent=True,
                       forwardRetryAllowed=False,closeoutStage=None,providerReserve={})
        if not qual:
            cleanup.update(closeoutStage='BUILD_CLOSEOUT',providerReserve=t.BUILD_RESERVE,
                           cumulativeLimits=True,requireIndependentReadback=True,
                           requireGrantOwnership=True,requireGrantsAbsent=True,
                           callSeconds={k:t.call_seconds(k,inventory[k],True) for k in (
                               'owner','owner_token','cache','quota_account','quota_role','reconcile','poll',
                               'cancel','bucket_policy','bucket_remove','project_policy','project_remove',
                               'repository_policy','repository_remove')})
        cleanup['authorityCheck'] = receipt_check(cleanup)
        out[name] = dict(forward=forward,cleanup=cleanup)
    return out


def plan(stage, descriptors):
    stage,descriptors = deepcopy((stage,descriptors))
    _checked(stage,descriptors)
    root = native.ROOT
    native._checkout(root,native.COMMIT)
    pins = native._sources(_reader(root,native.COMMIT))
    need(digest(pins)==stage['nativeSources']['sourcePinsSha256'],'SOURCE')
    run = subprocess.run([sys.executable,'-IBS',str(HERE/'planner_build.py')],cwd=root,
                         env=dict(native.ENV,HOME=str(root)),capture_output=True,timeout=20,
                         input=json.dumps([stage,descriptors],allow_nan=False).encode())
    need(run.returncode==0 and not run.stderr and len(run.stdout)<65536,'BUILD_PLANNER')
    native._checkout(root,native.COMMIT)
    return json.loads(run.stdout)


def admit(stage, descriptors, name, mode, request):
    need(type(name) is str and name in NAMES and type(mode) is str and mode in ('forward','cleanup'),'ROUTE')
    expected = plan(stage,descriptors)[name][mode]
    need(type(request) is dict and request==expected and digest(request)==digest(expected),'PLAN_DRIFT')
    need(expected['authorityCheck']!='RECEIPT_REFERENCE','MISSING_AUTHORITY')
    raise ValueError('PLANNING_ONLY')


if __name__=='__main__':
    need(sys.flags.isolated and sys.dont_write_bytecode and len(sys.argv)==1
         and Path.cwd()==native.ROOT,'ISOLATION')
    native._checkout(native.ROOT,native.COMMIT)
    stage,descriptors = json.loads(sys.stdin.buffer.read(262144))
    _checked(stage,descriptors)
    sys.addaudithook(native._offline)
    print(json.dumps(_derive(stage,descriptors),allow_nan=False,sort_keys=True))
