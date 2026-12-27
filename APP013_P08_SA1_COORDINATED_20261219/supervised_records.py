"""Private synthetic stage groups and one-use policy observation. No live entry."""
from contextlib import contextmanager
import hmac
import os
from pathlib import Path

from corrected_access import a, access, digest, encode, h, need, supervisor, _clocked_recovery, _ticks

LOCAL = 'SYNTHETIC_ONLY'
TMP = Path('/private/tmp')


def _task(task):
    a.require_fields(task,'binding window plan packet recordedNs')
    b,w,p,packet = (task[k] for k in ('binding','window','plan','packet'))
    name = b['name']
    i = a.ORDER.index(name)
    stages = packet['stages']
    need(packet['session']==b['session'] and len(stages)==i+1 and digest(packet)==b['packetSha256']
         and p['operationId']==b['operationId'] and (name=='BUILD')==(b['operationId']==b['targetOperationId'])
         and b['scopeSha256']==digest({k:v for k,v in p.items() if k!='decision'}),'TASK_SCOPE')
    a.require_fields(stages[i],'approval response decision')
    for kind,ref in stages[i].items():
        need(ref['path']==a.filename(b['session'],name,kind.upper()) and ref['commit']==b['decisionCommit'],'TASK_REF')
    decision = stages[i]['decision']
    need(decision['sha256']==b['decisionSha256'] and type(task['recordedNs']) is int
         and b['expiresNs']==task['recordedNs']+(w['purgeEnd']-w['recorded'])*a.clock.NS,'TASK_DECISION')
    _ticks(task,'forward',w['start'])
    if name in a.NATIVE:
        need(p['stage']==name and p['toolCommit']==b['toolCommit'] and p['decision']==decision
             and digest(p)==b['planSha256'] and all(v==a.stamp(w[k]) for k,v in p['window'].items())
             and (name=='BUILD' or p['resources']['targetOperationId']==b['targetOperationId']),'NATIVE_PLAN')
    else:
        access._bound(b,w,p,packet)
    return b


@contextmanager
def _local(base,task,key):
    need(isinstance(base,Path) and base.parent==TMP and base.name.startswith('signmons-operation-')
         and not any(os.path.lexists(x/'.git') for x in (base,*base.parents))
         and type(key) is bytes and len(key)==32 and any(key),'LOCAL_ONLY')
    try:
        b = _task(task)
        with h._directory(base,True) as fd:
            yield fd,b
    except (OSError,KeyError,IndexError,TypeError,AttributeError,RecursionError,OverflowError):
        raise ValueError('GROUP_INVALID') from None


def _tag(key,raw):
    return hmac.digest(key,b'SIGNMONS_SYNTHETIC_GROUP_V1\0'+raw,'sha256')


def _read(fd,name,key):
    need(name+'.pending' not in os.listdir(fd),'INCOMPLETE')
    raw = h._read(fd,name+'.group')
    need(hmac.compare_digest(_tag(key,raw),h._read(fd,name+'.claimed')),'GROUP_AUTH')
    return h._object(raw),digest(raw)


def _lineage(fd,base,task,key,previous):
    b,packet = task['binding'],task['packet']
    common = dict(execution=LOCAL,externalActionAuthorized=False,base=h.identity(base),
                  **{k:b[k] for k in ('session','targetOperationId','review','toolCommit')})
    link,seen = None,{b['operationId']}
    for i,name in enumerate(a.ORDER[:a.ORDER.index(b['name'])]):
        row,sha = _read(fd,name,key)
        prior = packet['stages'][:i]
        triple = {k:packet['stages'][i][k] for k in ('decision','approval','response')}
        prefix = digest(dict(packet,stages=prior+[triple]))
        need(common.items()<=row.items() and row['name']==name and row['previous']==link
             and row['packetSha256']==prefix and row['operationId'] not in seen
             and row['decision']==triple['decision'],'GROUP_LINEAGE')
        seen.add(row['operationId'])
        link = sha
    need(previous==link,'GROUP_PREVIOUS')
    return dict(common,name=b['name'],operationId=b['operationId'],previous=link,
                packetSha256=b['packetSha256'],decision=packet['stages'][-1]['decision'],taskSha256=digest(task))


def _group(lineage,evidence):
    # The supervisor validates each stage's own evidence schema before and after publication.
    need(type(evidence) is dict and evidence.get('execution')==LOCAL
         and evidence.get('externalActionAuthorized') is False,'LOCAL_EVIDENCE')
    return dict(lineage,evidence=evidence,evidenceSha256=digest(evidence))


def publish(base,task,key,evidence,previous):
    """Burn the stage before installing one complete group. Never replace an existing file."""
    with _local(base,task,key) as (fd,b):
        raw = encode(_group(_lineage(fd,base,task,key,previous),evidence))
        name = b['name']
        need(len(raw)<=1048576,'GROUP_SIZE')
        h._write(fd,name+'.claimed',_tag(key,raw))
        h._write(fd,name+'.pending',raw)
        os.link(name+'.pending',name+'.group',src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
        os.unlink(name+'.pending',dir_fd=fd)
        os.fsync(fd)
        _,sha = _read(fd,name,key)
        need(sha==digest(raw),'PUBLICATION_DRIFT')
        return sha


def verify(base,task,key,previous):
    with _local(base,task,key) as (fd,b):
        row,sha = _read(fd,b['name'],key)
        expected = _group(_lineage(fd,base,task,key,previous),row['evidence'])
        a.exact(row,expected,'GROUP_DRIFT')
        return sha,row['evidence']


def _inspect(folder,task,key,observation):
    b,w = task['binding'],task['window']
    target = access.route(b,w,task['plan'],'forward',None,packet=task['packet'])
    with h._directory(folder) as fd:
        raw = h._read(fd,'FORWARD')
        supervisor._sealed(folder,b,key,w)
        need(h._read(fd,'FORWARD')==raw,'CLAIM_DRIFT')
    checked = target(observation)
    need(checked['finished']*a.clock.NS>=h._object(raw[32:])['clock'][1],'OBSERVATION_BEFORE_CLAIM')
    return checked


def policy_local(base,task,key,observation):
    with _local(base,task,key) as (_,b):
        need(b['name']=='policy','POLICY_ONLY')
        folder = base/('signmons-attended-'+b['session'])/b['operationId']
        folder.parent.mkdir(mode=0o700,exist_ok=True)
        h.identity(folder.parent)
        folder.mkdir(mode=0o700)
        _clocked_recovery(_ticks(task,'forward',task['window']['start'])).reserve(folder,b,key)
        return dict(_inspect(folder,task,key,observation),execution=LOCAL)


def policy_attended(session,observe,key):
    """Disabled. The owner supplies a fresh reviewed observation only after the claim."""
    from operational_access import require_dispatch
    require_dispatch()
    records = a.Records(session['review'])
    refs = supervisor.writer.packet(records,session,'policy')
    b,w,mono,p = a.prepare(records.review,refs,'forward')
    task = dict(binding=b,window=w,recordedNs=mono,plan=p,packet=refs)
    request = access.route(b,w,p,'forward',None,packet=refs).args[0]['request']
    folder = TMP/('signmons-attended-'+b['session'])/b['operationId']
    h.identity(folder.parent)
    folder.mkdir(mode=0o700)
    claim = a.control(records.review,refs,'forward',folder,key)
    need(claim['bindingSha256']==digest(b),'CLAIM_DRIFT')
    result = h._object(encode(observe(request)))
    checked = _inspect(folder,task,key,result)
    need(checked['finished']<=a.clock.check('policy',w,w['recorded'],mono,'forward'),'FUTURE_OBSERVATION')
    raw = supervisor.completion(session,'policy',{'RESULT':result},result,key=key)
    a.clock.check('policy',w,w['recorded'],mono,'forward')
    return raw
