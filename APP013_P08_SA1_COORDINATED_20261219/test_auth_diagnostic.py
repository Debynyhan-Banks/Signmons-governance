"""Regression checks for the offline command and redacted evidence."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auth_diagnostic as app


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.evidence = json.loads(app.OUT.read_bytes())
        self.guard = self.evidence['syntheticGuard']
        self.native = self.evidence['syntheticNative']

    def test_fixed_scope(self):
        app.validate(self.native, self.guard)
        self.assertEqual(self.evidence['backendDiagnostic'], app.DIAGNOSTIC)
        self.assertEqual(self.evidence['authentication'], 'AUTH_OUTCOME_UNKNOWN')
        self.assertEqual(self.evidence['timing']['reason'], 'MEASUREMENTS_MISSING')
        self.assertEqual(self.evidence['status'], 'HOLD')
        self.assertIs(self.evidence['externalActionAuthorized'], False)
        self.assertIsNone(self.evidence['session'])

    def test_no_live_arguments(self):
        with patch.object(app, 'rehearse') as run:
            for args in ([], ['--run'], ['--rehearse', '--live'], ['--check', 'approval']):
                with self.assertRaisesRegex(ValueError, 'ARGUMENTS'):
                    app.main(args)
            run.assert_not_called()

    def test_pin_drift_stops_before_workers(self):
        with patch.object(app, 'TIMING', '0'*64), patch.object(app, 'isolated') as worker:
            with self.assertRaisesRegex(ValueError, 'TIMING'):
                app.rehearse()
            worker.assert_not_called()

    def test_native_and_cleanup(self):
        for change in (dict(authOnly=1), dict(disposableMirrorPurged=False), dict(nativeTests=5),
                       dict(latestAdmissionExclusive=661), dict(release='ACTIVE'), dict(openingVerified=True)):
            with self.assertRaisesRegex(ValueError, 'NATIVE'):
                app.validate(dict(self.native, **change), self.guard)

    def test_reject_extra_fields_or_false_positive(self):
        for change in (dict(request='sentinel'), dict(workerRootsPurged=4), dict(providerCalls=1),
                       dict(results=dict(self.guard['results'], missing=self.guard['results']['accepted']))):
            with self.assertRaisesRegex(ValueError, 'GUARD'):
                app.validate(self.native, dict(self.guard, **change))

    def test_stored_evidence_must_match(self):
        with patch.object(app, 'rehearse', return_value=dict(self.evidence, externalActionAuthorized=True)):
            with self.assertRaisesRegex(ValueError, 'DRIFT'):
                app.main(['--check'])


if __name__ == '__main__':
    unittest.main()
