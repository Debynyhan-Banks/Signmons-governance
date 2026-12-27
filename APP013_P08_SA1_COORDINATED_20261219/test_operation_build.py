"""Separate isolated proof processes, real staged ports and temporary files only."""
from copy import deepcopy
import json
import io
import gzip
import tarfile
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import planner_build
import stage_native as native

CHILD = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import operation_build as worker
import stage_native as native
sys.path.insert(0,str(native.ROOT/native.SA1))
def guard(event,args):
    if event.startswith(('subprocess.','socket.','sqlite3.')) or event in ('os.system','os.exec'):
        raise RuntimeError('OFFLINE')
    if event=='open' and isinstance(args[0],str):
        path = Path(args[0]).absolute()
        if not path.is_relative_to(Path.cwd()):
            native._offline(event,args)
sys.addaudithook(guard)
name,pair,ctx,primary,qualification = json.loads(sys.stdin.buffer.readline())
folder = Path.cwd()/('work-'+ctx['operationId'])
try:
    if primary is None:
        out = worker.run(name,pair,ctx,folder,sys.stdin.buffer.read(),qualification)
    else:
        out = worker.cleanup(name,pair,ctx,folder,primary,qualification)
except ValueError as exc:
    out = dict(refused=str(exc))
print(json.dumps(out))
"""


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage = json.loads((HERE/'stage_results.json').read_bytes())
        d = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        cls.pairs = planner_build.plan(stage,d)

    def setUp(self):
        tmp = TemporaryDirectory(prefix='signmons-operation-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        session,target,operation = (str(uuid4()) for _ in range(3))
        self.q = dict(session=session,operationId=operation,targetOperationId=target,
                      start=1778,now=1779,execution='PROOF_ONLY')
        self.b = dict(self.q,operationId=target,start=3420,now=3421)
        for op in (operation,target):
            (self.root/('work-'+op)).mkdir(mode=0o700)

    def invoke(self,name,ctx,primary=None,qualification=None,archive=b''):
        data = json.dumps([name,self.pairs[name],ctx,primary,qualification]).encode()+b'\n'+archive
        child = subprocess.run([sys.executable,'-IBS','-c',CHILD,str(HERE)],cwd=self.root,
                               env=dict(PATH='/usr/bin:/bin',HOME=str(self.root),TMPDIR=str(self.root)),
                               input=data,capture_output=True,timeout=25)
        self.assertEqual(child.returncode,0,child.stderr)
        self.assertFalse(child.stderr)
        return json.loads(child.stdout)

    def test_qualification_and_purge(self):
        result = self.invoke('BUILD_QUALIFY',self.q)
        self.assertEqual(result.get('status'),'BUILD_PREREQUISITES_QUALIFIED',result)
        self.assertEqual(result['receipt']['execution'],'PROOF_ONLY')
        self.assertEqual(self.invoke('BUILD_QUALIFY',self.q),dict(refused='REPLAY'))
        close = dict(self.q,now=2857)
        wrong = deepcopy(result)
        wrong['receipt']['principal'] = 'another'
        self.assertEqual(self.invoke('BUILD_QUALIFY',close,wrong),dict(refused='RECEIPT'))
        self.assertEqual(self.invoke('BUILD_QUALIFY',close,result),
                         dict(status='QUALIFICATION_PURGED',finished=2857,rootAbsent=True))

    def test_build_and_fresh_independent_process(self):
        m = json.loads((native.ROOT/native.SA1/'build-inputs.json').read_bytes())
        body = io.BytesIO()
        with tarfile.open(fileobj=body,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for name,pin in sorted(m['files'].items()):
                source = native.ROOT/name
                self.assertTrue(source.resolve()==source and source.is_relative_to(native.ROOT))
                raw = source.read_bytes()
                self.assertEqual(planner_build.digest(raw),pin['sha256'])
                info = tarfile.TarInfo(name)
                info.size,info.mode = len(raw),pin['mode']
                tar.addfile(info,io.BytesIO(raw))
        out = io.BytesIO()
        with gzip.GzipFile(fileobj=out,mode='wb',filename='',mtime=0) as gz:
            gz.write(body.getvalue())
        q = self.invoke('BUILD_QUALIFY',self.q)
        self.assertTrue(self.invoke('BUILD_QUALIFY',dict(self.q,now=2857),q)['rootAbsent'])
        b = self.invoke('BUILD',self.b,qualification=q,archive=out.getvalue())
        self.assertEqual(b.get('status'),'BUILD_AWAITING_INDEPENDENT',b)
        self.assertEqual(b['simulatedSubmissions'],1)
        close = dict(self.b,now=6209)
        bad = deepcopy(b)
        bad['fixture']['members']['bucket'] = True
        self.assertEqual(self.invoke('BUILD',close,bad,q),dict(refused='FIXTURE'))
        self.assertEqual(self.invoke('BUILD',close,b|dict(planSha256='0'*64),q),dict(refused='HANDOFF'))
        self.assertEqual(self.invoke('BUILD',close,b,q),dict(status='BUILT',rootAbsent=True,finished=6365,
                        sourceVerified=True,registryDigestVerified=True,grantsAbsent=True))
        self.assertFalse(any(self.root.iterdir()))

    def test_reject_wrong_scope(self):
        for change,reason in ((dict(execution='EXTERNAL'),'CONTEXT'),(dict(now=1838),'TIME'),
                              (dict(targetOperationId=self.q['operationId']),'IDENTITY')):
            self.assertEqual(self.invoke('BUILD_QUALIFY',self.q|change),dict(refused=reason))
        self.assertEqual(self.invoke('BUILD',self.b),dict(refused='QUALIFICATION'))
        result = self.invoke('BUILD_QUALIFY',self.q)
        self.assertEqual(self.invoke('BUILD',self.b,qualification=result),dict(refused='ARCHIVE'))
        result['receipt']['targetOperationId'] = str(uuid4())
        self.assertEqual(self.invoke('BUILD',self.b,qualification=result),dict(refused='RECEIPT'))


if __name__=='__main__':
    unittest.main()
