"""Synthetic v3beta projections only. No captured policy or account state."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy_explanation as p

WHEN = '2027-01-15T08:48:22Z'
PROJECT = '//cloudresourcemanager.googleapis.com/projects/signmons'
ABSENT = 'ALLOW_ACCESS_STATE_NOT_GRANTED'
PERMITS = 'DENY_ACCESS_STATE_NOT_DENIED'


def good(when=WHEN):
    """One visible project with a synthetic nonmatching binding."""
    binding = dict(allowAccessState=ABSENT, rolePermission='ROLE_PERMISSION_INCLUDED',
                   combinedMembership=dict(membership='MEMBERSHIP_NOT_MATCHED'))
    allow = dict(fullResourceName=PROJECT, relevance='HEURISTIC_RELEVANCE_HIGH',
                 allowAccessState=ABSENT, bindingExplanations=[binding])
    deny = dict(fullResourceName=PROJECT, relevance='HEURISTIC_RELEVANCE_NORMAL',
                denyAccessState=PERMITS, explainedPolicies=[])
    return dict(overallAccessState='CANNOT_ACCESS',
        accessTuple=dict(principal='signmons-build@signmons.iam.gserviceaccount.com',
                         fullResourceName=PROJECT, permission='serviceusage.services.use',
                         permissionFqdn='serviceusage.googleapis.com/services.use',
                         conditionContext=dict(request=dict(receiveTime=when))),
        allowPolicyExplanation=dict(allowAccessState=ABSENT, explainedPolicies=[allow]),
        denyPolicyExplanation=dict(denyAccessState=PERMITS, permissionDeniable=True, explainedResources=[deny]),
        pabPolicyExplanation=dict(principalAccessBoundaryAccessState='PAB_ACCESS_STATE_ALLOWED',
                                  explainedBindingsAndPolicies=[]))


def wire(value):
    return json.dumps(value, separators=(',', ':')).encode()


class Explanation(unittest.TestCase):
    def reject(self, value, when=WHEN):
        raw = wire(value) if type(value) is dict else value
        with self.assertRaisesRegex(ValueError, '^POLICY_EXPLANATION_UNCONFIRMED$') as ctx:
            p.parse(raw, when=when)
        self.assertIsNone(ctx.exception.__context__)

    def test_exact_projection_and_no_caller_mutation(self):
        value = good()
        target = value['accessTuple']
        self.assertEqual(p.TARGET, {k:target[k] for k in ('principal','permission','fullResourceName')})
        before = deepcopy(value)
        result = p.parse(wire(value), when=WHEN)
        self.assertEqual(result, dict(allow='MISSING', deny='PERMITS', boundary='PERMITS',
                                      visibility='COMPLETE_ALLOW_DENY_NO_CONFLICT'))
        result['allow'] = 'other'
        self.assertEqual(p.parse(wire(value), when=WHEN)['allow'], 'MISSING')
        self.assertEqual(value, before)
        self.assertNotRegex(p.FIELDS, r'(memberships|policy/|expression|message|role,|\*)')
        self.assertEqual(p.FIELDS.count('('),p.FIELDS.count(')'))
        self.assertIn('conditionContext/request/receiveTime',p.FIELDS)
        self.assertIn('principalAccessBoundaryAccessState',p.FIELDS)

    def test_explicit_not_enforced_without_boundary_rows_only(self):
        value = good()
        pab = value['pabPolicyExplanation']
        pab['principalAccessBoundaryAccessState'] = 'PAB_ACCESS_STATE_NOT_ENFORCED'
        del pab['explainedBindingsAndPolicies']
        del value['denyPolicyExplanation']['explainedResources'][0]['explainedPolicies']
        self.assertEqual(p.parse(wire(value), when=WHEN)['boundary'], 'PERMITS')
        pab['explainedBindingsAndPolicies'] = [dict(bindingAndPolicyAccessState='PAB_ACCESS_STATE_NOT_ENFORCED')]
        self.reject(value)

    def test_all_required_fields_and_no_extras(self):
        value = good()
        def walk(node):
            if type(node) is list:
                for item in node:
                    walk(item)
            elif type(node) is dict:
                for key, child in list(node.items()):
                    if child != []:
                        del node[key]
                        self.reject(value)
                        node[key] = child
                    walk(child)
                for key in ('errors', 'condition', 'policy', 'memberships', 'unexpected'):
                    node[key] = 'synthetic withheld'
                    self.reject(value)
                    del node[key]
        walk(value)

    def test_target_and_receive_time_must_agree_exactly(self):
        for key, bad in (('principal','serviceAccount:'+p.TARGET['principal']),
                         ('fullResourceName',PROJECT+'-other'), ('permission','serviceusage.services.get'),
                         ('permissionFqdn','serviceusage.googleapis.com/services.list')):
            value = good()
            value['accessTuple'][key] = bad
            self.reject(value)
        self.reject(good('2027-01-15T08:48:21Z'))
        for bad in (True, None, 1800000000, WHEN+' ', '2027-02-31T08:48:22Z', WHEN.replace('Z','+00:00')):
            self.reject(good(bad), bad)

    def test_redacted_errors_conflicts_and_incomplete_visibility_stop(self):
        for parent, key, values in [
            (None,'overallAccessState',['CAN_ACCESS','UNKNOWN_INFO','UNKNOWN_CONDITIONAL',
                                       'OVERALL_ACCESS_STATE_UNSPECIFIED']),
            ('allowPolicyExplanation','allowAccessState',['ALLOW_ACCESS_STATE_'+s for s in (
                'GRANTED','UNKNOWN_CONDITIONAL','UNKNOWN_INFO','UNSPECIFIED')]),
            ('denyPolicyExplanation','denyAccessState',['DENY_ACCESS_STATE_'+s for s in (
                'DENIED','UNKNOWN_CONDITIONAL','UNKNOWN_INFO','UNSPECIFIED')]),
            ('denyPolicyExplanation','permissionDeniable',[False,1]),
            ('pabPolicyExplanation','principalAccessBoundaryAccessState',['PAB_ACCESS_STATE_'+s for s in (
                'NOT_ALLOWED','UNSPECIFIED','UNKNOWN_INFO')]),
        ]:
            for bad in [*values, None, {}, [], 0, '']:
                value = good()
                (value[parent] if parent else value)[key] = bad
                self.reject(value)

    def test_nested_ambiguity_and_inconsistent_role_results(self):
        for parent, key, state in [('allowPolicyExplanation','explainedPolicies','allowAccessState'),
                                   ('denyPolicyExplanation','explainedResources','denyAccessState')]:
            value = good()
            row = value[parent][key][0]
            for rows in ([], [row, row], [dict(row, fullResourceName=PROJECT+'0')],
                         [dict(row, relevance='HEURISTIC_RELEVANCE_UNSPECIFIED')],
                         [dict(row, **{state:'UNKNOWN_INFO'})]):
                value[parent][key] = rows
                self.reject(value)
        value = good()
        row = value['allowPolicyExplanation']['explainedPolicies'][0]
        binding = row['bindingExplanations'][0]
        for update in (dict(allowAccessState='ALLOW_ACCESS_STATE_GRANTED'),
                       dict(conditionExplanation=dict(errors=[dict(code=3)])),
                       dict(conditionExplanation=dict(value=False)),
                       dict(rolePermission='ROLE_PERMISSION_UNKNOWN_INFO'),
                       dict(combinedMembership=dict(membership='MEMBERSHIP_UNKNOWN_INFO')),
                       dict(combinedMembership=dict(membership='MEMBERSHIP_MATCHED'))):
            row['bindingExplanations'] = [binding, dict(binding, **update)]
            self.reject(value)
        row['bindingExplanations'] = []
        self.reject(value)
        value = good()
        value['denyPolicyExplanation']['explainedResources'][0]['explainedPolicies'] = [
            dict(denyAccessState='DENY_ACCESS_STATE_DENIED')]
        self.reject(value)

    def test_duplicate_keys_invalid_encoding_and_oversize_never_echo(self):
        raw = wire(good())
        for bad in (raw+raw, raw.decode(), bytearray(raw), None, raw[:-1], b'\xff', b'null',
                    b'['*1200+b']'*1200, b' '*131072+raw, b'{"error":"private sentinel"}',
                    raw.replace(b'{"principal":', b'{"principal":"private sentinel","principal":'),
                    b'{"overallAccessState":"CAN_ACCESS",'+raw[1:]):
            self.reject(bad)


if __name__ == '__main__':
    unittest.main()
