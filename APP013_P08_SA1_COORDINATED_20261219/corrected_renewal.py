"""Validate a synthetic renewal transcript only. No transport, token or IAM writer."""
import json
import re
from uuid import UUID

import integrated_access as access
from integrated_access import a, digest, encode, need

ROLE_ID = 'bcdc6dae-414b-4fb0-ad58-64fc11616691'


def _context(ctx):
    a.require_fields(ctx,'attempt templateSha256 reviewedInputsSha256 request forward binding plan mode root')
    b,p,f = ctx['binding'],ctx['plan'],ctx['forward']
    a.require_fields(b,'session name operationId targetOperationId review toolCommit scopeSha256 '
                        'decisionCommit decisionSha256 packetSha256 expiresNs entry')
    a.require_fields(p,'session name operationId targetOperationId tools source requestSha256 terms window')
    w = p['window']
    op = b['operationId']
    ids = [b[k] for k in ('session','operationId','targetOperationId')]
    need(ctx['mode']=='forward' and b['name']==p['name']=='renewal' and digest(p)==b['scopeSha256']
         and len(set(ids))==3 and all(type(v) is str and str(UUID(v))==v and UUID(v).version==4 for v in ids)
         and ids==[p[k] for k in ('session','operationId','targetOperationId')]
         and ctx['root']=='/private/tmp/signmons-it1-'+op
         and b['toolCommit']==p['tools']==a.prior.native.COMMIT,'SCOPE')
    review = json.loads(access._read(access.HERE/'attended_results.json',access.REVIEW))
    d = json.loads(access._read(access.HERE/'integrated_review.json',access.TERMS))['review']['descriptors']
    need(p['source']==review['applicationSource'] and p['requestSha256']==review['stages']['renewal']
         and digest(p['terms'])==digest(d['renewal']['relativeSeconds']),'PINS')
    a.exact(w,a.clock.window('renewal',w['origin'],w['approved'],w['recorded'],w['prior']),'WINDOW')
    a.exact(b['entry'],dict(first=a.stamp(w['start']),stopExclusive=a.stamp(w['stop']),
                            preliminaryStop=a.stamp(w['preliminaryStop'])),'ENTRY')
    a.exact(ctx['attempt'],{k:b[k] for k in ('operationId','scopeSha256','decisionCommit','decisionSha256','entry')},
            'ATTEMPT')
    need(a.revision(b['review'])!=a.revision(b['decisionCommit']) and '0'*40 not in (b['review'],b['decisionCommit'])
         and type(b['expiresNs']) is int and b['expiresNs']>(w['purgeEnd']-w['recorded'])*a.clock.NS
         and b['decisionSha256']==digest(dict(owner=a.OWNER,operationId=op,decision=a.ACTIONS['renewal'],
                                             scopeSha256=digest(p),externalActionAuthorized=True)),'DECISION')
    proof,close = f['credentialProofSha256'],f['credentialCloseoutSha256']
    pins = [b['packetSha256'],proof,close]
    need(len(set(pins))==3 and all(re.fullmatch('[0-9a-f]{64}',v) and v!='0'*64 for v in pins)
         and w['start']>=access._timestamp('2026-12-21T16:52:54Z'),'REQUEST')
    # The supervisor replays the committed credential and purge. Rebuild the
    # exact worker projection from those pins, never an older operational plan.
    prior = dict(result=dict(sha256=proof),purge=dict(sha256=close))
    expected,_ = access._access(b,w,d,'forward',dict(stages=[prior]))
    a.exact(ctx,dict(expected,binding=b,plan=p,mode='forward',root=ctx['root']),'REQUEST')
    template = access.HERE.parent/(access.R11+'OPERATOR_TEMPLATE_20261221.py.txt')
    old = access._read(template,ctx['templateSha256']).decode()
    used = set(re.findall("(?m)^[A-Z0-9_]+_ID = '([a-f0-9-]{36})'",old))
    need(len(used)==8 and ROLE_ID in used and not set(ids).intersection(used|set(d['qualification']['retiredIds'])),
         'RETIRED')
    return w,f


def _policy(f,op):
    # Deliberately non-deployable condition. The only allowed difference in
    # readback is the replaced predecessor and the resulting revision.
    prior = f['expectedPredecessor']
    old = dict(version=3,etag='fixture-before',bindings=[dict(unrelated=True),prior])
    changed = dict(prior,condition=dict(proofOnly=op,expiry=f['expiry']))
    new = dict(old,etag='fixture-after',bindings=[old['bindings'][0],changed])
    return old,new


def _run(ctx,reserve,observations,now):
    w,f = _context(ctx)
    seal = digest(ctx)
    a.require_fields(observations,'execution routeSha256 cli http configurationUnchanged completedAt')
    need(observations['execution']=='SYNTHETIC_ONLY' and observations['routeSha256']==seal
         and type(observations['cli']) is type(observations['http']) is list
         and len(observations['cli'])==f['ownerCliCalls'] and len(observations['http'])==f['directHttps'],'SYNTHETIC')
    checked = dict(execution='SYNTHETIC_ONLY',routeSha256=seal,cli=[],http=[],configurationUnchanged=True)
    last = now()
    need(type(last) in (int,float) and w['start']<=last<w['stop'],'ENTRY')
    def interval(row,limit,stop):
        nonlocal last
        sent,received = row['sent'],row['received']
        need(type(sent) is type(received) is int and last<=sent<=received<stop
             and received-sent<=limit,'TIMING')
        last = received

    def claim(name):
        record = reserve(name)
        need(digest(ctx)==seal and (record is None or type(record) is bytes and record==encode(ctx['attempt'])),
             'RESERVATION')

    claim('cli-reservation.json')
    for row,argv,value in zip(observations['cli'],('projectArgv','tokenArgv'),
            (dict(projectNumberSha256=f['projectNumberSha256'],active=True),dict(ownerReady=True)),strict=True):
        interval(row,30,w['preliminaryStop'])
        expected = dict(sent=row['sent'],received=row['received'],argvSha256=digest(f[argv]),
                        exitCode=0,groupAbsent=True,observed=value)
        a.exact(row,expected,'CLI')
        checked['cli'].append(expected)
    role = dict(name=f['role'],stage='GA',title='Signmons Build Access Token',deleted=False,
                description='Signmons IT1-R1 operation '+ROLE_ID,includedPermissions=f['permissions'])
    initial = {k:k not in f['permissions'] for k in f['accountPermissions']}
    final = dict.fromkeys(f['finalPermissions'],True)
    before,after = _policy(f,ctx['binding']['operationId'])
    expected = [dict(target=f['target'],accountIdSha256=f['accountIdSha256'],disabled=False),
                role,initial,before,before,dict(previousEtag=before['etag'],ack=after),role,after,final]
    ledger = []
    for i,(step,body) in enumerate(zip(f['steps'],expected,strict=True)):
        claim(f'http-{i}.json')
        row = observations['http'][i]
        if step=='FINAL_ROLE':
            need(type(row['sent']) is int and row['sent']>=last+f['settleSeconds'],'SETTLE')
        interval(row,10,w['workEnd'])
        if step=='POLICY_WRITE':
            need(row['sent']<w['cutoff'] and last+f['settleSeconds']+30<w['workEnd'],'WRITE')
        receipt = dict(step=step,httpStatus=200,category='HTTP_RESPONSE')
        event = dict(receipt,sent=row['sent'],received=last,body=body)
        a.exact(row,event,'READBACK')
        checked['http'].append(event)
        ledger.append(receipt)
    finish = observations['completedAt']
    need(type(finish) is int and last<=finish<w['workEnd']<w['grantExpiry']
         and observations['configurationUnchanged'] is True and seal==digest(ctx)
         and digest(observations)==digest(dict(checked,completedAt=finish)),'FINISH')
    obs = dict(outcome='REPAIR_VERIFIED',reason=None,policyWrite='ACKNOWLEDGED',roleWrite='NOT_DISPATCHED',
               policyDeltaVerified=True,accountIdVerified=True,roleReadbackMatches=True,finalRoleMatches=True,
               accountPermissions=initial,projectPermissions=dict.fromkeys(f['projectPermissions']),
               finalPermissions=final,ledger=ledger)
    return dict(ctx['attempt'],observation=obs,cliReservations=2,directHttps=len(ledger),writes=1,
                category='OBSERVATION_COMPLETE',phase='HTTP',directCacheReads=0,sql=0,
                normalProcessReturn=True,configurationUnchanged=True,sdkInternalRequestCount='UNKNOWN',
                independentGroupAbsence='NOT_MEASURED',completedAt=a.stamp(finish),onTime=True)


def run(ctx,reserve,observations,now):
    """The supervisor resolves prior evidence and owns the one-use compact reservations."""
    try:
        return _run(ctx,reserve,observations,now)
    except (KeyError,TypeError,AttributeError,OverflowError,IndexError,RecursionError) as exc:
        raise ValueError('RENEWAL_INPUT') from exc
