"""One disabled qualification-to-Build run on the reviewed first-run timeline."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import MappingProxyType

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import disabled_package as pkg
import first_run_timing as rule
from review_controls import digest, need

OUT = HERE/'continuous_results.json'
FIRST = rule.ORDER.index('qualificationWork')


class Timeline:
    """Drive the disabled operator at the fixture's actual stage transitions."""
    def __init__(self,args,identity,windows):
        self.windows = MappingProxyType({k:tuple(v) for k,v in windows.items()})
        windows = dict(self.windows)
        name = 'synthetic-'+identity+'-continuous'
        changes = {k:(end-start)*1000 for k,(start,end) in windows.items()}
        self.rows = rule.fixture_events(name,changes)
        need(digest(pkg.schedule(args,self.rows))==digest(windows),'SCHEDULE')
        self.op = pkg.worker.Operator(args,identity,name)
        self.cursor = self.active = 0
        self.pending = None
        self.last = windows[rule.ORDER[0]][0]
        self.ends = {}
        # Credential, renewal and qualification decision inputs are synthetic
        # budget fixtures. The projected worker drives every later transition.
        for key in rule.ORDER[:FIRST]:
            self(key,'begin',windows[key][0])
            self(key,'end',windows[key][1])

    def __call__(self,key,phase,offset):
        need(self.cursor<len(self.rows) and key==rule.ORDER[self.cursor],'ORDER')
        need(type(offset) is int and offset>=self.last,'CLOCK')
        start,end = self.windows[key]
        if phase=='begin':
            need(self.pending is None and offset==start,'START')
            need(self.op.begin(key,self.active,self.active),'DISPATCH')
            self.pending = key
        else:
            need(self.pending==key and phase=='end' and offset==end,'END')
            elapsed = (offset-start)*1000
            self.active += elapsed
            need(self.op.finish(self.rows[self.cursor],self.active,self.active),'COMPLETE')
            self.ends[key] = offset
            self.pending = None
            self.cursor += 1
        self.last = offset

    def result(self):
        status = self.op.summary()
        need(self.cursor==len(rule.ORDER) and self.pending is None and
             status['reason']=='SYNTHETIC_COMPLETE' and status['stopForward'] is True,'INCOMPLETE')
        return dict(status=status,stageEnds={k:self.ends[k] for k in rule.ORDER[FIRST:]})


def code_hashes():
    names = ('continuous_sources.py','continuous_gate.py','continuous_worker.py','continuous_review.py')
    need(all((HERE/n).resolve()==HERE/n for n in names),'CODE_PATH')
    return {name:digest((HERE/name).read_bytes()) for name in names}


CHILD = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import continuous_review as review
import continuous_worker as worker
stream=sys.stdin.buffer
packet,args,identity,windows=json.loads(stream.readline())
progress=review.Timeline(args,identity,windows)
result=worker.run(Path.cwd(),packet,stream.read(),windows,progress=progress)
print(json.dumps(dict(result=result,timing=progress.result())))"""


def simulate(args,identity,windows):
    prior = pkg.prior
    review,old,packet,projection,pins,_,_ = prior.assemble()
    need(digest(review)==rule.REVIEW,'INPUT')
    with TemporaryDirectory(prefix='signmons-joint-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-poll-proof-preparation'
        root.mkdir(mode=0o700)
        archive = prior.poll.prior.prepare_archive(root,old)
        need(projection.stage(root)['candidateSha256']==pins,'PROJECTION')
        for name in review['descriptors']['renewal']['sourceFiles']:
            path = root/name
            if not path.exists():
                need(name not in pins and path.resolve()==path and root in path.parents,'SOURCE_PATH')
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as stream:
                    stream.write(projection.read(name))
        mirror = parent/'signmons-continuous-proof'
        root.rename(mirror)
        prior.verify_tree(mirror,review,pins)
        header = json.dumps([packet,args,identity,windows],allow_nan=False).encode()
        proc = subprocess.run([sys.executable,'-IB','-c',CHILD,str(HERE)],
            cwd=mirror,env=dict(HOME=str(mirror),TMPDIR=str(mirror),PATH='/usr/bin:/bin'),
            input=header+b'\n'+archive,timeout=100,capture_output=True)
        need(proc.returncode==0 and not proc.stderr and len(proc.stdout)<8192,'WORKER')
        data = json.loads(proc.stdout)
        prior.verify_tree(mirror,review,pins)
    need(not os.path.lexists(parent),'RESIDUAL')
    return data


def validate(data,identity,windows):
    ends = {k:windows[k][1] for k in rule.ORDER[FIRST:]}
    expected = dict(mode='PROOF_ONLY',qualificationStart=1778,checkedAt=2677,
                    qualificationPurgeDeadline=2858,gapSeconds=562,legacyGapRejected=True,
                    sameTarget=True,entryOffset=59,forwardPolls=135,simulatedSubmissions=1,
                    proofStatus='BUILT',grantsAbsent=True,sourceVerified=True,
                    registryDigestVerified=True,proofRootsAbsent=True,
                    refusals=['cleanup','policy','target','source','late','replay'],stageEnds=ends)
    need(digest(data['result'])==digest(expected),'PROOF')
    fixture = 'synthetic-'+identity+'-continuous'
    changes = {k:(end-start)*1000 for k,(start,end) in windows.items()}
    transcript = digest([pkg.worker.RULE,identity,fixture,rule.fixture_events(fixture,changes)])
    final = dict(rule.HOLD,reason='SYNTHETIC_COMPLETE',stopped=False,completedFields=25,
                 pendingField=None,packageSha256=identity,fixture=fixture,transcriptSha256=transcript,
                 cleanupStillRequired=False,stopForward=True)
    need(digest(data)==digest(dict(result=expected,timing=dict(status=final,stageEnds=ends))),'TRANSCRIPT')


def report():
    from continuous_sources import audit
    pins = code_hashes()
    summary,args,windows = audit()
    identity = digest(dict(sourceAudit=summary,modules=pins))
    data = simulate(args,identity,windows)
    validate(data,identity,windows)
    need(pins==code_hashes() and digest(audit())==digest([summary,args,windows]),'DRIFT')
    return dict(rule.HOLD,sourceAudit=summary,modules=pins,simulationSha256=identity,
                sameQualificationTimeline=True,operationalSourceCommit=None,
                liveOperatorInstalled=False,providerCleanupVerified=False,**data)


def main(args):
    need(args in (['--check'],['--review']) and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode,'OFFLINE_ONLY')
    raw = pkg.prior.encoded(report())
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('Continuous synthetic proof verified. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
