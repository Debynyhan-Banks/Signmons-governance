"""Local-only synthetic positive access workers and independent purge."""
import contextlib
import fcntl
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

import operation_access as a
import planner_access
import planner_build
import test_operation_build as build_tests
from review_controls import HERE, digest


class Access(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage = json.loads((HERE/'stage_results.json').read_bytes())
        desc = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.pairs = planner_access.plan(stage,desc)
        cls.stages = planner_build.plan(stage,desc)

    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(prefix='signmons-operation-'))
        self.enterContext(contextlib.chdir(folder))
        self.ctx = dict(execution='PROOF_ONLY',session=str(uuid4()),operationId=str(uuid4()),
                        targetOperationId=str(uuid4()),start=0,now=1)
        self.root = Path.cwd()/('work-'+self.ctx['operationId'])
        self.root.mkdir(mode=0o700)
        self.args = 'credential',self.pairs['credential'],self.ctx,self.root

    def test_both_workers(self):
        prior = None
        for name,finish in [('credential',72),('renewal',1001)]:
            start,now,end = a.SCHEDULE[name]
            ctx = dict(self.ctx,operationId=str(uuid4()),start=start,now=now)
            folder = Path.cwd()/('work-'+ctx['operationId'])
            folder.mkdir(mode=0o700)
            pair = self.pairs[name]
            result = a.run(name,pair,ctx,folder,prior)
            self.assertEqual(result['finished'],finish)
            with self.assertRaisesRegex(ValueError,'ROOT_USED'):
                a.run(name,pair,ctx,folder,prior)
            closed = a.cleanup(name,pair,dict(ctx,now=end),folder,result)
            self.assertEqual(closed['primarySha256'],digest(result))
            self.assertFalse(folder.exists())
            prior = result
        self.assertEqual((prior['writes'],prior['directHttps'],prior['roleWrites']),(1,9,0))

    def test_wrong_credential(self):
        result = a.run(*self.args)
        ctx = dict(self.ctx,operationId=str(uuid4()),start=360,now=361)
        folder = Path.cwd()/('work-'+ctx['operationId'])
        folder.mkdir(mode=0o700)
        for prior in (dict(result,cacheReserved=True),dict(result,session=str(uuid4())),dict(result,extra=True)):
            with self.assertRaisesRegex(ValueError,'PRIOR'):
                a.run('renewal',self.pairs['renewal'],ctx,folder,prior)
        self.assertFalse(any(folder.iterdir()))

    def test_bad_inputs(self):
        for ctx in (dict(self.ctx,now=True),dict(self.ctx,now=60),dict(self.ctx,execution='EXTERNAL')):
            with self.assertRaises(ValueError):
                a.run('credential',self.args[1],ctx,self.root)
        with self.assertRaisesRegex(ValueError,'ACCESS_PAIR'):
            a.run('credential',dict(self.args[1],live=True),self.ctx,self.root)
        with patch.object(a,'_coverage',return_value=3060),self.assertRaisesRegex(ValueError,'COVERAGE'):
            a.run(*self.args)
        self.assertFalse((self.root/'result.json').exists())

    def test_no_partial_purge_on_damage_or_lock(self):
        result = a.run(*self.args)
        files = set(self.root.iterdir())
        close = 'credential',self.args[1],dict(self.ctx,now=150),self.root,result
        with (self.root/'entry.lock').open() as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                a.cleanup(*close)
        (self.root/'attempt.json').write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'FILE_DRIFT'):
            a.cleanup(*close)
        self.assertEqual(set(self.root.iterdir()),files)

    def test_drift_and_missing_readback(self):
        original = a._Exchange.request
        for fault in ('POLICY_FRESH','FINAL_PERMISSIONS'):
            def inject(port,step,proposal):
                if step==fault:
                    return [] if step=='FINAL_PERMISSIONS' else dict(port.state,etag='conflict')
                return original(port,step,proposal)
            reserved = []
            with patch.object(a._Exchange,'request',inject),self.assertRaises(ValueError):
                a._renewal(dict(now=361,operationId=str(uuid4())),self.pairs['renewal']['forward'],reserved.append)
            self.assertEqual('http-5.json' in reserved,fault=='FINAL_PERMISSIONS')

    def test_policy_receipt(self):
        probe = build_tests.BuildTests('test_qualification_and_purge')
        probe.pairs = self.stages
        self.addCleanup(probe.doCleanups)
        probe.setUp()
        result = probe.invoke('BUILD_QUALIFY',probe.q)
        self.assertTrue(probe.invoke('BUILD_QUALIFY',dict(probe.q,now=2857),result)['rootAbsent'])
        receipt = result['receipt']
        ctx = dict(probe.q,operationId=str(uuid4()),start=2950,now=2950)
        self.build = self.stages['BUILD']
        self.assertTrue(a.policy(self.build,ctx,result)['cleanupAuthorityReviewed'])
        with patch.object(a,'_visibility',return_value=dict(a._visibility(),deny='UNKNOWN')):
            with self.assertRaisesRegex(ValueError,'VISIBILITY'):
                a.policy(self.build,ctx,result)
        receipt['checks']['ownerEffectiveAccess'] = 1
        with self.assertRaisesRegex(ValueError,'QUALIFICATION'):
            a.policy(self.build,ctx,result)
