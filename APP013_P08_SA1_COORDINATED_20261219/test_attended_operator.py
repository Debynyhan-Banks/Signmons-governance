"""Synthetic private inputs only. No repository approvals or native execution."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import attended_operator as a
from attended_operator import digest, stamp

O = 1800000000
TIMES = [(-130,-120,72,150),(210,240,1001,1418),(1600,1658,2017,2857),
         (2890,2900,2951,None),(3200,3260,None,None)]


class Fixture:
    """Inert in-memory rows. These are deliberately absent from governance Git."""
    review = 'f'*40

    def __init__(self,inputs):
        self.inputs = inputs
        self.data = {}
        p,s,_,launch,_ = inputs
        ids = {k:str(uuid4()) for k in a.ORDER}
        self.session = str(uuid4())
        self.packet = dict(session=self.session,stages=[])
        session = dict(owner=a.OWNER,session=self.session,review=self.review,operations=ids,
                       reviewSha256=s['reviewSha256'],toolCommit=s['toolCommit'],
                       applicationSource=s['applicationSource'],externalActionAuthorized=False,
                       packageSha256=digest(a.modules()))
        self.packet['setup'] = self.add('SESSION','REVIEW',session,1)
        qualification,prior,previous = None,None,None
        for index,name in enumerate(a.ORDER):
            ap,rec,end,done = TIMES[index]
            w = a.clock.window(name,O,O+ap,O+rec,prior)
            plan = a.scope(inputs,session,name,w,qualification)
            scope = digest({k:v for k,v in plan.items() if k!='decision'})
            body = dict(owner=a.OWNER,operationId=ids[name],decision=a.ACTIONS[name],
                        externalActionAuthorized=True,scopeSha256=scope)
            if name=='BUILD':
                f = p[name]['forward']
                body['coordinatedReview'] = dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
                    cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS',cleanupAuthorityReviewed=True,
                    role=f['roles']['conditionalProject'],principal=f['principal'],
                    quotaStart=stamp(O+3420),quotaEnd=stamp(O+6900),
                    accountIdSha256=f['accountIdSha256'],ownerRefreshOnce=True)
            commit = 2+index*2
            response = dict(owner=a.OWNER,text='synthetic test only '+name,session=self.session,
                            operationId=ids[name],action=a.ACTIONS[name],approvedAt=stamp(O+ap),
                            scopeSha256=scope,disposition='APPROVED_ONCE',affirmativeReviewed=True)
            refs = dict(decision=self.add(name,'DECISION',body,commit),
                        response=self.add(name,'RESPONSE',response,commit))
            approval = dict(owner=a.OWNER,session=self.session,operationId=ids[name],
                targetOperationId=ids['BUILD'],stage=name,oneUse=True,retry=False,noOverlapConfirmed=True,
                approvedAt=stamp(O+ap),recordedAt=stamp(O+rec),recordedMonotonicNs=(1000+rec)*a.clock.NS,
                reachableFrom=stamp(O-120),reachableThrough=stamp(O+7200),review=self.review,
                reviewSha256=s['reviewSha256'],sessionSha256=digest(session),
                requestSha256=s['reviews'][name]['requestSha256'],scopeSha256=scope,
                priorEvidenceSha256=digest(previous),decisionSha256=refs['decision']['sha256'],
                approvedAllowanceUsd=int(name=='BUILD'),window=w,
                ownerResponseSha256=digest(response['text'].encode()))
            refs['approval'] = self.add(name,'APPROVAL',approval,commit)
            self.packet['stages'].append(refs)
            if name=='BUILD':
                break
            result = dict(operationId=ids[name],execution='EXTERNAL',decisionCommit=refs['decision']['commit'],
                          decisionSha256=digest(body),scopeSha256=scope,completedAt=stamp(O+end))
            if name=='credential':
                result.update(status='VALID_THROUGH_CUTOFF',validThrough=stamp(O+3060),groupAbsent=True,
                    localResiduals=[],cliReserved=1,cacheReserved=1,exitCode=0,outputDisposition='OS_DEVNULL',
                    configurationUnchanged=True,leaderReaped=True,onTime=True)
            elif name=='renewal':
                f = p[name]['forward']
                obs = dict(outcome='REPAIR_VERIFIED',policyWrite='ACKNOWLEDGED',roleWrite='NOT_DISPATCHED',
                    policyDeltaVerified=True,finalRoleMatches=True,accountIdVerified=True,roleReadbackMatches=True,
                    accountPermissions={k:k!='iam.serviceAccounts.getAccessToken' for k in f['accountPermissions']},
                    finalPermissions=dict.fromkeys(f['finalPermissions'],True),
                    ledger=[dict(step=k,httpStatus=200,category='HTTP_RESPONSE') for k in f['steps']])
                result.update(category='OBSERVATION_COMPLETE',phase='HTTP',observation=obs,onTime=True,
                    normalProcessReturn=True,configurationUnchanged=True,expiry=stamp(O+6960),
                    writes=1,cliReservations=2,directHttps=9,directCacheReads=0,sql=0)
            elif name=='BUILD_QUALIFY':
                obs = {k:plan['resources'][k] for k in ('projectNumberSha256','billingAccountSha256')}
                obs.update(bucketLifecycleRules=0,bucketRetentionPresent=False,bucketSha256='1'*64,
                    bucketSoftDeleteSeconds='UNREPORTED',bucketVersioningEnabled=False,
                    costDisposition='CONTINUING_STORAGE_IMAGE_LOG_COSTS_POSSIBLE',encryption='GOOGLE_MANAGED',
                    repositoryCleanupDryRun=False,repositoryCleanupPolicies=0,repositorySha256='2'*64,
                    retentionPolicy='RETAIN_REVIEWED_EXISTING_POLICY',credentialCoverageScope='THIS_QUALIFICATION_ONLY',credentialCoveredUntil=stamp(O+2858),
                    buildPrincipalAccess='PENDING_POST_GRANT',resolvedInputs=dict(
                        node='docker.io/library/node@sha256:'+'a'*64,
                        builder='gcr.io/cloud-builders/docker@sha256:'+'b'*64))
                q = dict(version=2,execution='EXTERNAL',operationId=ids[name],targetOperationId=ids['BUILD'],
                    status='BUILD_PREREQUISITES_QUALIFIED',sourceManifestSha256=plan['sourceManifestSha256'],
                    checkedAt=stamp(O+end),inventorySha256=digest(plan['inventory']),stageScopeSha256=scope,
                    principal=launch.c.OWNER,qualifiedUntil=stamp(O+6900),resourcesSha256=digest(obs),
                    observations=obs,checks=dict.fromkeys(('owner','billing','services','resources',
                                                            'ownerEffectiveAccess','retention'),True))
                result.update(status=q['status'],receipt=q,residuals=[],independent=False,calls=32,
                              counts=dict(sql=0,cli=10,https=21,cache=1))
                refs['receipt'] = self.add(name,'RECEIPT',q,commit+1)
                qualification = refs['receipt'],q
            else:
                result.update(status='POLICY_VERIFIED',principal=p['BUILD']['forward']['principal'],
                    resource='//cloudresourcemanager.googleapis.com/projects/signmons',
                    permission='serviceusage.services.use',allow='MISSING',deny='PERMITS',boundary='PERMITS',
                    visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',cleanupAuthorityReviewed=True,
                    qualificationSha256=digest(qualification[1]))
            refs['result'] = self.add(name,'RESULT',result,commit+1)
            if done is not None:
                closed = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',completedAt=stamp(O+done),
                    operationId=ids[name],decisionCommit=refs['decision']['commit'],resultSha256=digest(result),
                    workerExitConfirmed=True,retry=False,rootAbsent=True,providerCleanupCalls=0,beforePurgeEnd=True)
                if name=='BUILD_QUALIFY':
                    closed.update(credentialCachePurged=False,globalReleaseLockPreserved=True,
                           qualificationStatus=result['status'],canonicalRoot='/private/tmp/signmons-sa1-build-qualify-'+ids[name])
                else:
                    closed.update(sdkCachePreserved=True,beforeCloseoutEnd=True)
                refs['purge'] = self.add(name,'PURGE',closed,commit+1)
            prior,previous = O+(end if done is None else done),refs

    def add(self,name,kind,row,number):
        key = a.filename(self.session,name,kind)
        self.data[key] = row
        return dict(path=key,commit=f'{number:040x}',sha256=digest(row))

    def read(self,ref,path,after):
        a.need(ref['path']==path,'PATH')
        return json.dumps(self.data[path]).encode()

    def current(self,session,name):
        a.need(session==self.session,'SESSION')

    def packet_at(self,index):
        packet = deepcopy(self.packet)
        packet['stages'] = packet['stages'][:index+1]
        row = packet['stages'][-1]
        packet['stages'][-1] = {k:row[k] for k in ('approval','response','decision')}
        return packet


class Attended(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()
        cls.fixture = Fixture(cls.inputs)

    def test_five_distinct_stages_native_compatibility(self):
        for i,name in enumerate(a.ORDER):
            packet = self.fixture.packet_at(i)
            binding,w,mono,plan = a.resolve(self.fixture,packet,self.inputs)
            self.assertEqual(binding['name'],name)
            self.assertEqual(binding['packetSha256'],digest(packet))
            self.assertEqual(binding['expiresNs'],mono+(w['purgeEnd']-w['recorded'])*a.clock.NS)
            if name in a.NATIVE:
                self.assertEqual(binding['planSha256'],digest(plan))
                self.assertEqual(self.inputs[3].validate(plan,name)[1],'run')
            if name=='BUILD':
                self.assertEqual(self.inputs[3].validate(plan,'BUILD_CLOSEOUT')[1],'closeout')
                self.assertEqual(plan['qualification'],packet['stages'][2]['receipt'])

    def test_records_fail_closed(self):
        for i,kind,key,bad in [
            (0,'response','affirmativeReviewed',False),(0,'approval','noOverlapConfirmed',False),
            (0,'decision','externalActionAuthorized',1),(0,'result','validThrough',stamp(O+3000)),
            (0,'purge','rootAbsent',False),(1,'result','writes',0),(1,'purge','workerExitConfirmed',False),
            (2,'receipt','execution','PROOF_ONLY'),(2,'approval','recordedMonotonicNs',1),
            (2,'decision','session','extra'),(2,'result','execution','PROOF_ONLY'),
            (3,'result','visibility','UNKNOWN'),(3,'result','deny','UNKNOWN'),
            (4,'approval','approvedAllowanceUsd',True),(4,'decision','scopeSha256','0'*64)]:
            keypath = self.fixture.packet['stages'][i][kind]['path']
            old = self.fixture.data[keypath]
            with self.subTest(stage=i,kind=kind,key=key),patch.dict(self.fixture.data,{keypath:old|{key:bad}}):
                with self.assertRaises(ValueError):
                    a.resolve(self.fixture,self.fixture.packet,self.inputs)

    def test_inconsistent_results_before_policy(self):
        for index,field,value in [(1,'status','UNKNOWN'),(1,'residuals',['UNKNOWN']),
                                  (2,'independent',True),(2,'calls',0),(2,'counts',{'sql':1}),
                                  (2,'version',1),(2,'billingAccountSha256',None),(2,'projectNumberSha256',None),
                                  (2,'resolvedInputs',None),(2,'buildPrincipalAccess',None)]:
            packet = self.fixture.packet_at(3)
            rows = packet['stages'][index]
            data = deepcopy(self.fixture.data)
            res = data[rows['result']['path']]
            if field in ('version','billingAccountSha256','projectNumberSha256','resolvedInputs','buildPrincipalAccess'):
                q = res['receipt']
                (q if field=='version' else q['observations'])[field] = value
                q['resourcesSha256'] = digest(q['observations'])
            else:
                res[field] = value
            data[rows['purge']['path']]['resultSha256'] = digest(res)
            with self.subTest(field=field),patch.object(self.fixture,'data',data),self.assertRaises(ValueError):
                a.resolve(self.fixture,packet,self.inputs)

    def test_missing_or_reordered_evidence(self):
        for field in ('decision','purge','result','receipt'):
            packet = self.fixture.packet_at(4)
            del packet['stages'][2][field]
            with self.assertRaisesRegex(ValueError,'EVIDENCE'):
                a.resolve(self.fixture,packet,self.inputs)
        packet = self.fixture.packet_at(4)
        packet['stages'][0],packet['stages'][1] = packet['stages'][1],packet['stages'][0]
        with self.assertRaises(ValueError):
            a.resolve(self.fixture,packet,self.inputs)

    def test_private_git_reader(self):
        self.run_private_git(False)

    def test_committed_credential_entry_and_deleted_result(self):
        self.run_private_git(True)

    def run_private_git(self,entry):
        with tempfile.TemporaryDirectory(prefix='signmons-records-') as temp:
            root = Path(temp).resolve()
            def git(*args):
                return subprocess.run(['/usr/bin/git','--no-replace-objects',*args],cwd=root,
                    env=dict(a.prior.native.ENV,HOME=str(root),GIT_AUTHOR_NAME='Fixture',
                             GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='test@example.invalid',
                             GIT_COMMITTER_EMAIL='test@example.invalid'),capture_output=True,check=True).stdout
            git('init','--quiet','--template=','.')
            p = root/'row.json'
            p.write_bytes(b'{}')
            git('add','row.json')
            git('commit','-qm','disposable input')
            first = git('rev-parse','HEAD').decode().strip()
            p.write_bytes(b'{"value":1}')
            git('commit','-qam','template')
            second = git('rev-parse','HEAD').decode().strip()
            if entry:
                self.check_entry(root,git,first)
                return
            new = root/'added.json'
            new.write_bytes(b'{}')
            git('add','added.json')
            git('commit','-qm','new input')
            head = git('rev-parse','HEAD').decode().strip()
            records = object.__new__(a.Records)
            records.head,records.line = head,[head,second,first]
            with patch.object(a,'git',git),patch.object(a,'HERE',root/'subdir'):
                ref = dict(path=new.name,commit=head,sha256=digest(b'{}'))
                self.assertEqual(records.read(ref,new.name,second),b'{}')
                for bad in [ref|dict(commit=second,path=p.name),ref|dict(sha256='a'*64)]:
                    with self.assertRaises(ValueError):
                        records.read(bad,bad['path'],first)

    def check_entry(self,root,git,first):
        fixture = Fixture(self.inputs)
        folder = root/HERE.name
        folder.mkdir()
        for name in (*a.modules(),a.OUTPUT.name):
            (folder/name).write_bytes((HERE/name).read_bytes())
        def commit(message,*refs):
            for ref in refs:
                raw = json.dumps(fixture.data[ref['path']],sort_keys=True,separators=(',',':')).encode()
                (root/ref['path']).write_bytes(raw)
                ref['sha256'] = digest(raw)
            git('add','.')
            git('commit','-qm',message)
            head = git('rev-parse','HEAD').decode().strip()
            for ref in refs:
                ref['commit'] = head
            return head
        review = commit('synthetic review')
        packet = fixture.packet_at(0)
        session = fixture.data[packet['setup']['path']]
        session['review'] = review
        commit('synthetic session',packet['setup'])
        stage = packet['stages'][0]
        fixture.data[stage['approval']['path']].update(review=review,sessionSha256=digest(session))
        decision = commit('synthetic credential',*stage.values())
        branch = git('branch','--show-current').decode().strip()
        with (patch.multiple(a,HERE=folder,git=git,BASE=first,BRANCH=branch),
              patch.object(a,'manifest',return_value=json.loads(a.OUTPUT.read_bytes())),
              patch.object(a,'load_inputs',return_value=self.inputs),
              patch.object(a.clock.time,'time_ns',return_value=(O+1)*a.clock.NS),
              patch.object(a.clock.time,'monotonic_ns',return_value=1001*a.clock.NS)):
            binding,_,_,_ = a.prepare(review,packet,'forward')
            self.assertEqual(binding['decisionCommit'],decision)
            result = root/a.filename(packet['session'],'credential','RESULT')
            result.write_bytes(b'{}')
            commit('synthetic result')
            result.unlink()
            commit('deleted synthetic result')
            with self.assertRaisesRegex(ValueError,'SUPERSEDED'):
                a.prepare(review,packet,'forward')

    def test_cli_cannot_start(self):
        for args in ([],['--execute'],['--approve'],['--inspect','test','run','bad']):
            with self.assertRaises(ValueError):
                a.main(args)


if __name__=='__main__':
    unittest.main()
