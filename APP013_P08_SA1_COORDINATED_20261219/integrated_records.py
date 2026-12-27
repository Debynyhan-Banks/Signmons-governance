"""Prepare exact attended records in memory. No Git writes, approval inference or dispatch."""
from copy import deepcopy
import os
import re
import time

import attended_operator as a
from operation_state import encode
from review_controls import digest, need

TRIPLE = ('DECISION', 'APPROVAL', 'RESPONSE')
FINAL = {'credential': ('RESULT', 'PURGE'), 'renewal': ('RESULT', 'PURGE'),
         'BUILD_QUALIFY': ('RESULT', 'PURGE', 'RECEIPT'), 'policy': ('RESULT',),
         'BUILD': ('RESULT', 'INDEPENDENT', 'PURGE')}


def _prefix(records, session, name, pending):
    """Discover refs only. Records.read and resolve enforce immutable first-parent history."""
    sid = session['session']

    def reference(stage, kind):
        path = a.filename(sid, stage, kind)
        if stage == name and pending:
            # A temporary tag for replay only. It never leaves the writer.
            raw, commit = pending[path], '0'*40
        else:
            commit = a.revision(a.git('log', '-1', '--format=%H', records.head, '--', path).decode().strip())
            raw = a.git('show', commit+':'+path)
        return dict(commit=commit, path=path, sha256=digest(raw))

    setup = reference('SESSION', 'REVIEW')
    need(setup['sha256'] == digest(session), 'SETUP')
    stages = []
    for stage in a.ORDER:
        kinds = TRIPLE if stage == name else TRIPLE+FINAL[stage]
        stages.append({k.lower():reference(stage,k) for k in kinds})
        if stage == name:
            return dict(session=sid, setup=setup, stages=stages)
    raise ValueError('STAGE')


def packet(records, session, name):
    """Return committed references for attended_operator.resolve, never an admission."""
    need(type(name) is str and name in a.ORDER and session['review']==records.review, 'STAGE')
    return _prefix(records, session, name, None)


class _Pending:
    """Only the uncommitted triple is transient. Replay every prerequisite from Git."""
    def __init__(self, records, raw):
        self.records, self.review, self.raw = records, records.review, raw
        self.current = records.current

    def read(self, ref, path, after):
        if path in self.raw:
            need(ref == dict(path=path,commit='0'*40,sha256=digest(self.raw[path])), 'PENDING')
            return self.raw[path]
        return self.records.read(ref, path, after)


def _build(plan, binding, w, rows, c):
    """Terminal evidence only. A release receipt requires a separate adoption decision."""
    primary, independent, purge = (rows[k] for k in FINAL['BUILD'])
    op = binding['operationId']
    upload = plan['resources']['upload']
    common = dict(version=2, operationId=op, execution='EXTERNAL', sourceCommit=c.APPLICATION_SOURCE,
        archiveSha256=c.APPLICATION_ARCHIVE, sourceVerified=True, registryDigestVerified=True,
        grantsAbsent=True, cleanup=dict.fromkeys(('project','bucket','repository'),'VERIFIED_ABSENT'),
        residuals=[], failure=None, terminalState='SUCCESS', uploadedArchiveSha256=upload['sha256'],
        uploadedArchiveBytes=upload['bytes'], effectiveDockerfileSha256=upload['dockerfileSha256'],
        resolvedInputs=plan['resources']['resolvedInputs'], decisionCommit=binding['decisionCommit'],
        decisionSha256=binding['decisionSha256'], scopeSha256=binding['scopeSha256'],
        image=primary['image'], buildId=primary['buildId'], requestSha256=primary['requestSha256'])
    need(c.matches(c.UUID, common['buildId']) and c.matches(c.DIGEST, common['requestSha256'])
         and c.matches(re.escape(c.IMAGE_PREFIX)+'@sha256:'+c.DIGEST,common['image']), 'BUILD_IDENTITY')
    previous = dict.fromkeys(plan['limits'], 0)
    for row, status, cache in ((primary,'BUILD_AWAITING_INDEPENDENT',1), (independent,'BUILT',2)):
        counts = row['counts']
        need(type(counts) is dict and counts.keys()==previous.keys()
             and all(type(n) is int and previous[k] <= n <= plan['limits'][k] for k,n in counts.items())
             and counts['cache']==cache and counts['cli']>previous['cli'] and counts['https']>previous['https'],
             'BUILD_COUNTS')
        a.exact(row, dict(common, status=status, independent=cache==2, counts=counts,
                          calls=sum(counts.values()), completedAt=row['completedAt']), 'BUILD_RESULT')
        previous = counts
    a.exact(purge, dict(status='LOCAL_ROOT_PURGED_AND_ABSENCE_VERIFIED', operationId=op,
        decisionCommit=binding['decisionCommit'], resultSha256=digest(independent), rootAbsent=True,
        workerExitConfirmed=True, retry=False, providerCleanupCalls=0, beforePurgeEnd=True,
        credentialCachePurged=False, globalReleaseLockPreserved=True,
        canonicalRoot='/private/tmp/signmons-sa1-build-'+op, completedAt=purge['completedAt']), 'BUILD_PURGE')
    first, second, done = (c.timestamp(r['completedAt']) for r in (primary,independent,purge))
    need(w['start']<=first<w['normalEnd'] and max(w['stop'],first)<=second<w['cleanupEnd']
         and second<=done<w['purgeEnd'] and w['cutoff']<done, 'BUILD_TIME')
    return done


def _prepare(records, session, name, rows, inputs):
    plans, summary, _, launch, _ = inputs
    c = launch.c
    a.check_session(session,records.review,summary)
    decision = 'DECISION' in rows
    kinds = ('REVIEW',) if name=='SESSION' else TRIPLE if decision else FINAL[name]
    need(set(rows)==set(kinds) and all(type(v) is dict for v in rows.values()), 'BUNDLE')
    sid = session['session']
    raw = {}
    for k in kinds:
        path, data = a.filename(sid,name,k), encode(rows[k])
        raw[path] = data
        need(not os.path.lexists(a.HERE.parent/path)
             and not a.git('log','-1','--full-history','--format=%H',records.head,'--',path), 'REUSED_PATH')
        need(c.strict_json(data)==rows[k], 'ENCODING')
    if name=='SESSION':
        a.exact(rows['REVIEW'],session,'SESSION')
        need(not a.git('log','-1','--full-history','--format=%H',records.head,'--',
                       a.filename(sid,'*','*')), 'REUSED_SESSION')
        return raw
    if decision:
        need(not a.git('log','-1','--full-history','--format=%H',records.head,'--',
                       a.filename(sid,name,'*')), 'REUSED_STAGE')
        refs = _prefix(records, session, name, raw)
        reader = _Pending(records,raw)
    else:
        refs = packet(records,session,name)
        reader = records
    binding,w,mono,plan = a.resolve(reader,refs,inputs)
    if decision:
        utc = time.time_ns()
        base = w['recorded']*a.clock.NS
        projected = base+time.monotonic_ns()-mono
        end = w['stop'] if name=='policy' else w['start']
        need(base<=min(utc,projected) and max(utc,projected)<end*a.clock.NS
             and abs(utc-projected)<=2*a.clock.NS,'RECORD_CLOCK')
    else:
        if name=='BUILD':
            done = _build(plan,binding,w,rows,c)
        else:
            ref = refs['stages'][-1]['decision']
            body = c.strict_json(records.read(ref,ref['path'],records.review))
            result = rows['RESULT']
            done = a.completion(name,plan,ref,body,w,result,rows.get('PURGE'),plans,c)
            if name=='BUILD_QUALIFY':
                a.exact(rows['RECEIPT'],result['receipt'],'QUALIFICATION_RECEIPT')
            if name=='policy':
                need(result['qualificationSha256']==refs['stages'][2]['receipt']['sha256'],'POLICY_TARGET')
        need(done*a.clock.NS<=time.time_ns(),'FUTURE_EVIDENCE')
    return raw


def bundle(session, name, rows):
    """Prepare session and owner records only. Final evidence goes through dispatch.completion."""
    need(type(rows) is dict and (name=='SESSION' or set(rows)==set(TRIPLE)),'COMPLETION_REQUIRED')
    return _encode_checked(session,name,rows)


def _encode_checked(session, name, rows):
    """Encode one explicit bundle. A human must verify the quote, identity and exact intent."""
    need(type(session) is dict and type(name) is str and name in ('SESSION',*a.ORDER)
         and type(rows) is dict, 'INPUT')
    try:
        session, rows = deepcopy((session, rows))
        records = a.Records(session['review'])
        raw = _prepare(records,session,name,rows,a.load_inputs())
        need(a.git('rev-parse','HEAD').decode().strip()==records.head,'HEAD_DRIFT')
        return raw
    except (KeyError,TypeError,OverflowError,AttributeError,RecursionError):
        raise ValueError('RECORD_SHAPE') from None
