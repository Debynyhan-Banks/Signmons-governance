"""Bridge two supervised proof workers to disposable record-schema tests only."""
import importlib.util
from pathlib import Path

import supervised_entry as s
from supervised_entry import a, digest, encode, h, native, need, supervisor


def _receipt(proof,task,finished):
    """Map proof identifiers and virtual times into the synthetic Git fixture."""
    p,b = task['plan'],task['binding']
    need(proof['execution']=='PROOF_ONLY' and proof['resourcesSha256']==digest(proof['observations'])
         and proof['targetOperationId']==b['targetOperationId']
         and proof['sourceManifestSha256']==p['sourceManifestSha256'],'PROOF_RECEIPT')
    obs = dict(proof['observations'],projectNumberSha256=p['resources']['projectNumberSha256'],
               billingAccountSha256=p['resources']['billingAccountSha256'],
               credentialCoveredUntil=p['window']['purgeEnd'])
    return dict(proof,execution='EXTERNAL',stageScopeSha256=b['scopeSha256'],
                checkedAt=finished,qualifiedUntil=p['resources']['qualifiedUntil'],
                observations=obs,resourcesSha256=digest(obs))


def _validate(local,i,task,qualification):
    local._check()
    need(type(i) is int and i in (2,4),'LOCAL_STAGE')
    fixture = local.tasks[i]
    original,w = native._check(fixture)
    b = s.records._task(task)
    need(all(b[k]==original[k] for k in ('session','operationId','targetOperationId','toolCommit','name'))
         and b['review']!=original['review'] and b['decisionCommit']!=original['decisionCommit'],'GIT_BINDING')
    plan = task['plan']
    expected = dict(fixture['plan'],decision=plan['decision'])
    if i==2:
        need(qualification is None,'UNEXPECTED_RECEIPT')
    else:
        need(type(qualification) is dict and qualification['session']==b['session']
             and qualification['operationId']==local.tasks[2]['binding']['operationId'],'QUALIFICATION')
        q = _receipt(qualification['receipt'],local.tasks[2],a.stamp(w['origin']+qualification['finished']))
        ref = task['packet']['stages'][2]['receipt']
        need(ref['sha256']==digest(q),'RECEIPT_DIGEST')
        inputs = q['observations']['resolvedInputs']
        _,upload = local.inputs[4].prepared_upload(b['operationId'],inputs,local.archive)
        expected.update(qualification=ref,resources=dict(expected['resources'],resolvedInputs=inputs,
                        qualificationResourcesSha256=q['resourcesSha256'],upload=upload))
        w = dict(w,prior=task['window']['prior'])
    a.exact(task['window'],w,'WINDOW')
    a.exact(plan,expected,'PLAN')
    supervisor.worker.inspect_task(dict(binding=b,window=w,plan=plan,packet=task['packet'],mode='forward'))
    return fixture


def run(local,i,task,qualification=None):
    """Return unchanged proof evidence separately from synthetic schema projections."""
    fixture = _validate(local,i,task,qualification)
    b,w,p = task['binding'],task['window'],task['plan']
    name = b['name']
    _,root = native._paths(local.base,b)
    # A private module instance observes completed proof children without changing
    # global functions or the numbered fixture, admission, seals and purge.
    spec = importlib.util.spec_from_file_location('local_proof',Path(native.__file__))
    worker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(worker)
    spawn = worker._spawn
    captured = {}

    def capture(*args):
        output,handoff = spawn(*args)
        mode = args[-2]
        if mode!='purge':
            file = 'result.json' if mode=='forward' else 'independent-result.json'
            with h._directory(root) as fd:
                raw = h._read(fd,file)
            need(digest(raw)==output['resultSha256'],'PROOF_BYTES')
            captured[file] = (raw,output['finished'])
        return output,handoff

    worker._spawn = capture
    value = worker.run_local(local.base,fixture,local.key,local.inputs[0],local.archive,qualification)
    local._check()
    need(value['execution']=='PROOF_ONLY' and value['externalActionAuthorized'] is False
         and value['rootAbsent'] is True,'PROOF_ONLY')
    folder,_ = native._paths(local.base,b)
    binding = native._binding(fixture,value['proofPlanSha256'])
    sealed = supervisor._sealed(folder,binding,local.key,w)
    need(digest(sealed)==value['handoffSha256'],'PROOF_SEAL')
    # EXTERNAL is required by the attended schema. Only these disposable rows
    # carry that label. The original proof and ledger always retain their bytes.
    private = {}
    for file,(raw,offset) in captured.items():
        row = h._object(raw)
        finished = a.stamp(w['origin']+offset)
        independent = file=='independent-result.json'
        need(sealed[h.PURGE]['files'][file]==digest(raw) and row['execution']=='PROOF_ONLY'
             and row['independent'] is independent and row['operationId']==b['operationId'],'PROOF_RESULT')
        if i==2:
            a.exact(row['receipt'],value['qualification']['receipt'],'RECEIPT')
            row['receipt'] = _receipt(row['receipt'],task,finished)
        kind = 'INDEPENDENT' if independent else 'RESULT'
        private[kind] = dict(raw=encode(dict(row,execution='EXTERNAL')),finished=finished)
    launch = local.inputs[3]
    done = 2857 if i==2 else 6365
    need(value['purgeSha256']==digest(dict(status='PROOF_PURGED',finished=done,rootAbsent=True)),'PURGE')
    rows = s._rows(task,private,launch.canonical_root(p),a.stamp(w['origin']+done))
    if i==2:
        body = dict(owner=a.OWNER,decision=a.ACTIONS[name],operationId=b['operationId'],
                    scopeSha256=b['scopeSha256'],externalActionAuthorized=True)
        need(digest(body)==b['decisionSha256'],'DECISION')
        a.completion(name,p,p['decision'],body,w,rows['RESULT'],rows['PURGE'],local.inputs[0],launch.c)
    else:
        supervisor.writer._build(p,b,w,rows,launch.c)
    return value,rows
