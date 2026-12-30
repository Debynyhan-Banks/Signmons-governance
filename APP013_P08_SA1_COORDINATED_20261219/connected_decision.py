"""On-demand attended decisions. No Git, account or provider operations.

The caller verifies the focused session and preceding records, shows the exact
preview, authenticates the owner, and obtains a separate response for one stage.
Only the two current clocks are bound at receipt. The pinned clock.window and
scope builders transform that relative approval into the original wire format.
The supervisor owns replay prevention, durable claims and final readback.
"""
import os
import re
import select
import sys
import time
from textwrap import wrap

import attended_operator as a
import integrated_access as access
from integrated_records import TRIPLE, FINAL
from operation_state import encode
from review_controls import digest, need

NS = a.clock.NS
RESERVE = 15
START = {
    'credential': 'origin = recording + 120, start = origin',
    'renewal': 'start = max(origin + 300, recording + 120)',
    'BUILD_QUALIFY': 'start = max(previous purge + 360, recording + 120)',
    'policy': 'start = recording, includes observation and verified publication',
    'BUILD': 'start = origin + 3420',
}


def _sample():
    return time.time_ns(), time.monotonic_ns()


def bounds(name, origin, prior):
    """Inclusive valid recording seconds, independent of the current prompt."""
    need(type(name) is str and name in a.ORDER, 'STAGE')
    if name == 'credential':
        need(origin is None and prior is None, 'ORIGIN')
        return None, None
    need(type(origin) is type(prior) is int and min(origin, prior) > 0, 'ORIGIN')
    first = max(prior + 1, origin + 3000 if name == 'BUILD' else origin)
    # Qualification needs 120s lead then 1080s through purge within coverage.
    last = origin + dict(renewal=480, BUILD_QUALIFY=3060-120-1080, policy=3240, BUILD=3300)[name]
    need(first <= last, 'EXPIRED')
    for second in (first, last):
        a.clock.window(name, origin, second, second, prior)
    return first, last


def _reference(ref, sid, stage, kind):
    a.require_fields(ref, 'path commit sha256')
    need(ref['path'] == a.filename(sid, stage, kind)
         and a.revision(ref['commit']) != '0'*40 and type(ref['sha256']) is str
         and re.fullmatch('[0-9a-f]{64}', ref['sha256']) and ref['sha256'] != '0'*64, 'REFERENCE')


def _prior(session, name, previous, qualification):
    sid = session['session']
    if name == 'credential':
        need(previous is None, 'PREVIOUS')
    else:
        stage = a.ORDER[a.ORDER.index(name)-1]
        kinds = TRIPLE + FINAL[stage]
        a.require_fields(previous, ' '.join(k.lower() for k in kinds))
        for k in kinds:
            ref = previous[k.lower()]
            _reference(ref, sid, stage, k)
            need(ref['commit'] == previous['decision' if k in TRIPLE else 'result']['commit'], 'PRIOR_COMMIT')
        need(previous['decision']['commit'] != previous['result']['commit'], 'PRIOR_ORDER')
    if name == 'BUILD':
        ref, q = qualification
        _reference(ref, sid, 'BUILD_QUALIFY', 'RECEIPT')
        need(ref['sha256'] == digest(q) and q['operationId'] == session['operations']['BUILD_QUALIFY']
             and q['targetOperationId'] == session['operations']['BUILD'], 'QUALIFICATION')
    else:
        need(qualification is None, 'UNEXPECTED_RECEIPT')


def predecessor(plans, available, identities):
    from operational_renewal import _predecessor
    return _predecessor(plans['renewal']['forward']['expectedPredecessor'], available, identities)


def _terms(name, plans, origin, prior_row, operation):
    # Deliberately select only public identities, resources and ceilings.
    # Native plans also hold paths, command vectors and large inventories.
    build = plans['BUILD']['forward']
    f = plans[name]['forward'] if name != 'policy' else build
    cfg = build['request']
    principal = f['ownerPrincipal'] if name in ('credential','renewal') else f['nativeInputs']['ownerPrincipal']
    account = build['principal']
    need(cfg['serviceAccount'].endswith('/'+account.removeprefix('serviceAccount:'))
         and plans['renewal']['forward']['target'] == account.removeprefix('serviceAccount:')
         and principal == plans['credential']['forward']['ownerPrincipal'], 'ACCOUNT')
    lines = ['Owner account  '+principal]
    if name == 'credential':
        limits, times = f['limits'], f['relativeSeconds']
        return lines + [
            f"Up to {limits['cli']} CLI call and {limits['conditionalCacheReads']} conditional cache read. "
            f"{limits['directHttps']} direct HTTPS calls. No IAM or resource changes.",
            'The SDK may refresh below 55 minutes, retry internally and update its persistent cache.',
            'Internal request count is unknown. Discard output and preserve the SDK cache.',
            f"Confirm validity beyond origin + {times['validThrough']}s and cleanup before +{times['closeoutEnd']}s."]
    lines.append('Build identity  '+account)
    if name == 'renewal':
        return lines + [
            f"Replace only {prior_row['condition']['title']} for {', '.join(prior_row['members'])}.",
            f"Require the recorded condition  {prior_row['condition']['expression']}",
            f"Verified binding SHA-256  {digest(prior_row)}",
            f"New binding  IT1-R11-{operation}. Stop on any mismatch. No fallback.",
            f"{f['role']} grants {', '.join(f['permissions'])} until {a.stamp(origin+f['relativeSeconds']['expiry'])}.",
            f"At most {f['ownerCliCalls']} CLI, {f['directHttps']} direct HTTPS, {f['policyWrites']} policy write, "
            f"{f['roleWrites']} role writes and {f['serviceAccountTokens']} service account tokens.",
            f"Write before {a.stamp(origin+f['relativeSeconds']['writeBefore'])}. Allow {f['timing']['settle']}s to settle.",
            f"Verify before {a.stamp(origin+f['relativeSeconds']['verifyBefore'])}. "
            f"Finish cleanup before {a.stamp(origin+f['relativeSeconds']['cleanupEnd'])}.",
            'An uncertain write can persist. No automatic rollback. SDK retries and cache updates may occur.']
    lines.extend(['Project  '+cfg['serviceAccount'].split('/')[1], 'Bucket  '+cfg['bucket'], 'Repository  '+cfg['repository']])
    checks = sum(len(permissions) for permissions in f['ownerPermissions'].values())
    if name == 'policy':
        return lines + [
            'Check serviceusage.services.use on //cloudresourcemanager.googleapis.com/projects/signmons.',
            'After your separate policy approval and the one-use claim, the operator interprets the result automatically.',
            'No manual policy answer. The Build requires a separate decision.',
            '1 owner CLI sign-in lookup and 1 masked v3beta HTTPS request share an 8s limit.',
            'The SDK may refresh sign-in, retry internally and update its cache. No impersonation or policy retry.',
            f"Verify all {checks} owner cleanup permissions and the purge recorded by qualification in this same session.",
            'Require complete visibility. Stop for unknowns, conflicting policy or missing evidence. No IAM edit or Build.',
            f"Finish observation before recording + {60-RESERVE}s. Reserve {RESERVE}s for verified publication."]
    limits, offsets = f['limits'], f['offsets']
    lines += [
        f"Up to {limits['cli']} CLI, {limits['https']} direct HTTPS, {limits['cache']} cache "
        f"{'read' if limits['cache']==1 else 'reads'}, {limits['sql']} SQL.",
        'SDK authentication, internal retries and persistent cache updates may occur.']
    if name == 'BUILD_QUALIFY':
        return lines + [
            f"Read project, billing, services, storage, IAM, registry and {checks} owner permissions.",
            'Read only. No provider changes or Build. Credential coverage applies only to qualification.',
            f"Finish work before start + {offsets['workEnd']}s and purge before start + {offsets['purgeEnd']}s."]
    from build_reserve import limits as build_limits
    bounds = build_limits(origin)
    roles = f['roles']
    start = origin + plans['BUILD_QUALIFY']['forward']['timing']['buildAnchor']
    return lines + [
        'Verify allow, deny and access boundary with one fresh masked v3beta request (10s). No policy retry.',
        f"Refresh owner once and verify {checks} permissions before edits. Allow {f['settleSeconds']}s to settle.",
        f"Grant {roles['bucket']} across the bucket, {roles['repository']} on the repository",
        f"and {roles['project']} on the project. These grants do not expire automatically.",
        f"Grant {roles['conditionalProject']} from {a.stamp(start)} until {a.stamp(start+offsets['purgeEnd'])}.",
        'Check cleanup access before grants. Quota access can enable other activity. Expiry leaves the policy row.',
        'Source commit  '+f['sourceCommit'],
        f"One 600s Build identity token. Upload once, create only. Submit {cfg['submissions']} Build "
        f"({cfg['options']['machineType']}, queue {cfg['queueTtl']}, timeout {cfg['timeout']}).",
        f"Submit before {a.stamp(bounds['cutoff'])}. Cancel only the identified Build once if needed.",
        f"Up to {f['maxForwardPolls']} forward polls. Stop forward work before {a.stamp(bounds['workEnd'])}.",
        f"Primary exit before {a.stamp(bounds['normalEnd'])}. Reserve 90s for handoff.",
        f"Independent cleanup must start before {a.stamp(bounds['closeoutStartBy'])}. Both cleanup windows retain 360s.",
        f"Verify digest and grant removal before {a.stamp(bounds['cleanupEnd'])}. Purge before {a.stamp(bounds['purgeEnd'])}.",
        'Earlier local limits may stop work sooner and leave the outcome unknown.',
        'Uncertain writes may persist. Retained source, images, logs and transfers can incur continuing costs.',
        'The allowance cannot cap the invoice. No deployment or release.']


def describe(shown):
    """Render the exact human terms bound by reply(), without internal prompt or clock data."""
    lines = [f"{shown['stage']} for {shown['owner']}   USD {shown['approvedAllowanceUsd']} allowance",
             'Session  '+shown['session'], 'Operation  '+shown['operationId'],
             'Build target  '+shown['targetOperationId']]
    if shown['previousOperation'] is not None:
        prior_stage = a.ORDER[a.ORDER.index(shown['stage'])-1]
        lines.append('Check previous '+prior_stage+' operation  '+shown['previousOperation']+' completed at '+a.stamp(shown['prior']))
    label = 'Template SHA-256  ' if shown['stage']=='renewal' else 'Request SHA-256  '
    lines.extend(['Review  '+shown['review'], label+shown['requestSha256'], *shown['terms']])
    if shown['origin'] is not None:
        lines.append('Origin  '+a.stamp(shown['origin'])+'   Last recording second  '+a.stamp(shown['latestRecorded']))
    lines.extend([shown['startRule']+'. Offsets in seconds. Entry lasts 60s.',
                  'Recording uses the response time. Answer within 600s and before expiry. One operation. No retry.',
                  'Confirm 122 minutes of sole attendance from credential approval'
                  + (' through '+shown['reachableThrough'] if shown['origin'] is not None else '')+'.',
                  'Stop for overlap, a mismatch or unverified evidence. No other action is approved.'])
    need(all(line.isascii() and line.isprintable() for line in lines), 'DISPLAY')
    return '\n'.join(lines)


def _preview(session, name, inputs, previous, prior, qualification, origin, issued, mono, challenge):
    first, last = bounds(name, origin, prior)
    need(type(issued) is type(mono) is int and min(issued, mono) > 0
         and type(challenge) is str and re.fullmatch('[0-9a-f]{32}', challenge), 'PROMPT')
    if first is not None:
        need(first <= issued//NS <= last, 'RECORDING_WINDOW')
    plans, summary = inputs[:2]
    need(a.revision(session['review']) != '0'*40, 'REVIEW')
    a.check_session(session, session['review'], summary)
    _prior(session, name, previous, qualification)
    build = plans['BUILD']['forward']
    request = build['policy'] if name == 'policy' else plans[name]
    pin = summary['reviews'][name]['requestSha256']
    need(digest(request) == pin and digest(summary['reviews']) == summary['reviewSha256'], 'REQUEST')
    # Displayed cross-stage resource identities must come from the same review.
    need(all(digest(plans[k]) == summary['reviews'][k]['requestSha256']
             for k in a.ORDER if k != 'policy'), 'DISPLAY_SOURCE')
    previous_id = None if not previous else session['operations'][a.ORDER[a.ORDER.index(name)-1]]
    # Retain the frozen template. Bind the resolved row and new title to the
    # displayed one-use challenge and rederive them when preparing the decision.
    prior_row = None
    if name in ('credential', 'renewal'):
        available = issued//NS if origin is None else origin-120
        prior_row = predecessor(plans, available, (session['session'], *session['operations'].values()))
    terms = _terms(name, plans, origin, prior_row, session['operations'][name])
    preview = dict(terms=terms, previousOperation=previous_id,
        owner=a.OWNER, session=session['session'], operationId=session['operations'][name],
        targetOperationId=session['operations']['BUILD'], stage=name, action=a.ACTIONS[name],
        sessionSha256=digest(session), review=session['review'], reviewSha256=summary['reviewSha256'],
        requestSha256=pin, priorEvidenceSha256=digest(previous), prior=prior, origin=origin,
        challenge=challenge, issuedNs=issued, issuedMonotonicNs=mono,
        earliestRecorded=first, latestRecorded=last, promptValidSeconds=600,
        recording='Receipt UTC second is both approval and recording. All offsets are seconds.',
        startRule=START[name], entrySeconds=60, clockSha256=digest(a.modules()),
        reachableFrom='recording' if origin is None else a.stamp(origin-120),
        reachableThrough='recording + 7320' if origin is None else a.stamp(origin+7200),
        coverageThrough='origin + 3060' if origin is None else a.stamp(origin+3060),
        grantExpiry='origin + 6960' if origin is None else a.stamp(origin+6960),
        oneUse=True, retry=False, noOverlapConfirmed=True, approvedAllowanceUsd=int(name == 'BUILD'))
    if name == 'BUILD':
        need(type(build['proposedAllowanceUsd']) is int and build['proposedAllowanceUsd'] == 1, 'ALLOWANCE')
        preview.update(qualificationSha256=digest(qualification),
            coordinatedReview=dict(visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT',
                cleanup='REQUIRE_VERIFICATION_BEFORE_GRANTS', cleanupAuthorityReviewed=True,
                role=build['roles']['conditionalProject'], principal=build['principal'],
                quotaStart=a.stamp(origin+3420), quotaEnd=a.stamp(origin+6900),
                accountIdSha256=build['accountIdSha256'], ownerRefreshOnce=True))
    return preview


def preview(session, name, inputs, previous, prior, qualification, origin=None):
    """Show before obtaining the owner's exact reply. No future decision bytes."""
    return _preview(session, name, inputs, previous, prior, qualification, origin,
                    *_sample(), os.urandom(16).hex())


def reply(display):
    """The short prompt identifies this exact displayed scope. Never infer assent."""
    return 'APPROVE ONCE ' + digest(display)[:16]


def prepare(session, name, inputs, previous, prior, qualification, intent):
    """Return the canonical three records for independent committed replay."""
    wall, mono = _sample()
    a.require_fields(intent, 'preview text affirmativeReviewed')
    shown = intent['preview']
    need(type(shown) is dict and intent['affirmativeReviewed'] is True
         and type(intent['text']) is str and intent['text'] == reply(shown), 'OWNER_INTENT')
    origin = shown['origin']
    issued, first_mono = shown['issuedNs'], shown['issuedMonotonicNs']
    expected = _preview(session, name, inputs, previous, prior, qualification, origin,
                        issued, first_mono, shown['challenge'])
    a.exact(shown, expected, 'PREVIEW')
    elapsed = wall-issued, mono-first_mono
    need(type(wall) is type(mono) is int and min(elapsed) >= 0 and max(elapsed) < 600*NS
         and abs(elapsed[0]-elapsed[1]) <= 2*NS, 'PROMPT_CLOCK')
    recorded = wall//NS
    if name == 'credential':
        origin = recorded+120
    w = a.clock.window(name, origin, recorded, recorded, prior)
    plan = a.scope(inputs, session, name, w, qualification)
    scope = digest({k:v for k,v in plan.items() if k != 'decision'})
    sid, op = session['session'], expected['operationId']
    body = dict(owner=a.OWNER, operationId=op, decision=a.ACTIONS[name],
                externalActionAuthorized=True, scopeSha256=scope)
    if name == 'BUILD':
        body['coordinatedReview'] = expected['coordinatedReview']
    a.verify_decision(name, plan, body, inputs[0])
    response = dict(owner=a.OWNER, text=intent['text'], session=sid, operationId=op,
        action=a.ACTIONS[name], approvedAt=a.stamp(recorded), scopeSha256=scope,
        disposition='APPROVED_ONCE', affirmativeReviewed=True)
    approval = {k:expected[k] for k in ('owner','session','operationId','targetOperationId','stage',
        'oneUse','retry','noOverlapConfirmed','review','reviewSha256','sessionSha256','requestSha256',
        'priorEvidenceSha256','approvedAllowanceUsd')}
    approval.update(approvedAt=a.stamp(recorded), recordedAt=a.stamp(recorded),
        recordedMonotonicNs=mono, reachableFrom=a.stamp(origin-120), reachableThrough=a.stamp(origin+7200),
        scopeSha256=scope, decisionSha256=digest(body), window=w,
        ownerResponseSha256=digest(response['text'].encode()))
    a.approval(approval, name, session, inputs[1], previous, scope, w, dict(sha256=digest(body)))
    return {a.filename(sid, name, kind):encode(row)
            for kind, row in zip(TRIPLE, (body, approval, response), strict=True)}


# Each entry binds a question, its two displayed choices and the existing
# result fields. Unknown is always 0. A nonmatching set cannot be published.
FINDINGS = (
    ('Allow grants access?', 'Granted', 'Missing', 'allow', 'GRANTED', 'MISSING'),
    ('Deny permits access?', 'Permits', 'Blocks', 'deny', 'PERMITS', 'BLOCKS'),
    ('Boundary permits access?', 'Permits', 'Blocks', 'boundary', 'PERMITS', 'BLOCKS'),
    ('Full visibility without conflict?', 'Complete and clear', 'Incomplete or conflicting',
     'visibility', 'COMPLETE_ALLOW_DENY_NO_CONFLICT', 'UNCONFIRMED'),
    ('All 21 owner permissions checked?', 'Verified', 'Failed or incomplete',
     'cleanupAuthorityReviewed', True, False),
)


def _question(request, challenge):
    permissions = request['ownerPermissions']
    need({key:len(values) for key,values in permissions.items()}
         == dict(project=7, bucket=5, repository=6, identity=3), 'PERMISSIONS')
    lines = ['Use fresh observations for this attempt only.',
             'Build identity  '+request['principal'], 'Resource  '+request['resource'],
             'Permission  '+request['permission'], 'Qualification SHA-256  '+request['qualificationSha256'],
             'Check the current qualification and owner cleanup permissions.']
    for group, values in permissions.items():
        lines += wrap(group+'  '+', '.join(values), width=100, subsequent_indent='    ')
    lines += ['Choose one digit per row. Use 0 for unknown on any row. No defaults or retry.',
              '    Finding                            1                    2']
    for i, (label, first, second, *_) in enumerate(FINDINGS, 1):
        lines.append(f'{i}.  {label:<35}{first:<21}{second}')
    lines += ['Enter the challenge, one space and five digits in row order, then press Enter.',
              'Challenge  '+challenge]
    need(all(line.isascii() and line.isprintable() for line in lines), 'DISPLAY')
    return '\n'.join(lines)


def _findings(raw, challenge):
    need(type(raw) is bytes and len(raw)==23 and raw[:17]==(challenge+' ').encode()
         and re.fullmatch(b'[012]{5}\n', raw[17:]), 'OBSERVATION')
    answers = raw[17:22]
    need(b'0' not in answers, 'OBSERVATION_UNKNOWN')
    return {key:(first if answer==ord('1') else second)
            for answer, (_,_,_,key,first,second) in zip(answers,FINDINGS,strict=True)}


def _prompt(request, challenge, remaining):
    """No preloaded reply, redirection, second attempt or unbounded read."""
    fd = sys.stdin.fileno()
    need(os.isatty(fd) and os.isatty(sys.stdout.fileno())
         and not select.select([fd], [], [], 0)[0], 'TERMINAL')
    message = _question(request, challenge)
    print(f'Observation time left at display  {remaining():.1f}s', message, sep='\n', flush=True)
    need(select.select([fd], [], [], remaining())[0], 'TIMEOUT')
    # Readiness can disappear. A competing reader must never strand this
    # operation past the deadline. Restore the terminal even on interruption.
    blocking = os.get_blocking(fd)
    try:
        os.set_blocking(fd, False)
        raw = os.read(fd, 257)
    finally:
        os.set_blocking(fd, blocking)
    need(not select.select([fd], [], [], 0)[0], 'EXTRA_INPUT')
    return raw


def observer(task, request):
    """Called only after the supervisor claim. The supervisor independently verifies the result."""
    b, w, mono = task['binding'], task['window'], task['recordedNs']
    need(b['name'] == 'policy' and b['expiresNs'] == mono+60*NS, 'POLICY_BINDING')
    route = access.route(b, w, task['plan'], 'forward', None, packet=task['packet'])
    a.exact(request, route.args[0]['request'], 'REQUEST')
    previous = [w['recorded']*NS, mono]

    def sample():
        wall, current = _sample()
        a.clock.evaluate('policy', w, w['recorded'], mono, 'forward', wall, current)
        need(wall >= previous[0] and current >= previous[1], 'CLOCK')
        previous[:] = wall, current
        left = min(w['stop']*NS-wall, b['expiresNs']-current) - RESERVE*NS
        need(left > 0, 'TIMEOUT')
        return wall, left

    def remaining():
        return sample()[1]/NS

    # The signed claim carries nanoseconds while completedAt carries whole
    # seconds. Never round a fast reply up into a future observation.
    wall, left = sample()
    if wall % NS:
        wait = NS-wall%NS
        need(wait < left, 'TIMEOUT')
        time.sleep(wait/NS)
        need(sample()[0]//NS > wall//NS, 'CLOCK')
    # Bind a fresh nonce to this claim's operation, receipt, decision and
    # question. The terminal answer is not retained in the result.
    challenge = digest([os.urandom(16).hex(), b, request])[:16]
    raw = _prompt(request, challenge, remaining)
    done = sample()[0]//NS
    finding = _findings(raw, challenge)
    result = {k:b[k] for k in ('operationId','decisionCommit','decisionSha256','scopeSha256')}
    result.update({k:request[k] for k in ('principal','resource','permission','qualificationSha256')})
    result.update(execution='EXTERNAL', status='POLICY_VERIFIED', completedAt=a.stamp(done), **finding)
    # Check the actual chosen values under the unchanged policy verifier.
    route(result)
    return result
