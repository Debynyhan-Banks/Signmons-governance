"""Mutate only synthetic records in memory. No calls to a launcher or SDK."""
from pathlib import Path
import sys
import unittest

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import recovery_evidence as check
from review_controls import digest


class RecoveryEvidence(unittest.TestCase):
    def test_only_terminal_may_change(self):
        journal = dict(terminal='SUCCESS',operationId='fixture',generation='123')
        for primary,count in ((False,44),(True,195)):
            names = check.BASE|{f'call-{i:04d}.json' for i in range(1,count+1)}
            if primary:
                names |= check.MARKERS|{'independent-attempt.json','result.json'}
            before = dict.fromkeys(names,'a'*64)
            before['journal.json'] = digest(journal if primary else dict(journal,terminal=None))
            after = before|{'journal.json':digest(journal)}
            self.assertEqual(check._files(before,after,journal,primary),count)
            for name in ('attempt.json','call-0001.json','bucket-grant.json'):
                with self.assertRaisesRegex(ValueError,'PREFIX'):
                    check._files(before,after|{name:'b'*64},journal,primary)
            changed = dict(journal,generation='998')
            with self.assertRaisesRegex(ValueError,'PREFIX'):
                check._files(before,after|{'journal.json':digest(changed)},changed,primary)
            with self.assertRaisesRegex(ValueError,'PREFIX'):
                check._files(before|{'unreviewed':None},after,journal,primary)

    def calls(self,primary):
        proof = dict(operationId='fixture',planSha256='b'*64)
        names = (check.SUBMIT+['poll']*135+['source','registry']+check.REMOVE+check.prior.READBACK
                 if primary else check.SUBMIT+['poll','owner','owner_token','cache']+check.REMOVE)
        plan = dict(limits={'https':220},inventory=dict.fromkeys(names,{'kind':'https'}))
        rows = {}
        variables = {'poll':dict(buildId='build')}
        variables.update(dict.fromkeys(('submit','source','principal_source'),dict(generation='123')))
        sets = iter(('project','bucket','repository','identity','repository','project'))
        for n,name in enumerate(names,1):
            args = dict(kind=next(sets)) if name.endswith('_permissions') else variables.get(name,{})
            rows[f'call-{n:04d}'] = dict(proof,name=name,kind='https',variablesSha256=digest(args),
                                         cleanup=n>(180 if primary else 44))
        total = 203 if primary else 61
        closed = dict(buildId='build',calls=total,counts={'https':total})
        return rows,(plan,proof,closed,primary)

    def test_no_forward_resume_or_second_removal(self):
        for primary,start,total in ((False,44,61),(True,195,203)):
            rows,args = self.calls(primary)
            self.assertEqual(check._calls(rows.__getitem__,*args),total)
            for index,change in ((1,dict(operationId='foreign')),(43,dict(name='upload')),
                                (start,dict(planSha256='c'*64)),(start+1,dict(cleanup=False)),
                                (start+2,dict(name='submit')),(start+3,dict(name='project_remove')),
                                (total,dict(variablesSha256='d'*64)),(total,dict(cleanup=1))):
                name = f'call-{index:04d}'
                altered = rows|{name:rows[name]|change}
                with self.subTest(index=index,primary=primary),self.assertRaisesRegex(ValueError,'CALL_SEQUENCE'):
                    check._calls(altered.__getitem__,*args)
            args[2]['counts']['https'] -= 1
            with self.assertRaisesRegex(ValueError,'TOTALS'):
                check._calls(rows.__getitem__,*args)

    def test_terminal_success_cannot_imply_source_proof(self):
        plan = dict(window=dict(purgeEnd='end',cutoff='stop'))
        proof = dict(operationId='fixture',planSha256='b'*64)
        preflight = dict(proof,permissionSetsSha256=check.prior.PERMISSIONS,
                         credentialVerifiedPast='end',submissionCutoff='stop')
        journal = dict(proof,preflight=preflight,terminal='SUCCESS',generation='123',image=None,
                       failure=None,buildId='22222222-3333-4444-8555-666666666666',requestSha256='a'*64,
                       sourceVerified=False,registryDigestVerified=False,submitted=True,uploaded=True,
                       principalVerified=True)
        for field,value in (('sourceVerified',True),('registryDigestVerified',True),
                            ('failure','UNKNOWN'),('terminal',None),('submitted',False)):
            with self.assertRaisesRegex(ValueError,'JOURNAL'):
                check._unconfirmed(None,plan,proof,journal|{field:value},{})


if __name__=='__main__':
    unittest.main()
