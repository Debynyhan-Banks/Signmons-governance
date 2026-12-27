"""Access action contracts for inspection. No SDK, template execution or file mutation."""
from datetime import datetime
from functools import partial
import json
from pathlib import Path
from types import SimpleNamespace
import re
from uuid import UUID

import attended_operator as a
import operator_access as historical
from operation_state import encode
from review_controls import HERE, R11, digest, need

TR = historical.TR
PREFIX = {'credential':'signmons-tr-','renewal':'signmons-it1-'}
REVIEW = '2d3a70b8dbebca84b7dfa001f493a13173292c106c248bd6cb890fd05e65632a'
TERMS = '3be8d9e18aee63ddadbd184ce89a8f76fcd8005fd1ab74dc2e6e65c4e4698b30'
MODEL = 'ac67a96ea77599f458a35a24d511e4e8c6621c7d79351158f808e8ac3855e45b'
POLICY = '1064be90e6634dea422d73e507231f71b8b6ced1ea9390f04b4174f1909a4765'


def _read(path,pin):
    need(path.resolve(strict=True)==path and path.is_file() and path.stat().st_nlink==1,'SOURCE')
    raw = path.read_bytes()
    need(digest(raw)==pin,'SOURCE')
    return raw


def _bound(b,w,p,packet):
    name = b['name']
    review = json.loads(_read(HERE/'attended_results.json',REVIEW))
    d = json.loads(_read(HERE/'integrated_review.json',TERMS))['review']['descriptors']
    ids = ('session','operationId','targetOperationId')
    required = set(ids)|{'name','review','toolCommit','scopeSha256','decisionCommit','decisionSha256',
                         'packetSha256','expiresNs'}
    need(name in (*PREFIX,'policy') and set(b)==required|({'entry'} if name=='renewal' else set())
         and len({b[k] for k in ids})==3
         and all(type(b[k]) is str and str(UUID(b[k]))==b[k] and UUID(b[k]).version==4 for k in ids)
         and a.revision(b['review'])!=a.revision(b['decisionCommit']) and b['toolCommit']==review['toolCommit']
         and type(b['expiresNs']) is int and b['expiresNs']>(w['purgeEnd']-w['recorded'])*a.clock.NS,'BINDING')
    a.exact(w,a.clock.window(name,w['origin'],w['approved'],w['recorded'],w['prior']),'WINDOW')
    if name=='renewal':
        a.exact(b['entry'],dict(first=a.stamp(w['start']),stopExclusive=a.stamp(w['stop']),
                                preliminaryStop=a.stamp(w['preliminaryStop'])),'ENTRY')
    terms = d[name] if name=='policy' else d[name]['offsets' if name=='credential' else 'relativeSeconds']
    expected = dict({k:b[k] for k in ids},name=name,window=w,tools=b['toolCommit'],terms=terms,
                    source=review['applicationSource'],requestSha256=review['stages'][name])
    a.exact(p,expected,'PLAN')
    need(b['scopeSha256']==digest(p) and packet['session']==b['session'] and digest(packet)==b['packetSha256']
         and len(packet['stages'])==a.ORDER.index(name)+1,'SCOPE')
    current = packet['stages'][-1]
    need(set(current)=={'approval','decision','response'} and all(
        ref['commit']==b['decisionCommit'] and ref['path']==a.filename(b['session'],name,kind.upper())
        for kind,ref in current.items()),'REFERENCES')
    need(current['decision']['sha256']==b['decisionSha256']==digest(dict(owner=a.OWNER,
         operationId=b['operationId'],decision=a.ACTIONS[name],scopeSha256=digest(p),
         externalActionAuthorized=True)),'DECISION')
    return d


def _access(b,w,d,mode,packet):
    name = b['name']
    tr = name=='credential'
    path,pin = ((TR+'SCOPE_20261220.json',d[name]['scopeSha256']) if tr else
                (R11+'EXECUTION_PACKAGE_20261221.json',d[name]['priorPackageSha256']))
    spec = json.loads(_read(HERE.parent/path,pin))
    prefix = TR if tr else R11
    paths = [k for k in historical.TEMPLATES if k.startswith(prefix)]
    templates = {k:_read(HERE.parent/k,historical.TEMPLATES[k][0]) for k in paths}
    forward,close = templates.values()
    old = b'signmons-tr75-' if tr else b'signmons-it1-r11-'
    need(spec['operatorTemplateSha256']==digest(forward) and spec['closeoutSha256']==digest(close)
         and old in forward and old in close and b'signmons-backend-r08-recovery' in forward
         and spec['sourceCommit']!=b['toolCommit'],'TEMPLATE')
    blockers = ('HISTORICAL_DECISION_SCHEMA','HISTORICAL_ROOT','HISTORICAL_SOURCE')
    attempt = {k:b[k] for k in ('operationId','decisionCommit','scopeSha256')}
    if tr:
        native = historical.native
        writer = _read(native.ROOT/native.APP/native.QUAL/'composed_qualification.py',MODEL)
        need(b"m.reserve(root/'attempt.json',proof)" in forward
             and b'os.write(fd, json.dumps(value, sort_keys=True).encode())' in writer
             and json.dumps(attempt,sort_keys=True).encode()!=encode(attempt),'RESERVATION_FORMAT')
        blockers += ('NONCOMPACT_CREDENTIAL_RESERVATIONS',)
        request = dict(argv=spec['argv'],limits=spec['limits'],output=spec['output'],
                       timeout=spec['relativeSeconds']['sdkRuntime'],validThrough=a.stamp(w['coverageThrough']))
    else:
        need(b'APPROVE_EXACT_IT1_R11_RENEWAL_ONCE' in forward and b"worker['preflight']" in close,
             'RENEWAL_AUTHORITY')
        blockers += ('R11_AUTHORITY_AND_SCHEDULE',)
        attempt.update(decisionSha256=b['decisionSha256'],entry=b['entry'])
        prior = packet['stages'][0]
        request = {k:spec[k] for k in ('projectArgv','tokenArgv','steps','accountIdSha256','projectNumberSha256',
                                       'accountPermissions','projectPermissions','finalPermissions')}
        request.update({k:d[name][k] for k in ('target','role','permissions','expectedPredecessor','settleSeconds',
                        'ownerCliCalls','directHttps','policyWrites','roleWrites','serviceAccountTokens')})
        request.update(credentialProofSha256=prior['result']['sha256'],credentialCloseoutSha256=prior['purge']['sha256'],
                       writeBefore=a.stamp(w['cutoff']),verifyBefore=a.stamp(w['workEnd']),expiry=a.stamp(w['grantExpiry']))
    forward_request = request
    if mode=='purge':
        request = dict(requiredFiles=sorted(a.recovery.FILES),workerExitRequired=True,
                       closeBefore=a.stamp(w['cleanupEnd']),purgeBefore=a.stamp(w['purgeEnd']),
                       preserveSdkCache=True,providerCleanupCalls=0)
    return dict(attempt=attempt,templateSha256=digest(close if mode=='purge' else forward),
                reviewedInputsSha256=pin,request=request,forward=forward_request),blockers


def _policy(b,d,packet):
    # The historical review supplies the question, never a fresh answer.
    _read(HERE.parent/'APP013_P08_SA1_BQ22_POLICY_VERIFICATION_20261221.md',POLICY)
    prior = packet['stages'][-2]
    receipt = prior['receipt']
    need(receipt['commit']==prior['purge']['commit']==prior['result']['commit']
         and receipt['path']==a.filename(b['session'],'BUILD_QUALIFY','RECEIPT')
         and re.fullmatch('[a-f0-9]{64}',receipt['sha256']),'QUALIFICATION')
    request = dict(principal=d['build']['principal'],resource='//cloudresourcemanager.googleapis.com/projects/signmons',
                   permission='serviceusage.services.use',qualificationSha256=receipt['sha256'],
                   visibility=d['policy']['requirements']['visibility'],ownerPermissions=d['build']['ownerPermissions'])
    return dict(request=request,forward=request,reviewProcedureSha256=POLICY),('FRESH_HUMAN_POLICY_OBSERVATION_REQUIRED',)


def _timestamp(value):
    epoch = int(datetime.fromisoformat(value).timestamp())
    need(a.stamp(epoch)==value,'TIME')
    return epoch


def _primary(ctx,raw):
    # Project only matching successful private worker output to the current public schema.
    b,w = ctx['binding'],ctx['plan']['window']
    need(type(raw) is bytes and len(raw)<=131072,'RESULT')
    result = a.recovery._object(raw)
    need(ctx['attempt'].items()<=result.items() and result.pop('sdkInternalRequestCount')=='UNKNOWN'
         and w['start']<=_timestamp(result['completedAt'])<w['workEnd'],'PRIMARY')
    if b['name']=='renewal':
        need(result.pop('entry')==b['entry'] and result.pop('independentGroupAbsence')=='NOT_MEASURED'
             and result['observation'].pop('reason') is None
             and result['observation'].pop('projectPermissions')==dict.fromkeys(
                 ctx['forward']['projectPermissions']),'RENEWAL')
        need('expiry' not in result,'WORKER_SHAPE')
        result['expiry'] = a.stamp(w['grantExpiry'])
    else:
        need('decisionSha256' not in result,'DECISION')
        result['decisionSha256'] = b['decisionSha256']
    need('execution' not in result,'WORKER_SHAPE')
    return dict(result,execution='EXTERNAL')


def _validate(ctx,seal,evidence,mode):
    need(evidence is not None,'DISPATCH_DISABLED')
    need(digest(ctx)==seal and ctx['mode']==mode,'ROUTE_DRIFT')
    b,p = ctx['binding'],ctx['plan']
    name = b['name']
    plans = {name:dict(forward=ctx['forward'])}
    closed = None
    if name=='policy':
        result = evidence
        need(result['qualificationSha256']==ctx['request']['qualificationSha256'],'QUALIFICATION')
        plans['BUILD'] = plans[name]
    else:
        need(type(evidence) is dict and set(evidence)=={'raw','ledger','closeout','recovery'},'EVIDENCE')
        result = _primary(ctx,evidence['raw'])
        closed = evidence['closeout']
        ledger = evidence['ledger']
        a.exact(evidence['recovery'],dict(status='CLEANUP_ONLY',mode='PURGE',bindingSha256=digest(b),
                                       ledgerSha256=digest(ledger)),'RECOVERY')
        extras = ['cache-reservation.json'] if name=='credential' else (
            ['cli-reservation.json']+[f'http-{i}.json' for i in range(9)])
        files = dict.fromkeys(['attempt.json',*extras],digest(ctx['attempt']))
        files.update({'entry.lock':digest(b''),'result.json':digest(evidence['raw'])})
        owner = ledger['owner']
        need(type(owner) is list and len(owner)==2 and all(type(v) is int and v>0 for v in owner),'OWNER')
        a.exact(ledger,dict(owner=owner,path=digest(ctx['root']),files=files),'LEDGER')
    end = a.completion(name,p,dict(commit=b['decisionCommit']),dict(scopeSha256=b['scopeSha256'],
          operationId=b['operationId'],owner=a.OWNER,decision=a.ACTIONS[name],externalActionAuthorized=True),
          p['window'],result,closed,plans,SimpleNamespace(timestamp=_timestamp))
    return dict(status='INSPECTED',finished=end,resultSha256=digest(result),externalActionAuthorized=False)


def credential(ctx,seal,evidence=None):
    return _validate(ctx,seal,evidence,'forward')


def renewal(ctx,seal,evidence=None):
    return _validate(ctx,seal,evidence,'forward')


def policy(ctx,seal,evidence=None):
    return _validate(ctx,seal,evidence,'forward')


def purge(ctx,seal,evidence=None):
    return _validate(ctx,seal,evidence,'purge')


def route(binding,window,plan,mode,root,*,packet):
    """Bind only previously verified attended inputs. No adapters can start an action."""
    try:
        b,w,p,refs = json.loads(encode([binding,window,plan,packet]))
        name = b['name']
        expected = Path('/private/tmp')/(PREFIX[name]+b['operationId']) if name in PREFIX else None
        need(mode in ('forward','purge') and (mode=='forward' or name in PREFIX) and root==expected,'ACCESS_ROUTE')
        d = _bound(b,w,p,refs)
        action = purge if mode=='purge' else {'credential':credential,'renewal':renewal,'policy':policy}[name]
        args,blockers = _policy(b,d,refs) if name=='policy' else _access(b,w,d,mode,refs)
        ctx = dict(args,binding=b,plan=p,mode=mode,root=str(root) if root else None)
        fn = partial(action,ctx,digest(ctx))
        fn.blockers,fn.action,fn.requestSha256 = blockers,action.__name__,digest(ctx)
        return fn
    except (KeyError,TypeError,AttributeError,OSError,RecursionError) as exc:
        raise ValueError('ACCESS_INPUT') from exc
