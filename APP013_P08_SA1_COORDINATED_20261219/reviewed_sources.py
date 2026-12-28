"""Read-only activation provenance. No session, identity, SDK or provider inputs."""
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
from uuid import UUID

import attended_operator as a
from review_controls import digest, need

HERE = Path(__file__).resolve().parent
ORIGINAL = '8a12c7221ed5f00b6f54e6de106f15a10d623a0a'
BASE = '45c9eff2675ef93f8dc694a90a0f2d675dc3cfe4'
ACTIVATION = 'activation_sources.json'
ACTIVATION_SHA = 'd1a8277291bc48fa0c1e9ff097b02afa0e369dd878ec0f0f474d76b8bdbd83c7'
OUTPUT = HERE/'handoff_sources.json'
ADDED = frozenset(('build_reserve.py','test_build_reserve.py'))
DELTA = ADDED | {'connected_decision.py','test_connected_decision.py','connected_operator.py',
                 'test_connected_operator.py','supervised_entry.py','supervised_native.py',
                 'local_operator.py','reviewed_sources.py','test_reviewed_sources.py'}
CHANGES = ('operational_access','supervised_entry','activation_package','connected_operator',
           'connected_decision','local_operator')
NEW = frozenset(prefix+n+'.py' for n in ('reviewed_sources','attended_activation')
                for prefix in ('','test_'))
REPLACED = frozenset(prefix+n+'.py' for n in CHANGES for prefix in ('','test_'))


def _git(root,*args,raw=b''):
    try:
        op = subprocess.run(['/usr/bin/git','--no-replace-objects','-c','core.fsmonitor=false',*args],
            cwd=root,env=a.prior.native.ENV,capture_output=True,timeout=10,input=raw)
    except (OSError,subprocess.TimeoutExpired):
        raise ValueError('REVIEW_GIT') from None
    need(op.returncode==0,'REVIEW_GIT')
    return op.stdout


def _file(path):
    need(path.exists(),'MISSING_SOURCE')
    info = path.lstat()
    need(path.resolve()==path and stat.S_ISREG(info.st_mode) and not info.st_mode&0o111
         and info.st_nlink==1 and info.st_size<=1048576,'ACTIVATION_FILE')
    return path.read_bytes()


def _manifest(raw,base,required,allowed):
    data = json.loads(raw)
    need(type(data) is dict and data.keys()=={'base','modules'} and data['base']==base
         and type(data['modules']) is dict and required<=data['modules'].keys()<=allowed
         and all(type(pin) is str and re.fullmatch(r'[0-9a-f]{64}',pin)
                 for pin in data['modules'].values()),'ACTIVATION_MANIFEST')
    need(digest(raw.removesuffix(b'\n'))==digest(data),'NONCANONICAL')
    return data['modules']


def _pins(here,base):
    raw = _file(here/ACTIVATION)
    need(digest(raw)==ACTIVATION_SHA,'ACTIVATION_PIN')
    return (_manifest(raw,ORIGINAL,NEW,NEW|REPLACED),
            _manifest(_file(here/OUTPUT.name),base,DELTA,DELTA))


def compare(name):
    """Check current replacement bytes, including before the activation commit."""
    need(name in NEW|REPLACED|DELTA,'ACTIVATION_NAME')
    raw = _file(HERE/name)
    previous,delta = _pins(HERE,BASE)
    pins = previous | delta
    if name in pins:
        need(digest(raw)==pins[name],'ACTIVATION_HASH')
    else:
        need(raw==_git(HERE.parent,'show',BASE+':'+HERE.name+'/'+name),'UNLISTED_CHANGE')
    return raw


def historical(name):
    """Rebuild only an old comparison. Current activation bytes remain checked."""
    need(name in REPLACED or name=='supervised_native.py','HISTORICAL_NAME')
    compare(name)
    return _git(HERE.parent,'show',ORIGINAL+':'+HERE.name+'/'+name)


def _tree(here,revision):
    result = {}
    for item in _git(here.parent,'ls-tree','-rz',revision+':'+here.name).split(b'\0')[:-1]:
        meta,path = item.split(b'\t',1)
        name = path.decode()
        if name.endswith(('.py','.json')):
            mode,kind,oid = meta.split()
            need(mode==b'100644' and kind==b'blob' and '/' not in name,'SOURCE_TREE')
            result[name] = oid.decode()
    return result


def _prior(here,base,pins):
    # Verify the first transition independently, including files superseded again.
    original,prior = _tree(here,ORIGINAL),_tree(here,base)
    added = NEW|{ACTIVATION}
    need(not added.intersection(original) and prior.keys()==original.keys()|added,'PRIOR_SET')
    hashes = pins | {ACTIVATION:ACTIVATION_SHA}
    need({k for k in prior if prior[k]!=original.get(k)}==hashes.keys(),'PRIOR_DELTA')
    query = ''.join(prior[k]+'\n' for k in hashes).encode()
    blobs = _git(here.parent,'cat-file','--batch',raw=query)
    for name,pin in hashes.items():
        header,_,blobs = blobs.partition(b'\n')
        fields = header.split()
        need(len(fields)==3 and fields[:2]==[prior[name].encode(),b'blob'],'PRIOR_BLOB')
        size = int(fields[2])
        need(0<=size<=1048576 and blobs[size:size+1]==b'\n' and digest(blobs[:size])==pin,'PRIOR_HASH')
        blobs = blobs[size+1:]
    need(not blobs,'PRIOR_BLOB')
    return prior


def _candidate(here,base,review=None):
    previous,delta = _pins(here,base)
    prior = _prior(here,base,previous)
    names = {p.name for p in here.iterdir() if p.suffix in ('.py','.json')}
    need(names==prior.keys()|ADDED|{OUTPUT.name} and not ADDED.intersection(prior)
         and OUTPUT.name not in prior,'SOURCE_SET')
    current,changed = {},{}
    for name in names:
        raw = _file(here/name)
        current[name] = hashlib.sha1(b'blob %d\0'%len(raw)+raw,usedforsecurity=False).hexdigest()
        if name!=OUTPUT.name and current[name]!=prior.get(name):
            changed[name] = digest(raw)
    need(changed==delta,'ACTIVATION_DRIFT')
    if review is not None:
        need(current==_tree(here,review),'REVIEW_BYTES')
    return dict(base=base,modules=previous|delta)


def candidate():
    """Working-copy check only. The committed entry requires verify()."""
    return _candidate(HERE,BASE)


def _suffix(root,review,head):
    from focused_history import GROUPS
    raw = _git(root,'log','--first-parent','--format=%H %P','--raw','--no-abbrev','-z',
               '--no-renames','--max-count=12',review+'..'+head)
    rows = iter(raw.split(b'\0'))
    groups = []
    expected = head
    for item in rows:
        if not item:
            break
        if item.strip().startswith(b':'):
            meta = item.split()
            need(len(meta)==5 and meta[:2]==[b':000000',b'100644'] and meta[-1]==b'A','RECORD_ADDITION')
            path = next(rows,b'').decode()
            need(groups and path not in groups[-1],'RECORD_PATH')
            groups[-1].add(path)
        else:
            header = item.decode().split()
            need(len(header)==2 and header[0]==expected,'RECORD_PARENT')
            expected = header[1]
            groups.append(set())
    need(expected==review and 0<len(groups)<=len(GROUPS) and len(groups[-1])==1,'RECORD_CHAIN')
    setup, = groups[-1]
    match = re.fullmatch(r'APP013_P08_SA1_([A-F0-9]{32})_SESSION_REVIEW\.json',setup)
    need(match and UUID(match[1]).version==4,'RECORD_SESSION')
    for paths,(stage,kinds) in zip(reversed(groups),GROUPS):
        need(paths=={a.filename(match[1],stage,k) for k in kinds},'RECORD_GROUP')
    need(not _git(root,'log','-1','--full-history','--format=%H',review,'--',
                  a.filename(match[1],'*','*')),'REUSED_SESSION')


def _head(root,review):
    need(_git(root,'symbolic-ref','HEAD').strip()==('refs/heads/'+a.BRANCH).encode()
         and _git(root,'rev-parse','--verify','refs/remotes/origin/'+a.BRANCH).strip()==review.encode()
         and not _git(root,'status','--porcelain','--ignored','--untracked-files=all'),'REVIEW_STATE')
    return a.revision(_git(root,'rev-parse','HEAD').decode().strip())


def _verify(here,base,review,initial):
    root = here.parent
    head = _head(root,a.revision(review))
    need(not _git(root,'for-each-ref','--count=1','refs/replace/') and
         _git(root,'rev-parse','--is-shallow-repository').strip()==b'false','REPOSITORY')
    need(type(initial) is bool and (not initial or head==review) and
         _git(root,'rev-list','--parents','--first-parent','-2',review).decode().split()==
         [review,base,base,ORIGINAL],'REVIEW_PARENT')
    if head!=review:
        _suffix(root,review,head)
    data = _candidate(here,base,review)
    need(_head(root,review)==head,'REVIEW_MOVED')
    return data


def verify(review,*,initial=False):
    from focused_history import FOCUSED
    need(HERE.parent==FOCUSED==a.HERE.parent and HERE==a.HERE
         and _git(FOCUSED,'rev-parse','--show-toplevel').decode().strip()==str(FOCUSED),'FOCUSED')
    return _verify(HERE,BASE,review,initial)
