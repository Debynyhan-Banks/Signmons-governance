"""Exercise exact staged access gates in a denied, source-only child."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import operator_access as access
import planner_access as planner
from review_controls import _reader

GOV = '659c31531b6a90124751402ae064889e5bfae218'
CHILD = """import json,sys
sys.path.insert(0,sys.argv[1])
import operator_access as access
native=access.native
sys.path.insert(0,str(native.ROOT/native.SA1))
sys.addaudithook(native._offline)
for name,mode,pair in json.load(sys.stdin.buffer):
    try:
        result=access.dispatch(name,mode,pair)
    except ValueError as error:
        if str(error) not in ('PAIR_DRIFT','ROUTE'):
            raise
        result=str(error)
    print(json.dumps(result))
"""


class AccessEntries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage = json.loads((HERE/'stage_results.json').read_bytes())
        descriptors = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.pairs = planner.plan(stage,descriptors)

    def launch(self,batch):
        native = access.native
        run = subprocess.run([sys.executable,'-IBS','-c',CHILD,str(HERE)],cwd=native.ROOT,
                             env=dict(native.ENV,HOME=str(native.ROOT)),check=False,timeout=30,
                             input=json.dumps(batch).encode(),capture_output=True)
        self.assertEqual(run.returncode,0,run.stderr.decode())
        self.assertFalse(run.stderr)
        return [json.loads(row) for row in run.stdout.splitlines()]

    def test_committed_guard_terms(self):
        read = _reader(HERE.parent,GOV)
        self.assertEqual(len(access.verify_templates(read)),4)
        for changed in access.TEMPLATES:
            with self.subTest(changed=changed),self.assertRaisesRegex(ValueError,'ACCESS_TEMPLATE'):
                access.verify_templates(lambda path: read(path)+(b' ' if path==changed else b''))

    def test_native_entries(self):
        for name,expected in [('credential',{'authority.committed':'COMMITTED_REFERENCE'}),
                              ('renewal',{'renewal_preflight.binding':'R11_UNBOUND',
                                          'contract.read_receipt':'RECEIPT_REFERENCE'})]:
            for mode in ('forward','cleanup'):
                result = expected.copy()
                if mode=='cleanup':
                    result[name+'_closeout.worker_exit'] = 'WORKER_EXIT_UNCONFIRMED'
                with self.subTest(name=name,mode=mode):
                    self.assertEqual(self.launch([[name,mode,self.pairs[name]]]),[result])

    def test_mixed_pairs_or_authority_rejected(self):
        bad = []
        for name,pair in self.pairs.items():
            for mode,request in pair.items():
                for key,value in [('externalActionAuthorized',True),('decision',{}),('approvedSpendUsd',False),
                                  ('workerExitConfirmed',True),('toolCommit','f'*40),('forwardSha256','0'*64)]:
                    bad.append([name,mode,pair|{mode:request|{key:value}}])
        bad.append(['renewal','cleanup',self.pairs['credential']])
        self.assertEqual(self.launch(bad),['PAIR_DRIFT']*len(bad))

    def test_unexpected_refusals_propagate(self):
        def wrong():
            raise ValueError('OTHER')
        with self.assertRaisesRegex(ValueError,'OTHER'):
            access._refusal(ValueError,'EXPECTED',wrong)
        with self.assertRaisesRegex(ValueError,'ADMISSION_ACCEPTED'):
            access._refusal(ValueError,'EXPECTED',lambda:None)


if __name__=='__main__':
    unittest.main()
