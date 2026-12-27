"""Disabled owner refresh and conditional coverage procedure. No callable live route."""

MANIFEST = '5e9f5b71f5fea324a6df58ac62e97f9b084912db5194f4b9bf362bac4d8cff3d'


def _outcome(clean, refreshed, covered, interrupted, reserved):
    if (clean is True and refreshed is True and covered is True and interrupted is False
            and type(reserved) is int and reserved==1):
        return 'VALID_THROUGH_CUTOFF'
    return 'CACHE_VALIDITY_UNCONFIRMED' if reserved else 'RENEWAL_UNCONFIRMED'


def run(ctx, reserve, gate):
    from operational_access import require_dispatch
    require_dispatch()

    import json
    import os
    from pathlib import Path
    import signal
    import subprocess
    import time
    import transport
    from corrected_credential import _bind
    from integrated_access import _read, a, digest, historical, need

    # The supervisor authenticates the decision packet and SDK inventory, owns
    # the lock, and has already consumed the single compact attempt reservation.
    proof, w, limits = _bind(ctx)
    seal = digest(ctx)
    staged = historical.native
    base = staged.ROOT/staged.APP
    folder = base/staged.QUAL
    need(Path(transport.__file__).resolve()==staged.ROOT/staged.SA1/'transport.py'
         and transport.c.APP==base, 'STAGED_TRANSPORT')
    manifest = json.loads(_read(folder/'source-manifest.json',MANIFEST))
    for path,pin in manifest['files'].items():
        _read(folder/path,pin)
    for path,pin in manifest['producerDependencies'].items():
        _read(base/path,pin)
    q = transport.load(staged.QUAL+'qualification_launch.py','credential_qualification')
    need(q.model.ROOT==folder and q.model.verify_local_manifest()==manifest
         and q.model.verify_locked_sources(), 'STAGED_HELPERS')
    acl = q.current_module('acl')
    need(acl.BACKEND==staged.ROOT and acl.OWNER==q.model.OWNER, 'STAGED_ACL')
    argv = tuple(ctx['request']['argv'])
    env = q.sdk_environment(os.environ)
    env['CLOUDSDK_CORE_LOG_HTTP'] = 'false'
    config = acl.config_snapshot(acl.CONFIG_ROOT,os.environ)
    io = q.NativeIO(time.time,proof['operationId'])
    result = dict(proof,cliReserved=1,cacheReserved=0,exitCode=None,leaderReaped=False,
                  groupAbsent=False,configurationUnchanged=False,sdkInternalRequestCount='UNKNOWN',
                  outputDisposition='OS_DEVNULL',validThrough=ctx['request']['validThrough'])
    child = None
    interrupted = refreshed = covered = closed = False
    handlers = {}

    # Never raise between creating the process and registering ownership.
    # Cancellation is sticky through group cleanup and coverage verification.
    def cancel(*_):
        nonlocal interrupted
        interrupted = True

    try:
        for sig in (signal.SIGINT,signal.SIGTERM):
            handlers[sig] = signal.signal(sig,cancel)
        try:
            first = gate('entry')
            need(w['start']<=first<w['cutoff'] and digest(ctx)==seal and not interrupted,'ENTRY')
            end = time.monotonic()+limits['sdkRuntime']
            child = subprocess.Popen(argv,cwd=staged.ROOT,env=env,start_new_session=True,
                stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            io.children.add(child)
            while True:
                code = child.poll()
                now = gate('work')
                left = min(end-time.monotonic(),first+limits['sdkRuntime']-now,w['workEnd']-12-now)
                need(left>0 and not interrupted,'SDK_TIMEOUT')
                if code is not None:
                    result['exitCode'] = code
                    refreshed = code==0
                    break
                time.sleep(min(.1,left))
        except BaseException:
            refreshed = False
        finally:
            # Even a clock refusal must not skip shutdown of our own process group.
            hard = time.monotonic()+limits['groupCleanup']
            deadline = min(time.time()+limits['groupCleanup'],w['workEnd']-limits['cacheCheck'])
            try:
                closed = io.close(deadline) is True and time.monotonic()<hard
                if child is not None:
                    result['leaderReaped'] = child.poll() is not None
                    try:
                        os.killpg(child.pid,0)
                    except ProcessLookupError:
                        result['groupAbsent'] = True
                result['configurationUnchanged'] = acl.config_snapshot(acl.CONFIG_ROOT,os.environ)==config
            except BaseException:
                closed = False

        def clean():
            return closed and result['leaderReaped'] and result['groupAbsent'] and result['configurationUnchanged']

        try:
            budget = limits['cacheCheck']
            if (clean() and refreshed and not interrupted and digest(ctx)==seal
                    and gate('work')+budget<w['workEnd']):
                need(reserve('cache-reservation.json') is None,'RESERVATION')
                result['cacheReserved'] = 1
                before = gate('work')
                need(before+budget<w['workEnd'] and not interrupted and digest(ctx)==seal,'CACHE_WINDOW')
                hard = time.monotonic()+budget
                with acl.http_deadline(budget):
                    # The staged helper validates the existing owner's token and
                    # strict expiry horizon. Discard its return value immediately.
                    acl.read_cached_token(acl.CONFIG_ROOT,w['coverageThrough'])
                covered = time.monotonic()<hard and gate('work')<before+budget
        except BaseException:
            covered = False
        try:
            unchanged = acl.config_snapshot(acl.CONFIG_ROOT,os.environ)==config
            result['configurationUnchanged'] &= unchanged
            done = gate('cleanup')
            on_time = w['start']<=done<w['cleanupEnd'] and digest(ctx)==seal
        except BaseException:
            result['configurationUnchanged'] = False
            done,on_time = time.time(),False
        confirmed = clean() and on_time
        result.update(completedAt=a.stamp(int(done)),onTime=on_time,
                      localResiduals=[] if confirmed else ['LOCAL_CLOSEOUT_UNCONFIRMED'])
    finally:
        for sig,handler in handlers.items():
            signal.signal(sig,handler)
    result['status'] = _outcome(confirmed,refreshed,covered,interrupted,result['cacheReserved'])
    return result
