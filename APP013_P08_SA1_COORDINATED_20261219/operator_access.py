"""Staged access admission only. Historical templates are inert comparison inputs."""
import json
from pathlib import Path
import sys

from review_controls import HERE, R11, digest, need
import stage_native as native

# planner_results.json, reviews.*.requestSha256. Both modes are covered.
PAIRS = {'credential':'4a410767d56f5226e664536d19b517ce0e2e24bf3d8d8b13151c46c2cb07c616',
         'renewal':'0766d43d83628d5b9bda10810779bb7e5223f202cc5c6b06263ce6a5c884bbc5'}
TR = 'APP013_P08_TR75_'
TEMPLATES = {
    TR+'OPERATOR_TEMPLATE_20261220.py.txt':('a6a3a1ed1b20752e191fe3f4df1d9371742a874e7364de077d038446f9dabfb3',
        b"authority.committed(G,COMMIT,ref['path'])"),
    TR+'CLOSEOUT_20261220.py.txt':('c9bda0b9a6302700de502fc211fecedf3cbb415f0493f3c11adada0e71ffb759',
        b"assert worker_exited is True and decision['externalActionAuthorized'] is True"),
    R11+'OPERATOR_TEMPLATE_20261221.py.txt':('ba3c1da95a87d969d93e417c3d0fe4d972779d9f1598cf41bc84c5121b4e14a3',
        b"c.need(c.matches(r'[0-9a-f]{40}', COMMIT) and c.matches(c.DIGEST, DECISION_SHA256), 'R11_UNBOUND')"),
    R11+'CLOSEOUT_20261221.py.txt':('173eb5629a162405700b23d5536f52d672d97ff9d05c3526daf9a082b11fd8bd',
        b"assert worker_exited is True and decision['scopeSha256']==c.digest(plan)"),
}


def verify_templates(read):
    """Parent checks the committed guards. Never import or adapt old procedures."""
    checked = {}
    for path,(pin,gate) in TEMPLATES.items():
        raw = read(path)
        need(digest(raw)==pin and raw.count(gate)==1,'ACCESS_TEMPLATE')
        if path.startswith(R11+'CLOSEOUT'):
            need(b"worker['preflight'](closeout=True)" in raw,'CLOSEOUT_GATE')
        checked[path] = pin
    return checked


def _refusal(stop,expected,check,*args):
    try:
        check(*args)
    except stop as exc:
        if type(exc) is stop and exc.args==(expected,):
            return str(exc)
        raise
    raise ValueError('ADMISSION_ACCEPTED')


def _credential(authority,request):
    # No path can be generated before the operation and decision exist.
    decision = request['decision']
    commit = request.get('decisionCommit') if decision is None else decision['commit']
    path = None if decision is None else decision['path']
    return {'authority.committed':_refusal(authority.Stop,'COMMITTED_REFERENCE',
                                          authority.committed,authority.GOV,commit,path)}


def _renewal(c,request):
    ref = request['decision']
    commit = request.get('decisionCommit') if ref is None else ref['commit']
    pin = None if ref is None else ref['sha256']
    # Independent checks, never progression beyond a refused preflight.
    binding = c.matches(r'[0-9a-f]{40}',commit) and c.matches(c.DIGEST,pin)
    return {'renewal_preflight.binding':_refusal(c.Stop,'R11_UNBOUND',c.need,binding,'R11_UNBOUND'),
            'contract.read_receipt':_refusal(c.Stop,'RECEIPT_REFERENCE',c.read_receipt,ref)}


def _credential_closeout(authority,cleanup):
    decision = cleanup['decision']
    ready = cleanup['workerExitConfirmed'] is True and decision['externalActionAuthorized'] is True
    exit_check = _refusal(authority.Stop,'WORKER_EXIT_UNCONFIRMED',authority.need,ready,'WORKER_EXIT_UNCONFIRMED')
    return {'credential_closeout.worker_exit':exit_check,**_credential(authority,cleanup)}


def _renewal_closeout(c,forward,cleanup):
    checks = _renewal(c,cleanup)
    ready = cleanup['workerExitConfirmed'] is True and cleanup['decision']['scopeSha256']==c.digest(forward)
    checks['renewal_closeout.worker_exit'] = _refusal(c.Stop,'WORKER_EXIT_UNCONFIRMED',
                                                     c.need,ready,'WORKER_EXIT_UNCONFIRMED')
    return checks


def dispatch(name,mode,pair):
    """Only the exact unsigned pair may reach read-only native refusal checks."""
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and Path.cwd()==native.ROOT,'ISOLATION')
    need(type(name) is str and name in PAIRS and type(mode) is str and mode in ('forward','cleanup'),'ROUTE')
    need(type(pair) is dict,'PAIR_DRIFT')
    pair = json.loads(json.dumps(pair,allow_nan=False))
    need(digest(pair)==PAIRS[name],'PAIR_DRIFT')
    forward,cleanup = pair['forward'],pair['cleanup']
    need(cleanup['forwardSha256']==digest(forward) and cleanup['independent'] is True
         and cleanup['workerExitConfirmed'] is cleanup['decisionCommit'] is None,'CLEANUP_LINK')
    for request in pair.values():
        need(request['sourceCommit']==request['toolCommit']==native.COMMIT and
             request['decision'] is request['operationId'] is request['session'] is None
             and request['externalActionAuthorized'] is False and request['release']=='DISABLED','UNBOUND')
    if name=='credential':
        sys.path.insert(0,str(native.ROOT/native.APP/native.NATIVE))
        import authority
        need(authority.BACKEND==native.ROOT and authority.GOV==HERE.parent,'AUTHORITY_ROOT')
        authority.verify_sources()
        return _credential(authority,forward) if mode=='forward' else _credential_closeout(authority,cleanup)
    import contract as c
    need(c.BACKEND==native.ROOT and c.GOVERNANCE==HERE.parent,'CONTRACT_ROOT')
    c.verify_local()
    return _renewal(c,forward) if mode=='forward' else _renewal_closeout(c,forward,cleanup)
