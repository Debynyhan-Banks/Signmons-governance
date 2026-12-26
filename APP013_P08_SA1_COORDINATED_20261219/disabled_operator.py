"""In-memory rehearsal only. No live adapter, persistence, decision or clock.

Supply continuous synthetic millisecond counters for active time. The caller
accounts for fixed waits separately. There can be no uncharged gap between
fields on either counter. Each simulation owns one independent transcript.
"""
from copy import deepcopy
import re
from threading import Lock

import first_run_timing as rule
from review_controls import digest, need


# Reproducible from cc49474's qualification_session, integrated review
# descriptors and first_run_results. No synthetic event can substitute a rule.
INPUTS = '2e0f6b7755dbbd6c883a117b97fd1048e49ec58547186ac04835fafddb80812c'
RULE = '210454160621af84a588160c245bd8a69b68f276eedb34693bce723c9aea7f58'


def _rules_match():
    return digest([rule.ORDER, rule.LIMITS, rule.REQUIRED, rule.REVIEW]) == RULE


class Operator:
    """Single writer per fixture. A refusal freezes progress, never cleanup duties."""

    def __init__(self, args, package_sha256, fixture):
        need(type(fixture) is str and re.fullmatch(r'synthetic-[A-Za-z0-9_-]{1,96}', fixture), 'FIXTURE')
        need(type(package_sha256) is str and re.fullmatch('[0-9a-f]{64}', package_sha256), 'PACKAGE')
        self._args = deepcopy(args)
        need(digest(self._args) == INPUTS and _rules_match(), 'REVIEW_DRIFT')
        self._lock = Lock()
        self._package = package_sha256
        self._fixture = fixture
        self._events = []
        self._first = self._last = self._start = None
        self._pending = self._failure = None
        self._prefix = self._seal()
        need(self._verified(self._events), 'INITIAL_FORECAST')

    def _seal(self):
        return digest([RULE, self._package, self._fixture, self._events])

    def _verified(self, rows):
        result = rule.replay(self._args, rows, len(rows), self._fixture)
        return (result['reason'] == 'SYNTHETIC_FIT_ONLY' and result['stopForward'] is True
                and result['remainingFields'] == list(rule.ORDER[len(rows):])
                and result['projection']['fullWindow'] is True
                and all(result[k] == v for k, v in rule.HOLD.items()))

    def _stop(self, reason):
        self._failure = self._failure or reason
        return False

    def _check(self, now):
        if self._failure:
            return False
        # Each completed prefix was replayed once when it was sealed. Recheck
        # its exact bytes on every transition without replaying it on every tick.
        if not _rules_match() or digest(self._args) != INPUTS or self._seal() != self._prefix:
            return self._stop('PREFIX_DRIFT')
        if any(type(x) is not int or x < 0 for x in now):
            return self._stop('INVALID_CLOCK')
        if self._last and any(x < y for x, y in zip(now, self._last)):
            return self._stop('CLOCK_BACKWARD')
        for origin in (self._first, self._start):
            if origin and abs((now[0] - origin[0]) - (now[1] - origin[1])) > 2000:
                return self._stop('CLOCK_DRIFT')
        return True

    def begin(self, field, wall_ms, mono_ms):
        now = (wall_ms, mono_ms)
        with self._lock:
            if not self._check(now):
                return False
            if self._pending is not None:
                return self._stop('OVERLAP')
            n = len(self._events)
            if n >= len(rule.ORDER) or type(field) is not str or field != rule.ORDER[n]:
                return self._stop('FIELD_ORDER')
            if self._last and self._last != now:
                return self._stop('UNCHARGED_GAP')
            self._first = self._first or now
            self._pending, self._start, self._last = field, now, now
            return True

    def _elapsed(self, now, completing):
        if not self._check(now):
            return None
        if self._pending is None:
            self._stop('NO_PENDING_FIELD')
            return None
        self._last = now
        elapsed = max(x - y for x, y in zip(now, self._start))
        cap = rule.LIMITS[self._pending] * 1000
        # Completion may land exactly on a cap. A still-pending field may not.
        if elapsed > cap or (elapsed == cap and not completing):
            self._stop('TIMEOUT')
            return None
        return elapsed

    def tick(self, wall_ms, mono_ms):
        with self._lock:
            return self._elapsed((wall_ms, mono_ms), False) is not None

    def finish(self, event, wall_ms, mono_ms):
        with self._lock:
            elapsed = self._elapsed((wall_ms, mono_ms), True)
            if elapsed is None:
                return False
            if type(event) is not dict or event.get('elapsedMs') != elapsed:
                return self._stop('ELAPSED_MISMATCH')
            rows = self._events + [deepcopy(event)]
            if not self._verified(rows):
                return self._stop('PREFIX_REFUSED')
            self._events = rows
            self._prefix = self._seal()
            self._pending = self._start = None
            return True

    def summary(self):
        with self._lock:
            complete = len(self._events) == len(rule.ORDER)
            state = ('SYNTHETIC_COMPLETE' if complete else
                     'SYNTHETIC_PENDING' if self._pending else 'SYNTHETIC_READY')
            return dict(rule.HOLD, reason=self._failure or state, stopped=self._failure is not None,
                        completedFields=len(self._events), pendingField=self._pending,
                        packageSha256=self._package, fixture=self._fixture, transcriptSha256=self._prefix,
                        cleanupStillRequired=not complete or self._failure is not None, stopForward=True)
