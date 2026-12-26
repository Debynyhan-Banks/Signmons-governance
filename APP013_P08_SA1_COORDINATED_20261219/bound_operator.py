"""Enforce a single disabled candidate through the existing proof launcher."""
from copy import deepcopy
import json
import os
from pathlib import Path
import stat
import sys
from threading import Lock
from unittest.mock import patch

from review_controls import SA1, digest, need
import bound_sources
import bound_closeout
import continuous_review as proof
import continuous_worker as worker

# Pinned synthetic wall clock in the existing release fixture.
BASE = 1795950000 - 3420
STEPS = (
    ('BUILD_QUALIFY','qualificationWork',1837,2677),
    ('QUALIFY_PURGE','qualificationPurge',2857,2857),
    ('BUILD','buildSubmission',3479,6053),
    ('BUILD_CLOSEOUT','independentCleanup',6053,6149),
    ('BUILD_PURGE','buildPurge',6209,6209),
)


def ledger(folder):
    """Keep a private, exact snapshot between calls including cleanup and purge."""
    rows = {}
    for path in folder.iterdir():
        meta = path.lstat()
        need(stat.S_ISREG(meta.st_mode) and meta.st_uid==os.getuid() and meta.st_nlink==1
             and stat.S_IMODE(meta.st_mode)==0o600 and meta.st_size<=1048576
             and not path.name.endswith('.tmp'),'PENDING_RECORD')
        rows[path.name] = digest(path.read_bytes())
    return rows


def private(folder, expected):
    need(folder==expected and folder.resolve(strict=True)==folder,'ROOT')
    info = folder.lstat()
    need(stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode)==0o700
         and info.st_uid==os.getuid(),'PRIVATE')
    return info.st_dev,info.st_ino


class Operator:
    def __init__(self,root,record,pins,timeline,launch):
        self.root,self.record,self.pins = root,record,pins
        self.binding = bound_sources.verify(root,record,pins)
        self.timeline = timeline
        self.run,self.remove = launch.execute,launch.purge
        self.lock = Lock()
        self.failed = False
        self.steps = []
        self.handoff = self.primary = self.closed = self.checked = None

    @property
    def cleanup_required(self):
        return self.failed or len(self.steps)!=len(STEPS)

    def check(self):
        need(self.binding==bound_sources.verify(self.root,self.record,self.pins),'BINDING')

    def execute(self,plan,stage,*,ports,root,clock,monotonic,pause):
        return self.dispatch(stage,plan,root,clock,ports,monotonic,pause)

    def purge(self,plan,folder,*,clock):
        stage = 'QUALIFY_PURGE' if plan['stage']=='BUILD_QUALIFY' else 'BUILD_PURGE'
        return self.dispatch(stage,plan,folder,clock,None,None,None)

    def dispatch(self,stage,plan,folder,clock,ports,mono,pause):
        need(self.lock.acquire(blocking=False),'BUSY')
        try:
            need(not self.failed and len(self.steps)<len(STEPS),'STOPPED')
            self.failed = True
            expected,field,start,end = STEPS[len(self.steps)]
            need(stage==expected and self.timeline.pending==field,'ORDER')
            self.check()
            qualify = stage in ('BUILD_QUALIFY','QUALIFY_PURGE')
            purge = stage.endswith('_PURGE')
            need(plan['stage']==('BUILD_QUALIFY' if qualify else 'BUILD') and
                 plan['execution']=='PROOF_ONLY' and plan['toolCommit']=='0'*40 and
                 plan['decision'] is plan['qualification'] is None,'PROOF_ONLY')
            need(plan['sourceCommit']==bound_closeout.SOURCE and plan['sdkReview'] is None
                 and plan['sourceManifestSha256']==bound_closeout.MANIFEST
                 and digest(plan['dependencyManifests'])==bound_closeout.DEPS,'SOURCE_PLAN')
            need(clock()==BASE+start and (purge or mono()==start),'ENTRY_TIME')
            directory = self.root/('qualification' if qualify else 'build')
            owner = private(folder,directory)
            scope = digest([self.binding,plan,owner])
            if stage in ('BUILD_QUALIFY','BUILD'):
                need(not any(folder.iterdir()),'REUSE')
                if not qualify:
                    self.check_target(plan)
                self.scope = scope
            else:
                need(scope==self.scope and ledger(folder)==self.saved,'MIXED_INPUT')
            if purge:
                if not qualify:
                    need(self.closeout(folder,plan)==self.checked,'CLOSEOUT_DRIFT')
                result = self.remove(plan,folder,clock=clock)
                need(not os.path.lexists(folder),'RESIDUAL')
            else:
                need(ports.proof is True,'PORTS')
                result = self.run(plan,stage,ports=ports,root=folder,clock=clock,monotonic=mono,pause=pause)
                need(private(folder,directory)==owner,'OWNER')
                saved = ledger(folder)
                if stage=='BUILD_CLOSEOUT':
                    need(self.saved.items()<=saved.items(),'PRIMARY_DRIFT')
                self.capture(stage,folder,plan,result)
                need(saved==ledger(folder),'EVIDENCE_DRIFT')
                self.saved = saved
            need(scope==digest([self.binding,plan,owner]),'PLAN_DRIFT')
            self.check()
            need(clock()==BASE+end and (purge or mono()==end),'END_TIME')
            self.steps.append(stage)
            self.failed = False
            return result
        finally:
            self.lock.release()

    def check_target(self,plan):
        receipt = self.handoff
        need(self.seal==digest([self.binding,receipt]) and
             plan['operationId']==receipt['targetOperationId']!=receipt['operationId'] and
             plan['sourceManifestSha256']==receipt['sourceManifestSha256'] and
             plan['resources']['qualificationResourcesSha256']==receipt['resourcesSha256'] and
             plan['resources']['resolvedInputs']==receipt['observations']['resolvedInputs'] and
             receipt['qualifiedUntil']==plan['window']['purgeEnd'],'TARGET')

    def capture(self,stage,folder,plan,result):
        independent = stage=='BUILD_CLOSEOUT'
        name = 'independent-result.json' if independent else 'result.json'
        need(result['operationId']==plan['operationId'] and result['execution']=='PROOF_ONLY'
             and result['independent'] is independent and result['residuals']==[]
             and digest(json.loads((folder/name).read_bytes()))==digest(result),'RESULT')
        attempt = dict(operationId=plan['operationId'],planSha256=digest(plan))
        need(json.loads((folder/'attempt.json').read_bytes())==attempt,'ATTEMPT')
        if stage=='BUILD_QUALIFY':
            receipt = deepcopy(result['receipt'])
            need(receipt['execution']=='PROOF_ONLY' and receipt['operationId']==plan['operationId']
                 and receipt['targetOperationId']==plan['resources']['targetOperationId']
                 and receipt['sourceManifestSha256']==plan['sourceManifestSha256']
                 and receipt['stageScopeSha256']==digest({k:v for k,v in plan.items() if k!='decision'})
                 and receipt['resourcesSha256']==digest(receipt['observations'])
                 and receipt['status']==result['status']=='BUILD_PREREQUISITES_QUALIFIED'
                 and json.loads((folder/'journal.json').read_bytes())==dict(attempt,status=receipt['status']),
                 'QUALIFICATION')
            self.handoff,self.seal = receipt,digest([self.binding,receipt])
        elif independent:
            self.closed = deepcopy(result)
            self.checked = self.closeout(folder,plan)
        else:
            need(result['status']=='BUILD_AWAITING_INDEPENDENT','PRIMARY')
            self.primary = deepcopy(result)

    def closeout(self,folder,plan):
        self.check_target(plan)
        return bound_closeout.verify(folder,plan,self.primary,self.closed,self.binding)

    def result(self):
        need(not self.failed and self.steps==[step[0] for step in STEPS] and self.checked,'INCOMPLETE')
        self.check()
        return dict(bindingSha256=self.binding,steps=self.steps,closeout=self.checked,
                    cleanupStillRequired=self.cleanup_required,bothRootsAbsent=True,execution='PROOF_ONLY')


def child():
    stream = sys.stdin.buffer
    record,pins,packet,args,identity,windows = json.loads(stream.readline())
    root = Path.cwd()
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and root==Path.home(),'ISOLATION')
    sys.addaudithook(worker.deny)
    bound_sources.verify(root,record,pins)
    sys.path.insert(0,str(root/SA1))
    import launch
    need(Path(launch.__file__)==root/SA1/'launch.py','LAUNCH')
    timeline = proof.Timeline(args,identity,windows)
    op = Operator(root,record,pins,timeline,launch)
    with patch.object(launch,'execute',op.execute),patch.object(launch,'purge',op.purge):
        result = worker.run(root,packet,stream.read(),windows,progress=timeline)
    need(all(not os.path.lexists(root/name) for name in ('qualification','build')),'RESIDUAL')
    print(json.dumps(dict(run=dict(result=result,timing=timeline.result()),operator=op.result())))
