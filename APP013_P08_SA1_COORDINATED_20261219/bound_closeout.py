"""Read-only check of a synthetic Build's durable evidence before private purge."""
import hashlib
import json
import os
import re
import stat

BINDING = '19488eb3916c0e6415f15cc1292788b2e984025fa5270d1e4a7391e7f93f6815'
SOURCE = '572bb3bc1f813c4428f68cda0534e260ca8eb3ef'
ARCHIVE = '8bd131b753c55bb6d10b202ffa08a6d906ca987c9f4f468c60bd96bdab0b5518'
MANIFEST = '2aedfef71856f52716837ba5b131f73135a1ff657312500c8d2ec7745f9e4852'
DEPS = '33069e09a9d9d15f5585b539bcf8777946898fa318fe618ca23121ea49fdc703'
PERMISSIONS = '3fae8fab675a5ca5ba88d37dccdcec3e8bed44412f3bed42e355ffd4f96fd70c'
INVENTORY = 'b89a2f6f6a4b286a97d3dc2c875bf9df15aa7d2c47687e552bb831d078187067'
KINDS = ('bucket','repository','project')
READBACK = ['owner','owner_token','cache','poll','bucket_policy','repository_policy',
            'project_policy','quota_account','quota_role']


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _encoded(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def _digest(value):
    return hashlib.sha256(_encoded(value)).hexdigest()


def _pin(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}',value) and value!='0'*64


def _read(path):
    try:
        with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as stream:
            info = os.fstat(stream.fileno())
            _need(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode)==0o600
                  and info.st_uid==os.getuid() and info.st_nlink==1 and info.st_size<=131072,'PRIVATE')
            raw = stream.read(131073)
        row = json.loads(raw)
        _need(type(row) is dict and len(raw)==info.st_size and _encoded(row)==raw,'RECORD')
        return row
    except (OSError,ValueError,RecursionError):
        raise ValueError('PRIVATE_RECORD') from None


def _grants(read, proof, journal):
    _need(journal['intents']==list(KINDS) and journal['uncertain']==[], 'GRANT_INTENT')
    bucket = {k:journal[k] for k in ('bucketBeforeSha256','bucketContentSha256','bucketGrantSha256')}
    _need(all(_pin(v) for v in bucket.values()) and all(_pin(journal[k]) for k in
          ('projectBeforeSha256','projectContentSha256','projectGrantSha256','quotaRoleSha256',
           'repositoryGrantSha256')) and read('bucket-grant')==proof|bucket,'OWNERSHIP')
    for kind in KINDS:
        expected = proof|bucket if kind=='bucket' else dict(proof,kind=kind)
        absent = read(kind+'-absent')
        if kind!='repository':
            _need(_pin(absent['restoredSha256']), 'RESTORATION')
            expected_absent = dict(expected,restoredSha256=absent['restoredSha256'])
        else:
            expected_absent = expected
        _need(read(kind+'-cleanup-check')==read(kind+'-remove-attempt')==expected
              and absent==expected_absent,'ABSENCE')


def _ledger(read, plan, proof, primary, closed):
    counts = dict.fromkeys(plan['limits'],0)
    forward,checks = [],[]
    split,total = primary['calls'],closed['calls']
    _need(type(split) is type(total) is int and 0<split<total<=sum(plan['limits'].values())
          and total-split==len(READBACK),'CALL_COUNT')
    for index in range(1,total+1):
        row = read(f'call-{index:04d}')
        name = row['name']
        kind = plan['inventory'][name]['kind']
        _need(type(row['cleanup']) is bool and _pin(row['variablesSha256'])
              and row==dict(proof,name=name,kind=kind,cleanup=row['cleanup'],
                            variablesSha256=row['variablesSha256']),'CALL_BINDING')
        counts[kind] += 1
        _need(counts[kind]<=plan['limits'][kind],'LIMIT')
        (checks if row['cleanup'] else forward).append(name)
        if index==split:
            _need(_encoded(counts)==_encoded(primary['counts']),'PRIMARY_COUNTS')
        if index>split:
            _need(row['cleanup'] and name==READBACK[index-split-1],'INDEPENDENT_READBACK')
    _need(_encoded(counts)==_encoded(closed['counts']) and forward.count('poll')==135
          and all(forward.count(k)==1 for k in ('upload','submit','owner_refresh'))
          and all(forward.count(k+'_add')==checks.count(k+'_remove')==1 for k in KINDS),'CALLS')


def _results(read, plan, primary, closed, journal):
    upload = plan['resources']['upload']
    expected = dict(version=2,operationId=plan['operationId'],execution='PROOF_ONLY',sourceCommit=SOURCE,
                    archiveSha256=ARCHIVE,sourceVerified=True,registryDigestVerified=True,grantsAbsent=True,
                    cleanup=dict.fromkeys(KINDS,'VERIFIED_ABSENT'),residuals=[],failure=None,
                    terminalState='SUCCESS',buildId=journal['buildId'],image=journal['image'],
                    uploadedArchiveSha256=upload['sha256'],uploadedArchiveBytes=upload['bytes'],
                    effectiveDockerfileSha256=upload['dockerfileSha256'],requestSha256=journal['requestSha256'],
                    resolvedInputs=plan['resources']['resolvedInputs'])
    for independent,row,name,status in ((False,primary,'result','BUILD_AWAITING_INDEPENDENT'),
                                        (True,closed,'independent-result','BUILT')):
        match = dict(expected,independent=independent,status=status,calls=row['calls'],counts=row['counts'])
        _need(_encoded(read(name))==_encoded(row)==_encoded(match),'RESULT')


def verify(folder,plan,primary,closed,binding):
    """Caller checks the exact source binding and directory identity at both dispatches."""
    try:
        return _verify(folder,plan,primary,closed,binding)
    except (KeyError,TypeError,OSError,AttributeError):
        raise ValueError('CLOSEOUT_INPUT') from None


def _verify(folder,plan,primary,closed,binding):
    _need(binding==BINDING and plan['stage']=='BUILD' and plan['execution']=='PROOF_ONLY'
          and plan['decision'] is plan['qualification'] is plan['sdkReview'] is None
          and plan['toolCommit']=='0'*40 and plan['sourceCommit']==SOURCE
          and plan['sourceManifestSha256']==MANIFEST and _digest(plan['dependencyManifests'])==DEPS
          and _digest(plan['inventory'])==INVENTORY,'BINDING')
    _need(folder.is_absolute() and folder.resolve(strict=True)==folder,'FOLDER')
    def read(name):
        return _read(folder/(name+'.json'))
    proof = dict(operationId=plan['operationId'],planSha256=_digest(plan))
    _need(read('attempt')==read('independent-attempt')==proof,'ATTEMPT')
    journal = read('journal')
    preflight = dict(proof,permissionSetsSha256=PERMISSIONS,credentialVerifiedPast=plan['window']['purgeEnd'],
                     submissionCutoff=plan['window']['cutoff'])
    _need(proof.items()<=journal.items() and journal['preflight']==preflight and journal['failure'] is None
          and journal['terminal']=='SUCCESS' and journal['generation']=='123'
          and journal['buildId']=='22222222-3333-4444-8555-666666666666' and _pin(journal['requestSha256'])
          and journal['image']=='us-east5-docker.pkg.dev/signmons/signmons/signmons-calldesk-backend@sha256:'+'a'*64
          and all(journal[k] is True for k in ('sourceVerified','registryDigestVerified','principalVerified',
                                                'uploaded','submitted')),'JOURNAL')
    _results(read,plan,primary,closed,journal)
    _grants(read,proof,journal)
    _ledger(read,plan,proof,primary,closed)
    # Five records, ten grant markers and the launch lock accompany the call ledger.
    _need((folder/'entry.lock').is_file() and not (folder/'entry.lock').is_symlink()
          and len(list(folder.iterdir()))==closed['calls']+16,'INVENTORY')
    return dict(bindingSha256=binding,execution='PROOF_ONLY',sameOperation=True,samePlan=True,
                sourceVerified=True,primaryPersisted=True,independentPersisted=True,grantsAbsent=True,
                grantsChecked=3,residuals=0,providerCleanupVerified=False,status='BUILT')
