"""An isolated proof worker receives one claimed request. Never a live adapter."""
import json
import os
from pathlib import Path
import sys
import uuid

import operation_access as access
import operation_build as build
import operation_state as state
from review_controls import digest, need
import stage_native as native


def guard(root):
    def inside(item):
        path = Path(os.fsdecode(item)).absolute()
        return path.is_relative_to(root) and path.resolve()==path

    def deny(event,args):
        if event=='open':
            if isinstance(args[0],int) or inside(args[0]):
                return
        if event in ('os.mkdir','os.rename','os.remove','os.rmdir','os.chmod','os.chown','os.truncate'):
            need(inside(args[0]) and (event!='os.rename' or inside(args[1])), 'OUTSIDE_ATTEMPT')
        if event in ('os.link','os.symlink','os.fork','os.kill','os.chdir'):
            raise RuntimeError('OFFLINE')
        native._offline(event,args)
    return deny


def work():
    base = Path.cwd()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
         and base==Path.home() and base.name.startswith('signmons-operation-'),'ISOLATION')
    os.umask(0o077)
    raw = sys.stdin.buffer.readline(131073)
    data = json.loads(raw)
    need(len(raw)<=131072 and state.encode(data)+b'\n'==raw,'ENVELOPE')
    row,mode,pair = data['decision'],data['mode'],data['pair']
    name = row['name']
    need(name in state.ORDER and mode in ('forward','cleanup') and row['execution']==state.PROOF
         and row['externalActionAuthorized'] is False and row['action']=='SIMULATE_ONCE'
         and all(str(uuid.UUID(row[k]))==row[k] for k in ('operationId','targetOperationId','session')),
         'PROOF_ONLY')
    root = base/('work-'+row['operationId'])
    closing = mode=='cleanup'
    need(name!='policy' or not closing,'NO_POLICY_CLEANUP')
    ctx = {k:row[k] for k in ('session','operationId','targetOperationId','start','execution')}
    ctx['now'] = data['now']
    state.check_time(row,data['previousEnd'],ctx['now'],data['elapsed'],closing)
    need(state.identity(base)==data['owner'],'OWNER')
    prefix = name+'-'
    claim = base/'claims'/(prefix+mode)
    need(data['commit']==data['claim']['commit'] and claim.read_bytes()==state.encode(data['claim']) and data['claim']['payload']==digest(
         {k:v for k,v in data.items() if k!='claim'}),'CLAIM')
    if closing:
        need(state.snapshot(root)==data['ledger'],'ATTEMPT_DRIFT')
    elif name!='policy':
        need(state.identity(root)==data['workOwner'] and not any(root.iterdir()),'ATTEMPT')
    archive = sys.stdin.buffer.read(616204)
    need(len(archive)==(616203 if name=='BUILD' and not closing else 0),'ARCHIVE')
    # An independent worker cannot re-enter the same claim, even from a copied envelope.
    path = base/'claims'/(prefix+mode+'.used')
    with path.open('xb') as stream:
        stream.write(state.encode(data['claim']))
        stream.flush()
        os.fsync(stream.fileno())
    sys.path.insert(0,str(native.ROOT/native.SA1))
    sys.addaudithook(guard(root))
    if name=='policy':
        result = access.policy(pair,ctx,data['qualification'])
    elif name in ('credential','renewal'):
        if closing:
            result = access.cleanup(name,pair,ctx,root,data['primary'])
        else:
            result = access.run(name,pair,ctx,root,data['credential'])
    elif closing:
        result = build.cleanup(name,pair,ctx,root,data['primary'],data['qualification'])
    else:
        result = build.run(name,pair,ctx,root,archive,data['qualification'])
    sys.stdout.buffer.write(state.encode(result))
