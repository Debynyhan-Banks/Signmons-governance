"""Local-only credential and renewal planning. No SDK or historical operator imports."""
from copy import deepcopy
import json

import stage_native as native

from review_controls import HERE, R11, _reader, digest, need

GOV = '8f53ae2dd999a1a8e3909677174b11a35e5b2751'
STAGE = '8d4aa242b83dff828aa880ccdf1573b95920b0fe5291c84266dc6ed614185c46'
DESCRIPTORS = '82d52d1c689893c4f268a580deb96d0f130c567e04ffbda3ea5bf79908b8fd7f'


def _references(credential,renewal):
    # Use only immutable terms from the public records. Do not resolve SDK paths.
    read = _reader(HERE.parent,GOV)
    scope = json.loads(read('APP013_P08_TR75_SCOPE_20261220.json'))
    package = json.loads(read(R11+'EXECUTION_PACKAGE_20261221.json'))
    previous = json.loads(read(R11+'PREDECESSOR_20261221.json'))
    need(digest(scope)==credential['scopeSha256'] and digest(package)==renewal['priorPackageSha256']
         and digest(previous)==package['retirementSha256'] and previous['reusable'] is False
         and previous['priorBindingSha256']==digest(renewal['expectedPredecessor']),'ACCESS_HISTORY')
    need(scope['limits']==credential['limits'] and scope['relativeSeconds']==credential['offsets']
         and package['timing']['lead']==credential['lead']==renewal['leadSeconds']
         and package['timing']['settle']==renewal['settleSeconds']
         and len(package['steps'])==renewal['directHttps']
         and package['steps'].count('POLICY_WRITE')==renewal['policyWrites'],'ACCESS_TERMS')
    return scope,package


def _pair(common,name,reference,terms,offsets,optional):
    forward = dict(common,name=name,mode='forward',sdkFiles=len(reference['sdkFiles']),
                   sdkInventorySha256=digest(reference['sdkFiles']),sdkInstallationVerified=False,
                   **terms)
    cleanup = dict(common,name=name,mode='cleanup',independent=True,forwardSha256=digest(forward),
                   relativeSeconds=offsets,afterEntryClosed=True,workerExitConfirmed=None,
                   decisionCommit=None,scopeSha256=None,attempt=None,result=None,
                   requiredFiles=['attempt.json','entry.lock','result.json'],optionalReservations=optional,
                   exclusiveLockRequired=True,verifyRootAbsence=True,preserveSdkCache=True,
                   providerCleanupCalls=0,retry=False)
    return dict(forward=forward,cleanup=cleanup)


def plan(stage,descriptors):
    """Resolve the reviewed native source identity for all four unbound routes."""
    stage,descriptors = deepcopy((stage,descriptors))
    need(digest(stage)==STAGE and digest(descriptors)==DESCRIPTORS,'ACCESS_INPUTS')
    inputs = stage['sourceInputs']
    source = inputs['renewal']
    build = inputs['BUILD']
    credential,renewal,q = (descriptors[k] for k in ('credential','renewal','qualification'))
    need(source['sourceCommit']==stage['revision']['commit']==build['toolCommit']
         and renewal['sourceFiles']==source['sourceFiles']
         and credential['renewalReviewSha256']==digest(renewal)
         and renewal['qualificationTermsSha256']==digest(q)
         and credential['offsets']['validThrough']==q['coverageThrough']
         and renewal['relativeSeconds']['expiry']==q['grantExpiry'],'ACCESS_CHAIN')
    native._checkout(native.ROOT,native.COMMIT)
    read = _reader(native.ROOT,native.COMMIT)
    need(all(digest(read(k))==v for k,v in source['sourceFiles'].items()),'ACCESS_SOURCES')
    scope,package = _references(credential,renewal)
    common = dict(owner=scope['owner'],ownerPrincipal=q['principal'],toolCommit=build['toolCommit'],sourceCommit=source['sourceCommit'],
                  applicationSource=build['sourceCommit'],sourceManifestSha256=build['sourceManifestSha256'],
                  checkout=stage['revision']['checkout'],sourceFilesSha256=digest(source['sourceFiles']),
                  session=None,operationId=None,decision=None,start=None,externalActionAuthorized=False,
                  approvedSpendUsd=0,release='DISABLED',noOverlapConfirmed=None)
    # Historical packet.py:3 and :528-549 use the old checkout as a default.
    check = dict(checkout=stage['historical']['checkout'],reusable=False,
                 incompatibleCheck='RENEWAL_COMMITTED_TREE_DRIFT')
    terms = {k:scope[k] for k in ('argv','configuration','output','cacheCategories','sdkException',
                                 'bindRule','automaticRetryAllowed')}
    terms.update(leadSeconds=credential['lead'],attendanceFromRecording=credential['attendanceFromRecording'],
                 limits=credential['limits'],relativeSeconds=credential['offsets'],
                 reviewedTermsSha256=credential['scopeSha256'],sourceFiles=source['sourceFiles'],
                 dependencyManifests=build['dependencyManifests'],historicalPreflight=check,
                 reservation=None,boundWindow=None,approvedAt=None,recordedAt=None)
    first = _pair(common,'credential',scope,terms,credential['offsets'],['cache-reservation.json'])
    # The old binding is comparison evidence only. No new IAM identity or expiry is assigned.
    terms = {k:v for k,v in renewal.items() if k not in common}
    terms.update({k:package[k] for k in ('projectArgv','tokenArgv','steps','timing','accountIdSha256',
                  'projectNumberSha256','accountPermissions','projectPermissions','finalPermissions')})
    terms.update(credentialPlanSha256=digest(first),credentialProofSha256=None,
                 credentialCloseoutSha256=None,predecessorVerified=None,expiry=None)
    files = ['cli-reservation.json']+[f'http-{i}.json' for i in range(renewal['directHttps'])]
    second = _pair(common,'renewal',package,terms,renewal['relativeSeconds'],files)
    native._checkout(native.ROOT,native.COMMIT)
    return dict(credential=first,renewal=second)


def admit(stage,descriptors,name,mode,request):
    need(type(name) is str and name in ('credential','renewal')
         and type(mode) is str and mode in ('forward','cleanup'),'ROUTE')
    expected = plan(stage,descriptors)[name][mode]
    need(type(request) is dict and request==expected and digest(request)==digest(expected),'PLAN_DRIFT')
    needed = ['decision','session','operationId','start']
    if mode=='cleanup':
        needed += ['decisionCommit','scopeSha256','attempt','result','workerExitConfirmed']
    elif name=='credential':
        needed += ['reservation','boundWindow','approvedAt','recordedAt']
    else:
        needed += ['credentialProofSha256','credentialCloseoutSha256','predecessorVerified','expiry']
    need(all(request[k] is not None for k in needed) and request['externalActionAuthorized'] is True
         and request['noOverlapConfirmed'] is True,'MISSING_AUTHORITY')
    raise ValueError('LOCAL_ONLY')
