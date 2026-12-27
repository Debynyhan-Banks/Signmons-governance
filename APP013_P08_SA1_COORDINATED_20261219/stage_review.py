"""Inspect the isolated backend revision only. No launch, session or approval mode."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0,str(HERE))

from review_controls import _reader, digest, need
import stage_inputs as inputs
import stage_native as native

RESULT = HERE/'stage_results.json'
BASE = HERE.parent.parent/inputs.OLD
FILES = ('stage_review.py','stage_inputs.py','stage_native.py')
SUBJECT = 'APP-013 3A: stage reviewed diagnostic sources in isolated disabled revision'
STAMP = '1798359755 -0500'


def sources():
    return {name:digest((HERE/name).read_bytes()) for name in FILES}


def revision(tree, parent):
    # Reproducible metadata without copying author contact details into the review.
    parent_headers = native._git('cat-file','commit',parent).split(b'\n\n',1)[0].splitlines()
    lines = [b'tree '+tree.encode(), b'parent '+parent.encode()]
    for key in (b'author ',b'committer '):
        identity, = [line.rsplit(b' ',2)[0] for line in parent_headers if line.startswith(key)]
        lines.append(identity+b' '+STAMP.encode())
    raw = b'\n'.join(lines)+b'\n\n'+SUBJECT.encode()+b'\n'
    need(raw==native._git('cat-file','commit',inputs.REVISION),'COMMIT_METADATA')
    return dict(parent=parent,tree=tree,commit=inputs.REVISION,identityFromParent=True,
                authorAndCommitterTime=STAMP,subject=SUBJECT,detached=True,checkout=inputs.STAGE.name)


def check_patch(get, read):
    package = json.loads(get('local_package_results.json'))
    pins = package['nativeFiles']
    need(len(pins)==14 and package['backendBase']==inputs.BASE and
         package['projectedGitTree']==inputs.TREE,'PATCH_IDENTITY')
    rows = native._git('diff-tree','--no-commit-id','--no-renames','-r','-z','--name-status',
                       inputs.BASE,inputs.REVISION)
    need(rows==b''.join(b'M\0'+key.encode()+b'\0' for key in sorted(pins)),'PATCH_SCOPE')
    previous = _reader(BASE,inputs.BASE)
    for key,expected in pins.items():
        need(digest(read(key))==expected and digest(previous(key))!=expected,'PATCH_BYTES')
    return dict(sha256=package['patchSha256'],replacements=len(pins),pathsSha256=digest(pins),
                historicalPathsPreserved=True)


def report():
    code = sources()
    native._checkout(inputs.STAGE,inputs.REVISION)
    # An unrelated copy with an identical HEAD cannot substitute for the paired project.
    common = subprocess.run(['/usr/bin/git','rev-parse','--path-format=absolute','--git-common-dir'],
                                     cwd=BASE,env=native.ENV,timeout=10,check=True,capture_output=True).stdout
    need(native._git('rev-parse','--path-format=absolute','--git-common-dir')==common,'PROJECT')
    gov = _reader(HERE.parent,inputs.GOV)
    def get(name):
        return gov(HERE.name+'/'+name)
    for name in ('local_package.py','review_controls.py'):
        get(name)
    rev = revision(inputs.TREE,inputs.BASE)
    patch = check_patch(get,_reader(inputs.STAGE,inputs.REVISION))
    binding = inputs.verify(inputs.STAGE,inputs.REVISION)
    original = binding['historical']
    need(original['toolCommit']!=rev['commit'] and original['checkout']!=rev['checkout']
         and b"git(B,'rev-parse','HEAD').decode().strip()==SOURCE" in get('on_demand_78.py'),
         'HISTORICAL_GATE')
    checks = native.verify(inputs.STAGE,inputs.REVISION)
    if checks['status']!='VERIFIED':
        raise ValueError(checks['firstRefusal'])
    need(checks['externalActionAuthorized'] is False and binding['externalActionAuthorized'] is False
         and checks['release']==binding['release']=='DISABLED'
         and binding['decision'] is binding['session'] is None and code==sources(),'DRIFT')
    return dict(binding,governanceInput=inputs.GOV,revision=rev,patch=patch,nativeSources=checks,
                modules=code,authentication='AUTH_OUTCOME_UNKNOWN',operatorInvoked=False,
                nativeAdmissionVerified=False,historicalApprovalReusable=False,providerCalls=0)


def main(args):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode
         and args in (['--check'],['--review']),'LOCAL_ONLY')
    raw = (json.dumps(report(),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if args==['--review']:
        sys.stdout.buffer.write(raw)
        return
    need(RESULT.read_bytes()==raw,'RESULT_DRIFT')
    print('Staged source verified. Historical operator bindings differ. HOLD. Release DISABLED.')


if __name__=='__main__':
    main(sys.argv[1:])
