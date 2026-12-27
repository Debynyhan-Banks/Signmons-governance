"""Local SA1 operator entry. Only the reviewed, unbound requests can enter."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))

from review_controls import _reader, digest, need
import execution_planner as planner
import operator_access
import operator_build
import stage_native as native

GOV = '659c31531b6a90124751402ae064889e5bfae218'
PLANNER = 'bdb0e9024848e7e952f85f049b7d53eeb4b488ce989d052ea93a2904d1a17e09'
OUTPUT = HERE/'operator_results.json'
HANDLER = {'credential': operator_access, 'renewal': operator_access,
           'BUILD_QUALIFY': operator_build, 'BUILD': operator_build}
# A different stop or an unexpected admission is a failed integration.
EXPECTED = {
    'credential': {
        'forward': {'authority.committed': 'COMMITTED_REFERENCE'},
        'cleanup': {'authority.committed': 'COMMITTED_REFERENCE',
                    'credential_closeout.worker_exit': 'WORKER_EXIT_UNCONFIRMED'}},
    'renewal': {
        'forward': {'renewal_preflight.binding': 'R11_UNBOUND',
                    'contract.read_receipt': 'RECEIPT_REFERENCE'},
        'cleanup': {'renewal_preflight.binding': 'R11_UNBOUND',
                    'contract.read_receipt': 'RECEIPT_REFERENCE',
                    'renewal_closeout.worker_exit': 'WORKER_EXIT_UNCONFIRMED'}},
    'BUILD_QUALIFY': {
        'forward': {'launch.execute:BUILD_QUALIFY': 'STAGE_IDENTITY'},
        'cleanup': {'launch.purge:BUILD_QUALIFY': 'STAGE_IDENTITY'}},
    'BUILD': {
        'forward': {'launch.execute:BUILD': 'STAGE_IDENTITY'},
        'cleanup': {'launch.execute:BUILD_CLOSEOUT': 'STAGE_IDENTITY',
                    'launch.purge:BUILD': 'STAGE_IDENTITY'}}}


def route(name, mode):
    need(type(name) is str and name in HANDLER and type(mode) is str
         and mode in planner.MODES, 'ROUTE')


def sources():
    paths = [HERE/name for name in ('operator_entry.py', 'operator_access.py', 'operator_build.py')]
    need(all(p.resolve(strict=True)==p and p.stat().st_nlink==1 for p in paths), 'OPERATOR_PATH')
    return {p.name: digest(p.read_bytes()) for p in paths}


def verified_inputs():
    read = _reader(HERE.parent, GOV)
    raw = read(HERE.name+'/planner_results.json')
    need(digest(raw)==PLANNER, 'PLANNER_RESULT')
    for module in (*json.loads(raw)['modules'], 'stage_native.py', 'review_controls.py',
                   'stage_inputs.py', 'stage_review.py'):
        read(HERE.name+'/'+module)
    templates = operator_access.verify_templates(read)
    stage, descriptors, plans, chain = planner.assemble()
    summary = planner.summary(stage, descriptors, plans, chain)
    need(planner.encode(summary)==raw and set(plans)==set(HANDLER), 'PLANNER_DRIFT')
    return plans, summary, templates


def local_guard(event, args):
    # Extend the source reader's restrictions to changes that do not open a file.
    if event in {'os.mkdir', 'os.remove', 'os.rename', 'os.rmdir', 'os.chmod', 'os.chown',
                 'os.link', 'os.symlink', 'os.truncate', 'os.kill', 'fcntl.flock'}:
        raise RuntimeError('STATE_CHANGE')
    native._offline(event, args)


def child():
    need(sys.flags.no_site and Path.cwd()==native.ROOT, 'ISOLATION')
    native._checkout(native.ROOT, native.COMMIT)
    raw = sys.stdin.buffer.read(131073)
    need(len(raw)<=131072, 'REQUEST_SIZE')
    name, mode, pair = json.loads(raw)
    route(name, mode)
    need(raw==planner.encode([name, mode, pair]), 'REQUEST_ENCODING')
    sys.path[:0] = [str(native.ROOT/native.SA1), str(native.ROOT/native.APP/native.NATIVE)]
    sys.addaudithook(local_guard)
    # Handlers independently pin the whole pair before reaching a native function.
    stops = HANDLER[name].dispatch(name, mode, pair)
    need(stops==EXPECTED[name][mode], 'OPERATOR_STOP')
    sys.stdout.buffer.write(planner.encode(stops))


def enter(name, mode, pair, summary):
    route(name, mode)
    need(digest(pair)==summary['reviews'][name]['requestSha256']
         and pair['cleanup']['forwardSha256']==digest(pair['forward']), 'PAIR')
    row = summary['routes'][name][mode]
    need(digest(pair[mode])==row['planSha256'] and row['refusal']=='MISSING_AUTHORITY', 'REQUEST')
    run = subprocess.run([sys.executable, '-IBS', str(HERE/'operator_entry.py'), '--local-entry'],
                         input=planner.encode([name, mode, pair]), cwd=native.ROOT,
                         env=dict(native.ENV, HOME=str(native.ROOT)), capture_output=True, timeout=20)
    need(run.returncode==0 and not run.stderr and
         run.stdout==planner.encode(EXPECTED[name][mode]), 'OPERATOR_STOP')
    return dict(planSha256=row['planSha256'], handler=HANDLER[name].__name__,
                refusals=json.loads(run.stdout), admitted=False)


def evidence(modules, summary, templates, routes):
    return dict(governanceInput=GOV, plannerSha256=PLANNER, reviewSha256=summary['reviewSha256'],
                toolCommit=summary['toolCommit'], applicationSource=summary['applicationSource'],
                decisionOrder=summary['decisionOrder'], modules=modules, historicalTemplates=templates,
                routes=routes, status='HOLD', release='DISABLED', authentication='AUTH_OUTCOME_UNKNOWN',
                liveOperatorInstalled=False, session=None, externalActionAuthorized=False,
                approvedSpendUsd=0, providerCalls=0, cleanupPerformed=False)


def _collect(selected=None):
    modules = sources()
    plans, summary, templates = verified_inputs()
    routes = {}
    for name, pair in plans.items():
        routes[name] = {}
        for mode in planner.MODES:
            if selected is None or selected==(name, mode):
                row = enter(name, mode, pair, summary)
            else:
                # Match the complete saved review without dispatching any other route.
                row = dict(planSha256=digest(pair[mode]), handler=HANDLER[name].__name__,
                           refusals=EXPECTED[name][mode], admitted=False)
            routes[name][mode] = row
    native._checkout(native.ROOT, native.COMMIT)
    need(modules==sources(), 'OPERATOR_DRIFT')
    return evidence(modules, summary, templates, routes)


def preflight(name, mode):
    """A single operator invocation must never report success for a refused request."""
    route(name, mode)
    result = _collect((name, mode))
    need(OUTPUT.read_bytes()==planner.encode(result), 'RESULT_DRIFT')
    return dict(name=name, mode=mode, status='HOLD', **result['routes'][name][mode])


def main(args):
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, 'ISOLATION')
    if args==['--local-entry']:
        return child()
    if len(args)==3 and args[0]=='--preflight':
        sys.stdout.buffer.write(planner.encode(preflight(*args[1:])))
        raise SystemExit(3)
    need(args in (['--check'], ['--review']), 'LOCAL_ONLY')
    raw = planner.encode(_collect())
    if args==['--review']:
        sys.stdout.buffer.write(raw)
    else:
        need(raw==OUTPUT.read_bytes(), 'RESULT_DRIFT')
        print('Eight local operator routes verified. No admission or cleanup performed. HOLD.')


if __name__=='__main__':
    main(sys.argv[1:])
