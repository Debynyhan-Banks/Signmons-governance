"""Run the unmodified native entry points under the same isolated source-only guard."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import operator_build as operator
import planner_build
import stage_native as native

CHILD = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import operator_build as operator
import stage_native as native
sys.path.insert(0,str(native.ROOT/native.SA1))
name,mode,pair = json.loads(sys.stdin.buffer.read())
sys.addaudithook(native._offline)
print(json.dumps(operator.dispatch(name,mode,pair)))
"""


class BuildOperatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage = json.loads((HERE/'stage_results.json').read_bytes())
        d = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.pairs = planner_build.plan(stage,d)

    def test_real_refusals(self):
        for name,pair in self.pairs.items():
            for mode in ('forward','cleanup'):
                with self.subTest(name=name,mode=mode):
                    run = subprocess.run([sys.executable,'-IBS','-c',CHILD,str(HERE)],cwd=native.ROOT,
                        env=dict(native.ENV,HOME=str(native.ROOT)),capture_output=True,timeout=15,
                        input=json.dumps([name,mode,pair]).encode())
                    self.assertEqual(run.returncode,0,run.stderr)
                    self.assertFalse(run.stderr)
                    target = 'launch.execute:' if mode=='forward' else 'launch.purge:'
                    expected = {target+name:'STAGE_IDENTITY'}
                    if name=='BUILD' and mode=='cleanup':
                        expected['launch.execute:BUILD_CLOSEOUT'] = 'STAGE_IDENTITY'
                    self.assertEqual(json.loads(run.stdout),expected)

    def test_reviewed_pair_pins(self):
        report = json.loads((HERE/'planner_results.json').read_bytes())
        for name,pair in self.pairs.items():
            self.assertEqual(operator.PAIRS[name],report['reviews'][name]['requestSha256'])
            self.assertEqual(operator.digest(pair),operator.PAIRS[name])

    def test_no_fallback_or_mixed_route(self):
        for name,mode in (('DEPLOY','forward'),('BUILD_CLOSEOUT','cleanup'),('BUILD','purge'),
                          ('BUILD',True),('BUILD','run')):
            with self.assertRaisesRegex(ValueError,'^ROUTE$'):
                operator.dispatch(name,mode,self.pairs['BUILD'])
        for name,pair in self.pairs.items():
            other = 'BUILD' if name=='BUILD_QUALIFY' else 'BUILD_QUALIFY'
            with self.assertRaisesRegex(ValueError,'^PAIR$'):
                operator.dispatch(name,'cleanup',dict(pair,cleanup=self.pairs[other]['cleanup']))

    def test_mutation_stops_both_routes_before_native_imports(self):
        for name,source in self.pairs.items():
            for group,key,value in [('forward','toolCommit',native.PARENT),('cleanup','decision',{}),
                                    ('cleanup','forwardRetryAllowed',True),('cleanup','attemptSha256','a'*64),
                                    ('cleanup','approvedSpendUsd',False),('forward','externalActionAuthorized',True),
                                    ('nativeInputs','execution','EXTERNAL'),('nativeInputs','execution','PROOF_ONLY'),
                                    ('nativeInputs','operationId','bound'),('nativeInputs','inventory',{}),
                                    ('nativeInputs','decision',{}),('nativeInputs','sdkReview',{})]:
                pair = deepcopy(source)
                row = pair['forward']['nativeInputs'] if group=='nativeInputs' else pair[group]
                row[key] = value
                pair['cleanup']['forwardSha256'] = operator.digest(pair['forward'])
                for mode in ('forward','cleanup'):
                    with self.subTest(name=name,mode=mode,key=key), self.assertRaisesRegex(ValueError,'^PAIR$'):
                        operator.dispatch(name,mode,pair)


if __name__=='__main__':
    unittest.main()
