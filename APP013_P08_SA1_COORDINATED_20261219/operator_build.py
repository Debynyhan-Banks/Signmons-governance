"""Probe only the unbound staged entry guards. No clock, root or approval is supplied."""
import json
from pathlib import Path
import sys

import stage_native as native
from review_controls import digest, need

# planner_results.json at 659c315, reviews.<stage>.requestSha256
PAIRS = {
    'BUILD_QUALIFY':'20c24db6c69a05092876b01dbd8c90fb13b29fcb7b7dcb25513c741ec21b085c',
    'BUILD':'8be8b4452cdc13477cfda204fd531680b43ad409b937d2136bf45dde09eaa49b',
}
SOURCE = '572bb3bc1f813c4428f68cda0534e260ca8eb3ef'
MANIFEST = '2aedfef71856f52716837ba5b131f73135a1ff657312500c8d2ec7745f9e4852'


def _pair(name, mode, pair):
    need(type(name) is str and name in PAIRS and type(mode) is str
         and mode in ('forward','cleanup'),'ROUTE')
    need(type(pair) is dict, 'PAIR')
    raw = json.dumps(pair,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    need(digest(raw)==PAIRS[name], 'PAIR')
    # Use only the authenticated snapshot. Changes to the caller's nested data
    # must never change the input between closeout and purge probes.
    snapshot = json.loads(raw)
    need(snapshot==pair, 'PAIR_TYPE')
    forward,cleanup = snapshot['forward'],snapshot['cleanup']
    p = forward['nativeInputs']
    need(forward['stage']==cleanup['stage']==p['stage']==name and
         forward['toolCommit']==cleanup['toolCommit']==p['toolCommit']==native.COMMIT and
         forward['sourceCommit']==cleanup['sourceCommit']==p['sourceCommit']==SOURCE and
         forward['sourceManifestSha256']==cleanup['sourceManifestSha256']==p['sourceManifestSha256']==MANIFEST
         and cleanup['forwardSha256']==digest(forward) and cleanup['attemptSha256'] is None
         and cleanup['closeoutStage']==('BUILD_CLOSEOUT' if name=='BUILD' else None),'BINDING')
    need(p['execution'] is p['operationId'] is p['decision'] is p['qualification'] is p['sdkReview'] is None
         and all(v is None for v in p['window'].values()) and p['allowanceUsd']==0
         and all(r['session'] is r['decision'] is None and r['externalActionAuthorized'] is False
                 for r in (forward,cleanup)), 'UNBOUND')
    return p,cleanup


def _modules():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and Path.cwd()==native.ROOT,'ISOLATION')
    base = native.ROOT/native.SA1
    manifest = base/native.MANIFEST
    need(manifest.resolve()==manifest and digest(manifest.read_bytes())==MANIFEST, 'MANIFEST')
    files = json.loads(manifest.read_bytes())['files']
    for name in ('launch','transport','artifact','contract'):
        path = base/(name+'.py')
        need(path.resolve()==path and digest(path.read_bytes())==files[path.name], 'SOURCE')
    import contract as c
    import launch
    import transport
    for module in (c,launch,transport,transport.artifact):
        need(Path(module.__file__)==base/(module.__name__+'.py'), 'MODULE')
    need(launch.c is transport.c is c and c.BACKEND==native.ROOT and c.APPLICATION_SOURCE==SOURCE
         and c.verify_local()['files']==files and
         c.strict_json(c.local_bytes(base/'release-binding.json'))==c.DISABLED, 'STAGED_RELEASE')
    return c,launch,transport


def dispatch(name, mode, pair):
    p,cleanup = _pair(name,mode,pair)
    c,launch,transport = _modules()
    need(p['inventory']==transport.vectors(p) and p['limits']==c.LIMITS[name], 'INVENTORY')

    def refusal(action, *args):
        try:
            action(*args)
        except c.Stop as exc:
            if exc.args!=('STAGE_IDENTITY',):
                raise
            return exc.args[0]
        raise ValueError('UNEXPECTED_ADMISSION')

    if mode=='forward':
        return {'launch.execute:'+name:refusal(launch.execute,p,name)}
    # Independent checks. Purge has no closeout dependency here, and receives
    # no directory. Both native entry points must stop before touching state.
    evidence = {'launch.purge:'+name:refusal(launch.purge,json.loads(c.canonical(p)),None)}
    if cleanup['closeoutStage'] is not None:
        close = cleanup['closeoutStage']
        evidence['launch.execute:'+close] = refusal(launch.execute,p,close)
    return evidence
