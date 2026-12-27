"""Supervised inspection of the five attended actions. No executable live mode."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
if __name__=='__main__':
    sys.path.insert(0,str(HERE))
import integrated_records as writer
import integrated_worker as worker
from integrated_worker import a, native, encode, digest, need
from review_controls import _reader

BASE = 'c49829df2b9f7b663a0cd13dbe0480ac0b805e4f'
OUTPUT = HERE/'integration_results.json'
FILES = ('integrated_records.py','integrated_access.py','integrated_worker.py','integrated_dispatch.py')


def manifest():
    prior = _reader(HERE.parent,BASE)
    proof = prior(HERE.name+'/attended_results.json')
    need(digest(proof)==worker.access.REVIEW and proof==a.prior.op.planner.encode(a.manifest()),'BASE')
    for name in a.modules():
        prior(HERE.name+'/'+name)
    native._checkout(native.ROOT,native.COMMIT)
    return dict(base=BASE,attendedSha256=digest(proof),toolCommit=native.COMMIT,
        modules={name:digest((HERE/name).read_bytes()) for name in FILES},
        modes=worker.MODES,release='DISABLED',status='HOLD',externalActionAuthorized=False,
        session=None,providerCalls=0,approvedSpendUsd=0,authentication='AUTH_OUTCOME_UNKNOWN')


def _absent(pid):
    try:
        os.killpg(pid,0)
    except ProcessLookupError:
        return True
    except PermissionError:
        pass
    return False


def _collect(child,raw,timeout):
    try:
        out,err = child.communicate(raw,timeout=timeout)
    except BaseException:
        # Only the isolated inspection process group started here. Never retry a task.
        try:
            os.killpg(child.pid,signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait(timeout=3)
        raise ValueError('WORKER_OUTCOME_UNKNOWN') from None
    need(child.returncode==0 and not err and _absent(child.pid) and 0<len(out)<=4096,
         'WORKER_EXIT_UNKNOWN')
    return a.recovery._object(out)


def _supervise(task,timeout):
    raw = encode(task)
    need(0<timeout<=30 and len(raw)<=524288,'BUDGET')
    expected = worker.inspect_task(task)
    child = subprocess.Popen([sys.executable,'-IBS',str(HERE/'integrated_worker.py'),'--inspect'],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        start_new_session=True,cwd=native.ROOT,env=dict(native.ENV,HOME=str(native.ROOT)))
    with child:
        result = _collect(child,raw,timeout)
    a.exact(result,expected,'WORKER_RESPONSE')
    return result


def inspect_stage(session,name,mode):
    """One inspection only. Derive every identity and path from committed inputs."""
    need(name in a.ORDER and mode in worker.MODES[name],'MODE')
    review = session['review']
    records = a.Records(review)
    need(BASE in records.line and records.line.index(review)<records.line.index(BASE),'INTEGRATION_REVIEW')
    read = _reader(HERE.parent,review)
    for path in (*FILES,OUTPUT.name):
        read(HERE.name+'/'+path)
    need(OUTPUT.read_bytes()==a.prior.op.planner.encode(manifest()),'PACKAGE')
    packet = writer.packet(records,session,name)
    b,w,mono,p = a.prepare(review,packet,mode)
    need(b['name']==name and b['review']==review,'ROUTE')
    task = dict(binding=b,window=w,plan=p,packet=packet,mode=mode)
    def check():
        need(a.git('rev-parse','HEAD').decode().strip()==records.head,'HEAD_DRIFT')
        a.clock.check(name,w,w['recorded'],mono,mode)
    check()
    end = {'forward':w['stop'],'closeout':w['cleanupEnd']-360,'purge':w['purgeEnd']}[mode]
    remaining = min(end-time.time(),mono/1e9+(end-w['recorded'])-time.monotonic())
    receipt = _supervise(task,min(30,remaining))
    check()
    return receipt


def _native_result(b,raw,finished,independent):
    row = a.recovery._object(raw)
    need(row['operationId']==b['operationId'] and row['execution']=='EXTERNAL'
         and row['independent'] is independent and not set(row).intersection(
            ('decisionCommit','decisionSha256','scopeSha256','completedAt')),'RESULT')
    if b['name']=='BUILD_QUALIFY':
        # Preserve the stage's observation timestamp, not the later process exit time.
        need(not independent and row['receipt']['checkedAt']<=finished,'RECEIPT_TIME')
        finished = row['receipt']['checkedAt']
    return dict(row,completedAt=finished,**{k:b[k] for k in ('decisionCommit','decisionSha256','scopeSha256')})


def _sealed(folder,b,key,w):
    """Verify consumed private claims after purge. Public result hashes alone are insufficient."""
    h = a.recovery
    link = h._scope(folder,b,key)
    phases = ['FORWARD']
    if b['name']=='BUILD':
        phases += ['BUILD_CLOSEOUT.ready','BUILD_CLOSEOUT']
    if b['name']!='policy':
        phases += ['PURGE.ready','PURGE']
    ledgers = {}
    last = None
    with h._directory(folder.parent) as parent, h._directory(folder,True) as fd:
        need(set(os.listdir(fd))==set(phases),'MISSING_CLAIM')
        for phase in phases:
            raw = h._read(fd,phase)
            mac = h.hmac.digest(key,encode([link,phase])+raw[32:],'sha256')
            need(h.hmac.compare_digest(mac,raw[:32]) and
                 mac==h._read(parent,'claimed-'+folder.name+'-'+phase),'CLAIM_AUTH')
            record = h._object(raw[32:])
            ticks = record['clock']
            need(ticks[0]<b['expiresNs'] and (last is None or
                 (ticks[0]>=last[0] and ticks[1]>=last[1] and
                  abs(ticks[0]-last[0]-ticks[1]+last[1])<=2*a.clock.NS)),'CLAIM_CLOCK')
            mode = {'FORWARD':'forward','BUILD_CLOSEOUT':'closeout','PURGE':'purge'}[phase.split('.')[0]]
            recorded_ns = b['expiresNs']-(w['purgeEnd']-w['recorded'])*a.clock.NS
            a.clock.evaluate(b['name'],w,w['recorded'],recorded_ns,mode,ticks[1],ticks[0])
            ledgers[phase] = record['ledger']
            if phase in ('PURGE','BUILD_CLOSEOUT'):
                a.exact(ledgers[phase],ledgers[phase+'.ready'],'CLAIM_LEDGER')
            last,link = ticks,digest(raw)
    return ledgers


def completion(session,name,rows,private,*,key=None):
    """Compare published bytes with independently captured evidence. No claim or publication."""
    records = a.Records(session['review'])
    refs = writer.packet(records,session,name)
    inputs = a.load_inputs()
    b,w,_,p = a.resolve(records,refs,inputs)
    folder = Path('/private/tmp')/('signmons-attended-'+b['session'])/b['operationId']
    ledgers = _sealed(folder,b,key,w)
    if name!='policy':
        root = (inputs[3].canonical_root(p) if name in a.NATIVE else
                Path('/private/tmp')/(worker.access.PREFIX[name]+b['operationId']))
        need(not os.path.lexists(root),'ROOT_REMAINS')
    if name in a.NATIVE:
        kinds = ('RESULT','INDEPENDENT') if name=='BUILD' else ('RESULT',)
        need(set(private)==set(kinds)|{'PURGE'},'MISSING_EXIT')
        for kind in kinds:
            proof = private[kind]
            a.require_fields(proof,'raw finished handoff ledger')
            ledger = proof['ledger']
            phase = 'BUILD_CLOSEOUT' if kind=='RESULT' and name=='BUILD' else 'PURGE'
            a.exact(ledger,ledgers[phase],'SEALED_LEDGER')
            finished = inputs[3].c.timestamp(proof['finished'])
            need(w['start']<=finished<=inputs[3].c.timestamp(rows['PURGE']['completedAt'])
                 and finished<w['cleanupEnd' if kind=='INDEPENDENT' else 'normalEnd'],'EXIT_TIME')
            file = 'independent-result.json' if kind=='INDEPENDENT' else 'result.json'
            need(ledger['files'][file]==digest(proof['raw']) and
                 ledger['path']==digest(rows['PURGE']['canonicalRoot']),'RESULT_LEDGER')
            a.exact(proof['handoff'],dict(mode=phase,status='CLEANUP_ONLY',bindingSha256=digest(b),
                    ledgerSha256=digest(ledger)),'HANDOFF')
            row = _native_result(b,proof['raw'],proof['finished'],kind=='INDEPENDENT')
            a.exact(rows[kind],row,'WORKER_RESULT')
        a.exact(rows['PURGE'],private['PURGE'],'PURGE')
    else:
        mode = 'forward' if name=='policy' else 'purge'
        root = None if name=='policy' else Path('/private/tmp')/(worker.access.PREFIX[name]+b['operationId'])
        target = worker.access.route(b,w,p,mode,root,packet=refs)
        if name!='policy':
            a.exact(private['ledger'],ledgers['PURGE'],'SEALED_LEDGER')
        result = target(private)
        need(result['resultSha256']==digest(rows['RESULT']),'MISMATCH')
        if name!='policy':
            a.exact(rows['PURGE'],private['closeout'],'PURGE')
    raw = writer._encode_checked(session,name,rows)
    need(a.git('rev-parse','HEAD').decode().strip()==records.head,'HEAD_DRIFT')
    return raw


def main(args):
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__,'ISOLATION')
    if args in (['--review'],['--check']):
        data = a.prior.op.planner.encode(manifest())
        if args==['--review']:
            sys.stdout.buffer.write(data)
        else:
            need(OUTPUT.read_bytes()==data,'DRIFT')
            print('Integration verified. Inspection only. External HOLD. Release DISABLED.')
        return
    need(len(args)==4 and args[0]=='--inspect','DISPATCH_DISABLED')
    raw = sys.stdin.buffer.read(4097)
    need(len(raw)<=4096 and digest(raw)==args[3],'INPUT')
    print(json.dumps(inspect_stage(a.recovery._object(raw),args[1],args[2]),sort_keys=True))


if __name__=='__main__':
    main(sys.argv[1:])
