"""Independent wire examples. Never import a worker or credential source."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_build_observation import history_query, observe, select_build

OP = '5b6445ab-4fa1-4d85-9a3d-03923a0ae503'
BUILDER = 'gcr.io/cloud-builders/docker@sha256:0141d23845dcca94e67dad1edc3dab4feed7f880e55d10e5acf93545c5889fb0'
START, END = 1798636738, 1798639348
API = 'type.googleapis.com/google.devtools.cloudbuild.v1.'
TAG = 'sa1-5b6445ab4fa14d859a3d03923a0ae503'
IMAGE = 'us-east5-docker.pkg.dev/signmons/signmons/signmons-calldesk-backend:'+TAG
ID = '87654321-1234-4abc-8123-123456789abc'


def build():
    return dict(id=ID, projectId='signmons', name='projects/signmons/locations/global/builds/'+ID,
        createTime='2026-12-30T13:26:59.123456789Z', status='FAILURE',
        tags=[TAG], images=[IMAGE], timeout='1200s', queueTtl='120s',
        source=dict(storageSource=dict(bucket='signmons_cloudbuild', generation='123456789',
            object='source/sa1-5b6445ab-4fa1-4d85-9a3d-03923a0ae503.tar.gz')),
        serviceAccount='projects/signmons/serviceAccounts/signmons-build@signmons.iam.gserviceaccount.com',
        options=dict(logging='CLOUD_LOGGING_ONLY', machineType='E2_STANDARD_2'),
        steps=[dict(name=BUILDER,args=['build','-t',IMAGE,'.'],status='SUCCESS'),
               dict(name=BUILDER,args=['push',IMAGE],status='FAILURE',exitCode=1)])


def operation(row):
    payload = dict(name='projects/signmons/locations/global/operations/abc123',
                   metadata={'@type':API+'BuildOperationMetadata','build':row})
    if row['status'] == 'FAILURE':
        payload.update(done=True, error={'code':13})
    return payload


def report(payload):
    return observe(select_build(payload), OP, BUILDER, START, END)


class HistoryQuery(unittest.TestCase):
    def test_exact_history_query(self):
        url = history_query(OP, START, 1798639438)
        self.assertEqual(url, 'https://cloudbuild.googleapis.com/v1/projects/signmons/locations/global/builds'
                         '?projectId=signmons&pageSize=2&filter=tags%3D%22sa1-5b6445ab4fa14d859a3d03923a0ae503%22'
                         '+AND+create_time%3E%3D%222026-12-30T13%3A18%3A58Z%22'
                         '+AND+create_time%3C%3D%222026-12-30T14%3A03%3A58Z%22')
        self.assertEqual(parse_qsl(urlsplit(url).query, strict_parsing=True), [
            ('projectId', 'signmons'), ('pageSize', '2'),
            ('filter', f'tags="{TAG}" AND create_time>="2026-12-30T13:18:58Z"'
                       ' AND create_time<="2026-12-30T14:03:58Z"')])

    def test_scope_drift_including_primary_deadline(self):
        for args in ((ID, START, 1798639438), (TAG, START, 1798639438), (OP, START, END),
                     (OP, START-1, 1798639438), (OP, START, 1798639439), (OP, START, START),
                     (OP, float(START), 1798639438), (OP, START, 1798639438.0), (OP, True, False)):
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, '^HISTORY_SCOPE$'):
                history_query(*args)

    def test_response_uses_separate_json_field(self):
        row = build()
        self.assertEqual(report(row)['identity'], 'MATCH')
        row['create_time'] = row.pop('createTime')
        self.assertEqual(report(row)['identity'], 'TIME_MISMATCH')


class Observation(unittest.TestCase):
    def test_direct_list_and_operation(self):
        row = build()
        for payload in (row, dict(builds=[row],nextPageToken=''), operation(row),
                        dict(operation(row),done=True,error={'code':13,'message':'private'})):
            before = deepcopy(payload)
            self.assertEqual(report(payload),dict(identity='MATCH',status='FAILURE',failedStep='PUSH'))
            self.assertEqual(payload,before)

    def test_unknown_response_fields_do_not_hide_provider_result(self):
        row = build()
        row['steps'][1]['futureDetail'] = 'private'
        row['options']['pool'] = {}
        row['artifacts'] = dict(images=[IMAGE])
        self.assertEqual(report(row),dict(identity='MATCH',status='FAILURE',failedStep='PUSH'))
        row.update(status='private')
        self.assertEqual(report(row),dict(identity='MATCH',status='UNKNOWN',failedStep='UNKNOWN'))

    def test_operation_identity_agreement(self):
        row = build()
        row.update(status='SUCCESS')
        row['steps'][1].update(status='SUCCESS',exitCode=0)
        payload = dict(operation(row), done=True,response={'@type':API+'Build',**deepcopy(row)})
        self.assertEqual(report(payload),dict(identity='MATCH',status='SUCCESS',failedStep='NONE'))
        payload['response']['id'] = OP
        with self.assertRaisesRegex(ValueError,'^CONFLICTING_RESULT$'):
            report(payload)

    def test_reject_malformed_mixed_ambiguous_or_foreign_envelopes(self):
        row = build()
        op = operation(row)
        for payload in (None, [], {}, {'builds':[]}, {'builds':[row,row]}, {'builds':[row],'nextPageToken':'private'},
                        dict(op,builds=[row]), dict(op,metadata={'build':row}), dict(op,done=False),
                        dict(op,name='projects/other/locations/global/operations/x'), dict(op,error={}),
                        dict(op,done=True,error={'code':1},response={}),dict(row,response=row),
                        {'builds':[op]}, dict(op,metadata=None)):
            with self.assertRaisesRegex(ValueError,'^[A-Z_]+$'):
                report(payload)

    def test_foreign_requests_never_export_status(self):
        for key, value in (('id',OP), ('id',None), ('name','projects/signmons/locations/us/builds/'+ID),
                           ('name','projects/123/locations/global/builds/'+ID), ('location','us-east5'),
                           ('projectId','foreign'), ('serviceAccount','other'), ('tags',[TAG,'other']),
                           ('images',[]), ('steps',[None,None]), ('source',None), ('createTime','private')):
            self.assertEqual(report(dict(build(), **{key:value}))['status'],'UNKNOWN')
        for key,value in (('bucket','other'), ('object','other'), ('generation','0'), ('generation',1),
                          ('generation','01'), ('generation','123 private')):
            row = build()
            row['source']['storageSource'][key] = value
            self.assertEqual(report(row)['identity'],'SOURCE_MISMATCH')
        for key,value in (('name','other'),('args',['push','other'])):
            row = build()
            row['steps'][1][key] = value
            self.assertEqual(report(row)['identity'],'STEP_MISMATCH')

    def test_creation_interval_and_subsecond_cutoff(self):
        for time in ('13:18:58', '14:02:28.000000000'):
            self.assertEqual(report(dict(build(),createTime='2026-12-30T'+time+'Z'))['identity'],'MATCH')
        for time in ('13:18:57.999999999','14:02:28.000000001','13:70:00'):
            self.assertEqual(report(dict(build(),createTime='2026-12-30T'+time+'Z'))['identity'],'TIME_MISMATCH')

    def test_project_number_is_a_digest_of_a_json_string(self):
        row = build()
        row['name'] = 'projects/123/locations/global/builds/'+ID
        with patch('cloud_build_observation._PROJECT',sha256(b'"123"').hexdigest()):
            self.assertEqual(report(row)['identity'],'MATCH')
        with patch('cloud_build_observation._PROJECT',sha256(b'123').hexdigest()):
            self.assertEqual(report(row)['identity'],'RESOURCE_MISMATCH')

    def test_inconsistent_success_and_source_provenance(self):
        row = build()
        row.update(status='SUCCESS')
        for state in ('CANCELLED','TIMEOUT','WORKING','FAILURE','private',None):
            row['steps'][1].update(status=state,exitCode=0)
            self.assertEqual(report(row)['status'],'UNKNOWN')
        row['steps'][1].update(status='SUCCESS')
        with self.assertRaisesRegex(ValueError,'CONFLICTING_RESULT'):
            report(operation(row))
        payload = dict(operation(row), done=True,response={'@type':API+'Build',**deepcopy(row)})
        payload['response']['steps'][1]['exitCode'] = False
        with self.assertRaisesRegex(ValueError,'CONFLICTING_RESULT'):
            report(payload)
        row['sourceProvenance'] = dict(resolvedStorageSource=dict(row['source']['storageSource'],generation='321'))
        self.assertEqual(report(row)['identity'],'SOURCE_MISMATCH')

    def test_unfinished_operation_cannot_contain_terminal_build(self):
        for state in ('SUCCESS','FAILURE','INTERNAL_ERROR','CANCELLED','EXPIRED','TIMEOUT'):
            row = dict(build(), status=state)
            payload = operation(row)
            payload.pop('error', None)
            payload.pop('done', None)
            for version in (payload,dict(payload,done=False)):
                with self.assertRaisesRegex(ValueError,'CONFLICTING_RESULT'):
                    report(version)

    def test_build_can_still_be_working_while_pushing(self):
        row = dict(build(), status='WORKING')
        row['steps'][1].update(status='WORKING', exitCode=0)
        self.assertEqual(report(operation(row)), dict(identity='MATCH', status='WORKING', failedStep='UNKNOWN'))
        for state in ('QUEUED', 'PENDING'):
            self.assertEqual(report(dict(row, status=state))['status'], 'UNKNOWN')

    def test_active_build_rejects_failed_steps_and_nonzero_exit(self):
        for status in ('PENDING','QUEUED','WORKING'):
            row = dict(build(),status=status)
            for step in row['steps']:
                step.pop('status')
                step.pop('exitCode',None)
            self.assertEqual(report(operation(row))['status'],status)
            for state in ('FAILURE','CANCELLED','TIMEOUT','INTERNAL_ERROR','EXPIRED','SUCCESS'):
                row['steps'][0]['status'] = state
                expected = 'WORKING' if status == 'WORKING' and state == 'SUCCESS' else 'UNKNOWN'
                self.assertEqual(report(row)['status'],expected)
            row['steps'][0].pop('status')
            row['steps'][1]['exitCode'] = 1
            self.assertEqual(report(row)['status'],'UNKNOWN')

    def test_invalid_step_enum_and_absent_success_details(self):
        row = build()
        for state in ('invalid',None,[],True):
            row['steps'][1]['status'] = state
            self.assertEqual(report(row), dict(identity='MATCH',status='UNKNOWN',failedStep='UNKNOWN'))
        row.update(status='SUCCESS')
        for step in row['steps']:
            step.pop('status')
            step.pop('exitCode',None)
        self.assertEqual(report(row),dict(identity='MATCH',status='SUCCESS',failedStep='NONE'))

    def test_step_inference(self):
        row = build()
        row['steps'][0].update(status='FAILURE')
        self.assertEqual(report(row)['failedStep'],'UNKNOWN')
        row['steps'][1].pop('exitCode')
        row['steps'][1].pop('status')
        self.assertEqual(report(row)['failedStep'],'BUILD')
        row['steps'][0].update(status='SUCCESS',exitCode=True)
        self.assertEqual(report(row)['status'],'UNKNOWN')
        row['steps'][0].pop('exitCode')
        row['steps'][0].update(status='WORKING')
        row.update(status='WORKING')
        self.assertEqual(report(row), dict(identity='MATCH',status='WORKING',failedStep='UNKNOWN'))


if __name__ == '__main__':
    unittest.main()
