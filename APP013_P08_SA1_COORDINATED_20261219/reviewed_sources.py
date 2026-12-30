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
HANDOFF = '7a1129481a1dc6f5e64a5e97401395fb52bce408'
HANDOFF_SHA = '1c639e05f3afd77a4f2043f2a753dc3e5d3746f52affaf05ba36892911070fc1'
STOPPED = '87036bade58ef615908f09b3207d6f91576ca93e'
POLICY_BASE = '6dd6eb57427cf1be82dbf60fc90906fdf0fdd920'
POLICY_OUTPUT = HERE/'policy_sources.json'
POLICY_SHA = '628f232c289c0f24ceb4c0c287aec9c1319919ec02e080c411b7ede830356c9e'
RENEWAL_BASE = '00130a59e3ee7ebdf99a49413b9b6ccd5fa27267'
RENEWAL_OUTPUT = HERE/'renewal_sources.json'
RENEWAL_REVIEW = '917a6a084690c08b97a375704b73eec93d6b0e6a'
RENEWAL_SHA = '886448bc7ce01b6169ba0c1cbeae95d610929e8f7a9dffdcee704637e025eadf'
BUILD_BASE = '1ce02a23b6e24f2730c566b5066ff86d45e8c1a1'
BUILD_OUTPUT = HERE/'build_policy_sources.json'
BUILD_REVIEW = '7146366ddf5e516f096894b4700dbda5d0e282ca'
BUILD_SHA = '7d3d9ec86e7ded5a1ef27e606ffbf6fdce3afa39cb38a64097a5ffb2609be02e'
BUILD_STOPPED = '8d3c8d67d32cc44ebf37c0c0b99c59845eedd0ed'
BUILD_INSPECTION = '86bd69a23d6237109501af4bd6c802ef1337fe72'
OBSERVATION_BASE = '56d2fbb93cae70df83ba3f6bd309efb9b6d6c15d'
OBSERVATION_OUTPUT = HERE/'observation_sources.json'
OBSERVATION_SHA = '567d20b2b0ee9fd9ca8be759021dbd0a597fa1969f54c9a2cce79ae3e7a25d05'
SESSION_BASE = 'ac4fb611136602127b30c744239ce3ff4b918b07'
SESSION_OUTPUT = HERE/'session_sources.json'
SESSION_NEW = frozenset(('session_contract.py','test_session_contract.py','session_runner.py','test_session_runner.py'))
SESSION_FILES = SESSION_NEW | {'reviewed_sources.py','test_reviewed_sources.py'}
OBSERVATION_NEW = frozenset(('build_observation.py','test_build_observation.py'))
OBSERVATION_FILES = OBSERVATION_NEW | {'supervised_native.py','reviewed_sources.py',
    'test_reviewed_sources.py','test_connected_decision.py','renewal_history.py','test_renewal_history.py'}
BUILD_NEW = frozenset(('build_policy.py','test_build_policy.py','test_build_preflight.py'))
RENEWAL_NEW = frozenset(('renewal_history.py','test_renewal_history.py'))
HANDOFF_DOCS = frozenset(('APP013_3A_PAYMENT_SECTION_CARD_20261020.md',
                          'APP013_REMAINING_EXECUTION_CONTRACT.md','TICKETS/APP-013.md',
                          'GLOBAL_EXECUTION_POINTER.md','EXECUTION_BOARD.md','SESSION_HANDOFF.md'))
POLICY_DIR = 'APP013_P08_SA1_POLICY_REVIEW_20261229'
LOCAL = frozenset(prefix+name+'.py' for name in ('connected_operator','connected_decision',
                  'reviewed_sources') for prefix in ('','test_'))
IMPORTED = frozenset(('policy_source.py','test_policy_source.py','policy_explanation.py',
                      'policy_qualification.py','policy_review.py','policy_compatibility.py',
                      'test_policy_review.py'))
POLICY_FILES = LOCAL | {POLICY_DIR+'/'+name for name in IMPORTED}
RENEWAL_FILES = LOCAL | RENEWAL_NEW | {'operational_access.py','operational_renewal.py',
                                      'activation_package.py','local_operator.py'}
BUILD_FILES = BUILD_NEW | RENEWAL_NEW | {'supervised_native.py','connected_operator.py',
    'connected_decision.py','test_connected_decision.py','reviewed_sources.py','test_reviewed_sources.py'}
# The existing qualification regression no longer expects a manual prompt.
# This test is never imported by the operator. Allow only this exact correction.
QUALIFICATION_TEST = 'test_policy_qualification.py'
QUALIFICATION_TEST_SHA = 'c7928d556421810cd2d4468d872eb71e42abf199cefec228dfc5e3d00eaba0a9'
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


def _policy_pins():
    return _manifest(_file(POLICY_OUTPUT),POLICY_BASE,POLICY_FILES,POLICY_FILES)


def _renewal_pins():
    return _manifest(_file(RENEWAL_OUTPUT),RENEWAL_BASE,RENEWAL_FILES,RENEWAL_FILES)


def _build_pins():
    return _manifest(_file(BUILD_OUTPUT),BUILD_BASE,BUILD_FILES,BUILD_FILES)


def _observation_pins():
    return _manifest(_file(OBSERVATION_OUTPUT),OBSERVATION_BASE,OBSERVATION_FILES,OBSERVATION_FILES)


def _session_pins():
    return _manifest(_file(SESSION_OUTPUT),SESSION_BASE,SESSION_FILES,SESSION_FILES)


def _compare(name,renewal,*,build=False,observation=False,session=False):
    need(name in NEW|REPLACED|DELTA|RENEWAL_FILES|BUILD_FILES|OBSERVATION_FILES|SESSION_FILES,'ACTIVATION_NAME')
    raw = _file(HERE/name)
    previous,delta = _pins(HERE,BASE)
    pins = previous | delta
    if session and name in SESSION_FILES:
        pins = _session_pins()
    elif observation and name in OBSERVATION_FILES:
        pins = _observation_pins()
    elif build and name in BUILD_FILES:
        pins = _build_pins()
    elif renewal and name in RENEWAL_FILES:
        pins = _renewal_pins()
    elif name in LOCAL:
        pins = _policy_pins()
    if name in pins:
        need(digest(raw)==pins[name],'ACTIVATION_HASH')
    else:
        need(raw==_git(HERE.parent,'show',BASE+':'+HERE.name+'/'+name),'UNLISTED_CHANGE')
    return raw


def compare(name):
    """Check current replacement bytes, including before the session review commit."""
    return _compare(name,True,build=True,observation=True,session=True)


def _historical(name,renewal,*,build=False,observation=False,session=False):
    need(name in REPLACED or name in ('supervised_native.py','operational_renewal.py'),'HISTORICAL_NAME')
    _compare(name,renewal,build=build,observation=observation,session=session)
    return _git(HERE.parent,'show',ORIGINAL+':'+HERE.name+'/'+name)


def historical(name):
    """Rebuild only an old comparison. Current replacement bytes remain checked."""
    return _historical(name,True,build=True,observation=True,session=True)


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
    _blobs(here,original,prior,pins | {ACTIVATION:ACTIVATION_SHA})
    return prior


def _blobs(here,original,prior,hashes):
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


def _handoff():
    """Verify both frozen transitions and the closed policy history."""
    root = HERE.parent
    need(_git(root,'rev-list','--parents','--first-parent','-2',HANDOFF).decode().split()==
         [HANDOFF,BASE,BASE,ORIGINAL] and STOPPED in _git(root,'rev-list','--first-parent',
         POLICY_BASE,'^'+HANDOFF).decode().splitlines(),'REVIEW_PARENT')
    sid = _suffix(root,HANDOFF,STOPPED)
    previous,delta = _pins(HERE,BASE)
    need(digest(_file(HERE/OUTPUT.name))==HANDOFF_SHA,'HANDOFF_PIN')
    start,prior = _prior(HERE,BASE,previous),_tree(HERE,HANDOFF)
    added = ADDED|{OUTPUT.name}
    need(not added.intersection(start) and prior.keys()==start.keys()|added,'HANDOFF_SET')
    _blobs(HERE,start,prior,delta | {OUTPUT.name:HANDOFF_SHA})
    need(prior==_tree(HERE,POLICY_BASE),'HANDOFF_DRIFT')
    return prior,previous|delta,sid


def _frozen_policy(prior,pins):
    """Recheck all six policy operator changes, including superseded versions."""
    need(_git(HERE.parent,'rev-list','--parents','-1',RENEWAL_BASE).decode().split()==
         [RENEWAL_BASE,POLICY_BASE],'REVIEW_PARENT')
    need(digest(_file(POLICY_OUTPUT))==POLICY_SHA,'POLICY_PIN')
    frozen = _tree(HERE,RENEWAL_BASE)
    need(frozen.keys()==prior.keys()|{POLICY_OUTPUT.name} and
         not (RENEWAL_NEW|{RENEWAL_OUTPUT.name}).intersection(frozen),'RENEWAL_SET')
    _blobs(HERE,prior,frozen,{name:pins[name] for name in LOCAL}|{POLICY_OUTPUT.name:POLICY_SHA})
    return frozen


def _direct_changes(base,review):
    root = HERE.parent
    need(_git(root,'rev-list','--parents','-1',review).decode().split()==[review,base],'REVIEW_PARENT')
    changed = _git(root,'diff-tree','--no-renames','--name-only','-r','-z',base,review)
    return set(changed.decode().split('\0')[:-1])


def _scope(base,review,files,output,error):
    # Only the reviewed source delta and scoped handoffs may accompany this revision.
    paths = _direct_changes(base,review)
    required = {HERE.name+'/'+name for name in files|{output.name}}
    need(required<=paths<=required|HANDOFF_DOCS,error)


def _frozen_renewal(prior,pins):
    # The ten committed groups end at a Build decision, never a completion.
    _scope(RENEWAL_BASE,RENEWAL_REVIEW,RENEWAL_FILES,RENEWAL_OUTPUT,'RENEWAL_SCOPE')
    need(digest(_file(RENEWAL_OUTPUT))==RENEWAL_SHA,'RENEWAL_PIN')
    frozen = _tree(HERE,RENEWAL_REVIEW)
    need(frozen.keys()==prior.keys()|RENEWAL_NEW|{RENEWAL_OUTPUT.name} and
         not (BUILD_NEW|{BUILD_OUTPUT.name}).intersection(frozen),'BUILD_SET')
    _blobs(HERE,prior,frozen,pins|{RENEWAL_OUTPUT.name:RENEWAL_SHA})
    _suffix(HERE.parent,RENEWAL_REVIEW,BUILD_BASE,count=10)
    return frozen


def _frozen_build(prior,pins):
    _scope(BUILD_BASE,BUILD_REVIEW,BUILD_FILES,BUILD_OUTPUT,'BUILD_SCOPE')
    need(digest(_file(BUILD_OUTPUT))==BUILD_SHA,'BUILD_PIN')
    frozen = _tree(HERE,BUILD_REVIEW)
    need(frozen.keys()==prior.keys()|BUILD_NEW|{BUILD_OUTPUT.name} and
         not (OBSERVATION_NEW|{OBSERVATION_OUTPUT.name}).intersection(frozen),'OBSERVATION_SET')
    _blobs(HERE,prior,frozen,pins|{BUILD_OUTPUT.name:BUILD_SHA})
    # The stopped attempt ends at its decision. Neither diagnostic added a result.
    _suffix(HERE.parent,BUILD_REVIEW,BUILD_STOPPED,count=10)
    for parent,child in ((BUILD_STOPPED,BUILD_INSPECTION),(BUILD_INSPECTION,OBSERVATION_BASE)):
        need(_direct_changes(parent,child)==HANDOFF_DOCS,'INSPECTION_SCOPE')
    return frozen


def _frozen_observation(prior,pins):
    # The observation repair directly followed the two documented diagnostics.
    _scope(OBSERVATION_BASE,SESSION_BASE,OBSERVATION_FILES,OBSERVATION_OUTPUT,'OBSERVATION_SCOPE')
    need(digest(_file(OBSERVATION_OUTPUT))==OBSERVATION_SHA,'OBSERVATION_PIN')
    frozen = _tree(HERE,SESSION_BASE)
    need(frozen.keys()==prior.keys()|OBSERVATION_NEW|{OBSERVATION_OUTPUT.name} and
         not (SESSION_NEW|{SESSION_OUTPUT.name}).intersection(frozen),'SESSION_SET')
    _blobs(HERE,prior,frozen,pins|{OBSERVATION_OUTPUT.name:OBSERVATION_SHA})
    return frozen


def _policy_candidate(review=None,*,renewal=False,build=False,observation=False,session=False):
    prior,legacy,sid = _handoff()
    pins = _policy_pins()
    policy = HERE.parent/POLICY_DIR
    external = _tree(policy,POLICY_BASE)
    new = {'policy_source.py','test_policy_source.py'}
    need(not new.intersection(external) and POLICY_OUTPUT.name not in prior,'POLICY_SET')
    base,allowed = POLICY_BASE,LOCAL
    added_here,local_pins = {POLICY_OUTPUT.name},pins
    if renewal:
        base,allowed = RENEWAL_BASE,RENEWAL_FILES
        prior = _frozen_policy(prior,pins)
        local_pins = _renewal_pins()
        added_here = RENEWAL_NEW|{RENEWAL_OUTPUT.name}
    if build:
        need(renewal,'BUILD_CHAIN')
        prior = _frozen_renewal(prior,local_pins)
        base,allowed = BUILD_BASE,BUILD_FILES
        build_pins = _build_pins()
        local_pins = local_pins | build_pins
        added_here = BUILD_NEW|{BUILD_OUTPUT.name}
    if observation:
        need(build,'OBSERVATION_CHAIN')
        prior = _frozen_build(prior,build_pins)
        base,allowed = OBSERVATION_BASE,OBSERVATION_FILES
        observation_pins = _observation_pins()
        local_pins = local_pins | observation_pins
        added_here = OBSERVATION_NEW|{OBSERVATION_OUTPUT.name}
    if session:
        need(observation,'SESSION_CHAIN')
        prior = _frozen_observation(prior,observation_pins)
        base,allowed = SESSION_BASE,SESSION_FILES
        local_pins = local_pins | _session_pins()
        added_here = SESSION_NEW|{SESSION_OUTPUT.name}
    for directory,baseline,added in ((HERE,prior,added_here),(policy,external,new)):
        # Both import directories are flat. Reject undeclared packages and binary shadows.
        need(directory.resolve()==directory and not directory.is_symlink(),'POLICY_PATH')
        names = {p.name for p in directory.iterdir() if p.suffix!='.md' or not p.is_file()}
        need(names==baseline.keys()|added,'POLICY_SET')
        current = {}
        for name in names:
            raw = _file(directory/name)
            current[name] = hashlib.sha1(b'blob %d\0'%len(raw)+raw,usedforsecurity=False).hexdigest()
            key = name if directory==HERE else POLICY_DIR+'/'+name
            checked = local_pins if directory==HERE else pins
            if key in checked:
                need(digest(raw)==checked[key],'POLICY_HASH')
        changed = {k for k in current if current[k]!=baseline.get(k)}
        if directory==HERE:
            need(changed==allowed|added,'POLICY_DELTA')
        else:
            need(QUALIFICATION_TEST in baseline and digest(_file(directory/QUALIFICATION_TEST))==
                 QUALIFICATION_TEST_SHA,'QUALIFICATION_TEST')
            need(changed<=new|{'policy_review.py','test_policy_review.py',QUALIFICATION_TEST},'IMPORT_DRIFT')
            if renewal:
                need(current==_tree(policy,RENEWAL_BASE),'POLICY_DRIFT')
        if review is not None:
            need(current==_tree(directory,review),'REVIEW_BYTES')
    need(not _git(HERE.parent,'log','-1','--format=%H',STOPPED+'..'+(review or base),
                  '--',a.filename(sid,'*','*')),'CLOSED_HISTORY')
    return dict(base=base,modules=legacy|pins|local_pins)


def candidate():
    """Working-copy check only. The committed entry requires verify()."""
    return _policy_candidate(renewal=True,build=True,observation=True,session=True)


def _suffix(root,review,head,*,count=None):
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
    if count is not None:
        need(len(groups)==count,'RECORD_COUNT')
    setup, = groups[-1]
    match = re.fullmatch(r'APP013_P08_SA1_([A-F0-9]{32})_SESSION_REVIEW\.json',setup)
    need(match and UUID(match[1]).version==4,'RECORD_SESSION')
    for paths,(stage,kinds) in zip(reversed(groups),GROUPS):
        need(paths=={a.filename(match[1],stage,k) for k in kinds},'RECORD_GROUP')
    need(not _git(root,'log','-1','--full-history','--format=%H',review,'--',
                  a.filename(match[1],'*','*')),'REUSED_SESSION')
    return match[1]


def _head(root,review):
    need(_git(root,'symbolic-ref','HEAD').strip()==('refs/heads/'+a.BRANCH).encode()
         and _git(root,'rev-parse','--verify','refs/remotes/origin/'+a.BRANCH).strip()==review.encode()
         and not _git(root,'status','--porcelain','--ignored','--untracked-files=all'),'REVIEW_STATE')
    return a.revision(_git(root,'rev-parse','HEAD').decode().strip())


def _line(root,review,initial):
    head = _head(root,a.revision(review))
    need(not _git(root,'for-each-ref','--count=1','refs/replace/') and
         _git(root,'rev-parse','--is-shallow-repository').strip()==b'false','REPOSITORY')
    need(type(initial) is bool and (not initial or head==review),'REVIEW_PARENT')
    return head


def _verify(here,base,review,initial):
    head = _line(here.parent,review,initial)
    need(_git(here.parent,'rev-list','--parents','--first-parent','-2',review).decode().split()==
         [review,base,base,ORIGINAL],'REVIEW_PARENT')
    if head!=review:
        _suffix(here.parent,review,head)
    data = _candidate(here,base,review)
    need(_head(here.parent,review)==head,'REVIEW_MOVED')
    return data


def _policy_verify(review,initial,*,renewal=False,build=False,observation=False,session=False):
    root = HERE.parent
    head = _line(root,review,initial)
    if session:
        _scope(SESSION_BASE,review,SESSION_FILES,SESSION_OUTPUT,'SESSION_SCOPE')
    elif observation:
        _scope(OBSERVATION_BASE,review,OBSERVATION_FILES,OBSERVATION_OUTPUT,'OBSERVATION_SCOPE')
    elif build:
        _scope(BUILD_BASE,review,BUILD_FILES,BUILD_OUTPUT,'BUILD_SCOPE')
    elif renewal:
        _scope(RENEWAL_BASE,review,RENEWAL_FILES,RENEWAL_OUTPUT,'RENEWAL_SCOPE')
    else:
        need(_git(root,'rev-list','--parents','-1',review).decode().split()==
             [review,POLICY_BASE],'REVIEW_PARENT')
    if head!=review:
        _suffix(root,review,head)
    data = _policy_candidate(review,renewal=renewal,build=build,observation=observation,session=session)
    need(_head(root,review)==head,'REVIEW_MOVED')
    return data


def verify(review,*,initial=False):
    from focused_history import FOCUSED
    need(HERE.parent==FOCUSED==a.HERE.parent and HERE==a.HERE
         and _git(FOCUSED,'rev-parse','--show-toplevel').decode().strip()==str(FOCUSED),'FOCUSED')
    return _policy_verify(review,initial,renewal=True,build=True,observation=True,session=True)
