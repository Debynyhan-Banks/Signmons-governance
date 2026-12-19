"""Offline APP-013 request accounting. Run only with python3 -I -B."""
from collections import Counter
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bucket_review import REV, SA, require, verify

TAG_READ = 'artifactregistry.tags.get'
LIMITS = dict(cli=28, https=220, cache=2, sql=0)


def permission_probe(r, q):
    """Intercept the serialized request. Simulate an owner with precisely the tested set."""
    call = q.Ports.call
    tested = []

    def boundary(ports, name, variables, end, cleanup):
        if name != 'owner_permissions' or variables['kind'] != 'repository':
            return call(ports, name, variables, end, cleanup)
        ports.calls.append((name, variables, cleanup))
        native = object.__new__(r.t.NativeTransport)
        native.active, native.p, native.closed = (name, variables), ports.p, False
        native.owner_token = 'FIXTURE'

        def respond(method, url, body, headers, deadline):
            require(method == 'POST' and url.endswith(r.t.REPOSITORY + ':testIamPermissions'), 'resource')
            tested.extend(json.loads(body)['permissions'])
            return 200, {}, json.dumps({'permissions': [p for p in tested if p != TAG_READ]}).encode()

        with patch.object(r.t, 'bounded_http', side_effect=respond):
            return native.http_call(name, variables, 0)

    with patch.object(q.Ports, 'call', new=boundary):
        result, _ = q.CollectorTests().run_case()
    require(tested and TAG_READ not in tested and result['status'] == 'BUILD_PREREQUISITES_QUALIFIED'
            and result['receipt']['checks']['ownerEffectiveAccess'], 'qualification gap changed')
    return dict(tested=tested, omitted=TAG_READ, status=result['status'], counts=result['counts'])


def observe(r, scenario):
    case = r.BuildTests()
    case.setUp()
    try:
        case.p['limits'] = LIMITS.copy()
        driver, ports = case.driver(), case.ports
        require(driver.p['execution'] == 'PROOF_ONLY' and ports.proof, 'proof only')
        original = ports.call
        independent = False
        denied_reads = []
        phases = {key: Counter() for key in ('forward', 'normal', 'independent')}
        starts = {}
        names = Counter()
        interrupted = scenario == 'interrupted_lost_submit'
        lost = interrupted or scenario == 'lost_submit'
        slow = scenario == 'late_slow'
        tag_denied = scenario == 'tag_denied'

        def call(name, variables, deadline, cleanup):
            phase = 'independent' if independent else 'normal' if cleanup else 'forward'
            starts.setdefault(phase, case.elapsed)
            vector = driver.p['inventory'][name]
            phases[phase][vector['kind']] += 1
            names[name] += 1
            if tag_denied and name == 'registry':
                native = object.__new__(r.t.NativeTransport)
                native.active, native.p, native.closed = (name, variables), driver.p, False
                native.owner_token = 'FIXTURE'
                with patch.object(r.t, 'bounded_http', return_value=(403, {}, b'')) as http:
                    try:
                        return native.http_call(name, variables, deadline)
                    finally:
                        method, url = http.call_args.args[:2]
                        denied_reads.append(method == 'GET' and '/packages/signmons-calldesk-backend/tags/sa1-' in url)
            value = original(name, variables, deadline, cleanup)
            if cleanup:
                # Charge the entire nominal cap even when a successful real response must be earlier.
                case.pause(r.t.call_seconds(name, vector, True))
            if name == 'submit':
                if slow:
                    case.pause(1199 - case.elapsed)
                if lost:
                    raise TimeoutError()
            if name == 'reconcile':
                return {} if interrupted and names[name] == 1 else {'builds': [ports.build('WORKING')]}
            if name == 'poll':
                if slow and not cleanup:
                    case.pause(min(9.5, deadline - case.now))
                if slow or lost or scenario == 'working' or scenario == 'last_success' and names[name] < 168:
                    return ports.build('WORKING')
            return value

        ports.call = call
        if interrupted:
            driver.cleanup = lambda: None  # durable journal survives, no normal recovery
        driver.run()
        forward = [n for n, cleanup in ports.calls if not cleanup]
        normal_end = case.elapsed
        require(normal_end <= 3060, 'normal deadline')
        case.pause(3060 - case.elapsed)
        independent = True
        result = case.driver(mode='closeout').closeout()
        require(case.elapsed < 3420, 'independent deadline')
        require(result['grantsAbsent'] and result['status'] ==
                ('BUILT' if scenario in ('normal', 'last_success') else 'BUILD_UNCONFIRMED'), scenario)
        require(result['counts'] == dict(dict.fromkeys(LIMITS, 0), **sum(phases.values(), Counter())),
                'persisted ledger')
        require(names['submit'] == names['upload'] == 1 and names['cancel'] <= 1, 'single attempt')
        require(names['cancel'] == int(slow or lost or scenario == 'working'), 'cancellation')
        require(names['reconcile'] == (2 if interrupted else int(lost)), 'reconciliation')
        require(not slow or starts['normal'] == 2700, 'work cutoff')
        require(not interrupted or case.elapsed - 3060 == 318, 'independent recovery')
        if tag_denied:
            require(denied_reads == [True] and names['registry'] == 1 and result['terminalState'] == 'SUCCESS'
                    and not result['registryDigestVerified'], 'late tag failure')
        if scenario == 'last_success':
            require(phases['forward'] == dict(cli=16, https=192, cache=1), 'peak')
        with patch.object(r.launch, 'canonical_root', return_value=case.root):
            r.launch.purge(case.p, case.root, clock=lambda: r.NOW + 3421)
        require(not case.root.exists(), 'purge')
        row = dict(status=result['status'], calls=phases, total=result['counts'], polls=names['poll'],
                    reconciles=names['reconcile'], cancellations=names['cancel'], sourceUploads=names['upload'],
                    submissions=names['submit'], registryVerified=result['registryDigestVerified'],
                    terminal=result['terminalState'], grantsAbsent=result['grantsAbsent'], fixturePurged=True,
                    normalSeconds=normal_end-starts.get('normal', normal_end),
                    independentSeconds=case.elapsed-3060, forwardSeconds=starts.get('normal', normal_end))
        if scenario == 'last_success':
            row['forwardInventory'] = dict(Counter(forward))
            row['nominalBeforePollSeconds'] = 420 + sum(
                r.t.call_seconds(name, driver.p['inventory'][name]) for name in forward[:forward.index('poll')]
            )
        return row
    finally:
        case.doCleanups()


def main():
    verify()
    sys.path.insert(0, str(SA))
    import test_release as r
    import test_qualification as q
    r.c.verify_local()
    require(json.loads((SA / 'release-binding.json').read_bytes()) == r.c.DISABLED, 'release')
    with patch.object(r.t, 'owned_process', side_effect=AssertionError('no CLI')), \
         patch.object(r.t, 'bounded_http', side_effect=AssertionError('no HTTP')), \
         patch.object(r.t.NativeTransport, '__init__', side_effect=AssertionError('no native')):
        r.BuildTests.archive = r.upload_fixture()[0]
        qualification = permission_probe(r, q)
        rows = {name: observe(r, name) for name in ('normal', 'last_success', 'working', 'lost_submit',
                                                  'interrupted_lost_submit', 'late_slow', 'tag_denied')}
    print(json.dumps(dict(source=REV, proofOnly=True, liveAuthorized=False, limits=LIMITS,
                          qualification=qualification, cases=rows), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
