"""Run one fixed scenario inside the disposable, provider-denied worker."""
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

import bound_operator as bound
import pending_clock
import restart_claim
from review_controls import SA1, need

# Distinct abrupt exit codes leave no ambiguity with an exception or signal.
CASES = {'complete':(None,0), 'observationInterrupt':('buildObservation',71),
         'cleanupInterrupt':('independentCleanup',72), 'observationExpiry':('buildObservation',73),
         'cleanupExpiry':('independentCleanup',74)}
LAUNCHED = ('qualificationWork','buildSubmission','buildObservation','buildCleanup','independentCleanup')


class Timeline(pending_clock.Timeline):
    def __call__(self,key,phase,offset):
        super().__call__(key,phase,offset)
        if phase=='begin' and key not in LAUNCHED:
            # Fields outside the launcher have only synthetic interval inputs.
            midpoint = sum(self.windows[key])*500
            self.sample(midpoint,midpoint)


def checkpoint(case,timeline,operation):
    key = timeline.pending
    need(key in LAUNCHED,'PENDING')
    wall = round((operation.clock()-bound.BASE)*1000)
    mono = round(operation.monotonic()*1000)
    timeline.sample(wall,mono)
    target,code = CASES[case]
    if target!=key or min(wall,mono)<=timeline.windows[key][0]*1000:
        return
    reason = 'INTERRUPTED'
    if case.endswith('Expiry'):
        # Inject a still-pending observation at the first forbidden instant.
        deadline = timeline.windows[key][1]*1000
        try:
            timeline.sample(deadline,deadline)
        except ValueError as exc:
            need(str(exc)==timeline.failure=='TIMEOUT','WRONG_STOP')
            reason = timeline.failure
        else:
            raise AssertionError('LATE_ACCEPTED')
    need(timeline.cleanup_required,'CLEANUP_LOST')
    print(json.dumps(dict(reason=reason,field=key,cleanupStillRequired=True)),flush=True)
    os._exit(code)


def run(root,case,header,archive):
    record,pins,packet,args,identity,windows = header
    sys.path.insert(0,str(root/SA1))
    import launch
    need(Path(launch.__file__)==root/SA1/'launch.py','LAUNCH')
    timeline = Timeline(args,identity,windows)
    operator = bound.Operator(root,record,pins,timeline,launch)
    original = launch.Operation.call
    def timed_call(operation,*a,**kw):
        # Every simulated transport call, including every poll and closeout read,
        # is gated before reserving its ledger row. Completion has its own gate.
        checkpoint(case,timeline,operation)
        return original(operation,*a,**kw)
    with patch.object(launch.Operation,'call',timed_call), \
         patch.object(launch,'execute',operator.execute),patch.object(launch,'purge',operator.purge):
        result = bound.worker.run(root,packet,archive,windows,progress=timeline)
    need(case=='complete' and all(not os.path.lexists(root/n) for n in ('qualification','build')),'RESIDUAL')
    run = dict(result=result,timing=timeline.result())
    bound.proof.validate(run,identity,windows)
    need(result==record['continuous']['result'] and all(timeline.counts.values()) and
         not timeline.cleanup_required and not operator.cleanup_required,'INCOMPLETE')
    return operator.result(),run,timeline.counts


def admit(state,identity):
    # The directory itself also consumes the attempt. A lost claim file
    # inside an existing directory can never look like a fresh admission.
    need(state.name=='restart-state' and state.parent.name.startswith('signmons-candidate-')
         and state.parent.resolve(strict=True)==state.parent and state.parent.is_absolute()
         and not any(os.path.lexists(p/'.git') for p in state.parents),'PRIVATE_STATE')
    try:
        state.mkdir(mode=0o700)
    except FileExistsError:
        restart_claim.inspect_claim(state,identity)
        raise ValueError('CLAIM_CONSUMED') from None
    return restart_claim.reserve(state,identity)


def child():
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode,'ISOLATION')
    root = Path.cwd()
    need(root==Path.home(),'PRIVATE')
    sys.addaudithook(bound.worker.deny)
    stream = sys.stdin.buffer
    case,header = json.loads(stream.readline())
    record,pins,packet,args,identity,windows = header
    need(case in CASES,'CASE')
    bound.bound_sources.verify(root,record,pins)
    state = root.parent/'restart-state'
    try:
        claim = admit(state,identity)
    except ValueError as exc:
        need(str(exc)=='CLAIM_CONSUMED','CLAIM')
        print(json.dumps(dict(reason='CLAIM_CONSUMED',state=restart_claim.inspect_claim(state,identity))))
        return
    operator,run_result,samples = run(root,case,header,stream.read())
    bound.bound_sources.verify(root,record,pins)
    state = claim.finish(operator,run_result['timing'])
    print(json.dumps(dict(operator=operator,run=run_result,state=state,samples=samples)))
