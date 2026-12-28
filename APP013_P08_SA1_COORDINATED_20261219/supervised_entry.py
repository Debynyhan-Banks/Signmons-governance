"""One attended decision at a time. Entry restricted to the connected operator."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import build_reserve
import attended_activation as admission
import reviewed_sources as sources
import activation_package as activation
import operational_access as access
import supervised_native as native
import supervised_records as records
from operational_access import a, h, previous, supervisor, digest, encode, need, require_dispatch, _reader

BASE = '470bf9c830b05993d307129d7c8c2e498444cf75'
PRIOR = '124a16ae579f9092f6b990af3e0dd20d9d103a8a3bc81dd810fe27d520628cac'
OUTPUT = HERE/'supervised_results.json'
FILES = ('supervised_entry.py','supervised_native.py','supervised_records.py')
FIXTURES = ('test_attended_operator.py','test_corrected_credential.py','test_corrected_renewal.py')
N = access.NATIVE


def manifest():
    read = _reader(HERE.parent,BASE)
    def source(name):
        if name==activation.FILES[0]:
            return sources.historical(name)
        return read(HERE.name+'/'+name)
    prior = source(activation.OUTPUT.name)
    need(digest(prior)==PRIOR and prior==a.prior.op.planner.encode(activation.manifest()),'ACTIVATION')
    for name in (*activation.FILES,*FIXTURES):
        source(name)
    return dict(base=BASE,priorSha256=PRIOR,toolCommit=N.COMMIT,
                modules={name:digest(sources.historical(name) if name in FILES[:2] else (HERE/name).read_bytes()) for name in FILES},
                order=list(a.ORDER),release='DISABLED',status='HOLD',authentication='AUTH_OUTCOME_UNKNOWN',
                session=None,approvedSpendUsd=0,externalActionAuthorized=False,providerCalls=0)


def _task(reader,packet,inputs):
    b,w,mono,p = a.resolve(reader,packet,inputs)
    return dict(binding=b,window=w,recordedNs=mono,plan=p,packet=packet)


def _resolve(session,name):
    require_dispatch()
    reader = a.Records(session['review'])
    need(name in a.ORDER and BASE in reader.line and
         reader.line.index(reader.review)<reader.line.index(BASE),'REVIEW')
    read = _reader(HERE.parent,reader.review)
    for path in (*FILES,OUTPUT.name):
        read(HERE.name+'/'+path)
    need(OUTPUT.read_bytes()==a.prior.op.planner.encode(manifest()),'SOURCE_DRIFT')
    inputs = a.load_inputs()
    packet = supervisor.writer.packet(reader,session,name)
    task = _task(reader,packet,inputs)
    need(task['binding']['name']==name and a.git('rev-parse','HEAD').decode().strip()==reader.head,
         'HEAD_DRIFT')
    return task,reader.head,inputs[3]


def _folder(b):
    return Path('/private/tmp')/('signmons-attended-'+b['session'])/b['operationId']


def _child():
    require_dispatch()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
         and Path.cwd()==N.ROOT,'ISOLATION')
    os.umask(0o077)
    data = admission.packet()
    a.require_fields(data,'session name mode head key taskSha256')
    task,head,_ = _resolve(data['session'],data['name'])
    mode,key = data['mode'],bytes.fromhex(data['key'])
    need(len(key)==32 and any(key) and data['head']==head and data['name'] in a.NATIVE
         and digest(task)==data['taskSha256'] and mode in supervisor.worker.MODES[data['name']],
         'WORKER_INPUT')
    sys.path.insert(0,str(N.ROOT/N.SA1))
    need(sys.version_info[:3]==(3,14,2) and sys.platform=='darwin'
         and Path(sys.executable).resolve()==Path(sys.modules['transport'].PYTHON),'RUNTIME')
    admission.check_child(task)
    result = native.run_external(task,mode,key)
    sys.stdout.buffer.write(encode(dict(result,taskSha256=digest(task),mode=mode)))


def _phase(task,mode):
    w = task['window']
    need(w['name'] in a.NATIVE and mode in supervisor.worker.MODES[w['name']],'MODE')
    opened = dict(forward=w['start'],closeout=w['stop'],purge=w['cutoff']+1)[mode]
    end = w[dict(forward='normalEnd',closeout='cleanupEnd',purge='purgeEnd')[mode]]
    return opened,end


def _wait(task,mode):
    require_dispatch()
    w = task['window']
    first,end = _phase(task,mode)
    last = (w['recorded']*a.clock.NS,task['recordedNs'])
    while True:
        wall,mono = time.time_ns(),time.monotonic_ns()
        projected = w['recorded']*a.clock.NS+mono-task['recordedNs']
        need(wall>=last[0] and mono>=last[1] and abs(wall-projected)<=2*a.clock.NS
             and max(wall,projected)<end*a.clock.NS,'TIMING')
        if min(wall,projected)>=first*a.clock.NS:
            a.clock.evaluate(w['name'],w,w['recorded'],task['recordedNs'],mode,wall,mono)
            return end-max(wall,projected)/a.clock.NS
        need(mode!='forward','EARLY')
        last = wall,mono
        time.sleep(.1)


def _spawn(session,task,mode,key,head):
    require_dispatch()
    w = task['window']
    data = encode(dict(session=session,name=w['name'],key=key.hex(),head=head,
                       mode=mode,taskSha256=digest(task)))
    need(len(data)<=65536,'INPUT')
    env = dict(N.ENV,HOME='/Users/debynyhanbanks',PATH='/usr/bin:/bin:/opt/homebrew/bin',
               LANG='en_US.UTF-8',PYTHONDONTWRITEBYTECODE='1')
    remaining = _wait(task,mode)
    started = time.monotonic()
    with subprocess.Popen([sys.executable,'-IBS',str(HERE/'supervised_entry.py'),'--child'],
            cwd=N.ROOT,env=env,start_new_session=True,stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
        admission.issue(child.pid,task,data)
        reply = supervisor._collect(child,data,max(0,remaining-(time.monotonic()-started)))
    need(reply.pop('taskSha256')==digest(task) and reply.pop('mode')==mode,'WORKER_OUTPUT')
    a.require_fields(reply,'resultSha256 handoff')
    done = access._clock(task)('purge' if mode=='purge' else 'cleanup')
    need(done<_phase(task,mode)[1],'LATE_EXIT')
    return reply,a.stamp(int(done))


def _capture(folder,root,b,phase,kind,reply,finished):
    require_dispatch()
    filename = 'result.json' if kind=='RESULT' else 'independent-result.json'
    with h._attempt(folder,root,b,phase) as ledger:
        with h._directory(root) as fd:
            raw = h._read(fd,filename)
        need(digest(raw)==ledger['files'][filename]==reply['resultSha256'],'OUTPUT_DRIFT')
    return dict(raw=raw,finished=finished,ledger=ledger)


def _rows(task,private,root,finished):
    b,w = task['binding'],task['window']
    build = b['name']=='BUILD'
    kinds = ('RESULT','INDEPENDENT') if build else ('RESULT',)
    need(b['name'] in a.NATIVE and set(private)==set(kinds),'NATIVE_EVIDENCE')
    rows = {}
    for kind in kinds:
        proof = private[kind]
        rows[kind] = supervisor._native_result(b,proof['raw'],proof['finished'],kind=='INDEPENDENT')
    closed = dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED',operationId=b['operationId'],
        decisionCommit=b['decisionCommit'],resultSha256=digest(rows[kinds[-1]]),completedAt=finished,
        workerExitConfirmed=True,rootAbsent=True,providerCleanupCalls=0,retry=False,
        beforePurgeEnd=access.access._timestamp(finished)<w['purgeEnd'],globalReleaseLockPreserved=True,
        credentialCachePurged=False,canonicalRoot=str(root))
    if not build:
        rows['RECEIPT'] = rows['RESULT']['receipt']
        closed['qualificationStatus'] = rows['RESULT']['status']
    return dict(rows,PURGE=closed)


def _native(session,task,key,head,launch):
    require_dispatch()
    b = task['binding']
    folder,root = _folder(b),launch.canonical_root(task['plan'])
    need(h.identity(folder.parent) and not os.path.lexists(root),'ATTEMPT')
    folder.mkdir(mode=0o700)
    private = {}
    reply,end = _spawn(session,task,'forward',key,head)
    need(reply['handoff'] is None,'FORWARD')
    # Even an unconfirmed primary requires its own authorized cleanup. Do not
    # project a successful result or receipt until the independent purge exits.
    for mode in supervisor.worker.MODES[b['name']][1:]:
        phase = h.CLOSE if mode=='closeout' else h.PURGE
        kind = 'INDEPENDENT' if private else 'RESULT'
        proof = _capture(folder,root,b,phase,kind,reply,end)
        _wait(task,mode)
        seal = h.save(folder,b,key,root,True,phase)
        need(seal['ledgerSha256']==digest(proof['ledger']),'LEDGER_DRIFT')
        reply,end = _spawn(session,task,mode,key,head)
        proof['handoff'] = reply['handoff']
        a.exact(reply['handoff'],dict(status='CLEANUP_ONLY',mode=phase,bindingSha256=digest(b),
                                     ledgerSha256=digest(proof['ledger'])),'HANDOFF')
        private[kind] = proof
    need(reply['resultSha256'] is None and not os.path.lexists(root),'PURGE_UNKNOWN')
    try:
        # Late primary exit blocks acceptance, never independent cleanup or
        # purge. Collection retains the outer timeout to avoid killing cleanup.
        if b['name']=='BUILD':
            build_reserve.primary_exit(task['window'],access.access._timestamp(private['RESULT']['finished']))
        rows = _rows(task,private,root,end)
        return supervisor.completion(session,b['name'],rows,dict(private,PURGE=rows['PURGE']),key=key)
    except (KeyError,TypeError,ValueError,AttributeError):
        raise ValueError('OUTCOME_UNKNOWN_AFTER_LOCAL_PURGE') from None


def _group(session,name,bundle):
    expected = {a.filename(session['session'],name,k) for k in supervisor.writer.FINAL[name]}
    need(type(bundle) is dict and set(bundle)==expected,'INCOMPLETE_GROUP')
    rows = {}
    for path,value in bundle.items():
        need(type(value) is bytes and len(value)<=131072,'OUTPUT_SIZE')
        rows[path] = h._object(value)
    return rows


def _publication(session,task,key,rows=None):
    """Bind every committed predecessor to its private, authenticated completion group."""
    require_dispatch()
    admission.match(session,task,key)
    b = task['binding']
    link = None
    with h._directory(_folder(b).parent,True) as fd:
        for i,refs in enumerate(task['packet']['stages']):
            name = a.ORDER[i]
            op = session['operations'][name]
            label = 'evidence-'+op
            decision = refs['decision']
            prefix = dict(session=digest(session),previous=link,stage=name,decision=decision)
            if name==b['name']:
                if rows is None:
                    need(label not in os.listdir(fd),'CONSUMED')
                    return
                group = encode(dict(prefix,rows=rows))
                h._write(fd,label,h.hmac.digest(key,group,'sha256')+group)
                return
            raw = h._read(fd,label)
            need(h.hmac.compare_digest(h.hmac.digest(key,raw[32:],'sha256'),raw[:32]),'OUTBOX_AUTH')
            group = h._object(raw[32:])
            need(prefix.items()<=group.items(),'OUTBOX_CHAIN')
            expected = {refs[k.lower()]['path']:refs[k.lower()]['sha256'] for k in supervisor.writer.FINAL[name]}
            a.exact({path:digest(row) for path,row in group['rows'].items()},expected,'OUTBOX_GROUP')
            link = digest(raw)
    raise ValueError('MISSING_DECISION')


def attended(session,name,key,observe=None):
    """The policy decision uses the operator’s own terminal, never a callback."""
    require_dispatch()
    need(type(key) is bytes and len(key)==32 and any(key) and name in a.ORDER
         and name!='policy' and observe is None,'ENTRY')
    task,head,launch = _resolve(session,name)
    admission.match(session,task,key)
    a.clock.check(name,task['window'],task['window']['recorded'],task['recordedNs'],'forward')
    if name!='credential':
        _publication(session,task,key)
    if name in access.STAGES:
        bundle = access.execute(session,name,key)
    else:
        bundle = _native(session,task,key,head,launch)
    rows = _group(session,name,bundle)
    need(a.git('rev-parse','HEAD').decode().strip()==head,'PUBLICATION_DRIFT')
    # An exclusive local outbox. Commit only the verified complete group in a
    # separate operator step. No Git writes, private keys or provider output here.
    _publication(session,task,key,rows)
    return bundle


class Local:
    """Explicit per-stage API with fixed fixture inputs and two disposable private roots."""
    def __init__(self,base,access_base,inputs):
        from test_attended_operator import Fixture
        self.base,self.access_base = base,access_base
        self.owner,self.access_owner = h.identity(base),h.identity(access_base)
        need(base.parent==access_base.parent==Path('/private/tmp')
             and base.name.startswith('signmons-operation-') and access_base.name.startswith('signmons-corrected-')
             and not any(base.iterdir()) and not any(access_base.iterdir()),'DISPOSABLE')
        self.inputs = inputs
        self.reader = Fixture(inputs)
        self.key = os.urandom(32)
        self.archive = a.prior.archive(inputs[1])
        self.tasks = [_task(self.reader,self.reader.packet_at(i),inputs) for i in range(len(a.ORDER))]
        self.expected = digest([self.reader.packet,self.reader.data,self.tasks,inputs[:2]])
        self.history = []
        self.metrics = {}
        self.publication = {}
        (base/'supervisor').mkdir(mode=0o700)

    def _check(self):
        need(self.owner==h.identity(self.base) and self.access_owner==h.identity(self.access_base)
             and self.expected==digest([self.reader.packet,self.reader.data,self.tasks,self.inputs[:2]]),
             'FIXTURE_DRIFT')

    def _validate(self,i,evidence):
        task = self.tasks[i]
        b = task['binding']
        name = b['name']
        refs = self.reader.packet['stages'][i]
        need(evidence['execution']=='SYNTHETIC_ONLY' and evidence['externalActionAuthorized'] is False
             and evidence['bindingSha256']==digest(b) and evidence['decision']==refs['decision']['sha256']
             and evidence['completion']==list(supervisor.writer.FINAL[name]),'EVIDENCE')
        value = evidence['proof']
        if name in access.STAGES:
            a.exact(value,dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,files=(4,13)[i],
                         resultSha256=refs['result']['sha256'],purgeSha256=refs['purge']['sha256']),'ACCESS')
            folder = self.access_base/('signmons-attended-'+b['session'])/b['operationId']
            supervisor._sealed(folder,b,self.key,task['window'])
            need(not os.path.lexists(self.access_base/Path(previous.route(task,'purge')['root']).name),'ROOT')
        elif name=='policy':
            folder = self.base/('signmons-attended-'+b['session'])/b['operationId']
            supervisor._sealed(folder,b,self.key,task['window'])
            need(value['execution']=='SYNTHETIC_ONLY' and value['externalActionAuthorized'] is False
                 and value['resultSha256']==refs['result']['sha256'] and value['status']=='INSPECTED',
                 'POLICY')
        else:
            build = name=='BUILD'
            need(value['execution']=='PROOF_ONLY' and value['externalActionAuthorized'] is False
                 and value['rootAbsent'] is True and value['workerCount']==(3 if build else 2)
                 and value['simulatedSubmissions']==int(build) and value['status']==(
                     'BUILT' if build else 'BUILD_PREREQUISITES_QUALIFIED'),'NATIVE_RESULT')
            folder,root = native._paths(self.base,b)
            binding = native._binding(task,value['proofPlanSha256'])
            sealed = supervisor._sealed(folder,binding,self.key,task['window'])
            last = 'independent-result.json' if build else 'result.json'
            need(not os.path.lexists(root) and digest(sealed)==value['handoffSha256']
                 and sealed[h.PURGE]['files'][last]==value['resultSha256']
                 and value['purgeSha256']==digest(dict(status='PROOF_PURGED',
                       finished=6365 if build else 2857,rootAbsent=True)),'NATIVE_SEAL')
            if build:
                need(all(value[k] is True for k in ('sourceVerified','registryDigestVerified','grantsAbsent'))
                     and value['qualification'] is None,'UNCERTAIN_BUILD')
            else:
                # The proof receipt has its own synthetic resource IDs and clock.
                # Never label it as the attended fixture or publish it as live evidence.
                q = value['qualification']
                receipt = q['receipt']
                ref = self.reader.data[refs['receipt']['path']]
                need(q['session']==b['session'] and q['operationId']==b['operationId']
                     and value['resultSha256']==q['resultSha256'] and receipt['execution']=='PROOF_ONLY'
                     and digest(receipt)!=refs['receipt']['sha256']
                     and all(receipt[k]==ref[k] for k in ('operationId','targetOperationId','status',
                              'sourceManifestSha256','principal','checks','inventorySha256')),'RECEIPT')
        return value

    def replay(self):
        self._check()
        previous_sha,results = None,{}
        for i,expected in enumerate(self.history):
            task = self.tasks[i]
            sha,ev = records.verify(self.base,task,self.key,previous_sha)
            need(sha==expected,'HISTORY')
            results[a.ORDER[i]] = self._validate(i,ev)
            previous_sha = sha
        return results

    def run(self,name,packet):
        from test_corrected_credential import sample as credential
        from test_corrected_renewal import sample as renewal
        from test_attended_operator import O
        started = time.monotonic_ns()
        with h._directory(self.base/'supervisor',True) as fd:
            prior = self.replay()
            i = len(prior)
            need(i<len(a.ORDER) and name==a.ORDER[i],'STAGE_OR_REPLAY')
            task = self.tasks[i]
            a.exact(packet,task['packet'],'DECISION')
            a.exact(_task(self.reader,packet,self.inputs),task,'REPLAY')
            h._write(fd,name,encode(dict(taskSha256=digest(task),execution='SYNTHETIC_ONLY')))
            if name in access.STAGES:
                obs = (credential,renewal)[i](previous.route(task,'forward'))
                times = [O+n for n in ([1,61,64,64,72] if i==0 else [361])]
                value = previous.verify_pair_stage(self.access_base,task,self.key,obs,times,O+(150,1418)[i],
                         prior.get('credential'),records=self.reader,packet=packet,inputs=self.inputs)
            elif name=='policy':
                obs = self.reader.data[a.filename(self.reader.session,name,'RESULT')]
                value = records.policy_local(self.base,task,self.key,obs)
            else:
                qualification = prior['BUILD_QUALIFY']['qualification'] if name=='BUILD' else None
                value = native.run_local(self.base,task,self.key,self.inputs[0],self.archive,qualification)
            self._check()
            ev = dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,proof=value,
                      bindingSha256=digest(task['binding']),decision=task['binding']['decisionSha256'],
                      completion=list(supervisor.writer.FINAL[name]))
            self._validate(i,ev)
            link = self.history[-1] if self.history else None
            begin = time.monotonic_ns()
            self.history.append(records.publish(self.base,task,self.key,ev,link))
            self.replay()
            self.publication[name] = (time.monotonic_ns()-begin+999999)//1000000
            self.metrics[name] = (time.monotonic_ns()-started+999999)//1000000
            return self.history[-1]


def _margin(deadline,entry,validation_ms,seal_ms,phase_ms):
    return (deadline-entry)*1000-validation_ms-seal_ms-phase_ms


def proof(source_ms):
    """Integration test only. Return aggregate observations without any identifiers or approval bytes."""
    inputs = a.load_inputs()
    with (tempfile.TemporaryDirectory(dir='/private/tmp',prefix='signmons-operation-') as tmp,
          tempfile.TemporaryDirectory(dir='/private/tmp',prefix='signmons-corrected-') as pair):
        local = Local(Path(tmp),Path(pair),inputs)
        for i,name in enumerate(a.ORDER):
            local.run(name,local.reader.packet_at(i))
        results = local.replay()
        build = results['BUILD']
        metrics = dict(stageElapsedMs=local.metrics,publicationAndReplayMs=local.publication,
                       nativePhaseMs={k:results[k]['phaseElapsedMs'] for k in a.NATIVE},
                       nativeHandoffMs={k:results[k]['handoffElapsedMs'] for k in a.NATIVE})
        # Include one measured source recheck for each child in addition to seal
        # and process time. No estimate of provider, human or Git commit latency.
        q,b = (results[k] for k in a.NATIVE)
        windows = {k:t['window'] for k,t in zip(a.ORDER,local.tasks)}
        origin = windows['credential']['origin']
        def remaining(stage,mode,end,entry):
            return _margin(end,entry,source_ms,stage['handoffElapsedMs'][mode],stage['phaseElapsedMs'][mode])
        qw = windows['BUILD_QUALIFY']
        first = native._qualification_entry(qw,q['qualification']['finished'])
        metrics['qualificationPurgeEntryOffset'] = first-origin
        metrics['lastSecondPurgeSlackMs'] = remaining(q,'purge',qw['purgeEnd'],qw['purgeEnd']-1)
        slack = dict(qualificationPurge=remaining(q,'purge',qw['purgeEnd'],first),
                     buildCloseout=remaining(b,'closeout',windows['BUILD']['normalEnd'],origin+6209),
                     buildPurge=remaining(b,'purge',windows['BUILD']['purgeEnd'],origin+6365),
                     policyEntry=60000-local.metrics['policy']-source_ms,
                     policyToBuildRecord=(windows['BUILD']['recorded']-origin-2951)*1000-local.publication['policy'])
        metrics.update(localSlackMs=slack,localHandoffsFit=all(v>0 for v in slack.values()))
        count = sum(results[n]['workerCount'] for n in a.NATIVE)+4
        need(count==9 and len(local.history)==5,'PROOF')
    need(not os.path.lexists(tmp) and not os.path.lexists(pair),'TEMPORARY_CLEANUP')
    return dict(execution='SYNTHETIC_ONLY',externalActionAuthorized=False,groups=5,workerExits=count,
                verifiedPurges=4,independentBuildCloseouts=1,simulatedSubmissions=build['simulatedSubmissions'],
                registryDigestVerifiedInFixture=build['registryDigestVerified'],temporaryRootsAbsent=True),metrics


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    if args==['--child']:
        with admission.child('supervised_entry.py'):
            try:
                _child()
            except BaseException:
                raise SystemExit(1) from None
        return
    need(args in (['--review'],['--check'],['--local-proof']),'LOCAL_ONLY')
    start = time.monotonic_ns()
    data = a.prior.op.planner.encode(manifest())
    if args==['--review']:
        sys.stdout.buffer.write(data)
        return
    need(data==OUTPUT.read_bytes(),'MANIFEST_DRIFT')
    if args==['--local-proof']:
        check_ms = (time.monotonic_ns()-start+999999)//1000000
        result,metrics = proof(check_ms)
        metrics['sourceCheckMs'] = check_ms
        sys.stdout.buffer.write(a.prior.op.planner.encode(dict(result=result,measurements=metrics)))
        need(metrics['localHandoffsFit'],'LOCAL_TIMING')
    else:
        print('Historical supervisor manifest and replacement pins verified. No session. HOLD.')


if __name__=='__main__':
    main(sys.argv[1:])
