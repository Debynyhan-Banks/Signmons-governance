"""Synthetic credential procedure. No SDK, credential material, private reads or live mode."""
import json
import math
import re
from uuid import UUID

import integrated_access as access
from integrated_access import HERE, a, digest, encode, need


def _bind(ctx):
    """Recheck the worker projection. Session and packet provenance stay with the supervisor."""
    b,p = ctx['binding'],ctx['plan']
    a.require_fields(b,'name session operationId targetOperationId review toolCommit scopeSha256 '
                       'decisionCommit decisionSha256 packetSha256 expiresNs')
    names = ('session','operationId','targetOperationId')
    ids = {k:b[k] for k in names}
    need(len(set(ids.values()))==3 and all(type(v) is str and str(UUID(v))==v and UUID(v).version==4
         for v in ids.values()),'IDENTITIES')
    review = json.loads(access._read(HERE/'attended_results.json',access.REVIEW))
    descriptors = json.loads(access._read(HERE/'integrated_review.json',access.TERMS))['review']['descriptors']
    need(not set(ids.values()).intersection(descriptors['qualification']['retiredIds'])
         and '0'*40 not in (b['review'],b['decisionCommit']),'RETIRED')
    d = descriptors['credential']
    spec = json.loads(access._read(HERE.parent/(access.TR+'SCOPE_20261220.json'),d['scopeSha256']))
    w = p['window']
    a.exact(w,a.clock.window('credential',w['origin'],w['approved'],w['recorded'],None),'CREDENTIAL_CLOCK')
    need(b['name']=='credential' and b['toolCommit']==review['toolCommit']==access.historical.native.COMMIT
         and a.revision(b['review'])!=a.revision(b['decisionCommit'])
         and re.fullmatch('[0-9a-f]{64}',b['packetSha256'])
         and type(b['expiresNs']) is int and b['expiresNs']>(w['purgeEnd']-w['recorded'])*a.clock.NS
         and b['scopeSha256']==digest(p),'CREDENTIAL_BINDING')
    a.exact(p,dict(ids,name='credential',tools=b['toolCommit'],source=review['applicationSource'],
                   requestSha256=review['stages']['credential'],terms=d['offsets'],window=w),'CREDENTIAL_SCOPE')
    need(b['decisionSha256']==digest(dict(owner=a.OWNER,operationId=b['operationId'],
         decision=a.ACTIONS['credential'],externalActionAuthorized=True,scopeSha256=digest(p))),
         'CREDENTIAL_DECISION')
    proof = {k:b[k] for k in ('operationId','decisionCommit','scopeSha256')}
    request = dict(argv=spec['argv'],limits=d['limits'],output=spec['output'],timeout=d['offsets']['sdkRuntime'],
                   validThrough=a.stamp(w['coverageThrough']))
    a.exact(ctx,dict(binding=b,plan=p,mode='forward',root='/private/tmp/signmons-tr-'+b['operationId'],
            attempt=proof,templateSha256=spec['operatorTemplateSha256'],reviewedInputsSha256=d['scopeSha256'],
            request=request,forward=request),'CREDENTIAL_REQUEST')
    return proof,w,d['offsets']


def _sample(now):
    t = now()
    need(type(t) in (int,float) and math.isfinite(t),'CLOCK')
    return t


def run(ctx, reserve, observations, now):
    """Check one bounded synthetic refresh, then one reserved conditional coverage observation."""
    try:
        proof,w,limits = _bind(ctx)
        seal = digest(ctx)
        a.require_fields(observations,'execution routeSha256 refresh cache')
        need(observations['execution']=='SYNTHETIC_ONLY' and observations['routeSha256']==seal,'SYNTHETIC')
        first = _sample(now)
        need(w['start']<=first<w['cutoff'],'ENTRY')
        refresh = json.loads(encode(observations['refresh']))
        a.exact(refresh,dict(exitCode=0,cliReserved=1,outputDisposition='OS_DEVNULL',
                sdkInternalRequestCount='UNKNOWN',leaderReaped=True,groupAbsent=True,
                configurationUnchanged=True,closed=True,timeout=False,retries=0),'REFRESH')
        exited = _sample(now)
        need(first<=exited<=first+limits['sdkRuntime'] and exited<w['workEnd']-12,'SDK_TIMEOUT')
        closed = _sample(now)
        need(exited<=closed<=exited+limits['groupCleanup']
             and closed+limits['cacheCheck']<w['workEnd'] and digest(ctx)==seal,'GROUP_CLEANUP')
        receipt = reserve('cache-reservation.json')
        need(receipt is None or type(receipt) is bytes and receipt==encode(proof),'RESERVATION')
        checked = _sample(now)
        need(closed<=checked and checked+limits['cacheCheck']<w['workEnd'],'CACHE_RESERVE')
        need(digest(ctx)==seal,'ROUTE_DRIFT')
        coverage = json.loads(encode(observations['cache']))
        expires = coverage['expiresAt']
        need(type(expires) is int and expires>w['coverageThrough'],'COVERAGE')
        a.exact(coverage,dict(expiresAt=expires,reads=1,discarded=True,configurationUnchanged=True,
                status='VALID_THROUGH_CUTOFF'),'CACHE')
        done = _sample(now)
        need(checked<=done<=checked+limits['cacheCheck'] and done<w['workEnd']
             and digest(ctx)==seal,'CACHE_DEADLINE')
        a.exact(observations,dict(execution='SYNTHETIC_ONLY',routeSha256=seal,refresh=refresh,
                                  cache=coverage),'OBSERVATIONS')
        return dict(proof,status=coverage['status'],completedAt=a.stamp(int(done)),onTime=True,
            validThrough=ctx['request']['validThrough'],cacheReserved=coverage['reads'],localResiduals=[],
            **{k:v for k,v in refresh.items() if k not in ('closed','timeout','retries')})
    except (AttributeError,KeyError,TypeError,OverflowError,RecursionError):
        raise ValueError('CREDENTIAL_INPUT') from None
