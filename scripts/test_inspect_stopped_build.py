"""Exercise the actual disabled reader with a separate wire example. No transport."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inspect_stopped_build as inspector
from test_cloud_build_observation import build, operation


class Inspection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = inspector.local_case()
        cls.worker = cls.case.worker
        cls.calls = [inspector.reservation(cls.case, name, False, {'generation': '123456789'})
                     for name in ('source', 'principal_source', 'submit')]

    def run_cli(self, raw=None, calls=None, missing=False):
        out = StringIO()
        with patch.object(inspector, 'local_case', return_value=self.case), \
                patch.object(inspector, 'inventory', return_value=self.calls if calls is None else calls,
                             side_effect=FileNotFoundError if missing else None), \
                patch.object(self.worker.Build, '__init__', side_effect=AssertionError), redirect_stdout(out):
            code = inspector.main([] if raw is None else ['--stdin'], BytesIO(raw or b''))
        self.assertNotIn('private', out.getvalue())
        result = json.loads(out.getvalue())
        self.assertFalse(result['retryAllowed'])
        self.assertEqual(result['cloudOutcome'], 'UNKNOWN')
        self.assertEqual(result['cleanup'], 'UNVERIFIED')
        self.assertEqual(result['registryDigest'], 'UNVERIFIED')
        self.assertEqual(result['release'], 'DISABLED')
        return code, result['savedObservation']

    def test_without_response(self):
        self.assertEqual(self.run_cli(), (0, 'NOT_SUPPLIED'))

    def test_preview_uses_the_recorded_window_without_io_or_worker(self):
        out = StringIO()
        with patch.object(inspector, 'local_case', return_value=self.case), \
                patch.object(inspector, 'inventory', return_value=self.calls), \
                patch.object(self.worker.Build, '__init__', side_effect=AssertionError), \
                patch('socket.socket', side_effect=AssertionError), redirect_stdout(out):
            self.assertEqual(inspector.main(['--preview-query'], None), 0)
        result = json.loads(out.getvalue())
        self.assertEqual(result['preview'], dict(method='GET', requestsSent=0,
            url=inspector.cloud.history_query(self.case.plan['operationId'], 1798636738, 1798639438)))
        self.assertEqual(result['cloudOutcome'], 'UNKNOWN')
        self.assertFalse(result['retryAllowed'])
        self.assertEqual(result['release'], 'DISABLED')

    def test_error_is_neither_an_empty_page_nor_a_failed_build(self):
        for status in (400, 403, 429, 500):
            raw = json.dumps({'error': {'code': status, 'message': 'private'}}).encode()
            self.assertEqual(self.run_cli(raw), (2, dict(identity='API_ERROR', httpStatus=status,
                                                        status='UNKNOWN', failedStep='UNKNOWN')))
        for value in ({}, {'builds': []}, {'builds': [], 'nextPageToken': ''}):
            self.assertEqual(self.run_cli(json.dumps(value).encode()),
                             (2, dict(identity='NO_ROWS', status='UNKNOWN', failedStep='UNKNOWN')))

    def test_error_mixed_with_a_build_cannot_supply_status(self):
        for value in (dict(build(), error={'code': 400}), dict(error={'code': 400}, builds=[build()]),
                      dict(error={'code': 'private'}), dict(builds=[], nextPageToken='private')):
            code, saved = self.run_cli(json.dumps(value).encode())
            self.assertEqual(code, 2)
            self.assertNotIn(saved['identity'], ('MATCH', 'API_ERROR', 'NO_ROWS'))
            self.assertEqual(saved['status'], 'UNKNOWN')

    def test_fields_recognized_on_primary_and_recovery(self):
        row = build()
        row.update(artifacts={'images':row['images']}, statusDetail='private')
        row['options']['pool'] = {}
        for value in (row, operation(row), dict(builds=[row])):
            code, saved = self.run_cli(json.dumps(value).encode())
            self.assertEqual(code, 0)
            if 'metadata' in value:
                self.assertEqual(saved.pop('submitName'), 'ACCEPTED')
            self.assertEqual(saved, dict(identity='MATCH', status='FAILURE', failedStep='PUSH',
                generationReservations='MATCH', primaryReader='ACCEPTED_FIELDS', closeoutReader='ACCEPTED_FIELDS'))

    def test_operation_name_checked_separately_before_recording_id(self):
        payload = operation(build())
        payload['name'] += '.123='
        code, saved = self.run_cli(json.dumps(payload).encode())
        self.assertEqual(code, 0)
        self.assertEqual(saved['primaryReader'], 'ACCEPTED_FIELDS')
        self.assertEqual(saved['submitName'], 'BUILD_OPERATION_NAME')
        self.assertEqual(saved['closeoutReader'], 'ACCEPTED_FIELDS')

    def test_step_option_exposes_blind_spot_without_concealing_failed_push(self):
        row = build()
        row['steps'][1]['automapSubstitutions'] = False
        raw = json.dumps(row).encode()
        before = deepcopy(self.case.plan)
        code, saved = self.run_cli(raw)
        self.assertEqual(code, 0)
        self.assertEqual(saved['failedStep'], 'PUSH')
        self.assertEqual(saved['primaryReader'], 'BUILD_STEPS')
        self.assertEqual(saved['closeoutReader'], 'BUILD_STEPS')
        self.assertEqual((code, saved), self.run_cli(raw))
        self.assertEqual(self.case.plan, before)

    def test_independent_closeout_has_distinct_cutoff(self):
        row = build()
        row['createTime'] = '2026-12-30T14:02:29Z'
        code, saved = self.run_cli(json.dumps(row).encode())
        self.assertEqual(code, 0)
        self.assertEqual(saved['primaryReader'], 'BUILD_CREATE_TIME')
        self.assertEqual(saved['closeoutReader'], 'ACCEPTED_FIELDS')

    def test_generation_related_reservations_are_all_required(self):
        raw = json.dumps(build()).encode()
        for i in range(3):
            calls = self.calls.copy()
            calls[i] = '0'*64
            code, saved = self.run_cli(raw, calls)
            self.assertEqual(code, 2)
            self.assertEqual(saved['generationReservations'], 'MISMATCH')
            self.assertEqual(saved['status'], 'UNKNOWN')
            self.assertNotIn('primaryReader', saved)
        code, saved = self.run_cli(raw, missing=True)
        self.assertEqual(code, 2)
        self.assertEqual(saved['generationReservations'], 'UNAVAILABLE')
        self.assertEqual(saved['failedStep'], 'UNKNOWN')

    def test_no_echo_or_ambiguous_selection(self):
        for raw, category in ((b'{"id":"private","id":"two"}', 'JSON_INVALID'),
                              (b'{"builds":[]}', 'NO_ROWS'),
                              (b'{"builds":[{"secret":"private"}],"nextPageToken":"private"}', 'AMBIGUOUS_LIST'),
                              (b'private'*20000, 'JSON_SIZE'),
                              (b'{"id":NaN}', 'JSON_INVALID')):
            code, saved = self.run_cli(raw)
            self.assertEqual(code, 2)
            self.assertEqual(saved['identity'], category)

    def test_successful_observation_never_adopts_an_image(self):
        row = build()
        row.update(status='SUCCESS', logUrl='private')
        row['steps'][1].update(status='SUCCESS', exitCode=0)
        code, saved = self.run_cli(json.dumps(row).encode())
        self.assertEqual(code, 0)
        self.assertEqual(saved['status'], 'SUCCESS')

    def test_other_attempt_fails_before_decoder(self):
        row = build()
        row['tags'] = ['private']
        code, saved = self.run_cli(json.dumps(row).encode())
        self.assertEqual(code, 2)
        self.assertEqual(saved['identity'], 'TARGET_MISMATCH')
        self.assertNotIn('primaryReader', saved)
