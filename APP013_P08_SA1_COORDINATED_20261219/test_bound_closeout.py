"""Adversarial checks for synthetic proof records, with no runner or provider."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bound_closeout as check

PIN = '1'*64
PROOF = dict(operationId='test-build',planSha256=PIN)


class CloseoutTests(unittest.TestCase):
    def test_private_record_encoding_and_links(self):
        with TemporaryDirectory() as temporary:
            path = Path(temporary)/'attempt.json'
            path.write_bytes(check._encoded(PROOF))
            path.chmod(0o600)
            self.assertEqual(check._read(path),PROOF)
            link = path.with_name('link')
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                check._read(link)
            path.write_bytes(b'{"operationId":"a","operationId":"b"}')
            with self.assertRaises(ValueError):
                check._read(path)
            path.write_bytes(check._encoded(PROOF))
            path.chmod(0o644)
            with self.assertRaises(ValueError):
                check._read(path)

    def test_wrong_binding_or_authority(self):
        for binding,mode in ((PIN,'PROOF_ONLY'),(check.BINDING,'EXTERNAL')):
            with self.assertRaisesRegex(ValueError,'BINDING'):
                check.verify(None,dict(stage='BUILD',execution=mode),{},{},binding)

    def test_grant_evidence(self):
        bucket = dict.fromkeys(('bucketBeforeSha256','bucketContentSha256','bucketGrantSha256'),PIN)
        journal = dict(bucket,intents=list(check.KINDS),uncertain=[],projectBeforeSha256=PIN,
                       projectContentSha256=PIN,projectGrantSha256=PIN,quotaRoleSha256=PIN,
                       repositoryGrantSha256=PIN)
        rows = {'bucket-grant':PROOF|bucket}
        for kind in check.KINDS:
            proof = PROOF|bucket if kind=='bucket' else dict(PROOF,kind=kind)
            for suffix in ('cleanup-check','remove-attempt','absent'):
                rows[kind+'-'+suffix] = proof.copy()
            if kind!='repository':
                rows[kind+'-absent']['restoredSha256'] = PIN
        check._grants(rows.__getitem__,PROOF,journal)
        for name in rows:
            changed = deepcopy(rows)
            changed[name]['planSha256'] = '2'*64
            with self.subTest(name=name),self.assertRaises(ValueError):
                check._grants(changed.__getitem__,PROOF,journal)
        with self.assertRaises(ValueError):
            check._grants(rows.__getitem__,PROOF,dict(journal,uncertain=['project']))

    def test_ledger_rejects_mixed_attempts_and_wrong_phase(self):
        forward = ['owner_refresh']+[k+'_add' for k in check.KINDS]+['upload','submit']+['poll']*135
        normal = forward+[k+'_remove' for k in check.KINDS]
        names = normal+check.READBACK
        plan = dict(limits={'https':220},inventory=dict.fromkeys(names,dict(kind='https')))
        rows = {f'call-{n:04d}':dict(PROOF,name=name,kind='https',cleanup=n>len(forward),variablesSha256=PIN)
                for n,name in enumerate(names,1)}
        results = [dict(calls=len(seq),counts={'https':len(seq)}) for seq in (normal,names)]
        check._ledger(rows.__getitem__,plan,PROOF,*results)
        for index,change in ((1,dict(operationId='foreign')),(2,dict(planSha256='2'*64)),
                             (len(names),dict(cleanup=False)),(len(names),dict(name='owner'))):
            changed = deepcopy(rows)
            changed[f'call-{index:04d}'].update(change)
            with self.subTest(index=index),self.assertRaises(ValueError):
                check._ledger(changed.__getitem__,plan,PROOF,*results)

    def test_results_require_clean_independent_success(self):
        upload = dict(sha256=PIN,bytes=123,dockerfileSha256=PIN)
        plan = dict(operationId='test-build',resources=dict(upload=upload,resolvedInputs={}))
        journal = dict(buildId='fixture',image='fixture',requestSha256=PIN)
        base = dict(journal,version=2,operationId='test-build',execution='PROOF_ONLY',sourceCommit=check.SOURCE,
                    archiveSha256=check.ARCHIVE,sourceVerified=True,registryDigestVerified=True,grantsAbsent=True,
                    cleanup=dict.fromkeys(check.KINDS,'VERIFIED_ABSENT'),residuals=[],failure=None,
                    terminalState='SUCCESS',uploadedArchiveSha256=PIN,uploadedArchiveBytes=123,
                    effectiveDockerfileSha256=PIN,resolvedInputs={},calls=1,counts={})
        primary = dict(base,status='BUILD_AWAITING_INDEPENDENT',independent=False)
        closed = dict(base,status='BUILT',independent=True)
        rows = {'result':primary,'independent-result':closed}
        check._results(rows.__getitem__,plan,primary,closed,journal)
        for change in (dict(independent=1),dict(residuals=['project']),dict(grantsAbsent=False),
                       dict(sourceCommit='f'*40),dict(archiveSha256=PIN),dict(failure='UNKNOWN')):
            bad = dict(closed,**change)
            with self.assertRaises(ValueError):
                check._results({'result':primary,'independent-result':bad}.__getitem__,plan,primary,bad,journal)
        with self.assertRaises(ValueError):
            check._results(rows.__getitem__,plan,dict(primary,calls=2),closed,journal)


if __name__=='__main__':
    unittest.main()
