"""Synthetic absolute offsets only. No runtime clock, timer or dispatch."""
from contextlib import contextmanager
from threading import Lock

import continuous_review as proof
from review_controls import need


class Timeline(proof.Timeline):
    """Check both clocks between the existing whole-second stage boundaries."""

    def __init__(self, args, identity, windows):
        self._lock = Lock()
        self.failure = None
        self.samples = 0
        self.counts = dict.fromkeys(proof.rule.ORDER, 0)
        super().__init__(args, identity, windows)

    @property
    def cleanup_required(self):
        return self.failure is not None or self.op.summary()['cleanupStillRequired']

    @contextmanager
    def _transition(self):
        # Serialize a sample with the begin or finish of the same field.
        with self._lock:
            need(self.failure is None, 'STOPPED')
            try:
                yield
            except BaseException as error:
                self.failure = str(error) if isinstance(error, ValueError) else 'INTERRUPTED'
                raise

    def __call__(self, key, phase, offset):
        with self._transition():
            super().__call__(key, phase, offset)

    def sample(self, wall_ms, mono_ms):
        """Charge elapsed work since begin, excluding only scheduled idle gaps."""
        with self._transition():
            need(type(wall_ms) is int and type(mono_ms) is int, 'INVALID_CLOCK')
            need(self.pending is not None, 'NO_PENDING_FIELD')
            start, end = self.windows[self.pending]
            delta = self.active - start*1000
            # Operator.tick checks both reversals, 2 s relative skew and the
            # first-run limit. Some simulated Build intervals end even earlier.
            if not self.op.tick(wall_ms+delta, mono_ms+delta):
                raise ValueError(self.op.summary()['reason'])
            need(max(wall_ms, mono_ms) < end*1000, 'TIMEOUT')
            self.counts[self.pending] += 1
            self.samples += 1

    def result(self):
        with self._transition():
            return super().result()
