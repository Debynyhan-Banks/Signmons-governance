"""Earlier local Build deadlines. Never alter the signed provider plan."""
import attended_clock as clock
from review_controls import need

HANDOFF = 90


def limits(origin):
    """UTC seconds, all ends exclusive. Keep each full 360-second cleanup."""
    need(type(origin) is int and origin>0,'BUILD_ORIGIN')
    return dict(cutoff=origin+4620-HANDOFF,workEnd=origin+6120-HANDOFF,
                normalEnd=origin+6480-HANDOFF,closeoutStartBy=origin+6480,
                cleanupEnd=origin+6840,purgeEnd=origin+6900)


def _checked(window):
    """Reject drift from the original plan before deriving narrower local limits."""
    origin = window['origin']
    sealed = clock.window('BUILD',origin,window['approved'],window['recorded'],window['prior'])
    need(window==sealed and all(type(window[k]) is type(v) for k,v in sealed.items()),'BUILD_WINDOW')
    local = limits(origin)
    need(local['closeoutStartBy']==window['normalEnd']
         and local['normalEnd']+HANDOFF==local['closeoutStartBy']
         and local['workEnd']+360==local['normalEnd']
         and local['cutoff']+1500==local['workEnd']
         and window['stop']+1000<local['cutoff']
         and local['cleanupEnd']==window['cleanupEnd']==local['closeoutStartBy']+360
         and local['purgeEnd']==window['purgeEnd']==local['cleanupEnd']+60,'BUILD_RESERVE')
    return local


def runtime_times(window,times,mode):
    """Only the primary Operation's effective deadlines change, never the wire plan.

    The pinned operation passes gate()'s deadline into every transport call.
    That also bounds the preflight, settlement, polling and primary cleanup.
    Independent cleanup uses the original plan and its separate allowance.
    """
    local = _checked(window)
    keys = ('start','cutoff','workEnd','normalEnd','cleanupEnd','purgeEnd')
    need(mode in ('forward','closeout') and times=={k:window[k] for k in keys},'BUILD_RUNTIME')
    result = times.copy()
    if mode=='forward':
        for key in ('cutoff','workEnd','normalEnd'):
            need(local[key]<times[key],'BUILD_EXPANSION')
            result[key] = local[key]
    return result


def after_setup(operation,task,mode):
    """Recheck both clocks after transport preflight and ledger reconstruction."""
    w = task['window']
    need(operation.p==task['plan'] and operation.p['stage']=='BUILD'
         and operation.mode==('run' if mode=='forward' else 'closeout'),'BUILD_OPERATION')
    times = runtime_times(w,operation.times,mode)
    clock.check('BUILD',w,w['recorded'],task['recordedNs'],mode)
    operation.times = times


def primary_exit(window,finished):
    """A late result cannot count as success. Never block cleanup on this verdict."""
    need(type(finished) is int and window['start']<=finished<_checked(window)['normalEnd'],
         'PRIMARY_HANDOFF_LATE')
