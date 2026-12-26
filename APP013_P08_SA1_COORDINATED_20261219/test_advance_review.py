"""Check only the static packet and isolated, disposable rehearsal."""
import copy
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import advance_review as review
import handoff_worker


class AdvanceTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads(review.PACKET.read_bytes())
        self.samples = json.loads(review.EVIDENCE.read_bytes())

    def test_no_live_mode(self):
        with patch.object(review,'single') as run:
            for args in ([], ['--execute'], ['--check','receipt'], ['--rehearse','--live']):
                with self.assertRaisesRegex(ValueError,'ARGUMENTS'):
                    review.main(args)
            run.assert_not_called()

    def test_source_review_and_empty_authority(self):
        self.assertEqual(review.encoded(review.load_static()),review.PACKET.read_bytes())
        self.assertEqual(len(self.packet['pending']),11)
        self.assertEqual(set(self.packet['pending'].values()),{None})
        self.assertEqual(self.packet['approvedSpendUsd'],0)
        self.assertEqual(self.packet['proposedBuildAllowanceUsd'],1)
        self.assertEqual(len(self.packet['renewalSources']['replacements']),4)
        self.assertEqual(len(self.packet['buildDependencies']['replacements']),2)
        self.assertEqual(self.packet['archive']['fileCount'],417)
        self.assertEqual(self.packet['request']['submissions'],1)
        self.assertEqual(self.packet['request']['retries'],0)
        self.assertEqual(sum(map(len,self.packet['ownerPermissions'].values())),21)
        self.assertEqual(self.samples['providerCalls'],0)
        self.assertIsNone(self.samples['liveMeasurements'])

    def test_modified_packet_prevents_proof(self):
        with tempfile.TemporaryDirectory() as folder:
            altered = Path(folder)/'changed.json'
            altered.write_bytes(review.encoded(dict(self.packet,candidateSource='0'*40)))
            with patch.object(review,'PACKET',altered), patch.object(review,'prepare_archive') as prepare:
                with self.assertRaisesRegex(ValueError,'STATIC_DRIFT'):
                    review.single()
                prepare.assert_not_called()

    def test_no_bound_fields(self):
        for key,form in self.packet['forms'].items():
            self.assertIsNone(form['decision'])
            self.assertEqual(set(form['required'].values()),{None})
            for path in ['decision','owner','window','operation','session','extra']:
                p = copy.deepcopy(self.packet)
                changed = p['forms'][key]
                (changed if path=='decision' else changed['required'])[path] = 'untrusted'
                with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError,'BOUND'):
                    review.persist(Path(folder),p)

    def test_no_partial_persistence_success(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(review.os,'fsync',side_effect=OSError()), self.assertRaises(OSError):
                review.persist(Path(folder),self.packet)
            with self.assertRaises(FileExistsError):
                review.persist(Path(folder),self.packet)
        self.assertFalse(Path(folder).exists())

    def test_concurrent_writers_exclude_one_another(self):
        with tempfile.TemporaryDirectory() as folder:
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(review.persist,Path(folder),self.packet) for _ in range(2)]
            self.assertEqual(sum(isinstance(f.exception(),FileExistsError) for f in futures),1)
            self.assertEqual(sum(f.exception() is None for f in futures),1)
            self.assertEqual(len(list(Path(folder).iterdir())),5)

    def test_history_is_consistent_and_non_authorizing(self):
        samples = self.samples['iterations']
        self.assertEqual(review.encoded(review.summarize(samples)),review.EVIDENCE.read_bytes())
        self.assertEqual(self.samples['stressStop'],'BUILD_DEADLINE_workEnd')
        self.assertEqual(self.samples['extraWholeSecondsAtLastEntry']['workEnd'],-40)
        self.assertIs(self.samples['externalActionAuthorized'],False)
        with self.assertRaisesRegex(ValueError,'REPETITION'):
            review.summarize([samples[0]]*3)

    def test_untrusted_outcome_time_or_cleanup(self):
        for change in [
                lambda r:r.update(outerRootAbsent=False),
                lambda r:r.update(totalNs=True),
                lambda r:r['cases'][0]['localNs'].update(buildPurge=0),
                lambda r:r['cases'].reverse(),
                lambda r:r['cases'].pop(),
                lambda r:r['cases'][1].update(forwardPolls=163),
                lambda r:r['cases'][2].update(simulatedSubmissions=1),
                lambda r:r['cases'][3].update(residuals=1),
                lambda r:r['cases'][4].update(proofRootsAbsent=False),
                lambda r:r['cases'][5].update(proofStatus='BUILT')]:
            row = copy.deepcopy(self.samples['iterations'][0])
            change(row)
            with self.assertRaises(ValueError):
                review.validate_run(row)

    def test_worker_prohibits_provider_paths(self):
        for name,args in [('socket.connect',()),('subprocess.Popen',()),('sqlite3.connect',()),
                          ('open',('/fixture/.config/credentials.db',))]:
            with self.assertRaises(RuntimeError):
                handoff_worker.deny(name,args)

    def test_replay_and_cleanup(self):
        row = review.single()
        review.validate_run(row)
        self.assertTrue(all(c['lateAndReplayRejected'] and c['proofRootsAbsent'] for c in row['cases']))
        self.assertTrue(row['outerRootAbsent'])


if __name__ == '__main__':
    unittest.main()
