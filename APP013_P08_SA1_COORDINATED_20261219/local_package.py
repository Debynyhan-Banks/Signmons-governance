"""Assemble the disabled SA1 source patch and verify its native Git tree offline."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))

import bound_sources
import candidate_review as candidate
import continuous_sources
import integrated_review
import package_clock
import recovery_review as recovery
from review_controls import _reader, digest, need

GOV = '3d9154f1ba4acb0e3f2274b7c2a50c3b7dc2919f'
RESULT = HERE/'local_package_results.json'
FILES = ('local_package.py','package_worker.py','package_clock.py','package_handoff.py')


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw)+raw, usedforsecurity=False).hexdigest()


def render(read, files):
    chunks = []
    for path, after in sorted(files.items()):
        before = read(path)
        need(before != after and before.endswith(b'\n') and after.endswith(b'\n'), 'PATCH_INPUT')
        chunks.append(f'diff --git a/{path} b/{path}\nindex {blob(before)}..{blob(after)} 100644\n')
        chunks.extend(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True),
                                           'a/'+path, 'b/'+path))
    return ''.join(chunks).encode()


def projected_tree(patch, files):
    # Never write the original repository's object store, index, refs or worktree.
    with TemporaryDirectory(prefix='signmons-index-') as tmp:
        sandbox = Path(tmp).resolve()
        env = dict(PATH='/usr/bin:/bin', HOME=tmp, GIT_CONFIG_NOSYSTEM='1',
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL='',
                   GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
        def git(*args, data=b'', cwd=sandbox):
            return subprocess.run(['/usr/bin/git','--no-replace-objects',*args], cwd=cwd, env=env,
                                  input=data, capture_output=True, timeout=30, check=True).stdout
        objects = git('rev-parse','--path-format=absolute','--git-path','objects',
                      cwd=candidate.ROOT).decode().strip()
        git('init','--bare','--quiet','--template=')
        env['GIT_ALTERNATE_OBJECT_DIRECTORIES'] = objects
        git('read-tree',candidate.COMMIT)
        git('apply','--cached','--whitespace=error-all','-',data=patch)
        tree = git('write-tree').decode().strip()
        changed = git('diff-tree','--no-renames','-r','--name-only','-z',candidate.COMMIT,tree)
        need(changed==b''.join(k.encode()+b'\0' for k in sorted(files)), 'PATCH_SCOPE')
        for name, raw in files.items():
            need(git('ls-tree',tree,'--',name)==f'100644 blob {blob(raw)}\t{name}\n'.encode()
                 and git('cat-file','blob',tree+':'+name)==raw, 'PATCH_BYTES')
    need(not os.path.lexists(sandbox),'INDEX_RESIDUAL')
    return tree


def transfer(root, identity, key, command, extra=b''):
    child = package_clock.run_bounded(
        [sys.executable,'-IB',str(package_clock.WORKER),command,identity],
        seconds=60,cwd=root,input=key+extra)
    need(child.returncode==0 and not child.stderr and len(child.stdout)<=8192,'TRANSFER')
    return json.loads(child.stdout)


def recover_case(case, record, packet, args, windows, old, files, read, expected):
    from interruption_worker import CASES
    import recovery_claim
    with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-continuous-candidate'
        root.mkdir(mode=0o700)
        archive = integrated_review.poll.prior.prepare_archive(root,old)
        candidate.stage(root,files,record['sourceLocations'],read)
        pins = candidate.snapshot(root,read,files)
        binding = bound_sources.verify(root,record,pins)
        identity = os.urandom(32).hex()
        header = [record,pins,packet,args,identity,windows]
        data = json.dumps([case,header],allow_nan=False).encode()+b'\n'+archive
        handoff,stop = recovery.invoke(root,recovery.CAPTURE,data,CASES[case][1])
        recovery.prior.interrupted(root,case,stop)
        need(handoff['case']==case and digest(recovery.prior.snapshot(parent))==handoff['seal'],'SEAL')
        token = digest([identity,binding,handoff,stop])
        payload = json.dumps([record,pins,identity,handoff,stop,token],allow_nan=False).encode()
        key = os.urandom(32)
        timer = package_clock.Deadline('independentCleanup',remaining_seconds=180)
        need(transfer(root,identity,key,'save',payload)=={'saved':True},'SAVE')
        seal = handoff['seal']
        del handoff, payload, token
        # The saving process has exited. No serialized fixture is passed to its successor.
        timer.remaining()
        outcome = transfer(root,identity,key,'recover')
        timer.finish()
        need(set(outcome)=={'state','evidence','start','cleanupSeconds','purgedAt'}
             and digest(outcome)==digest({k:expected[k] for k in outcome})
             and outcome['state']==recovery_claim.inspect(root,identity,seal)
             and outcome['state']['status']=='RECOVERED'
             and outcome['evidence']['newForwardCalls']==0,'CLOSEOUT')
        need(transfer(root,identity,key,'recover')=={'refused':'HANDOFF_CONSUMED'},'REPLAY')
        need(recovery.prior.invoke(root,data,0)['reason']=='CLAIM_CONSUMED'
             and candidate.snapshot(root,read,files)==pins,'RESTART')
    need(not os.path.lexists(parent),'RESIDUAL')
    return dict(status=outcome['evidence']['status'],forwardCalls=0,cleanupReplayRefused=True,
                forwardReplayRefused=True,fixtureRemoved=True)


def report():
    def modules():
        return {name:digest((HERE/name).read_bytes()) for name in FILES}
    code = modules()
    gov = _reader(HERE.parent,GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
    previous = json.loads(get('recovery_results.json'))
    for item in ('continuous','bound','interruption','recovery'):
        for name,pin in json.loads(get(item+'_results.json'))['modules'].items():
            need(digest(get(name))==pin,'HISTORY')
    for name in ('candidate_review.py','continuous_sources.py','review_controls.py',
                 'disabled_operator.py','poll_worker.py','first_run_timing.py'):
        get(name)
    record = json.loads(get('candidate_results.json'))
    need(digest(get('candidate_results.json'))==bound_sources.RECORD
         and candidate.COMMIT==record['candidateCommit']==previous['candidateCommit'],'COMMIT')
    summary,args,windows = continuous_sources.audit()
    review,old,packet,_,pins,_,_ = integrated_review.assemble()
    need(summary==json.loads(get('continuous_results.json'))['sourceAudit']
         and digest(review)==json.loads(get('integrated_review.json'))['reviewSha256'],'INPUT')
    read = _reader(candidate.ROOT,candidate.COMMIT)
    files,links,tools = candidate.committed(read,pins)
    need(candidate.check_sources(read,files,review,packet)==record['sourceLocations']
         and record['links']==links and record['tools']==tools,'SOURCES')
    patch = render(read,files)
    tree = projected_tree(patch,files)
    forms = review['forms']
    need(set(forms)=={'credential','renewal','qualification','policy','build'}
         and all(form['decision'] is None and form['externalActionAuthorized'] is False
                 and all(v is None for v in form['required'].values()) for form in forms.values()),'DECISIONS')
    cases = {case:recover_case(case,record,packet,args,windows,old,files,read,previous['cases'][case])
             for case in recovery.OFFSETS}
    need(code==modules() and render(read,files)==patch and
         candidate.committed(read,pins)==(files,links,tools),'DRIFT')
    result = dict(package_clock.rule.HOLD,governanceInput=GOV,backendBase=candidate.COMMIT,
                  modules=code,patchSha256=digest(patch),projectedGitTree=tree,archive=record['archive'],
                  nativeFiles=pins,links=links,renewalMatches=31,buildDependencyMatches=2,
                  decisionsRequired={k:sorted(f['required']) for k,f in forms.items()},
                  descriptors=review['descriptorSha256'],formsSha256=digest(forms),
                  liveOperatorInstalled=False,toolCommit=None,providerCleanupVerified=False,
                  historicalApprovalReusable=False,scope='LOCAL_ONLY',recoveredFixtures=cases)
    return result,patch


def main(argv):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and
         argv in (['--check'],['--review'],['--patch']),'OFFLINE_ONLY')
    result,patch = report()
    raw = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if argv==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(RESULT.read_bytes()==raw,'RESULT_DRIFT')
        if argv==['--patch']:
            sys.stdout.buffer.write(patch)
        else:
            print('Local package verified. HOLD. Release DISABLED. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
