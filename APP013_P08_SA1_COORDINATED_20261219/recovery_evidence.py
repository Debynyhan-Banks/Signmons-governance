"""Read-only evidence for the two reviewed synthetic cleanup continuations."""
import bound_closeout as prior
from bound_operator import ledger, private
from review_controls import digest, need

# Reserved forward prefix through the single submission, in Build.run order.
SUBMIT = """owner owner_refresh owner_token cache identity bucket repository tags object_absence
bucket_policy repository_policy project_policy project quota_account quota_role quota_service
quota_explanation owner_permissions owner_permissions owner_permissions owner_permissions
bucket_policy bucket_add bucket_policy repository_add repository_policy quota_account quota_role
project_policy project_add project_policy quota_account quota_role quota_account quota_role
project_policy build_token principal_permissions principal_permissions upload source principal_source submit""".split()
REMOVE = """poll bucket_policy bucket_remove bucket_policy repository_policy repository_remove
repository_policy project_policy quota_account quota_role project_remove project_policy
quota_account quota_role""".split()
BASE = {'attempt.json','entry.lock','journal.json','bucket-grant.json'}
MARKERS = {kind+'-'+suffix+'.json' for kind in prior.KINDS
           for suffix in ('cleanup-check','remove-attempt','absent')}


def _calls(read,plan,proof,closed,primary):
    forward = SUBMIT+(['poll']*135+['source','registry'] if primary else ['poll'])
    cleanup = REMOVE+prior.READBACK if primary else prior.READBACK[:3]+REMOVE
    order = forward+cleanup
    counts = dict.fromkeys(plan['limits'],0)
    kinds = iter(('project','bucket','repository','identity','repository','project'))
    for i,name in enumerate(order,1):
        variables = {}
        if name=='poll':
            variables = dict(buildId=closed['buildId'])
        elif name in ('source','principal_source','submit'):
            variables = dict(generation='123')
        elif name.endswith('_permissions'):
            variables = dict(kind=next(kinds))
        kind = plan['inventory'][name]['kind']
        expected = dict(proof,name=name,kind=kind,variablesSha256=digest(variables),cleanup=i>len(forward))
        need(digest(read(f'call-{i:04d}'))==digest(expected),'CALL_SEQUENCE')
        counts[kind] += 1
        need(counts[kind]<=plan['limits'][kind],'CALL_LIMIT')
    need(digest(counts)==digest(closed['counts']) and type(closed['calls']) is int
         and closed['calls']==len(order),'TOTALS')
    return len(order)


def _files(before,after,journal,primary):
    # Only the terminal poll can change the interrupted journal. Reconstruct
    # its exact canonical preimage to check all other fields remained intact.
    previous = 195 if primary else 44
    names = BASE|{f'call-{i:04d}.json' for i in range(1,previous+1)}
    if primary:
        names |= MARKERS|{'result.json','independent-attempt.json'}
    else:
        after = dict(after,**{'journal.json':digest(dict(journal,terminal=None))})
    need(set(before)==names and before.items()<=after.items(),'PREFIX')
    return previous


def _unconfirmed(read,plan,proof,journal,closed):
    # A terminal read does not replace the interrupted source and registry checks.
    preflight = dict(proof,permissionSetsSha256=prior.PERMISSIONS,
                     credentialVerifiedPast=plan['window']['purgeEnd'],submissionCutoff=plan['window']['cutoff'])
    need(proof.items()<=journal.items() and journal['preflight']==preflight and journal['failure'] is None
         and journal['terminal']=='SUCCESS' and journal['image'] is None and journal['generation']=='123'
         and journal['buildId']=='22222222-3333-4444-8555-666666666666' and prior._pin(journal['requestSha256'])
         and journal['sourceVerified'] is journal['registryDigestVerified'] is False
         and journal['principalVerified'] is journal['uploaded'] is journal['submitted'] is True,'JOURNAL')
    upload = plan['resources']['upload']
    expected = dict(version=2,operationId=plan['operationId'],execution='PROOF_ONLY',sourceCommit=prior.SOURCE,
                    archiveSha256=prior.ARCHIVE,sourceVerified=False,registryDigestVerified=False,grantsAbsent=True,
                    cleanup=dict.fromkeys(prior.KINDS,'VERIFIED_ABSENT'),residuals=[],failure=None,
                    terminalState='SUCCESS',buildId=journal['buildId'],image=None,
                    uploadedArchiveSha256=upload['sha256'],uploadedArchiveBytes=upload['bytes'],
                    effectiveDockerfileSha256=upload['dockerfileSha256'],requestSha256=journal['requestSha256'],
                    resolvedInputs=plan['resources']['resolvedInputs'],independent=True,status='BUILD_UNCONFIRMED',
                    counts=closed['counts'],calls=closed['calls'])
    need(digest(read('independent-result'))==digest(closed)==digest(expected),'UNCONFIRMED')
    prior._grants(read,proof,journal)


def verify(folder,plan,before,closed):
    """Verify the original prefix and the exact cleanup suffix, before purge only."""
    try:
        owner = private(folder,folder)
        need(plan['execution']=='PROOF_ONLY' and plan['stage']=='BUILD' and plan['toolCommit']=='0'*40
             and plan['decision'] is plan['qualification'] is plan['sdkReview'] is None
             and plan['sourceCommit']==prior.SOURCE and plan['sourceManifestSha256']==prior.MANIFEST
             and digest(plan['dependencyManifests'])==prior.DEPS and digest(plan['inventory'])==prior.INVENTORY
             and plan['limits']==dict(cli=40,https=220,sql=0,cache=2),'PLAN')
        def read(name):
            return prior._read(folder/(name+'.json'))
        after = ledger(folder)
        proof = dict(operationId=plan['operationId'],planSha256=digest(plan))
        need(read('attempt')==read('independent-attempt')==proof,'ATTEMPT')
        journal = read('journal')
        primary = 'result.json' in before
        previous = _files(before,after,journal,primary)
        total = _calls(read,plan,proof,closed,primary)
        if primary:
            prior.verify(folder,plan,read('result'),closed,prior.BINDING)
        else:
            _unconfirmed(read,plan,proof,journal,closed)
        need(len(after)==total+15+int(primary) and after==ledger(folder)
             and owner==private(folder,folder),'INVENTORY')
        return dict(status=closed['status'],execution='PROOF_ONLY',previousCalls=previous,totalCalls=total,
                    appendedCalls=total-previous,newForwardCalls=0,newRemovals=0 if primary else 3,
                    samePlan=True,sameOperation=True,grantsAbsent=True,sourceVerified=primary,
                    residuals=0,providerCleanupVerified=False,forwardRetryAllowed=False)
    except (KeyError,TypeError,OSError,AttributeError):
        raise ValueError('RECOVERY_INPUT') from None
