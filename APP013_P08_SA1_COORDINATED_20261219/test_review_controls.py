"""Offline SA1 control checks. Use SIGNMONS_BACKEND_REPO for a non-sibling checkout."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_controls as c


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = Path(os.environ.get('SIGNMONS_BACKEND_REPO', c.HERE.parents[1] / 'backend')).resolve()
        path = cls.backend / c.APP / 'p08-sa1-diagnostic-review-20261225/review.json'
        cls.changes = json.loads(path.read_bytes())['candidateSha256']

    def test_unchanged_authority_and_exact_impact(self):
        report = c.check(self.backend, self.changes)
        self.assertFalse(report['externalActionAuthorized'])
        self.assertFalse(report['cleanupAuthorityVerified'])
        self.assertFalse(report['historicalApprovalReusable'])
        self.assertFalse(report['sdk']['installedFilesVerified'])
        self.assertEqual(report['sdk']['distinctPins'], 1330)
        self.assertEqual(report['approvedSpendUsd'], 0)
        self.assertEqual(report['release'], 'DISABLED')
        self.assertEqual(report['pendingBuildFields'], 11)
        self.assertEqual(report['priorSessionLocks'], 11)
        self.assertEqual(report['priorRenewalLocks'], 31)
        self.assertEqual(report['renewalPinsToReview'], sorted(k for k in self.changes if k.startswith(c.SA1)))
        self.assertEqual(len(report['buildDependenciesToReview']), 2)

    def test_missing_replaced_or_expanded_projection(self):
        changed = dict(self.changes)
        path = c.SA1 + 'contract.py'
        del changed[path]
        for proposal in (changed, {**changed, path: '0' * 64},
                         {**changed, c.SA1 + 'release-binding.json': '1' * 64}):
            with self.assertRaisesRegex(ValueError, 'PROJECTION'):
                c.check(self.backend, proposal)

    def test_sdk_conflict_traversal_and_inventory_drift(self):
        name = '/opt/homebrew/test'
        sdk = dict(files={name: '1' * 64})
        for other in ({name: '2' * 64}, {name + '/../outside': '1' * 64}, {'/other': '1' * 64}):
            with self.assertRaisesRegex(ValueError, 'SDK_LOCK'):
                c._sdk({}, other, sdk, {})
        with self.assertRaisesRegex(ValueError, 'SDK_REVIEW'):
            c._sdk({}, {}, sdk, {'BUILD': dict(sdkFiles=1, sdkSha256='0' * 64)})

    def test_decision_spend_cleanup_and_binding_rejected(self):
        for index, field, value in [
                (0, 'decision', 'approved'), (1, 'approvedSpendUsd', 1), (1, 'approvedSpendUsd', False),
                (1, 'cleanupReserve', dict(cache=1, cli=11, https=28)), (2, 'release', 'PREPARED'),
                (3, 'reservation', 'bound'), (4, 'externalActionAuthorized', True)]:
            records = [json.loads((c.HERE / n).read_bytes()) for n in (
                'TR78_REVIEW.json', 'build_package.json', 'qualification_terms.json',
                'qualification_session.json', '../' + c.R11 + 'EXECUTION_PACKAGE_20261221.json')]
            records[index][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                c._hold(*records)

    def test_stale_session_and_source_substitution(self):
        with patch.object(c.os.path, 'lexists', return_value=True):
            with self.assertRaisesRegex(ValueError, 'PRIOR_RESERVATION'):
                c.check(self.backend, self.changes)
        real = c._reader
        for target in (c.SA1 + 'release-binding.json', c.HERE.name + '/on_demand_78.py'):
            def substitute(root, revision):
                read = real(root, revision)
                return lambda name: b'{}' if name == target else read(name)
            with patch.object(c, '_reader', substitute):
                with self.assertRaisesRegex(ValueError, 'RENEWAL_SOURCE|PLANNER'):
                    c.check(self.backend, self.changes)

    def test_missing_root_then_parallel_clean_repeat(self):
        with self.assertRaises(ValueError):
            c.check(self.backend / 'package.json', self.changes)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: c.check(self.backend, self.changes), range(2)))
        self.assertEqual(results[0], results[1])


if __name__ == '__main__':
    unittest.main()
