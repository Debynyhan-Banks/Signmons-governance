"""Public terms for one proposed attended session. No response, claim or dispatch."""
import attended_operator as a
import build_reserve
import connected_decision as decision
import renewal_history as history
from review_controls import digest, need

# Frozen plans (including cleanup), review summary and published SDK inventories.
# Never read installed SDK files or derive an expected digest from caller data.
INPUTS = '6e49bafe01ab4ed9cefa7decb59fefcdddf770c357b6250b9cfc4981a4ad04b6'


def _terms(plans, prior, renewal_id):
    renewal = plans['renewal']['forward']
    f = plans['BUILD']['forward']
    cfg, roles, limits = f['request'], f['roles'], f['limits']
    reserve = plans['BUILD']['cleanup']['providerReserve']
    # Offset zero is confirmation. No synthetic approval timestamps.
    end = build_reserve.limits(120)
    return [
        'Proposal only. One owner confirmation would cover all five conditional stages once, in order.',
        'The current live path still requires five separate decisions. This review grants no authority.',
        'Remain available for 122 minutes from confirmation with no other Signmons operator active.',
        'Times are seconds after confirmation. Each admission uses the first eligible second after',
        'verified prior evidence, cleanup and checks. Entry windows last 60s. Ends are exclusive.',
        'Check UTC and monotonic clocks with at most 2s drift. Stop on overlap, mismatch, uncertainty',
        'or insufficient time. Preserve required cleanup and evidence. No extension, retry or resume.',
        '1. Credential check at +120. Complete cleanup, purge and readback before +300.',
        *decision._terms('credential', plans, None, None, None)[:-1],
        'Require coverage strictly past +3180 for qualification. Build requires fresh coverage.',
        '2. Renewal. Admit by +600. Start at the later of +420 or admission plus 120s.',
        'Build identity  '+f['principal'],
        'Require prior reservation closed at '+a.stamp(history.closed_until())+'. No reuse or fallback.',
        f"Replace only {prior['condition']['title']} for {', '.join(prior['members'])}.",
        'Require the exact old condition  '+prior['condition']['expression'],
        'New binding  IT1-R11-'+renewal_id,
        f"{renewal['role']} grants {', '.join(renewal['permissions'])} until +7080.",
        'Up to 2 CLI calls, 9 direct HTTPS requests and one policy write. No role edits or token minting.',
        'Finish preliminary checks within 240s and before +970. Write before +1020. Allow 420s to settle.',
        'Verify before +1620 and finish cleanup and readback before +1680. No automatic rollback.',
        '3. Read-only qualification. Admit by +1980. Start 360s after renewal purge or 120s after',
        'admission, whichever is later, by +2100. Exit before start plus 1020s.',
        *decision._terms('BUILD_QUALIFY', plans, None, None, None)[2:],
        'Verify purge after start plus 60s. Preserve 360s before Build.',
        '4. Policy. Admit by +3360. Verify the same qualification, purge and all 21 cleanup permissions.',
        'Check serviceusage.services.use for the Build identity on project signmons. One owner CLI lookup',
        'and one masked v3beta HTTPS request share 8s. No impersonation or IAM change.',
        f"Observe before admission plus {60-decision.RESERVE}s. Leave {decision.RESERVE}s for verified publication.",
        'Require full visibility, missing allow, no deny and no blocking access boundary here and at Build.',
        '5. Build. Admit from +3120 through +3420 after verified policy. Enter from +3540 before +3600.',
        'Refresh owner once for coverage past +7020. Repeat the masked check once (10s), no retry.',
        'Verify all 21 owner permissions and cleanup access before edits. No policy retry.',
        f"Grant {roles['bucket']} across the bucket, {roles['repository']} on the repository",
        f"and {roles['project']} on the project to the Build identity. These do not expire automatically.",
        f"Grant {roles['conditionalProject']} from +3540 until +7020. Allow {f['settleSeconds']}s to settle.",
        'Quota access may enable other activity. Expiry leaves the policy row.',
        'SDK authentication, internal retries and persistent cache updates may occur.',
        f"Up to {limits['cli']} CLI, {limits['https']} direct HTTPS and {limits['cache']} cache reads total.",
        f"Reserve {reserve['cli']} CLI, {reserve['https']} HTTPS and {reserve['cache']} cache read for cleanup.",
        'One 600s Build identity token. One create-only source upload. One Build submission',
        f"before +{end['cutoff']} ({cfg['options']['machineType']}, queue {cfg['queueTtl']}, timeout {cfg['timeout']}).",
        f"At most {f['maxForwardPolls']} forward polls over {f['pollSpan']}s. Stop work before +{end['workEnd']}.",
        'If uncertain, one primary lookup and up to six cleanup polls. Cancel only a verified active',
        'owned Build once across both workers. A lost reply stays unconfirmed. Work may continue remotely.',
        f"Primary exit before +{end['normalEnd']}. Reserve {build_reserve.HANDOFF}s for handoff and 360s per cleanup.",
        f"Start independent cleanup before +{end['closeoutStartBy']}. Finish before +{end['cleanupEnd']}.",
        'Verify source, registry digest and removal of owned Build grants. Retain inconsistent evidence.',
        f"Purge after +4740. Complete final readback before +{end['purgeEnd']}. Earlier local limits apply.",
        f"Proposed USD {f['proposedAllowanceUsd']} allowance for this Build only. It cannot cap the invoice. Uncertain writes can",
        'persist. Retained source, images, logs and transfers may incur continuing costs.',
        'No other authority. No SQL, deployment, release, production changes, billing changes,',
        'Stripe, Twilio, customer data or appointments. No authentication or payment verdict.']


def review(session, inputs):
    """The runner separately verifies the review revision and actual availability."""
    plans, summary = inputs[:2]
    need(digest(inputs[:3]) == INPUTS, 'SESSION_INPUTS')
    need(a.revision(session['review']) != '0'*40, 'REVIEW')
    a.check_session(session, session['review'], summary)
    ids = session['operations']
    need(not history.retired_ids().intersection((session['session'], *ids.values())), 'RETIRED_OPERATION')
    prior = history.current(plans['renewal']['forward']['expectedPredecessor'])
    pins = {name:summary['reviews'][name]['requestSha256'] for name in a.ORDER}
    build = plans['BUILD']['forward']
    need(digest(summary['reviews']) == summary['reviewSha256'] and all(
        pins[name] == digest(build['policy'] if name == 'policy' else plans[name])
        for name in a.ORDER), 'REQUEST')
    return dict(session, operations=ids.copy(), sessionSha256=digest(session), requestSha256=pins,
                predecessorSha256=digest(prior), proposedAllowanceUsd=build['proposedAllowanceUsd'],
                terms=_terms(plans, prior, ids['renewal']))


def describe(value):
    """Render the proposal and its public pins. No private paths, commands or ledgers."""
    lines = ['Signmons CallDesk  '+value['owner'], *value['terms'],
             'Session  '+value['session'], 'Session SHA-256  '+value['sessionSha256'],
             'Review  '+value['review'], 'Review SHA-256  '+value['reviewSha256'],
             'Clock package SHA-256  '+value['packageSha256'], 'Tool  '+value['toolCommit'],
             'Source  '+value['applicationSource'], 'Prior binding SHA-256  '+value['predecessorSha256']]
    for name in a.ORDER:
        lines.extend([name+'  '+value['operations'][name], 'Request SHA-256  '+value['requestSha256'][name]])
    need(all(line.isascii() and line.isprintable() for line in lines), 'DISPLAY')
    return '\n'.join(lines)
