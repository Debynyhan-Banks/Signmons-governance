"""Local arithmetic, reviewed descriptor and real clock gate checks. No decisions or workers."""
import json
from pathlib import Path
import sys
import time
import unittest

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
import attended_clock as clock

O = 1_800_000_000
NS = clock.NS
MONO = 1_000*NS
CASES = {
    'credential': (-130, -120, None),
    'renewal': (210, 240, 150),
    'BUILD_QUALIFY': (1600, 1658, 1418),
    'policy': (2890, 2900, 2857),
    'BUILD': (3200, 3260, 2951),
}


def derive(name, *times):
    approved, recorded, prior = times or CASES[name]
    return clock.window(name, O, O+approved, O+recorded, None if prior is None else O+prior)


def sample(row, mode, offset, skew=0):
    utc = O*NS+offset
    recorded = row['recorded']
    return clock.evaluate(row['name'], row, recorded, MONO, mode, utc, MONO+utc-recorded*NS+skew)


class ClockTests(unittest.TestCase):
    def test_matches_reviewed_limits(self):
        d = json.loads((HERE/'integrated_review.json').read_bytes())['review']['descriptors']
        b = derive('BUILD')
        for k, v in d['build']['stages']['BUILD']['secondsFromStart'].items():
            self.assertEqual(b[k], O+v)
        self.assertEqual(b['grantExpiry'], O+d['build']['timing']['grantExpiry'])
        self.assertEqual(b['attendedUntil'], O+d['build']['timing']['attendanceEnd'])
        q = derive('BUILD_QUALIFY')
        for k, v in d['qualification']['stageOffsets'].items():
            self.assertEqual(q[k], q['start']+v)
        r = derive('renewal')
        for k, native in [('cutoff','writeBefore'), ('workEnd','verifyBefore'),
                          ('cleanupEnd','cleanupEnd'), ('purgeEnd','purgeEnd')]:
            self.assertEqual(r[k], O+d['renewal']['relativeSeconds'][native])
        c = derive('credential')
        self.assertEqual(c['coverageThrough'], O+d['credential']['offsets']['validThrough'])
        self.assertEqual(c['attendedUntil']-c['recorded'], d['credential']['attendanceFromRecording'])

    def interval(self, name, mode, first, stop):
        row = derive(name)
        self.assertEqual(sample(row, mode, first*NS), O+first)
        self.assertEqual(sample(row, mode, stop*NS-1), O+stop-1)
        for offset, skew in [(first*NS-1,0), (first*NS,-1), (stop*NS-1,1), (stop*NS,0)]:
            with self.assertRaises(ValueError):
                sample(row, mode, offset, skew)

    def test_forward_intervals(self):
        for name, start in zip(CASES, (0, 360, 1778, 2900, 3420), strict=True):
            self.interval(name, 'forward', start, start+60)

    def test_final_purge_and_closeout_are_distinct(self):
        self.interval('credential', 'purge', 60, 240)
        self.interval('renewal', 'purge', 420, 1620)
        self.interval('BUILD_QUALIFY', 'purge', 1839, 2858)
        self.interval('BUILD', 'closeout', 3480, 6480)
        self.interval('BUILD', 'purge', 4621, 6900)
        for name, mode in [('credential','closeout'), ('renewal','closeout'),
                           ('BUILD_QUALIFY','closeout'), ('policy','purge'), ('BUILD','cleanup')]:
            with self.assertRaisesRegex(ValueError, 'MODE'):
                sample(derive(name), mode, 6500*NS)

    def test_actual_purge_and_recording_shift_start(self):
        self.assertEqual(derive('renewal', 90, 105, 75)['start'], O+300)
        self.assertEqual(derive('renewal', 400, 480, 225)['stop'], O+660)
        self.assertEqual(derive('BUILD_QUALIFY', 721, 722, 720)['start'], O+1080)
        self.assertEqual(derive('BUILD_QUALIFY', 1600, 1860, 1559)['purgeEnd'], O+3060)
        self.assertEqual(derive('policy', 3110, 3240, 3059)['stop'], O+3300)
        self.assertEqual(derive('BUILD', 3299, 3300, 3298)['start'], O+3420)

    def test_full_minute_freshness(self):
        self.assertEqual(derive('credential', -541, -120, None)['stop'], O+60)
        for name, args in [('credential',(-542,-120,None)), ('credential',(-121,-119,None)),
                           ('renewal',(201,481,200)), ('renewal',(260,366,240)),
                           ('BUILD_QUALIFY',(1500,1861,1350)), ('BUILD_QUALIFY',(1570,1600,1560)),
                           ('BUILD_QUALIFY',(1240,1860,1200)), ('BUILD_QUALIFY',(990,999,719)),
                           ('policy',(3100,3241,3059)), ('policy',(2900,2910,2900)),
                           ('policy',(3100,3180,3060)), ('BUILD',(2999,3260,2951)),
                           ('BUILD',(3290,3301,3210)), ('BUILD',(3291,3290,3000))]:
            with self.subTest(name=name,args=args), self.assertRaises(ValueError):
                derive(name, *args)

    def test_rebinding_mutation_and_unknown_types(self):
        row = derive('BUILD')
        for mutation in [dict(start=O+3419), dict(stop=O+3500), dict(extra=True),
                         dict(stop=float(row['stop'])), dict(name='renewal'), dict(recorded=O+3301)]:
            with self.assertRaises(ValueError):
                sample(dict(row, **mutation), 'forward', 3421*NS)
        for bad in [True, None, -1, 0, 0.1, '8']:
            with self.assertRaises(ValueError):
                clock.window('credential', O, bad, O-120, None)
            with self.assertRaises(ValueError):
                clock.check('BUILD', row, row['recorded'], bad, 'forward')

    def test_both_clocks_and_anchor(self):
        row = derive('BUILD')
        self.assertEqual(sample(row, 'forward', 3450*NS, 2*NS), O+3450)
        for skew in (2*NS+1, -2*NS-1, -191*NS):
            with self.assertRaisesRegex(ValueError, 'CLOCK'):
                sample(row, 'forward', 3450*NS, skew)
        with self.assertRaisesRegex(ValueError, 'SEAL'):
            clock.evaluate('BUILD', row, O+3259, MONO, 'forward', (O+3450)*NS, MONO+191*NS)

    def test_runtime_signature_and_expired_window(self):
        row = clock.window('credential', 1000, 850, 880, None)
        with self.assertRaises(ValueError):
            clock.check('credential', row, 880, time.monotonic_ns(), 'forward')
        with self.assertRaises(TypeError):
            clock.check('credential', row, 880, MONO, 'forward', 1000*NS, MONO+120*NS)


if __name__ == '__main__':
    unittest.main()
