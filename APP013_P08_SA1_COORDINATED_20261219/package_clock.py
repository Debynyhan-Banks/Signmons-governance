"""Local package worker watchdog. No credential, provider, shell or live mode."""
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time

import first_run_timing as rule
from review_controls import digest, need

WORKER = Path(__file__).resolve().with_name('package_worker.py')
BUDGETS = '18a246e9077c92f731cc947ceb5b58a63e88bceb684b2a4904be6bd8261e44ac'
NS = 1_000_000_000
# Keep later cleanup allocations intact when checking a phase's remaining horizon.
CHAINS = (
    ('credentialRecord','credentialPublish','credentialPurge'),
    ('renewalResponse','renewalRecord','renewalPublish','renewalPrechecks',
     'renewalWriteResponse','renewalVerification','renewalPurge'),
    ('qualificationResponse','qualificationRecord','qualificationPublish',
     'qualificationWork','qualificationCleanup','qualificationPurge'),
    ('policyReview','buildResponse','buildRecord','buildPublish','buildSubmission',
     'buildObservation','buildCleanup','independentCleanup','buildPurge'),
)
CLEANUP = {'credentialPurge','renewalPurge','qualificationCleanup','qualificationPurge',
           'buildCleanup','independentCleanup','buildPurge'}


class Deadline:
    """Single-use phase clock. A supplied horizon includes subsequent cleanup."""

    def __init__(self, field, *, remaining_seconds=None, cap_seconds=None):
        self.origin = self.last = (time.time_ns(), time.monotonic_ns())
        need(digest(rule.LIMITS)==BUDGETS and type(field) is str and field in rule.LIMITS, 'BUDGET')
        chain = next(row for row in CHAINS if field in row)
        self.reserve_seconds = sum(rule.LIMITS[k] for k in chain[chain.index(field)+1:] if k in CLEANUP)
        limit = rule.LIMITS[field]
        if cap_seconds is not None:
            need(type(cap_seconds) is int and cap_seconds>0, 'CAP')
            limit = min(limit, cap_seconds)
        if remaining_seconds is not None:
            need(type(remaining_seconds) is int and remaining_seconds>0, 'HORIZON')
            limit = min(limit, remaining_seconds-self.reserve_seconds)
        if limit<=0:
            raise TimeoutError('CLEANUP_RESERVED')
        self.limit_ns = limit*NS
        self.stopped = False

    def _check(self, completing):
        need(not self.stopped, 'STOPPED')
        self.stopped = True
        now = time.time_ns(), time.monotonic_ns()
        need(all(value>=prev for value,prev in zip(now,self.last)), 'CLOCK_BACKWARD')
        wall,mono = (value-origin for value,origin in zip(now,self.origin))
        need(abs(wall-mono)<=2*NS, 'CLOCK_DRIFT')
        elapsed = max(wall,mono)
        if elapsed>self.limit_ns or (not completing and elapsed==self.limit_ns):
            raise TimeoutError('TIMEOUT')
        self.last = now
        self.stopped = completing
        return elapsed

    def remaining(self):
        return (self.limit_ns-self._check(False))/NS

    def finish(self):
        return self._check(True)


def _stop(child):
    # Own only this new process group. A waiting descendant can hold the pipes.
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(child.pid,sig)
        except ProcessLookupError:
            break
    child.wait()


def run_bounded(argv, *, seconds, cwd, input=None):
    """Supervise one reviewed offline child. Bytes stay in pipes, never in argv."""
    need(type(argv) in (list,tuple) and len(argv)==5 and all(type(x) is str for x in argv), 'COMMAND')
    command = tuple(argv)
    need(command[:3]==(sys.executable,'-IB',str(WORKER)) and command[3] in ('save','recover')
         and re.fullmatch('[0-9a-f]{64}',command[4]) and command[4]!='0'*64, 'COMMAND')
    need(type(seconds) is int and 0<seconds<=rule.LIMITS['buildPurge'], 'SECONDS')
    need(input is None or type(input) is bytes, 'INPUT')
    field = 'buildObservation' if command[3]=='save' else 'independentCleanup'
    timer = Deadline(field,cap_seconds=seconds)
    need(isinstance(cwd,Path) and cwd.name=='signmons-continuous-candidate'
         and cwd.parent.name.startswith('signmons-candidate-') and cwd.resolve(strict=True)==cwd
         and not any(os.path.lexists(p/'.git') for p in (cwd,*cwd.parents)), 'PRIVATE_PATH')
    for path in (cwd.parent,cwd):
        info = path.lstat()
        need(stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode)==0o700
             and info.st_uid==os.getuid(), 'PRIVATE_MODE')
    script = WORKER.lstat()
    need(stat.S_ISREG(script.st_mode) and script.st_nlink==1 and WORKER.resolve()==WORKER, 'SCRIPT')
    timer.remaining()
    with subprocess.Popen(command,cwd=cwd,env=dict(PATH='/usr/bin:/bin',HOME=str(cwd),TMPDIR=str(cwd)),
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True) as child:
        try:
            while True:
                try:
                    out,err = child.communicate(input,timeout=min(0.05,timer.remaining()))
                    break
                except subprocess.TimeoutExpired:
                    # communicate resumes unfinished input and output on the next call.
                    input = None
            timer.finish()
            return subprocess.CompletedProcess(command,child.returncode,out,err)
        except BaseException:
            if child.returncode is None:
                _stop(child)
            raise
