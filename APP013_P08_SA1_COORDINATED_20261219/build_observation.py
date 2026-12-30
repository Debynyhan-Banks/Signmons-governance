"""Recognize two exact response forms and protect an identified running Build."""
from review_controls import need


def _response(raw):
    # Leave the provider value intact for the separate success/provenance checks.
    need(type(raw) is dict, 'BUILD_RESPONSE')
    view = raw.copy()
    options = raw.get('options')
    if type(options) is dict and 'pool' in options:
        need(type(options['pool']) is dict and not options['pool'], 'BUILD_POOL')
        view['options'] = {k:v for k,v in options.items() if k != 'pool'}
    if 'artifacts' in raw:
        artifacts = raw['artifacts']
        need(type(artifacts) is dict and set(artifacts) == {'images'}
             and type(artifacts['images']) is list and artifacts['images']
             and artifacts['images'] == raw.get('images'), 'BUILD_ARTIFACTS')
        # The staged reader still compares top-level images to the pinned request.
        del view['artifacts']
    return view


def _recover(op, until, poll_budget):
    """Spend only the primary's one lookup, six polls and single cancellation."""
    if op.j['buildId'] is None:
        page = op.call('reconcile', cleanup=True)
        need(type(page) is dict and set(page) <= {'builds','nextPageToken'}
             and page.get('nextPageToken','') == '', 'BUILD_RECONCILE_PAGE')
        rows = page.get('builds')
        need(type(rows) is list and len(rows) == 1, 'BUILD_RECONCILE_AMBIGUOUS')
        op.owned(rows[0])
        op.j['buildId'] = rows[0]['id']
        op.save()

    target = {'buildId':op.j['buildId']}
    for ordinal in range(6):
        state = op.owned(op.call('poll', target, True))
        if state not in ('PENDING','QUEUED','WORKING'):
            op.j['terminal'] = state
            op.save()
            return []

        # Distribute four more reads over the unused observation time. Reserve
        # the sixth for readback after cancel. Never borrow the cleanup window.
        now = op.monotonic()
        latest = max(op.clock(), op.origin + (now - op.mono_start))
        # Leave room for the final read and the staged two-second clock slack.
        remaining = min(until - now, op.times['workEnd'] - latest - poll_budget - 2)
        if ordinal < 4 and remaining > 0 and not op.named.get('cancel'):
            op.wait(remaining / (4 - ordinal))
            continue
        if not op.named.get('cancel'):
            op.call('cancel', target, True)
        if ordinal < 5:
            op.wait(2, True)
    return ['PROVIDER_TERMINAL_UNKNOWN']


def bind(operation):
    """Adapt one fresh staged Build. Independent closeout only needs the reader."""
    import build
    op = operation
    need(type(op) is build.Build and op.p['stage'] == 'BUILD'
         and op.mode in ('run','closeout') and op.j is None
         and not {'owned','call','provider_closeout'}.intersection(vars(op)), 'BUILD_OBSERVATION_SCOPE')
    ports = op.ports
    need((op.p['execution'] == 'PROOF_ONLY' and ports.proof is True)
         or (op.p['execution'] == 'EXTERNAL' and type(ports) is build.NativeTransport
             and ports.operation is op and ports.p == op.p and ports.mode == op.mode
             and not ports.closed), 'BUILD_OBSERVATION_PORT')
    owned = op.owned
    op.owned = lambda raw: owned(_response(raw))
    if op.mode == 'closeout':
        return

    original_call = op.call
    original_closeout = op.provider_closeout
    until = None

    def call(name, variables=None, cleanup=False):
        nonlocal until
        try:
            return original_call(name, variables, cleanup)
        finally:
            if name == 'submit' and until is None:
                until = op.monotonic() + build.t.BUILD_POLL_SPAN

    def closeout():
        if (until is None or op.named.get('submit') != 1 or not op.j['submitted']
                or op.j['terminal'] is not None or op.j['failure'] != 'BUILD_OUTCOME_UNKNOWN'):
            return original_closeout()
        try:
            seconds = build.t.call_seconds('poll', op.p['inventory']['poll'], True)
            return _recover(op, until, seconds)
        except BaseException:
            # Preserve uncertainty and let the original verified inverses run.
            return ['PROVIDER_TERMINAL_UNKNOWN']

    op.call = call
    op.provider_closeout = closeout
