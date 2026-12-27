"""Controlled local fixtures, no executable input from the caller."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __name__ == '__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import package_clock as clock


class DeadlineTests(unittest.TestCase):
    def test_all_caps_and_exact_finish(self):
        for field,limit in clock.rule.LIMITS.items():
            with self.subTest(field=field), patch.object(clock.time,'time_ns',return_value=0) as wall, \
                    patch.object(clock.time,'monotonic_ns',return_value=0) as mono:
                pending,complete = clock.Deadline(field),clock.Deadline(field)
                wall.return_value = mono.return_value = limit*clock.NS
                self.assertEqual(complete.finish(),limit*clock.NS)
                with self.assertRaises(TimeoutError):
                    pending.remaining()
                for timer in (pending,complete):
                    with self.assertRaisesRegex(ValueError,'STOPPED'):
                        timer.finish()

    def test_cleanup_horizon(self):
        for field,reserve in (('qualificationWork',180),('buildSubmission',780),('buildObservation',780),
                              ('buildCleanup',420),('independentCleanup',60)):
            with self.assertRaisesRegex(TimeoutError,'CLEANUP_RESERVED'):
                clock.Deadline(field,remaining_seconds=reserve)
            timer = clock.Deadline(field,remaining_seconds=reserve+1)
            self.assertEqual(timer.reserve_seconds,reserve)
            self.assertTrue(0<timer.remaining()<=1)
        with self.assertRaisesRegex(ValueError,'HORIZON'):
            clock.Deadline('buildPurge',remaining_seconds=True)

    def test_reversal_drift_and_overrun_latch(self):
        for wall,mono,message in ((-1,0,'CLOCK_BACKWARD'),(0,-1,'CLOCK_BACKWARD'),
                                  (2*clock.NS+1,0,'CLOCK_DRIFT'),(0,2*clock.NS+1,'CLOCK_DRIFT'),
                                  (clock.NS+1,clock.NS,'TIMEOUT'),(clock.NS,clock.NS+1,'TIMEOUT')):
            with patch.object(clock.time,'time_ns',side_effect=[0,wall]), \
                    patch.object(clock.time,'monotonic_ns',side_effect=[0,mono]):
                timer = clock.Deadline('buildCleanup',cap_seconds=1)
                with self.assertRaisesRegex((ValueError,TimeoutError),message):
                    timer.finish()
                with self.assertRaisesRegex(ValueError,'STOPPED'):
                    timer.remaining()


class ChildTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(prefix='signmons-candidate-')
        self.addCleanup(folder.cleanup)
        parent = Path(folder.name).resolve()
        self.cwd = parent/'signmons-continuous-candidate'
        self.cwd.mkdir(mode=0o700)
        self.worker = parent/'package_worker.py'
        self.worker.write_text("""import os,signal,sys,time
assert sys.flags.isolated and sys.dont_write_bytecode
assert os.environ['HOME']==os.getcwd()
signal.signal(signal.SIGTERM,signal.SIG_IGN)
if sys.argv[1]=='save':
    time.sleep(20)
time.sleep(0.12)
raw = sys.stdin.buffer.read()
sys.stdout.buffer.write(raw)
sys.stderr.buffer.write(b'test')
sys.exit(7)
""")
        self.enterContext(patch.object(clock,'WORKER',self.worker))
        self.argv = [sys.executable,'-IB',str(self.worker),'recover','a'*64]

    def test_completed_and_partial_pipe_input(self):
        data = b'fixture'*100000
        result = clock.run_bounded(self.argv,seconds=4,cwd=self.cwd,input=data)
        self.assertEqual((result.returncode,result.stderr,result.stdout),(7,b'test',data))

    def test_timeout_reaps_uncooperative_child(self):
        self.argv[3] = 'save'
        children = []
        original = subprocess.Popen
        def spawn(*args,**kwargs):
            children.append(original(*args,**kwargs))
            return children[-1]
        with patch.object(subprocess,'Popen',side_effect=spawn), self.assertRaises(TimeoutError):
            clock.run_bounded(self.argv,seconds=1,cwd=self.cwd)
        self.assertEqual(len(children),1)
        self.assertLess(children[0].returncode,0)

    def test_refuse_unreviewed_command_and_limit(self):
        with patch.object(subprocess,'Popen',side_effect=AssertionError):
            for i,bad in enumerate(('/bin/sh','-c','elsewhere.py','live','bad')):
                args = self.argv.copy()
                args[i] = bad
                with self.assertRaisesRegex(ValueError,'COMMAND'):
                    clock.run_bounded(args,seconds=1,cwd=self.cwd)
            for seconds in (False,1.5,0,-1,61):
                with self.assertRaisesRegex(ValueError,'SECONDS'):
                    clock.run_bounded(self.argv,seconds=seconds,cwd=self.cwd)
            self.cwd.chmod(0o755)
            with self.assertRaisesRegex(ValueError,'PRIVATE_MODE'):
                clock.run_bounded(self.argv,seconds=1,cwd=self.cwd)


if __name__ == '__main__':
    unittest.main()
