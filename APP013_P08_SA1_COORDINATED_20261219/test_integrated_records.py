"""Synthetic inputs and simulated Git reads only. No publication or approvals."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import integrated_records as writer
from integrated_records import a, digest, encode
from test_attended_operator import Fixture, O


class Writer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = a.load_inputs()

    def setUp(self):
        f = self.fixture = Fixture(self.inputs)
        f.head = 'a'*40
        self.session = f.data[f.packet['setup']['path']]
        self.refs = {ref['path']:ref for refs in f.packet['stages'] for ref in refs.values()}
        self.refs[f.packet['setup']['path']] = f.packet['setup']
        self.reused = False
        self.elapsed = 1
        for mock in (patch.object(a,'Records',return_value=f),patch.object(a,'git',self.git),
                     patch.object(a,'load_inputs',return_value=self.inputs)):
            mock.start()
            self.addCleanup(mock.stop)

    def git(self,*args):
        if args[0]=='rev-parse':
            return self.fixture.head.encode()
        if args[0]=='log':
            if '--full-history' in args:
                return b'old' if self.reused else b''
            return self.refs[args[-1]]['commit'].encode()
        self.assertEqual(args[0],'show')
        commit,path = args[-1].split(':')
        self.assertEqual(commit,self.refs[path]['commit'])
        return encode(self.fixture.data[path])

    def rows(self,name,kinds):
        return {k:deepcopy(self.fixture.data[a.filename(self.fixture.session,name,k)]) for k in kinds}

    def write(self,name,rows):
        rec = rows.get('APPROVAL',{}).get('window',{}).get('recorded',O+7200)
        with (patch.object(writer.time,'time_ns',return_value=(rec+self.elapsed)*a.clock.NS),
              patch.object(writer.time,'monotonic_ns',return_value=(rec-O+1000+self.elapsed)*a.clock.NS)):
            if 'RESULT' in rows:
                with self.assertRaisesRegex(ValueError,'COMPLETION_REQUIRED'):
                    writer.bundle(self.session,name,rows)
                raw = writer._encode_checked(self.session,name,rows)
            else:
                raw = writer.bundle(self.session,name,rows)
        self.assertEqual(raw,{a.filename(self.fixture.session,name,k):encode(v) for k,v in rows.items()})
        return raw

    def test_writes_each_kind_and_reconstructs_refs(self):
        self.write('SESSION',{'REVIEW':self.session})
        for i,name in enumerate(a.ORDER):
            with self.subTest(name=name):
                self.assertEqual(writer.packet(self.fixture,self.session,name),self.fixture.packet_at(i))
                self.write(name,self.rows(name,writer.TRIPLE))
                if name!='BUILD':
                    self.write(name,self.rows(name,writer.FINAL[name]))

    def test_incomplete_replayed_and_untrusted(self):
        name = 'credential'
        rows = self.rows(name,writer.TRIPLE)
        for kind,attr,bad in [('RESPONSE','affirmativeReviewed',1),('RESPONSE','text','yes'),
                              ('RESPONSE','owner','unknown'),('RESPONSE','disposition','NO'),
                              ('RESPONSE','action',a.ACTIONS['BUILD']),('APPROVAL','noOverlapConfirmed',False),
                              ('APPROVAL','approvedAllowanceUsd',1),('APPROVAL','oneUse',False),
                              ('APPROVAL','approvedAt',a.stamp(O-150)),('DECISION','extra',False)]:
            changed = deepcopy(rows)
            changed[kind][attr] = bad
            with self.subTest(field=attr),self.assertRaises(ValueError):
                self.write(name,changed)
        for changed in [{}, {'DECISION':rows['DECISION']}, dict(rows,RESULT={}),dict(rows,RESPONSE={})]:
            with self.assertRaises(ValueError):
                self.write(name,changed)
        self.reused = True
        with self.assertRaisesRegex(ValueError,'REUSED_PATH'):
            self.write(name,rows)

    def test_no_stale_or_future_recording(self):
        for name,delay in [('policy',60),('credential',120),('renewal',-1)]:
            self.elapsed = delay
            with self.assertRaisesRegex(ValueError,'RECORD_CLOCK'):
                self.write(name,self.rows(name,writer.TRIPLE))

    def test_binding_and_commit_mismatch(self):
        changed = dict(self.session,owner='not the owner')
        with self.assertRaises(ValueError):
            writer.bundle(changed,'SESSION',dict(REVIEW=changed))
        name = 'renewal'
        rows = self.rows(name,writer.TRIPLE)
        rows['APPROVAL']['priorEvidenceSha256']='a'*64
        with self.assertRaises(ValueError):
            self.write(name,rows)
        for stage,kind,key in [('credential','PURGE','rootAbsent'),('BUILD_QUALIFY','RECEIPT','inventorySha256'),
                               ('policy','RESULT','qualificationSha256'),('renewal','RESULT','decisionCommit')]:
            rows = self.rows(stage,writer.FINAL[stage])
            rows[kind][key] = False
            with self.subTest(stage=stage),self.assertRaises(ValueError):
                self.write(stage,rows)

    def test_final_build_and_forged_or_partial_closeout(self):
        b,_,_,plan = a.resolve(self.fixture,self.fixture.packet_at(4),self.inputs)
        c = self.inputs[3].c
        upload = plan['resources']['upload']
        op = b['operationId']
        row = dict(version=2, operationId=op, execution='EXTERNAL', sourceCommit=c.APPLICATION_SOURCE,
            archiveSha256=c.APPLICATION_ARCHIVE, sourceVerified=True, registryDigestVerified=True,
            grantsAbsent=True, cleanup=dict.fromkeys(('project','bucket','repository'),'VERIFIED_ABSENT'),
            residuals=[], failure=None, terminalState='SUCCESS', uploadedArchiveSha256=upload['sha256'],
            uploadedArchiveBytes=upload['bytes'], effectiveDockerfileSha256=upload['dockerfileSha256'],
            resolvedInputs=plan['resources']['resolvedInputs'], decisionCommit=b['decisionCommit'],
            decisionSha256=b['decisionSha256'], scopeSha256=b['scopeSha256'], completedAt=a.stamp(O+4655),
            image=c.IMAGE_PREFIX+'@sha256:'+'1'*64,buildId=str(uuid4()),requestSha256='2'*64,
            status='BUILD_AWAITING_INDEPENDENT',independent=False,calls=63,counts=dict(cli=12,https=50,cache=1,sql=0))
        close = dict(row,status='BUILT',independent=True,completedAt=a.stamp(O+6305),calls=72,
                     counts=dict(cli=15,https=55,cache=2,sql=0))
        purge = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',operationId=op,
            decisionCommit=b['decisionCommit'],resultSha256=digest(close),rootAbsent=True,
            workerExitConfirmed=True,retry=False,providerCleanupCalls=0,beforePurgeEnd=True,
            credentialCachePurged=False,globalReleaseLockPreserved=True,
            canonicalRoot='/private/tmp/signmons-sa1-build-'+op,completedAt=a.stamp(O+6365))
        rows = dict(RESULT=row,INDEPENDENT=close,PURGE=purge)
        self.write('BUILD',rows)
        for key,bad in [('image',c.IMAGE_PREFIX+'@sha256:'+'3'*64), ('independent',False),
                        ('calls',0),('grantsAbsent',False),('completedAt',a.stamp(O+6840)),
                        ('residuals',['project']),('requestSha256','4'*64)]:
            changed = deepcopy(rows)
            changed['INDEPENDENT'][key] = bad
            changed['PURGE']['resultSha256'] = digest(changed['INDEPENDENT'])
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.write('BUILD',changed)
        with self.assertRaises(ValueError):
            self.write('BUILD',dict(RESULT=row,PURGE=purge))


if __name__=='__main__':
    unittest.main()
