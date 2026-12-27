"""Attended entry deadlines only. Ownership, evidence and one-use state stay with the caller."""
import time

NS = 1_000_000_000
NAMES = ('credential', 'renewal', 'BUILD_QUALIFY', 'policy', 'BUILD')


def _need(ok, reason):
    if not ok:
        raise ValueError(reason)


def _positive(*values):
    _need(all(type(v) is int and v > 0 for v in values), 'CLOCK')


def window(name, origin, approved, recorded, prior):
    """Derive a fixed, half-open interval from committed UTC seconds, never from arrival."""
    _need(type(name) is str and name in NAMES, 'STAGE')
    _positive(origin, approved, recorded)
    _need(approved <= recorded, 'DECISION_ORDER')
    if name == 'credential':
        _need(prior is None and recorded + 120 == origin, 'CREDENTIAL_TIME')
    else:
        _positive(prior)
        _need(prior < approved, 'DECISION_ORDER')
    row = dict(name=name, origin=origin, approved=approved, recorded=recorded, prior=prior,
               attendedUntil=origin+7200, grantExpiry=origin+6960, coverageThrough=origin+3060)
    if name == 'credential':
        start = origin
        cutoff, work, normal, cleanup, purge = 60, 180, 180, 180, 240
    elif name == 'renewal':
        _need(origin+60 <= prior < origin+240 and recorded <= origin+480, 'RENEWAL_TIME')
        start = max(origin+300, recorded+120)
        cutoff, work, normal, cleanup, purge = 900, 1500, 1500, 1560, 1620
        row.update(preliminaryStop=min(start+240, origin+cutoff-50), settleSeconds=420)
        _need(start+60+240 <= origin+cutoff, 'WRITE_RESERVE')
    elif name == 'BUILD_QUALIFY':
        # A late renewal purge can close the attempt without enabling qualification.
        _need(origin+720 <= prior < origin+1560, 'RENEWAL_PURGE')
        start = max(prior+360, recorded+120)
        _need(start+1080 <= row['coverageThrough'] and start+1080+360 <= origin+3420,
              'QUALIFICATION_TIME')
        offset = start-origin
        cutoff, work, normal, cleanup, purge = (offset+s for s in (60, 900, 1020, 1020, 1080))
    elif name == 'policy':
        # Earliest possible qualification starts at +1080. Native purge is after cutoff.
        _need(origin+1140 < prior < row['coverageThrough'] and recorded+60 <= origin+3300,
              'POLICY_TIME')
        start = recorded
        cutoff = work = normal = cleanup = purge = start-origin+60
    else:
        _need(origin+1141 < prior < origin+3300 and approved >= origin+3000
              and recorded <= origin+3300, 'BUILD_TIME')
        start = origin+3420
        cutoff, work, normal, cleanup, purge = 4620, 6120, 6480, 6840, 6900
        _need(start+59+1000 < origin+cutoff and origin+purge < row['grantExpiry']
              and origin+purge+300 <= row['attendedUntil'], 'BUILD_RESERVE')
    _need(start+59 <= approved+600, 'FRESHNESS')
    return dict(row, start=start, stop=start+60, cutoff=origin+cutoff, workEnd=origin+work,
                normalEnd=origin+normal, cleanupEnd=origin+cleanup, purgeEnd=origin+purge)


def evaluate(name, bounds, recorded, recorded_ns, mode, utc_ns, mono_ns):
    """Pure interval check. Both clocks must fit the same mode and original recording."""
    _positive(recorded, recorded_ns, utc_ns, mono_ns)
    _need(type(bounds) is dict and type(mode) is str, 'WINDOW')
    expected = window(name, bounds.get('origin'), bounds.get('approved'), recorded, bounds.get('prior'))
    _need(bounds == expected and all(type(bounds[k]) is type(v) for k,v in expected.items()), 'SEAL')
    _need(mono_ns >= recorded_ns and utc_ns >= recorded*NS, 'CLOCK')
    projected = recorded*NS + (mono_ns-recorded_ns)
    _need(abs(utc_ns-projected) <= 2*NS, 'CLOCK')
    if mode == 'forward':
        first, stop = expected['start'], expected['stop']
    elif mode == 'closeout' and name == 'BUILD':
        # Reserve the entire independent readback and final local purge.
        first = expected['stop']
        stop = min(expected['cleanupEnd']-360, expected['purgeEnd']-420)
    elif mode == 'purge' and name != 'policy':
        first, stop = expected['stop'], expected['purgeEnd']
        if name in ('BUILD_QUALIFY', 'BUILD'):
            first = expected['cutoff']+1
    else:
        raise ValueError('MODE')
    _need(first*NS <= min(utc_ns, projected) and max(utc_ns, projected) < stop*NS, 'WINDOW')
    return utc_ns // NS


def check(name, window, recorded, recorded_ns, mode):
    """Sample immediately before entry. Never wait or extend the recorded window."""
    return evaluate(name, window, recorded, recorded_ns, mode, time.time_ns(), time.monotonic_ns())
