"""Verify the committed disabled candidate in disposable local rehearsals only."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
from review_controls import APP, SA1, _reader, digest, need

GOV = '47ab516aae5fbdfa43923e6ddf4f79c04ac961f5'
COMMIT = '566de6765a5a1735cd2ada3293ab40e347a46863'
ROOT = HERE.parent.parent/'signmons-backend-r08-recovery'
PREFIX = 'evidence/APP-013/p08-disabled-candidate-20261226/'
TREE = PREFIX+'tree/'
OUT = HERE/'candidate_results.json'
TOOLS = ('candidate.py','links.py','test_candidate.py','test_links.py','README.md')


def inventory(rows, pins):
    names = {PREFIX+name for name in TOOLS} | {TREE+k for k in pins}
    for row in rows.split(b'\0')[:-1]:
        meta, name = row.split(b'\t',1)
        need(meta.split()[:2]==[b'100644',b'blob'] and name.decode() in names,'GIT_ENTRY')
        names.remove(name.decode())
    need(not names,'GIT_INCOMPLETE')


def committed(read, pins):
    env = dict(PATH='/usr/bin:/bin',GIT_ALLOW_PROTOCOL='',GIT_NO_LAZY_FETCH='1',
               GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0')
    rows = subprocess.run(['/usr/bin/git','--no-replace-objects','ls-tree','-rz',COMMIT,'--',PREFIX],
                          cwd=ROOT,env=env,check=True,capture_output=True,timeout=30).stdout
    inventory(rows,pins)
    tools = {k:digest(read(PREFIX+k)) for k in TOOLS}
    sys.path.insert(0,str(ROOT/PREFIX))
    try:
        import candidate
        import links
    finally:
        sys.path.remove(str(ROOT/PREFIX))
    need(all(Path(m.__file__)==ROOT/PREFIX/(m.__name__+'.py') for m in (candidate,links)),'IMPORT')
    files = {k:read(TREE+k) for k in pins}
    need({k:digest(v) for k,v in files.items()}==pins and candidate.load()==files,'GIT_SOURCE')
    counts = links.verify(files)
    for name in links.unchanged(files):
        read(name)
    return files,counts,tools


def check_sources(read, files, review, packet):
    binding = review['descriptors']
    renewal = binding['renewal']['sourceFiles']
    deps = {APP+k:v for k,v in binding['build']['dependencies'].items()}
    need(len(renewal)==31 and len(deps)==2 and len(renewal.keys() & files.keys())==5
         and deps.keys()<=files.keys(),'SCOPE')
    sources = {**renewal,**deps}
    locations = {k:TREE+k if k in files else k for k in sources}
    need({k:digest(read(v)) for k,v in locations.items()}==sources,'SOURCE_LINK')
    manifest = json.loads(files[SA1+'build-inputs.json'])
    need(len(manifest['files'])==packet['archive']['fileCount']==417,'ARCHIVE_SIZE')
    for name,meta in manifest['files'].items():
        raw = read(name)
        need(not name.startswith('evidence/') and digest(raw)==meta['sha256']
             and len(raw)==meta['bytes'],'APP_SOURCE')
    return locations


def stage(root, files, locations, read):
    need(root.resolve()==root and root.name=='signmons-continuous-candidate'
         and root.parent.name.startswith('signmons-candidate-')
         and not any(p in (ROOT,HERE.parent) or os.path.lexists(p/'.git')
                     for p in (root,*root.parents))
         and all(p.is_dir() and p.stat().st_mode & 0o777==0o700
                 and p.stat().st_uid==os.getuid() for p in (root,root.parent)),'PRIVATE_ROOT')
    need(digest({k:digest(v) for k,v in files.items()})=='c9f9d375550d0b3d47bf1d86f697115735c179a3041fb542ac9cc3a18d317f08'
         and digest(locations)=='9fede83ec2e2bcbc3a82a1cfe17fd15309d26e725936d772a09fbe290197dbc8',
         'STAGE_INPUT')
    # The prior fixture supplies the runtime layout only. Replace all 14 paths
    # from the candidate commit before importing or executing any proof code.
    for name in files.keys() | locations.keys():
        path = root/name
        need(root in path.parents and path.resolve()==path and
             ((name not in files and not path.exists()) or
              (path.is_file() and path.stat().st_nlink==1)),'DESTINATION')
    for name,raw in files.items():
        (root/name).write_bytes(raw)
    for name,source in locations.items():
        path = root/name
        need(root in path.parents and path.resolve()==path,'DESTINATION')
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as out:
                out.write(read(source))


def snapshot(root, read, files):
    # Two compiled policy fixtures are pinned outputs. The parser package
    # link is part of the historical native fixture and never a source path.
    policy = json.loads(read(APP+'p08-local-preparation-20261022/plan.json'))['compiledHashes']
    pg = root/'node_modules/pg'
    need(pg.is_symlink() and pg.resolve(strict=True)==ROOT/'node_modules/pg','PARSER')
    pins = {}
    for path in root.rglob('*'):
        if path==pg:
            continue
        need(path.resolve()==path,'MIRROR_PATH')
        if path.is_dir():
            continue
        need(path.is_file() and path.stat().st_nlink==1,'MIRROR_TYPE')
        name = path.relative_to(root).as_posix()
        pin = policy[name] if name in policy else digest(read(TREE+name if name in files else name))
        need(digest(path.read_bytes())==pin,'MIRROR_SOURCE')
        pins[name] = pin
    need(files.keys()<=pins.keys() and policy.keys()<=pins.keys(),'MIRROR_INCOMPLETE')
    return pins


def report():
    gov = _reader(HERE.parent,GOV)
    prior = json.loads(gov(HERE.name+'/continuous_results.json'))
    for name,pin in prior['modules'].items():
        need(digest(gov(HERE.name+'/'+name))==pin,'HISTORY')
    import continuous_review as proof
    from continuous_sources import audit
    summary,args,windows = audit()
    need(prior['sourceAudit']==summary and prior['modules']==proof.code_hashes(),'REVIEW')
    integrated = proof.pkg.prior
    review,old,packet,_,pins,_,_ = integrated.assemble()
    read = _reader(ROOT,COMMIT)
    files,counts,tools = committed(read,pins)
    locations = check_sources(read,files,review,packet)
    identity = digest(dict(backend=COMMIT,projection=pins,tools=tools,
                           timeline=prior['simulationSha256'],reviewer=digest(Path(__file__).read_bytes())))
    with TemporaryDirectory(prefix='signmons-candidate-') as tmp:
        parent = Path(tmp).resolve()
        root = parent/'signmons-continuous-candidate'
        root.mkdir(mode=0o700)
        archive = integrated.poll.prior.prepare_archive(root,old)
        need(digest(archive)==packet['archive']['archiveSha256'],'ARCHIVE')
        stage(root,files,locations,read)
        integrated.verify_tree(root,review,pins)
        before = snapshot(root,read,files)
        data = json.dumps([packet,args,identity,windows],allow_nan=False).encode()+b'\n'+archive
        run = integrated.child([sys.executable,'-IB','-c',proof.CHILD,str(HERE)],root,data)
        proof.validate(run,identity,windows)
        need(run['result']==prior['result'] and snapshot(root,read,files)==before,'BUILD')
        auth = parent/'signmons-auth-review-candidate'
        root.rename(auth)
        integrated.verify_tree(auth,review,pins)
        need(snapshot(auth,read,files)==before,'AUTH_INPUT')
        entry = integrated.auth.PREFIX+'admission.py'
        read(entry)
        native = integrated.child([sys.executable,'-IB',str(ROOT/entry)],auth)
        expected = json.loads(gov(HERE.name+'/integrated_review.json'))['proof']['syntheticNative']
        need(digest(native)==digest(expected) and native['openingVerified'] is False,'NATIVE')
        need(snapshot(auth,read,files)==before,'AUTH_OUTPUT')
        integrated.verify_tree(auth,review,pins)
    need(not os.path.lexists(parent),'RESIDUAL')
    need(committed(read,pins)==(files,counts,tools) and check_sources(read,files,review,packet)==locations
         and digest(audit())==digest([summary,args,windows]) and prior['modules']==proof.code_hashes(),'DRIFT')
    return dict(proof.rule.HOLD,governanceBase=GOV,candidateCommit=COMMIT,mode='DISABLED_CANDIDATE',
                operationalSourceCommit=None,toolCommit=None,liveOperatorInstalled=False,
                providerCleanupVerified=False,historicalApprovalReusable=False,
                candidateFiles=pins,projectionSha256=digest(pins),sourceLocations=locations,
                renewalMatches=31,buildDependencyMatches=2,links=counts,archive=packet['archive'],
                simulationSha256=identity,mirrorFiles=len(before),mirrorSha256=digest(before),
                privateRootPurged=True,tools=tools,syntheticNative=native,continuous=run)


def main(args):
    need(args in (['--review'],['--check']) and __debug__ and sys.flags.isolated
         and sys.dont_write_bytecode,'OFFLINE_ONLY')
    raw = (json.dumps(report(),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(not OUT.is_symlink() and OUT.read_bytes()==raw,'RESULT_DRIFT')
        print('Disabled candidate verified. 31/31 renewal, 2/2 Build. HOLD. AUTH_OUTCOME_UNKNOWN.')


if __name__=='__main__':
    main(sys.argv[1:])
