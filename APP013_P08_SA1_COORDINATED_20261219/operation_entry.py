"""Locally exercise the operational path with separate synthetic committed decisions."""
import gzip
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from threading import Lock

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
from review_controls import digest, need, _reader
import operation_state as state
import operator_entry as op

native = op.native
GOV = 'bc94c24d41a4247a3f577917efcfee949450b440'
OUTPUT = HERE/'operation_results.json'
STATUS = dict(credential='VALID_THROUGH_CUTOFF',renewal='REPAIR_VERIFIED',
              BUILD_QUALIFY='BUILD_PREREQUISITES_QUALIFIED',policy='POLICY_VERIFIED',
              BUILD='BUILD_AWAITING_INDEPENDENT')
ACCESS_PURGE = 'LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED'
CLOSED = dict(credential=ACCESS_PURGE,renewal=ACCESS_PURGE,BUILD_QUALIFY='QUALIFICATION_PURGED',
              BUILD='BUILT')
CHILD = """import sys
sys.path.insert(0,sys.argv[1])
from operation_worker import work
work()
"""


def inputs():
    read = _reader(HERE.parent,GOV)
    raw = read(HERE.name+'/operator_results.json')
    need(digest(raw)=='a1f48c777fa4d759ab183bf3ff6c29646c33c742a495ac2c724e5b34b028042f'
         and json.loads(raw)['modules']==op.sources(),'OPERATOR_INPUT')
    plans,summary,_ = op.verified_inputs()
    need(summary['reviewSha256']==json.loads(raw)['reviewSha256'],'REVIEW')
    stage = _reader(native.ROOT,native.COMMIT)
    for path in ('test_release.py','test_qualification.py'):
        stage(native.SA1+path)
    return plans,summary


def archive(summary):
    # Reconstruct the exact USTAR stream from the 417 checked application blobs.
    manifest = json.loads(_reader(native.ROOT,native.COMMIT)(native.SA1+'build-inputs.json'))
    read = _reader(native.ROOT,summary['applicationSource'])
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf,mode='wb',filename='',mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for name,pin in sorted(manifest['files'].items()):
                body = read(name)
                need(digest(body)==pin['sha256'] and len(body)==pin['bytes'],'BLOB')
                info = tarfile.TarInfo(name)
                info.mode,info.size = pin['mode'],len(body)
                tar.addfile(info,io.BytesIO(body))
    data = buf.getvalue()
    need(digest(data)==summary['archive']['archiveSha256'],'ARCHIVE')
    return data


def sources():
    keys = ('operation_entry','operation_state','operation_worker','operation_access','operation_build')
    return {k+'.py':digest((HERE/(k+'.py')).read_bytes()) for k in keys}


class Operation(state.Session):
    def __init__(self,folder,plans,summary,data):
        super().__init__(folder,summary)
        self.plans,self.data = plans,data
        self.guard = Lock()
        self.active = None
        self.results = {}
        self.seals = {}
        self.started = set()

    def check_history(self):
        self.verify_binding()
        for (name,mode),claim in self.seals.items():
            self.confirm(name,mode,claim)
            self.confirm(name,mode+'.used',claim)
        need(len(self.log)==len(self.results),'HISTORY')
        previous = None
        for i,item in enumerate(self.log):
            name = item['name']
            need(name==state.ORDER[i] and item['primary']==digest(self.results[name])
                 and item['commit']==self.seals[name,'forward']['commit'],'RESULT_DRIFT')
            self.confirm(name,'complete',item)
            row = state.issue(name,self.ids,self.summary,previous)
            need(self.git('show',item['commit']+':decision.json')==state.encode(row),'HISTORY_DRIFT')
            previous = item

    def commit(self,row):
        with self.guard:
            self.check_history()
            return super().commit(row)

    def enter(self,name,revision,mode,now,elapsed):
        need(self.guard.acquire(blocking=False),'BUSY')
        try:
            need(mode in ('forward','cleanup') and (name,mode) not in self.started,'CONSUMED')
            self.check_history()
            closing = mode=='cleanup'
            need(name!='policy' or not closing,'NO_POLICY_CLEANUP')
            row = self.verify(name,revision,now,elapsed,closing)
            need(now==state.TIMES[name][-1 if closing else -2],'FIXTURE_CLOCK')
            key = 'BUILD' if name=='policy' else name
            pair = self.plans[key]
            need(digest(pair)==self.summary['reviews'][key]['requestSha256'] and
                 (name!='policy' or digest(pair['forward']['policy'])==row['requestSha256']),'PLAN')
            root = self.folder/('work-'+row['operationId'])
            task = dict(decision=row,commit=revision,mode=mode,pair=pair,now=now,elapsed=elapsed,
                        owner=self.owner,previousEnd=self.previous()['finished'] if self.log else -600,
                        credential=self.results.get('credential') if name=='renewal' else None,
                        qualification=self.results.get('BUILD_QUALIFY') if name in ('BUILD','policy') else None)
            if closing:
                need((name,'forward') in self.seals and self.active is not None and self.active['commit']==revision
                     and self.active['name']==name and self.active['primary']['finished']<now
                     and self.active['ledger']==state.snapshot(root)
                     and self.active['seal']==digest([revision,self.active['primary'],self.active['ledger']]),
                     'HANDOFF')
                task.update(primary=self.active['primary'],ledger=self.active['ledger'])
            else:
                need(self.active is None,'PENDING_CLEANUP')
                if name!='policy':
                    root.mkdir(mode=0o700)
                    task['workOwner'] = state.identity(root)
            self.verify_binding()
            claim = dict(commit=revision,payload=digest(task))
            self.started.add((name,mode))
            self.claim(name,mode,claim)
            task['claim'] = claim
            data = self.data if name=='BUILD' and not closing else b''
            child = subprocess.run([sys.executable,'-IBS','-c',CHILD,str(HERE)],cwd=self.folder,
                        env=dict(native.ENV,HOME=str(self.folder),TMPDIR=str(self.folder)),
                        input=state.encode(task)+b'\n'+data,capture_output=True,timeout=30)
            need(child.returncode==0 and not child.stderr and len(child.stdout)<=131072,'WORKER')
            result = json.loads(child.stdout)
            need(state.encode(result)==child.stdout and type(result['finished']) is int and
                 result['finished']>=now and result['status']==(CLOSED if closing else STATUS)[name],'RESULT')
            self.seals[name,mode] = claim
            self.check_history()
            if closing:
                need(result['finished']<state.PURGE[name] and result['rootAbsent'] is True
                     and not os.path.lexists(root),'PURGE')
                if name=='BUILD':
                    need(all(result[k] is True for k in ('sourceVerified','registryDigestVerified',
                                                         'grantsAbsent')),'CLOSEOUT')
                primary = self.active['primary']
            else:
                need(result['session']==row['session'] and result['operationId']==row['operationId'],'IDENTITY')
                if name=='policy':
                    need(result['cleanupAuthorityReviewed'] is True and
                         result['visibility']=='COMPLETE_ALLOW_DENY_NO_CONFLICT','POLICY')
                else:
                    need(result['finished']<state.TIMES[name][-1],'LATE_PRIMARY')
                    ledger = state.snapshot(root)
                    need(ledger['owner']==task['workOwner'],'OWNERSHIP')
                    self.active = dict(name=name,commit=revision,primary=result,ledger=ledger,
                                       seal=digest([revision,result,ledger]))
                    return json.loads(child.stdout)
                primary = result
            entry = dict(name=name,commit=revision,primary=digest(primary),
                         result=digest(result),finished=result['finished'])
            self.claim(name,'complete',entry)
            self.log.append(entry)
            self.results[name] = primary
            self.active = self.pending = None
            return result
        finally:
            self.guard.release()


def execute(folder,plans,summary,data):
    session = Operation(folder,plans,summary,data)
    rows = {}
    for name in state.ORDER:
        row = session.expected(name)
        revision = session.commit(row)
        now,close = state.TIMES[name][-2:]
        primary = session.enter(name,revision,'forward',now,now-row['recorded'])
        rows[name] = dict(status=primary['status'],finished=primary['finished'])
        if close is not None:
            result = session.enter(name,revision,'cleanup',close,close-row['recorded'])
            rows[name].update(cleanup=result['status'],purged=result['finished'])
    session.check_history()
    need(len(session.log)==5 and len(session.seals)==9 and not list(folder.glob('work-*'))
         and primary['simulatedSubmissions']==1,'COMPLETE')
    return dict(routes=rows,committedProofDecisions=len(session.log),workerProcesses=len(session.seals),
                simulatedSubmissions=primary['simulatedSubmissions'],independentPurges=4,
                proofReadback={k:result[k] for k in ('sourceVerified','registryDigestVerified','grantsAbsent')})


def report():
    code = sources()
    plans,summary = inputs()
    data = archive(summary)
    with tempfile.TemporaryDirectory(prefix='signmons-operation-') as temp:
        folder = Path(temp).resolve()
        result = execute(folder,plans,summary,data)
    native._checkout(native.ROOT,native.COMMIT)
    need(not os.path.lexists(folder) and sources()==code,'DRIFT')
    return dict(result,execution='PROOF_ONLY',source=summary['applicationSource'],toolCommit=native.COMMIT,
                governanceInput=GOV,modules=code,reviewSha256=summary['reviewSha256'],release='DISABLED',
                disposableStateRemoved=True,externalActionAuthorized=False,providerCalls=0,
                approvedSpendUsd=0,authentication='AUTH_OUTCOME_UNKNOWN',status='HOLD')


def main(args):
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and args in (['--check'],['--review']),'LOCAL_ONLY')
    raw = op.planner.encode(report())
    if args==['--check']:
        need(raw==OUTPUT.read_bytes(),'RESULT_DRIFT')
        print('Proof complete. Five decisions, one simulated submission, four independent purges. HOLD.')
    else:
        sys.stdout.buffer.write(raw)


if __name__=='__main__':
    main(sys.argv[1:])
