"""One attended policy read. No launcher, input file, refresh fallback or retry."""
from datetime import datetime
import os
from pathlib import Path
import re
import sys
import time

from review_controls import digest, need

OWNER = 'debynyhan@signmons.com'
ARGV = ('/opt/homebrew/bin/gcloud', 'auth', 'print-access-token', '--account='+OWNER,
        '--quiet', '--verbosity=none')
URL = 'https://policytroubleshooter.googleapis.com/v3beta/iam:troubleshoot'
MASK = 'bb4429e4c4ca37a73bd59fe09e4e6fc60b222f9c107506bdb41643c49610ec0a'
SDK = '51ea2381c0b5f73bdf929d91e4090c67c43c80403fa1067376ab914f8d8f2c62'
LIMIT = 131072


def _reserve(op, operator, task):
    """Spend the action before any sign-in. The durable FORWARD claim prevents restart."""
    op.gate.match(operator.session, task, operator.key)
    action = op.gate._active.stage
    need(type(operator) is op.Operator and op.gate.allowed(op.Operator._policy.__code__)
         and action.name == task['binding']['name'] == 'policy'
         and action.head == operator.history.head == task['binding']['decisionCommit']
         and not hasattr(action, 'policy_read'), 'POLICY_ENTRY')
    action.policy_read = True
    return action


def _payload(review, task, query, now, claim):
    b = task['binding']
    receipt = task['packet']['stages'][2]['receipt']
    when = int(datetime.fromisoformat(query.when).timestamp())
    need(type(query) is review.Query and type(query.timeout_seconds) is int
         and query.timeout_seconds == 8 and query.endpoint == URL
         and query.fields == review.explanation.FIELDS and digest(query.fields.encode()) == MASK
         and query.binding == digest(b) and query.qualification == receipt['sha256']
         and query.when == review.a.stamp(when) and claim <= when*review.NS <= now
         and now-when*review.NS < 8*review.NS, 'POLICY_QUERY')
    target = dict(principal='signmons-build@signmons.iam.gserviceaccount.com',
                  fullResourceName='//cloudresourcemanager.googleapis.com/projects/signmons',
                  permission='serviceusage.services.use',
                  conditionContext=dict(request=dict(receiveTime=query.when)))
    body = dict(accessTuple=target)
    need(query.body() == body, 'POLICY_TARGET')
    return review.op.encode(body), when*review.NS


def _inventory(operator, transport):
    plans, summary, sdk = operator.inputs[:3]
    files = sdk['BUILD']['files']
    need(operator.pin == digest([operator.session, operator.inputs[:3]])
         and digest(summary['reviews']) == summary['reviewSha256'] == operator.session['reviewSha256']
         and digest(plans['BUILD']) == summary['reviews']['BUILD']['requestSha256']
         and digest(plans['renewal']) == summary['reviews']['renewal']['requestSha256']
         and plans['renewal']['forward']['tokenArgv'] == list(ARGV)
         and digest(sdk['BUILD']) == plans['BUILD']['forward']['sdkSha256']
         and digest(files) == SDK and len(files) == 1330
         and transport.GCLOUD == ARGV[0] and {transport.GCLOUD, transport.PYTHON} <= files.keys(),
         'POLICY_INPUT')
    return files


def read(operator, task, query):
    """Called only after the focused operator records the decision and authenticates the claim."""
    headers = {}
    try:
        import connected_operator as op
        import policy_review as review
        action = _reserve(op, operator, task)
        wall, mono = review.decision._sample()
        b = task['binding']
        need(review.op is op and type(operator.history) is op.History and operator.history.root == op.FOCUSED
             and operator.base == op.TMP and operator.folder == op.TMP/('signmons-attended-'+b['session'])
             and operator.history.sid == b['session'] and len(operator.completed) == 3
             and operator.completed[2][1]['receipt'] == task['packet']['stages'][2]['receipt'],
             'POLICY_SESSION')
        folder = operator.folder/b['operationId']
        sealed = review._claim(folder, task, operator.key)
        previous, left = review._sample(task, sealed[1])
        body, request_ns = _payload(review, task, query, wall, sealed[1][0])
        mask = query.fields
        ns = review.NS
        # Keep the original whole-second context and publication reserve.
        deadline = min(mono + 8*ns - (wall-request_ns), previous[1]+left) / ns

        def check():
            nonlocal previous
            op.gate.match(operator.session, task, operator.key)
            need(op.gate._active.stage is action and action.policy_read is True
                 and operator.history.head == action.head and review._claim(folder, task, operator.key) == sealed,
                 'POLICY_DRIFT')
            previous, _ = review._sample(task, previous)
            need(max(previous[0]-request_ns, previous[1]-mono) < 8*ns and time.monotonic() < deadline,
                 'POLICY_TIME')

        native = op.a.prior.native
        t = sys.modules['transport']
        need(Path(t.__file__).resolve() == native.ROOT/native.SA1/'transport.py'
             and t.c.BACKEND == native.ROOT and t.c.APP == native.ROOT/native.APP
             and Path(t.PYTHON) == op.gate.PYTHON and t.c.OWNER == OWNER, 'POLICY_STAGE')
        files = _inventory(operator, t)
        check()
        # The operator verified the staged checkout immediately before the claim.
        # Verify these dependencies against the reviewed release before loading.
        need(t.c.verify_local(), 'POLICY_SOURCE')
        acl = t.load('p08-narrow-access-check-local-20261101/source/access_check.py', 'policy_config')
        restore = t.load('p08-restoration-local-20261028/source/restore.py', 'policy_environment')
        need(acl.BACKEND == native.ROOT and acl.OWNER == restore.OWNER == OWNER
             and restore.ROOT == t.c.APP/'p08-restoration-local-20261028/source'
             and os.environ.get('HOME') == '/Users/debynyhanbanks', 'POLICY_HELPERS')
        check()
        with acl.http_deadline(deadline-time.monotonic()):
            for path, pin in files.items():
                need(Path(path).is_absolute() and digest(Path(path).read_bytes()) == pin, 'SDK_DRIFT')
            before = acl.config_snapshot(acl.CONFIG_ROOT, os.environ)
            restore.local_environment_gate()
        env = dict(HOME='/Users/debynyhanbanks', PATH='/usr/bin:/bin:/opt/homebrew/bin', LANG='en_US.UTF-8',
                   PYTHONDONTWRITEBYTECODE='1', CLOUDSDK_PYTHON=t.PYTHON, CLOUDSDK_CORE_DISABLE_PROMPTS='true',
                   CLOUDSDK_CORE_DISABLE_FILE_LOGGING='true', CLOUDSDK_CORE_LOG_HTTP='false',
                   CLOUDSDK_CORE_MAX_LOG_DAYS='0', CLOUDSDK_CORE_DISABLE_USAGE_REPORTING='true')
        check()
        raw = t.owned_process(list(ARGV), deadline, env, limit=65536)
        need(type(raw) is bytes and re.fullmatch(rb'[A-Za-z0-9._~+/=-]{20,4096}\n?', raw), 'OWNER_LOOKUP')
        headers.update({'Authorization':'Bearer '+raw.rstrip(b'\n').decode('ascii'),
                        'Content-Type':'application/json', 'x-goog-user-project':'signmons',
                        'X-Goog-FieldMask':mask})
        raw = None
        with acl.http_deadline(deadline-time.monotonic()):
            need(acl.config_snapshot(acl.CONFIG_ROOT, os.environ) == before, 'CONFIG_DRIFT')
        check()
        status, _, data = t.bounded_http('POST', URL, body, headers, deadline, limit=LIMIT)
        check()
        need(type(status) is int and status == 200 and type(data) is bytes and 0 < len(data) <= LIMIT,
             'POLICY_RESPONSE')
        return status, data
    except Exception:
        pass
    finally:
        headers.clear()
        raw = data = _ = None
    raise ValueError('OBSERVATION_UNAVAILABLE')
