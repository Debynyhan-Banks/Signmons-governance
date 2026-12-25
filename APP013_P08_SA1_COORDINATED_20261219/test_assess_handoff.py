import unittest

from assess_handoff import assess


class HandoffTest(unittest.TestCase):
    def test_rehearsed_and_later_renewal(self):
        early = assess(909, 863, 61, 120, 1190, 60)
        self.assertEqual(early["qualificationRecordingMarginSeconds"], 28)
        self.assertEqual(early["qualificationStart"], 1952)
        self.assertEqual(early["buildEntrySeconds"], 60)
        self.assertIsNone(early["stop"])
        self.assertIs(early["externalActionAuthorized"], False)
        late = assess(1235, 863, 61, 120, 1190, 60)
        self.assertEqual(late["qualificationRecordingMarginSeconds"], -298)
        self.assertIsNotNone(late["stop"])
        self.assertNotIn("buildEntrySeconds", late)

    def test_realistic_cleanup_delay_can_exhaust_build_interval(self):
        r = assess(909, 863, 1079, 120, 1190, 60)
        self.assertEqual(r["buildEntrySeconds"], 0)
        self.assertLess(r["fullBuildEntryMarginSeconds"], 0)
        self.assertIsNotNone(r["stop"])

    def test_limits_and_age(self):
        self.assertIsNotNone(assess(1560, 1, 60, 1, 1)["stop"])
        self.assertIsNotNone(assess(909, 0, 60, 1, 1)["stop"])
        self.assertIsNotNone(assess(909, 1, 60, 1, 1, 540)["stop"])
        self.assertIsNotNone(assess(909, 120, 1080, 60, 1)["stop"])
        self.assertEqual(assess(909, 120, 61, 60, 1)["buildEntrySeconds"], 0)
        with self.assertRaises(ValueError):
            assess(909, 120, 61, -1, 1)

    def test_build_recording_and_exclusive_cutoff(self):
        # Qualification at 1980, cleanup at 2880, policy ready at 3000.
        def seconds(lag):
            return assess(1235, 625, 900, 120, 420, 0, lag)["buildEntrySeconds"]
        self.assertEqual([seconds(n) for n in (20, 21, 79, 80)], [60, 59, 1, 0])
