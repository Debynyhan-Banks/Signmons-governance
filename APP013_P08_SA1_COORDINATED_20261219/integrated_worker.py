"""Single isolated worker for inspecting the exact action. No provider entry point."""
from functools import partial
import inspect
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import integrated_access as access
import attended_operator as a
from operation_state import encode
from review_controls import digest, need

native = a.prior.native
MODES = {'credential':('forward','purge'), 'renewal':('forward','purge'),
         'BUILD_QUALIFY':('forward','purge'), 'policy':('forward',),
         'BUILD':('forward','closeout','purge')}


def _native(b,w,p,mode,packet):
    import launch
    name = b['name']
    decision = packet['stages'][-1]['decision']
    need(p['execution']=='EXTERNAL' and p['stage']==name and p['operationId']==b['operationId']
         and p['toolCommit']==b['toolCommit']==native.COMMIT and digest(p)==b['planSha256']
         and digest({k:v for k,v in p.items() if k!='decision'})==b['scopeSha256']
         and decision==p['decision']==dict(commit=b['decisionCommit'],sha256=b['decisionSha256'],
                                      path=a.filename(b['session'],name,'DECISION')),'NATIVE_BINDING')
    if name=='BUILD':
        need(p['qualification']==packet['stages'][2]['receipt'] and
             b['operationId']==b['targetOperationId'],'QUALIFICATION_BINDING')
    else:
        need(p['resources']['targetOperationId']==b['targetOperationId'],'TARGET')
    stage = 'BUILD_CLOSEOUT' if mode=='closeout' else name
    times,_ = launch.validate(p,stage)
    need(all(times[k]==w[k] for k in launch.c.WINDOW_KEYS),'NATIVE_CLOCK')
    if mode=='purge':
        target = partial(launch.purge,p,launch.canonical_root(p))
    else:
        target = partial(launch.execute,p,stage)
    # Resolve and bind the native signature without constructing NativeTransport.
    inspect.signature(target).bind()
    return 'launch.'+target.func.__name__+':'+stage,[],digest([stage,mode,p])


def inspect_task(task):
    a.require_fields(task,'binding window plan packet mode')
    b,w,p,packet,mode = (task[k] for k in ('binding','window','plan','packet','mode'))
    name = b['name']
    need(mode in MODES[name] and packet['session']==b['session']
         and digest(packet)==b['packetSha256'] and len(packet['stages'])==a.ORDER.index(name)+1,'TASK')
    a.exact(w,a.clock.window(name,w['origin'],w['approved'],w['recorded'],w['prior']),'CLOCK')
    if name in a.NATIVE:
        action,blocks,request = _native(b,w,p,mode,packet)
    else:
        root = None if name=='policy' else Path('/private/tmp')/(access.PREFIX[name]+b['operationId'])
        target = access.route(b,w,p,mode,root,packet=packet)
        inspect.signature(target).bind()
        action,blocks,request = target.action,list(target.blockers),target.requestSha256
    return dict(taskSha256=digest(task),action=action,blockers=blocks,requestSha256=request,
                status='INSPECTED_HOLD',externalActionAuthorized=False,providerCalls=0)


def _offline(event,args):
    if event=='open' and isinstance(args[0],(str,bytes)):
        path = Path(os.fsdecode(args[0])).absolute()
        if path.parent in (HERE,HERE.parent):
            need(path.resolve()==path and type(args[2]) is int and not args[2]&(
                os.O_CREAT|os.O_APPEND|os.O_TRUNC|os.O_RDWR|os.O_WRONLY),'SOURCE_ONLY')
            return
    if event in ('os.remove','os.rename','os.mkdir','os.rmdir','os.chmod','os.truncate','os.fork'):
        raise ValueError('SOURCE_ONLY')
    native._offline(event,args)


def main():
    need(sys.argv[1:]==['--inspect'] and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and __debug__ and Path.cwd()==native.ROOT,'ISOLATION')
    raw = sys.stdin.buffer.read(524289)
    need(len(raw)<=524288,'INPUT_SIZE')
    task = json.loads(raw)
    need(encode(task)==raw,'INPUT_ENCODING')
    sys.path.insert(0,str(native.ROOT/native.SA1))
    sys.addaudithook(_offline)
    import contract as c
    need(c.BACKEND==native.ROOT and c.verify_local() and
         c.strict_json(c.local_bytes(c.HERE/'release-binding.json'))==c.DISABLED,'RELEASE')
    sys.stdout.buffer.write(encode(inspect_task(task)))


if __name__=='__main__':
    main()
