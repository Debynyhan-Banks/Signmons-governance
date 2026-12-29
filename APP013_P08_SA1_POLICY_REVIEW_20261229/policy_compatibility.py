"""Verify the one sanitized observation against the reviewed, unbound Build plan."""
from hashlib import sha256
import json
from pathlib import Path

import policy_explanation as reader
from review_controls import digest, need

GOVERNANCE = 'e016cc3ad5ba5087533eee30492b75ce3e5ad6c9'
BACKEND = 'b7de13f471cc29345c73099e04a5090222bcdbfe'
EVIDENCE_SHA256 = '9268a32cc5608d376afbdba1afd90d7dc1ca4ebb128cafb74c00364b0985260e'
# planner_results.json pins both unbound requests and the staged manifest.
REVIEW = '6d8d43c5b9e6d8c474cac40f1e86e007145449db655780d2711cb1bd139a0954'


def verify(raw: bytes, inputs) -> dict:
    """Compare saved evidence only. No current access, qualification or grant is inferred."""
    need(type(raw) is bytes and sha256(raw).hexdigest()==EVIDENCE_SHA256, 'COMPATIBILITY_RECORD')
    data = json.loads(raw)
    try:
        plans, review = inputs[:2]
        pair = plans['BUILD']
        build, cleanup = pair['forward'], pair['cleanup']
        qualify = plans['BUILD_QUALIFY']['forward']
        source = Path(__file__).resolve().with_name('policy_explanation.py')
        need(data['governanceCommit']==GOVERNANCE and data['backendCommit']==BACKEND
             and data['kind']=='COMPATIBILITY_ONLY' and data['externalActionAuthorized'] is False
             and data['endpoint']=='https://policytroubleshooter.googleapis.com/v3beta/iam:troubleshoot'
             and Path(reader.__file__).resolve()==source and digest(source.read_bytes())==data['readerSha256']
             and digest(reader.FIELDS.encode())==data['fieldsSha256'], 'COMPATIBILITY_SOURCE')
        need(reader.TARGET==dict(principal=data['principal'], fullResourceName=data['resource'],
                                 permission=data['permission'])
             and build['principal']=='serviceAccount:'+data['principal']
             and build['nativeInputs']['resources']['projectNumberSha256']==reader.PROJECT_PIN,
             'COMPATIBILITY_TARGET')
        need(digest(review['reviews'])==review['reviewSha256']==REVIEW
             and digest(pair)==review['reviews']['BUILD']['requestSha256']
             and digest(plans['BUILD_QUALIFY'])==build['qualificationPlanSha256']
             and build['ownerPermissions']==qualify['ownerPermissions'], 'COMPATIBILITY_PLAN')
        # The pinned build.py quota_role_stamp requires exactly this one permission.
        # project_edit limits this role to [start, purgeEnd) and removes its binding.
        timing = qualify['timing']
        need(data['permission']=='serviceusage.services.use'
             and build['roles']['conditionalProject']=='projects/signmons/roles/SignmonsBuildQuotaUse'
             and timing['buildAnchor']+build['offsets']['purgeEnd']==timing['targetHorizon']==6900
             and cleanup['requireIndependentReadback'] is cleanup['requireGrantsAbsent'] is True
             and build['decision'] is None and build['externalActionAuthorized'] is False,
             'COMPATIBILITY_QUOTA')
    except (KeyError, IndexError, TypeError, AttributeError, OSError, OverflowError, RecursionError):
        raise ValueError('COMPATIBILITY_INPUT') from None
    return data
