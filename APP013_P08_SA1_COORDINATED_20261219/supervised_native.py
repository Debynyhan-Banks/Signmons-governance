"""Isolated proof workers and the guarded, single-decision native entry."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
from uuid import UUID

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import build_reserve
import corrected_access as controls
import operation_build as proof
import operation_worker
from corrected_access import a, h, supervisor, encode, digest, need

NATIVE = supervisor.native
QUAL = proof.QUAL
PHASE = {'closeout':h.CLOSE,'purge':h.PURGE}


def run_external(task,mode,key):
    from operational_access import require_dispatch
    require_dispatch()
    # Invoked only inside the supervisor's isolated, re-resolved single-action worker.
    b,w,p = task['binding'],task['window'],task['plan']
    name = b['name']
    need(name in a.NATIVE and mode in supervisor.worker.MODES[name],'NATIVE_ROUTE')
    c,launch,transport = proof.routes._modules()
    supervisor.worker.inspect_task(dict(binding=b,window=w,plan=p,packet=task['packet'],mode=mode))
    folder = Path('/private/tmp')/('signmons-attended-'+b['session'])/b['operationId']
    root = launch.canonical_root(p)
    def check():
        a.clock.check(name,w,w['recorded'],task['recordedNs'],mode)
    check()
    handoff = None
    if mode=='forward':
        need(not os.path.lexists(root),'REPLAY')
        h.reserve(folder,b,key)
    else:
        handoff = h.recover(folder,b,key,root,PHASE[mode])
    check()
    if mode=='purge':
        launch.purge(p,root)
        check()
        need(not os.path.lexists(root),'PURGE')
        return dict(resultSha256=None,handoff=handoff)
    if name==QUAL:
        result = launch.execute(p,name)
    else:
        # Follow the pinned launcher construction here so the primary can stop
        # earlier without changing the reviewed plan, grants or cleanup scope.
        import build
        need(name=='BUILD' and p['execution']=='EXTERNAL' and mode in ('forward','closeout')
             and Path(build.__file__)==c.HERE/'build.py' and build.Operation is launch.Operation
             and build.t is transport and build.c is c,'BUILD_SOURCE')
        _,route = launch.validate(p,h.CLOSE if mode=='closeout' else name)
        ports = transport.NativeTransport(p,route)
        operation = None
        try:
            if mode=='forward':
                # Bind only this forward instance, before creating any work files.
                import build_policy
                build_policy.bind(ports,transport)
                check()
                root.mkdir(mode=0o700)
            operation = build.Build(p,ports,root,mode=route)
            build_reserve.after_setup(operation,task,mode)
            import build_observation
            build_observation.bind(operation)
            result = operation.run() if mode=='forward' else operation.closeout()
        finally:
            if operation is None:
                ports.close()
            else:
                operation.close()
    file = 'independent-result.json' if mode=='closeout' else 'result.json'
    need(result['execution']=='EXTERNAL' and result['operationId']==b['operationId']
         and result['independent'] is (mode=='closeout')
         and digest(result)==digest(c.local_bytes(root/file)),'RESULT')
    return dict(resultSha256=digest(result),handoff=handoff)


def _check(task):
    a.require_fields(task,'binding window plan packet recordedNs')
    b,w,p,packet = (task[k] for k in ('binding','window','plan','packet'))
    name = b['name']
    need(name in a.NATIVE and b['toolCommit']==p['toolCommit']==NATIVE.COMMIT
         and b['review']=='f'*40 and b['packetSha256']==digest(packet)
         and packet['session']==b['session'] and len(packet['stages'])==a.ORDER.index(name)+1
         and type(task['recordedNs']) is int and task['recordedNs']>0
         and b['expiresNs']==task['recordedNs']+(w['purgeEnd']-w['recorded'])*a.clock.NS,'TASK')
    a.require_fields(b,'name session operationId targetOperationId review toolCommit scopeSha256 '
                       'decisionCommit decisionSha256 packetSha256 expiresNs planSha256')
    # This isolated adapter accepts only the numbered Fixture decision for this stage.
    need(b['decisionCommit']==f'{2+2*a.ORDER.index(name):040x}','FIXTURE_DECISION')
    a.require_fields(packet['stages'][-1],'decision response approval')
    need(all(v['path']==a.filename(b['session'],name,k.upper()) and v['commit']==b['decisionCommit']
             for k,v in packet['stages'][-1].items()),'REFERENCE')
    for k in ('session','operationId','targetOperationId'):
        need(str(UUID(b[k]))==b[k] and UUID(b[k]).version==4,'IDENTITY')
    a.exact(w,a.clock.window(name,w['origin'],w['approved'],w['recorded'],w['prior']),'WINDOW')
    ref = packet['stages'][-1]['decision']
    need(p['stage']==name and p['operationId']==b['operationId'] and p['execution']=='EXTERNAL'
         and b['planSha256']==digest(p) and p['decision']==ref==dict(commit=b['decisionCommit'],
             path=a.filename(b['session'],name,'DECISION'),sha256=b['decisionSha256'])
         and b['scopeSha256']==digest({k:v for k,v in p.items() if k!='decision'})
         and p['window']=={k:a.stamp(w[k]) for k in p['window']}
         and w['start']-w['origin']==(1778 if name==QUAL else 3420)
         and b['targetOperationId']==p['resources'].get('targetOperationId',p['operationId']),'PLAN')
    return b,w


def _paths(base,b):
    need(base.parent==Path('/private/tmp') and base.name.startswith('signmons-operation-'),'DISPOSABLE')
    h.identity(base)
    folder = base/('signmons-attended-'+b['session'])/b['operationId']
    return folder,base/('work-'+b['operationId'])


def _binding(task,sha):
    return dict(task['binding'],planSha256=sha,execution='PROOF_ONLY',reviewTaskSha256=digest(task))


def _qualification_entry(w,finished):
    # The original fixture reserves its final second for recording absence.
    # Start the independent worker after verified exit, not at that last second.
    first = max(w['cutoff']+1,w['origin']+finished+1)
    need(first<w['purgeEnd'],'NO_PURGE_WINDOW')
    return first


def _clock(task,mode,primary=None):
    w = task['window']
    if mode=='purge' and w['name']==QUAL:
        need(primary['finished']==2017,'QUALIFICATION_EXIT')
        now = _qualification_entry(w,primary['finished'])
    else:
        now = {'forward':w['start']+1,'closeout':w['origin']+6209,'purge':w['origin']+6365}[mode]
    return controls._ticks(task,mode,now)


def _close(p,primary,root,epoch,c,t,launch,r):
    fixture = primary['fixture']
    need(digest(fixture)=='202f8aaa5398cb82342a297226c75e6c6748e5c37ae5626ff39e85367d69fdcc'
         and primary['simulatedSubmissions']==1,'FIXTURE')
    ports = r.Ports(p,b'')
    for key in proof.FIELDS:
        setattr(ports,key,fixture[key])
    result,finished = proof._execute(p,root,ports,6209,epoch,c,t,launch,True)
    first = h._object(c.local_bytes(root/'result.json'))
    need(ports.calls==[(key,True) for key in proof.READS] and result['status']=='BUILT'
         and result['calls']==first['calls']+len(proof.READS) and not any(ports.members.values())
         and all(result[k] is True for k in ('sourceVerified','registryDigestVerified','grantsAbsent'))
         and result['archiveSha256']==t.artifact.SHA256 and finished==6305
         and result['requestSha256']==digest(t.artifact.build_request(
             p['operationId'],p['resources']['resolvedInputs'],'123'))
         and all(result[k]==first[k] for k in ('buildId','image','requestSha256','sourceCommit',
                                                'resolvedInputs','uploadedArchiveSha256')),'CLOSEOUT')
    return dict(status='BUILT',finished=finished,resultSha256=digest(result))


def _child():
    base = Path.cwd()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
         and base==Path.home()==Path(os.environ['TMPDIR']),'ISOLATION')
    os.umask(0o077)
    line = sys.stdin.buffer.readline(1048577)
    data = h._object(line.removesuffix(b'\n'))
    need(len(line)<=1048576 and line.endswith(b'\n') and data['execution']=='PROOF_ONLY','INPUT')
    archive = sys.stdin.buffer.read(616204)
    task,mode,pair = data['task'],data['mode'],data['pair']
    b,w = _check(task)
    name = b['name']
    folder,root = _paths(base,b)
    need(h.identity(base)==data['owner'] and mode in supervisor.worker.MODES[name]
         and h.identity(root)==data['workOwner'],'OWNER')
    ctx = {k:b[k] for k in ('session','operationId','targetOperationId')}
    start = w['start']-w['origin']
    ctx.update(start=start,execution='PROOF_ONLY',now=start+1 if mode=='forward' else
               (2857 if name==QUAL else 6209))
    key = bytes.fromhex(data['key'])
    h.time = _clock(task,mode,data['primary'])
    sys.path.insert(0,str(NATIVE.ROOT/NATIVE.SA1))
    # Read only staged sources and the exact disposable claim and operation directories.
    guard = operation_worker.guard(root)
    def offline(event,args):
        if event=='open' and (isinstance(args[0],int) or Path(os.fsdecode(args[0])) in (folder,folder.parent)):
            return
        if event=='open' and not os.path.isabs(args[0]):
            # Only recovery's descriptor-relative names, never freeform paths.
            file = os.fsdecode(args[0])
            need(file in {'FORWARD','BUILD_CLOSEOUT','BUILD_CLOSEOUT.ready','PURGE','PURGE.ready'}
                 or file in {'claimed-'+folder.name+'-'+phase for phase in
                             ('FORWARD',h.CLOSE,h.CLOSE+'.ready',h.PURGE,h.PURGE+'.ready')}
                 or ('/' not in file and file not in ('','.','..') and (root/file).is_file()
                     and not args[2] & (os.O_CREAT|os.O_APPEND|os.O_TRUNC|os.O_RDWR|os.O_WRONLY)),
                 'LOCAL_NAME')
            return
        guard(event,args)
    sys.addaudithook(offline)
    supervisor.worker._native(b,w,task['plan'],mode,task['packet'])
    prior,primary = data['qualification'],data['primary']
    p,epoch,c,t,launch,_,r = proof._prepare(name,pair,ctx,root,mode!='forward',prior)
    if name=='BUILD':
        need(digest(archive)==t.artifact.SHA256,'ARCHIVE')
        _,p['resources']['upload'] = t.artifact.prepared_upload(p['operationId'],r.INPUTS,archive)
    binding = _binding(task,digest(p))
    if mode=='forward':
        need(primary is None,'PRIMARY')
        handoff = h.reserve(folder,binding,key)
        output = proof.run(name,pair,ctx,root,archive,prior)
        need(output['planSha256']==digest(p),'PROOF_PLAN')
    else:
        handoff = h.recover(folder,binding,key,root,PHASE[mode])
        need(primary['planSha256']==digest(p) and primary['resultSha256']==digest(c.local_bytes(root/'result.json')),
             'PRIMARY')
        if mode=='closeout':
            output = _close(p,primary,root,epoch,c,t,launch,r)
        else:
            now = 2857 if name==QUAL else 6365
            with patch.object(launch,'canonical_root',return_value=root):
                # The sealed start and later recorded absence bound the local deletion.
                start_purge = h.time.time_ns()//a.clock.NS-w['origin']
                need(start_purge<=now,'PURGE_ORDER')
                launch.purge(p,root,clock=lambda:epoch+start_purge)
            need(not os.path.lexists(root),'PURGE')
            output = dict(status='PROOF_PURGED',finished=now,rootAbsent=True)
    sys.stdout.buffer.write(encode(dict(output=output,handoff=handoff,inputSha256=digest(line))))


def _spawn(base,task,key,pair,archive,prior,primary,mode,owner):
    b,w = _check(task)
    data = dict(task=task,key=key.hex(),mode=mode,execution='PROOF_ONLY',pair=pair,
                qualification=prior,primary=primary,owner=h.identity(base),workOwner=owner)
    line = encode(data)+b'\n'
    need(len(line)<=1048576,'SIZE')
    payload = line+(archive if b['name']=='BUILD' else b'')
    with subprocess.Popen([sys.executable,'-IBS',str(HERE/'supervised_native.py'),'--proof'],
             cwd=base,env=dict(NATIVE.ENV,HOME=str(base),TMPDIR=str(base)),start_new_session=True,
             stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
        result = supervisor._collect(child,payload,30)
    need(result['inputSha256']==digest(line) and data['owner']==h.identity(base),'CHILD')
    return result['output'],result['handoff']


def _marker(folder,key,b,packet,primary,write):
    # Match exactly the same admission prefix even after its completion rows are appended.
    prefix = dict(packet,stages=packet['stages'][:3])
    prefix['stages'][-1] = {k:prefix['stages'][-1][k] for k in ('decision','approval','response')}
    tag = h.hmac.digest(key,encode(['QUALIFICATION_PROOF',h.identity(folder),b['session'],
                        b['targetOperationId'],b['review'],prefix,primary]),'sha256')
    with h._directory(folder.parent,True) as fd:
        marker = 'proof-'+folder.name
        if write:
            h._write(fd,marker,tag)
        need(h.hmac.compare_digest(h._read(fd,marker),tag), 'QUALIFICATION_PROOF')


def _elapsed(start):
    return (time.monotonic_ns()-start+999999)//1000000


def run_local(base,task,key,plans,archive,qualification=None):
    """One synthetic stage in distinct supervised children. Seal only after verified exit."""
    task,qualification = json.loads(encode([task,qualification]))
    b,w = _check(task)
    name = b['name']
    pair = json.loads(encode(plans[name]))
    proof.routes._pair(name,'forward',pair)
    folder,root = _paths(base,b)
    need(type(key) is bytes and len(key)==32 and any(key) and not os.path.lexists(root),'CLAIM')
    folder.parent.mkdir(mode=0o700,exist_ok=True)
    h.identity(folder.parent)
    if name==QUAL:
        need(qualification is None,'UNEXPECTED_RECEIPT')
    else:
        need(type(qualification) is dict and qualification.get('session')==b['session']
             and qualification['receipt']['targetOperationId']==b['targetOperationId']==b['operationId']
             and task['plan']['qualification']==task['packet']['stages'][2]['receipt']
             and type(archive) is bytes and digest(archive)=='8bd131b753c55bb6d10b202ffa08a6d906ca987c9f4f468c60bd96bdab0b5518',
             'QUALIFICATION')
        previous = dict(b,operationId=qualification['operationId'])
        need(str(UUID(previous['operationId']))==previous['operationId'],'QUALIFICATION')
        qfolder,qroot = _paths(base,previous)
        need(not os.path.lexists(qroot),'PREVIOUS_ROOT')
        need(qfolder.is_dir() and (qfolder.parent/('proof-'+qfolder.name)).is_file(),'QUALIFICATION_PROOF')
        _marker(qfolder,key,b,task['packet'],qualification,False)
    try:
        folder.mkdir(mode=0o700)
        root.mkdir(mode=0o700)
    except FileExistsError:
        raise ValueError('CONSUMED') from None
    owner = h.identity(root)
    phases,delays = {},{}
    primary = binding = result_hash = None
    for mode in supervisor.worker.MODES[name]:
        ticks = _clock(task,mode,primary)
        if mode!='forward':
            start = time.monotonic_ns()
            isolated = controls._clocked_recovery(ticks)
            saved = isolated.save(folder,binding,key,root,True,PHASE[mode])
            delays[mode] = _elapsed(start)
        start = time.monotonic_ns()
        output,handoff = _spawn(base,task,key,pair,archive,qualification,primary,mode,owner)
        phases[mode] = _elapsed(start)
        if mode=='forward':
            primary = output
            binding = _binding(task,primary['planSha256'])
            need(handoff==dict(mode='FORWARD',status='RESERVED',bindingSha256=digest(binding),
                              ledgerSha256=digest(None)),'RESERVATION')
        else:
            need(handoff==dict(saved,status='CLEANUP_ONLY'),'HANDOFF')
        if mode!='purge':
            file = 'result.json' if mode=='forward' else 'independent-result.json'
            with h._directory(root) as fd:
                result_hash = digest(h._read(fd,file))
            need(result_hash==output['resultSha256'] and h.identity(root)==owner,'WORKER_RESULT')
        else:
            need(not os.path.lexists(root) and output['rootAbsent'] is True,'PURGE')
    sealed = supervisor._sealed(folder,binding,key,w)
    files = sealed['PURGE']['files']
    need(files['result.json']==primary['resultSha256'] and
         (name==QUAL or files['independent-result.json']==result_hash),'RESULT_BINDING')
    if name==QUAL:
        _marker(folder,key,b,task['packet'],primary,True)
    verified = True if name=='BUILD' else None
    return dict(status='BUILT' if verified else primary['status'],execution='PROOF_ONLY',
        proofPlanSha256=primary['planSha256'],
        rootAbsent=True,externalActionAuthorized=False,qualification=None if verified else primary,
        simulatedSubmissions=primary.get('simulatedSubmissions',0),resultSha256=result_hash,
        purgeSha256=digest(output),handoffSha256=digest(sealed),workerCount=len(phases),
        sourceVerified=verified,registryDigestVerified=verified,grantsAbsent=verified,
        phaseElapsedMs=phases,handoffElapsedMs=delays)


if __name__=='__main__':
    need(sys.argv[1:]==['--proof'],'PROOF_ONLY')
    _child()
