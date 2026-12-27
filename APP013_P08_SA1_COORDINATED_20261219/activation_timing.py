"""Whole-second constraints only. No clock sampling, decision creation or execution."""
import attended_clock as clock

# Translate signed offsets into the positive integer domain of attended_clock.window.
# The translation is cancelled on return. It represents no actual credential start.
_SHIFT = 1024


def _window(name, prior, recorded, approved=None):
    w = clock.window(name, _SHIFT, _SHIFT+(recorded if approved is None else approved),
                     _SHIFT+recorded, None if prior is None else _SHIFT+prior)
    return {k:w[k]-_SHIFT for k in ('start','stop','cutoff','workEnd','normalEnd','cleanupEnd',
            'purgeEnd','grantExpiry','attendedUntil','coverageThrough','preliminaryStop') if k in w}


def _require(fits):
    if not fits:
        raise ValueError('TIMING_NO_FIT')


def _edge(name, prior, recorded):
    """Check the upper recording bound and that the next whole second is refused."""
    w = _window(name, prior, recorded)
    try:
        _window(name, prior, recorded+1)
    except ValueError:
        return w
    raise ValueError('RECORD_BOUND_DRIFT')


def _remaining(first, last, required):
    """Available slack from a timestamp to an inclusive limit after reserving required work."""
    _require(all(type(n) is int for n in (first,last,required)) and required>=0)
    slack = last-first-required
    _require(slack>=0)
    return slack


def review():
    """Intersect entry gates with the stricter successful-completion evidence gates."""
    stages = {}
    handoffs = {}
    prior = None
    # A full entry minute must precede the renewal write reserve. Both 360s gaps
    # constrain qualification, with the latter measured from its scheduled end.
    latest_record = dict(credential=-120, renewal=900-240-60-120,
                         BUILD_QUALIFY=min(3060,3420-360)-1080-120,
                         policy=3420-120-60, BUILD=3420-120)
    _require(tuple(latest_record)==clock.NAMES)
    earliest = dict(credential=(None,-120), renewal=(60,61), BUILD_QUALIFY=(720,721),
                    policy=(1141,1142), BUILD=(1142,3000))
    for name,record in latest_record.items():
        w = _edge(name,prior,record)
        start = w['start']
        early = _window(name,*earliest[name])['start']
        lower = start+59-600
        if prior is not None:
            lower = max(lower,prior+1)
            if name=='BUILD':
                lower = max(lower,3000)
            handoffs[name] = dict(afterLastSuccess=prior,secondsToLatestRecord=record-prior,
                                  extraWholeSecondsAfterStrictOrder=_remaining(prior,record,1))
        _require(early<=start and w['stop']==start+60 and lower<=record
                 and start>=record+(0 if name=='policy' else 120))
        _require(_window(name,prior,record,lower)==w)
        try:
            _window(name,prior,record,lower-1)
        except ValueError:
            pass
        else:
            raise ValueError('APPROVAL_BOUND_DRIFT')
        # attended_operator.completion requires beforeCloseoutEnd for both access
        # stages. Later removal can reconcile local state but cannot advance.
        if name in ('credential','renewal'):
            first_purge = w['stop']
            last = min(w['cleanupEnd'],w['purgeEnd'])-1
        elif name=='policy':
            first_purge = None
            last = w['workEnd']-1
        else:
            first_purge = w['cutoff']+1
            last = w['purgeEnd']-1
        _require(last >= (first_purge if first_purge is not None else start))
        stages[name] = dict(earliestStart=early, latestRecord=record, latestStart=start,
            earliestApprovalAtLatestHandoff=lower, latestApproval=record,
            entryStopExclusive=w['stop'], cutoffExclusive=w['cutoff'], workEndExclusive=w['workEnd'],
            normalEndExclusive=w['normalEnd'], cleanupEndExclusive=w['cleanupEnd'],
            purgeFirst=first_purge, purgeEndExclusive=None if name=='policy' else w['purgeEnd'],
            lastSuccess=last)
        prior = last

    c,r,q,p,b = stages.values()
    w = _window('BUILD',p['lastSuccess'],b['latestRecord'])
    _require(c['lastSuccess']==179 and r['lastSuccess']==1559 and q['lastSuccess']==3059
             and p['lastSuccess']==3299 and b['lastSuccess']==6899)
    r.update(preliminaryStopExclusive=_window('renewal',c['lastSuccess'],r['latestRecord'])['preliminaryStop'],
             minimumSettle=420, earliestPurgeForQualification=720,
             writeReserveExtraAtLatestEntry=_remaining(r['entryStopExclusive']-1,r['cutoffExclusive']-1,240))
    # 60s refresh, 3s group check, 8s cache check. Everything else, including
    # independent removal, shares what remains before the success deadline.
    c['extraWholeSecondsAfterLatestEntryAndWork'] = _remaining(
        c['entryStopExclusive']-1,c['lastSuccess'],60+3+8)
    q['latestStartMinusMinimumStartAfterLastRenewal'] = _remaining(
        r['lastSuccess'],q['latestStart'],360)
    q['coverageSlackAtLatestStart'] = _remaining(q['latestStart'],w['coverageThrough'],1080)
    q['gapSlackAtLatestStart'] = _remaining(q['latestStart'],b['latestStart'],1080+360)
    q.update(workSecondsFromStart=900,normalSecondsFromStart=1020,purgeSecondsFromStart=1080,
             coverageThrough=w['coverageThrough'])
    p['qualificationPurgeToBuildRecord'] = b['latestRecord']-q['lastSuccess']
    p['publicationAndVerificationSharedSeconds'] = p['workEndExclusive']-p['latestRecord']
    p['lastFinishAllowingSeparateApprovalAndRecordSeconds'] = b['latestRecord']-2
    close = min(w['cleanupEnd']-360,w['purgeEnd']-420)
    _require(close==w['normalEnd'] and w['purgeEnd']<w['grantExpiry'])
    b.update(approvalFloor=3000,submissionReserve=1000,
             extraWholeSecondsBeforeSubmissionCutoff=_remaining(w['stop']-1,w['cutoff']-1,1000),
             closeoutFirst=w['stop'],closeoutStopExclusive=close,
             closeoutAndPurgeReserve=420,independentReserve=360,purgeReserve=60,
             handoffAfterLastPrimarySecond=_remaining(w['normalEnd']-1,close-1,0),
             grantExpiry=w['grantExpiry'],grantTail=w['grantExpiry']-w['purgeEnd'],
             attendanceEnd=w['attendedUntil'],attendanceExtraBeyondRequiredTail=_remaining(
                 w['purgeEnd'],w['attendedUntil'],300))
    return dict(status='HOLD',limitsOnly=True,externalActionAuthorized=False,actualDurationsKnown=False,
        arithmeticFit=True,stages=stages,handoffs=handoffs,credentialAttendanceFrom=-120,
        constraints=[
            'Seconds relative to credential start. Deadlines and purge openings use the latest admissible start.',
            'Both clocks must lie inside the same half-open window, with at most 2 seconds of drift.',
            'Prior verified completion < approval <= recording. Start + 59 <= approval + 600.',
            'Credential coverage must extend strictly past 3060. Entry windows last 60 seconds.',
            'Only confirmed access purge before cleanupEnd can advance. Later local removal still requires reconciliation.',
            'Publish before start except policy. Policy publication and verification share the entry minute.',
            'Renewal starts at max(300, recording + 120). Preliminary checks before min(start + 240, 850).',
            'Write before 900. Acknowledgment + 420 + 30 < 1500. Verify before 1500.',
            '720 <= renewal purge < 1560. Qualification starts at max(purge + 360, recording + 120).',
            'Qualification start + 1080 <= 3060 and qualification start + 1080 + 360 <= 3420.',
            'Policy recording + 60 <= 3300. Policy verified < Build approval. 3000 <= Build approval <= recording <= 3300.',
            'Build entry + 1000 < 4620. Primary exit, handoff and independent entry all before 6480.',
            'Independent exit before 6840. Purge after cutoff and before 6900. No borrowing from cleanup.',
            'If the remaining review, work or cleanup cannot fit, stop forward action and retain required cleanup.'
        ])
