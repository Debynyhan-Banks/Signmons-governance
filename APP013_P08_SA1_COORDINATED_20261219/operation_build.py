"""Staged SA1 launch and independent cleanup, synthetic ports and offsets only."""
from pathlib import Path
import os
from copy import deepcopy
import stat
import sys
from unittest.mock import patch
from uuid import UUID

import operator_build as routes
from review_controls import digest, need

QUAL = 'BUILD_QUALIFY'
FIELDS = ('members','bucket_revision','repository_revision','policy')
READS = ('owner','owner_token','cache','poll','bucket_policy','repository_policy',
         'project_policy','quota_account','quota_role')


def _prepare(name, pair, ctx, root, closing, qualification):
    p,_ = routes._pair(name,'cleanup' if closing else 'forward',pair)
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and type(ctx) is dict and set(ctx)=={'session','operationId','targetOperationId','start','now','execution'}
         and ctx['execution']=='PROOF_ONLY' and type(ctx['now']) is type(ctx['start']) is int,'CONTEXT')
    session,operation,target = (ctx[k] for k in ('session','operationId','targetOperationId'))
    need(all(type(v) is str and str(UUID(v))==v and UUID(v).version==4 for v in (session,operation,target))
         and session not in (operation,target) and (name==QUAL)==(operation!=target),'IDENTITY')
    start = 1778 if name==QUAL else 3420
    need(ctx['start']==start and ctx['now']==((2857 if name==QUAL else 6209) if closing else start+1),'TIME')
    cwd = Path.cwd()
    need(cwd.name.startswith('signmons-operation-') and root==cwd/('work-'+operation)
         and not any(os.path.lexists(f/'.git') for f in (cwd,*cwd.parents)), 'ROOT')
    for path in (cwd,root):
        m = path.lstat()
        need(stat.S_ISDIR(m.st_mode) and stat.S_IMODE(m.st_mode)==0o700 and m.st_uid==os.getuid()
             and path.resolve()==path,'PRIVATE')
    need(closing or not any(root.iterdir()),'REPLAY')
    import contract as c
    import transport as t
    import launch
    import test_qualification as q
    import test_release as r
    base = routes.native.ROOT/routes.native.SA1
    for module in (c,t,t.artifact,launch,q,q.q,r,r.b):
        need(Path(module.__file__)==base/(module.__name__+'.py'),'STAGED')
    need(c.HERE==base and q.c is r.c is launch.c is t.c is c and q.t is r.t is t
         and digest((base/'source-manifest.json').read_bytes())==routes.MANIFEST
         and c.strict_json(c.local_bytes(base/'release-binding.json'))==c.DISABLED,'SOURCE')
    c.verify_local()
    epoch = r.NOW-3420
    window = {k:r.iso(epoch+start+x) for k,x in zip(c.WINDOW_KEYS,c.OFFSETS[name],strict=True)}
    p.update(operationId=operation,execution='PROOF_ONLY',window=window)
    p['retention']['privatePurge'] = window['purgeEnd']
    resources = p['resources']
    resources.update(projectNumberSha256=digest('123456789012'),
                     billingAccountSha256=t.billing_digest('billingAccounts/ABCDEF-123456-ABCDEF'))
    if name==QUAL:
        need(qualification is None,'UNEXPECTED_RECEIPT')
        resources.update(targetOperationId=target,qualifiedUntil=r.iso(epoch+6900))
    else:
        need(type(qualification) is dict and qualification.get('session')==session and
             qualification.get('status')=='BUILD_PREREQUISITES_QUALIFIED','QUALIFICATION')
        receipt = qualification.get('receipt')
        need(type(receipt) is dict and type(receipt.get('observations')) is dict,'RECEIPT')
        obs = receipt['observations']
        prior = deepcopy(p)
        prior.update(stage=QUAL,operationId=receipt['operationId'],inventory=t.vectors(dict(stage=QUAL)),
                     limits=c.LIMITS[QUAL],window={k:r.iso(epoch+1778+x) for k,x in
                                                  zip(c.WINDOW_KEYS,c.OFFSETS[QUAL],strict=True)})
        prior['retention']['privatePurge'] = prior['window']['purgeEnd']
        prior['resources'] = dict(projectNumberSha256=resources['projectNumberSha256'],
                                  billingAccountSha256=resources['billingAccountSha256'],
                                  targetOperationId=operation,qualifiedUntil=window['purgeEnd'])
        launch.validate(prior,QUAL)
        need(type(receipt['version']) is int and receipt['version']==2 and receipt['execution']=='PROOF_ONLY' and receipt['status']==qualification['status']
             and receipt['operationId']==qualification['operationId']!=operation
             and receipt['targetOperationId']==operation and receipt['principal']==c.OWNER
             and receipt['sourceManifestSha256']==routes.MANIFEST
             and receipt['qualifiedUntil']==window['purgeEnd']
             and receipt['checkedAt']==r.iso(epoch+qualification['finished'])
             and type(qualification['finished']) is int and qualification['finished']==2017
             and receipt['resourcesSha256']==digest(obs)=='7d0419f8d306308ebcc364b6437821836ae2a2b2288a87c23304ca7c8013bc79'
             and receipt['inventorySha256']==digest(prior['inventory']) and qualification['planSha256']==digest(prior)
             and receipt['stageScopeSha256']==qualification['stageScopeSha256']
             ==digest({k:v for k,v in prior.items() if k!='decision'})
             and obs['credentialCoveredUntil']==r.iso(epoch+2858)
             and obs['credentialCoverageScope']=='THIS_QUALIFICATION_ONLY'
             and obs['buildPrincipalAccess']=='PENDING_POST_GRANT' and obs['resolvedInputs']==r.INPUTS
             and all(resources[k]==obs[k] for k in ('projectNumberSha256','billingAccountSha256'))
             and digest(receipt['checks'])==digest(dict.fromkeys(('owner','billing','services','resources',
                                                                  'ownerEffectiveAccess','retention'),True)),'RECEIPT')
        resources.update(resolvedInputs=obs['resolvedInputs'],qualificationResourcesSha256=digest(obs))
    return p,epoch,c,t,launch,q,r


def _execute(p,root,ports,now,epoch,c,t,launch,closing):
    stage = 'BUILD_CLOSEOUT' if closing else p['stage']
    need(p['execution']=='PROOF_ONLY' and p['decision'] is p['sdkReview'] is p['qualification'] is None
         and ports.proof is True and p['allowanceUsd']==0,'DISABLED')
    original = ports.call
    def advance(seconds):
        nonlocal now
        need(seconds>=0,'CLOCK')
        now += seconds
    def delayed(name,variables,deadline,cleanup):
        if closing:
            need(cleanup and len(ports.calls)<len(READS) and name==READS[len(ports.calls)],'READBACK')
        advance(t.call_seconds(name,p['inventory'][name],cleanup))
        value = original(name,variables,deadline,cleanup)
        if name=='build_token':
            value['expiresAt'] = epoch+now+600
        return value
    ports.call = delayed
    with patch.object(t,'PROJECT_PIN',digest('123456789012')), \
         patch.object(t,'ACCOUNT_PIN',digest('123456789123')):
        result = launch.execute(p,stage,ports=ports,root=root,clock=lambda:epoch+now,
                                monotonic=lambda:now,pause=advance)
    file = 'independent-result.json' if closing else 'result.json'
    need(ports.closed and result['execution']=='PROOF_ONLY' and result['independent'] is closing
         and result['operationId']==p['operationId'] and result['residuals']==[]
         and digest(c.strict_json(c.local_bytes(root/file)))==digest(result)
         and all(n<=p['limits'][k] for k,n in result['counts'].items()),'RESULT')
    return result,int(now)


def run(name,pair,ctx,root,archive,qualification=None):
    p,epoch,c,t,launch,q,r = _prepare(name,pair,ctx,root,False,qualification)
    if name==QUAL:
        ports = q.Ports(p)
    else:
        need(type(archive) is bytes and len(archive)==t.artifact.SIZE
             and digest(archive)==t.artifact.SHA256,'ARCHIVE')
        data,upload = t.artifact.prepared_upload(p['operationId'],p['resources']['resolvedInputs'],archive)
        p['resources']['upload'] = upload
        ports = r.Ports(p,data)
    result,finished = _execute(p,root,ports,ctx['now'],epoch,c,t,launch,False)
    output = dict(session=ctx['session'],operationId=p['operationId'],status=result['status'],
                  finished=finished,planSha256=digest(p),resultSha256=digest(result))
    if name==QUAL:
        need(result['status']=='BUILD_PREREQUISITES_QUALIFIED','QUALIFY')
        output.update(receipt=result['receipt'],stageScopeSha256=digest({k:v for k,v in p.items() if k!='decision'}))
    else:
        need(result['status']=='BUILD_AWAITING_INDEPENDENT' and result['grantsAbsent']
             and ports.calls.count(('upload',False))==ports.calls.count(('submit',False))==1,'PRIMARY')
        output.update(upload=upload,fixture={k:getattr(ports,k) for k in FIELDS},simulatedSubmissions=1)
    return output


def cleanup(name,pair,ctx,root,primary,qualification=None):
    p,epoch,c,t,launch,_,r = _prepare(name,pair,ctx,root,True,qualification)
    now = ctx['now']
    if name!='BUILD':
        need(primary['receipt']['execution']=='PROOF_ONLY','RECEIPT')
    else:
        p['resources']['upload'] = primary['upload']
    result = c.strict_json(c.local_bytes(root/'result.json'))
    attempt = dict(operationId=p['operationId'],planSha256=digest(p))
    need(primary['session']==ctx['session'] and primary['operationId']==p['operationId']
         and type(primary['finished']) is int and primary['finished']==(2017 if name==QUAL else 4655)
         and primary['status']==result['status'] and result['execution']=='PROOF_ONLY'
         and result['operationId']==p['operationId'] and result['independent'] is False and not result['residuals']
         and primary['planSha256']==digest(p) and primary['resultSha256']==digest(result)
         and digest(c.strict_json(c.local_bytes(root/'attempt.json')))==digest(attempt),'HANDOFF')
    output = dict(status='QUALIFICATION_PURGED',rootAbsent=True)
    if name==QUAL:
        need(result['status']=='BUILD_PREREQUISITES_QUALIFIED'
             and digest(primary['receipt'])==digest(result['receipt']),'RECEIPT')
    else:
        fixture = primary['fixture']
        need(result['status']=='BUILD_AWAITING_INDEPENDENT' and set(fixture)==set(FIELDS)
             and digest(fixture)=='202f8aaa5398cb82342a297226c75e6c6748e5c37ae5626ff39e85367d69fdcc'
             and type(primary['simulatedSubmissions']) is int and primary['simulatedSubmissions']==1,'FIXTURE')
        ports = r.Ports(p,b'')
        for key in FIELDS:
            setattr(ports,key,fixture[key])
        closed,now = _execute(p,root,ports,now,epoch,c,t,launch,True)
        need(ports.calls==[(key,True) for key in READS] and closed['status']=='BUILT'
             and closed['calls']==result['calls']+len(READS) and not any(ports.members.values())
             and all(closed[k] is True for k in ('sourceVerified','registryDigestVerified','grantsAbsent'))
             and closed['archiveSha256']==t.artifact.SHA256
             and closed['requestSha256']==digest(t.artifact.build_request(
                 p['operationId'],p['resources']['resolvedInputs'],'123'))
             and all(closed[k]==result[k] for k in ('buildId','image','requestSha256','sourceCommit',
                                                    'resolvedInputs','uploadedArchiveSha256')),'INDEPENDENT')
        output.update(status='BUILT',sourceVerified=True,registryDigestVerified=True,grantsAbsent=True)
        now += 60
    with patch.object(launch,'canonical_root',return_value=root):
        launch.purge(p,root,clock=lambda:epoch+now)
    need(not os.path.lexists(root),'PURGE')
    return dict(output,finished=now)
