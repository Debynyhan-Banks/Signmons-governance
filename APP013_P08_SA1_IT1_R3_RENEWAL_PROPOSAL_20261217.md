# APP-013 / 3A / P08 / SA1 — IT1-R3 local renewal review

**Owner decision requested** — Approve local preparation and synthetic testing of the exact December 13 replacement condition only. No live action, time slot or credential approval is requested. The December 4 local decision at d67b069 covered replacement of the original IT1-R1 condition. It did not cover replacement of IT1-R2.

## What blocks the next check

The December 4 operation created the custom role. The December 13 operation retained that role and replaced its temporary grant. The service account policy readback and three permission checks passed at that time (d4baf10). The replacement expired December 13 at 8:30 a.m. Eastern. The actual role, policy, effective permissions and credential horizon are now unknown.

The operator still constructs its required policy target with the original operation ID, expiry and IT1-R1 title. Its own output uses the IT1-R2 title and December 13 operation ID and expiry. Feeding that output back through the unchanged policy function produces `R2_POLICY_TARGET` before any write. Changing only the dates, or replacing the role creation ID everywhere, cannot solve this. The latter would break verification of the original role description.

This is a local reproduction of a **future renewal** problem. BQ16 expired because no final plan was bound or launched by the cutoff, despite timely owner approval (b6fa14f). It never exercised this code. BQ16 cannot be reused.

## Proposed change and review limits

1. In a new governance template, keep the role tied to the verified IT1-R1 creation receipt. Independently pin the one exact IT1-R2 condition using the December 13 plan, successful result, policy delta and purge receipt. Reject conflicting, partial or mismatched evidence. Preserve all historical files. No backend change.
2. Reuse the existing account, identity, permission and policy checks. Require two matching version 3 reads with the same etag. Only the single expired IT1-R2 condition may be replaced. Keep the member, role, unrelated bindings and audit settings unchanged. Reject drift, ambiguous grants, stale dates or an earlier operation. Preserve the already-sufficient stop and original role checks.
3. Test the exact R1 to R2 to proposed R3 sequence with inert data, including wrong ID, title, expiry, active grant, stale R1, missing or duplicate target, role mismatch, concurrent policy change, ambiguous write and readback mismatch. Recheck the full synthetic transaction, expiry limits, one-attempt guard, effective permissions and independent purge. Record evidence and stop for review.
4. Keep the existing maximum of two CLI calls, nine HTTPS requests including one conditional policy write, zero role writes, SQL or direct cache reads for any separately approved future renewal. No retry, rollback, account change, token minting or additional budget. Local preparation permits zero external calls or writes.

The implementer owns local validation. The owner retains separate decisions for an attended window without overlap, credential coverage, any IAM renewal and read-only qualification. No Build, deployment, payment, booking or customer action. The next local result must show exact R2 acceptance with all negative cases refusing unsafe changes. The same-job Sandbox payment and matching signed event remain unproved.

## Reproduce the refusal

From the focused governance checkout beside the pinned backend, run the following local check. It loads the historical template without entering its operator. The second ID and times are inert test inputs. Expected output is `R2_POLICY_TARGET`.

```sh
python3 -B - <<'PY'
from pathlib import Path
import hashlib, json, runpy
def receipt(name):
    return json.loads(Path(name).read_text())

base = "APP013_P08_SA1_IT1_"
old = base + "R1_"
last = base + "R2_0630_"
package = receipt(last + "EXECUTION_PACKAGE_20261213.json")
template = last + "OPERATOR_TEMPLATE_20261213.py.txt"
assert hashlib.sha256(Path(template).read_bytes()).hexdigest() == package["operatorTemplateSha256"]
op = runpy.run_path(template)
c = op["c"]
for prefix, day in [(old, "20261204"), (last, "20261213")]:
    plan = receipt(prefix + "PLAN_" + day + ".json")
    result = receipt(prefix + "RESULT_" + day + ".json")
    closed = receipt(prefix + "LOCAL_CLOSEOUT_" + day + ".json")
    assert plan["operationId"] == result["operationId"] == closed["operationId"]
    assert hashlib.sha256(c.canonical(plan).encode()).hexdigest() == result["scopeSha256"]
    assert closed["rootAbsent"] and result["observation"]["policyDeltaVerified"]
    assert result["observation"]["outcome"] == "REPAIR_VERIFIED"
    if prefix == old:
        assert (plan["operationId"], plan["expiry"]) == (op["PRIOR_OPERATION"], op["PRIOR_EXPIRY"])
initial = {"version": 3, "etag": "BwE=", "bindings": [op["binding"](op["PRIOR_OPERATION"], op["PRIOR_EXPIRY"])]}
change = op["policy_change"]
renewed = change(initial, plan["operationId"], plan["expiry"], c.timestamp(plan["start"]))
assert renewed["bindings"][0]["condition"]["title"] == "IT1-R2-" + plan["operationId"]
try:
    change(renewed, "aaaa1111-0000-4111-b111-222222222222", "2026-12-17T12:00:00Z", c.timestamp("2026-12-17T11:00:00Z"))
except c.Stop as exc:
    assert str(exc) == "R2_POLICY_TARGET"
    print(str(exc))
else:
    raise AssertionError("Expected the historical template to refuse the R2 condition")
PY
```

The paired JSON pins both histories, the backend commit and local test results. The 40 existing qualification tests passed independently of this reproduction. No runtime or UI change. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, owner accepted 4/8 walkthrough sections, R1 newly closed 0/27. No scope deviation.
