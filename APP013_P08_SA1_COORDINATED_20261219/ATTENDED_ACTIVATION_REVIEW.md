# APP-013 / 3A / P08 / SA1 · Attended activation review

**December 28, 2026 · HOLD before attendance.** Debynyhan Banks accepted the [local supervisor](SUPERVISED_REVIEW.md) and authorized this review. No session can start from the accepted revision. Choosing another time or repeating an approval cannot fix the missing operator entry.

## Decision for Debynyhan Banks

I recommend one bounded change to the existing supervisor. Authorize a **local operator entry for review**, or pause here. Keep dispatch disabled during development. No separate rehearsal or attendance request. Keep all five decisions, the existing deadlines, cleanup requirements and source comparisons. No new service, dependency, milestone or release permission is proposed. Effort depends on the measured fit.

The acceptance test for that change should use the real record reader with committed synthetic decisions in disposable history. Exercise one stage per explicit choice. Demonstrate that the operator can retain the same private handoff key through independent cleanup, accept only a fresh human finding after the claim, derive the bound result from checked records, and publish and read back each exact group including the final one. Measure the full local path including Git, archive preparation, delayed human input and cleanup. Reserve time for completion and reject late input. Stop on missing authority, drift, overlap, interruption, uncertain exit or insufficient time. Preserve consumed claims. Report any remaining shortfall to the owner before scheduling. This proposal is pending.

## Why the accepted source stops

1. [Entry and CLI](supervised_entry.py#L232-L252) both enforce [disabled dispatch](operational_access.py#L24-L26) for external work. The [CLI modes](supervised_entry.py#L422-L449) are local. A search for `supervised_entry` in tracked Python, shell and MJS files at the reviewed heads found only the module and its test. A guard edit alone would invalidate the [activation source comparison](activation_package.py#L107-L118) and [supervisor provenance](supervised_entry.py#L26-L59).
2. The [policy request](integrated_access.py#L108-L119) identifies the target, qualification receipt and checks. The [callback](supervised_records.py#L136-L155) must return a [complete result](attended_operator.py#L188-L200) bound to the operation, decision commit, decision and scope hashes, completion time and execution type. No attended caller assembles those fields. The synchronous wait has no timeout. Checking the clock after return can reject late evidence but cannot bound the wait.
3. [Operator and interruption review](ATTENDED_OPERATOR_REVIEW.md) details the five separate decisions and five completion commits. The supervisor returns bytes and authenticates prior groups. An operator must still publish and compare them. There is no successor to check the last group. The sole operator, private key custody and fresh human reviewer are unconfirmed. Debynyhan retains decision authority. Never share key material. No native restart, automatic rollback or retry is assumed.

## Time evidence

The [timing review](ATTENDED_TIMING_REVIEW.md) tracks the entire 122 minutes through independent cleanup. The policy clock starts at recording. Its 60 seconds include the decision commit, source replay, human observation and completion checks. In the proposed successful sequence the following calls to [load_inputs](attended_operator.py) occur across that work.

| Path | Calls |
| --- | ---: |
| [Decision writer](integrated_records.py#L149-L165) including Records | 2 |
| [Supervisor resolution](supervised_entry.py#L45-L59) including four nested manifest reads | 6 |
| [Policy before observation](supervised_records.py#L136-L150) including prepare and control | 5 |
| [Completion](integrated_dispatch.py#L145-L187) including the final writer | 4 |

Three isolated source reads in one process took 1,207.440, 1,055.197 and 1,192.437 ms on the designated Mac. At the sample median, 17 reads would take **20.27 seconds**. This is an estimate from a static call count. No complete attended interval was measured. Packet replay, commits, human response and connected latency remain unmeasured. Do not add the overlapping manifest checks below. The prior 24 ms fixture used a supplied answer.

Build also has work missing from the [fixture worker](supervised_native.py#L145-L186). In the [pinned checkout](STAGING_REVIEW.md) at `0a1e6261b257cd28288d006642678f87eb693a1f`, see `evidence/APP-013/p08-sa1-release-local-20261129/transport.py` lines 294–306 and `artifact.py` lines 14–46. Native Build reconstructs the archive with two Git calls for each of 417 blobs at `572bb3bc1f813c4428f68cda0534e260ca8eb3ef`. The fixture supplies the archive. The duration of those 834 subprocess calls is unknown. Neither timing finding proves a deadline miss.

## Verify without activation

Review sources at governance `a9eb2dd02605780b370ca32f83ec8ceb03e3ee53` and backend `8fba2ed0167c226f384495f6bd60ae5788b93a4c`. From the focused governance root on the designated Mac with the detached checkout present, run the following read-only checks.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB activation_package.py --check
"$PY" -IB supervised_entry.py --check
shasum -a 256 activation_results.json supervised_results.json
"$PY" -IB - <<'PY'
import sys, time
sys.path.insert(0, '.')
import attended_operator as a
for i in range(3):
    start = time.monotonic_ns()
    inputs = a.load_inputs()
    print((time.monotonic_ns() - start) / 1e6)
PY
```

Both checks passed with HOLD in 4.780 and 4.965 seconds respectively. Times vary. Six module hashes matched committed bytes. Compare [activation](activation_results.json) SHA-256 `124a16ae579f9092f6b990af3e0dd20d9d103a8a3bc81dd810fe27d520628cac` and [supervisor](supervised_results.json) SHA-256 `a85095860fe1b78f60252c8fbc8193c021878af764c7f09a74799776bc863019`. Expect no session, external authorization false, release DISABLED and $0 allowance.

## Handoff

The lead checked provenance, timing samples and paired records. Two parallel reviewers traced the deadlines and operator procedure. The independent tester checked the supervisor, identified the archive difference, verified the combined references and timing counts and compared the seven checkpoint headers. No fallback. Both pinned checks, 29 governance tests, frozen baseline, paired consistency, backend wrapper, architecture, 62 local link checks and whitespace passed. Documentation only. Runtime tests, lint, build, database and browser QA were inapplicable. Governance 470bf9c and a9eb2dd added zero connected observations. This review adds none. Stop and escalate to Debynyhan. No scope deviation.

No executable change, claim, private state inspection, installed SDK validation, credentials, IAM, SQL, provider call, charge, deployment or customer action. Prior approvals remain unusable. Withdrawal leaves the same hold. Authentication remains `AUTH_OUTCOME_UNKNOWN`. The next connected result is a diagnostic Build with matching registry digest and confirmed cleanup. Separate staging deployment, protected GET and signed same-job Sandbox proof remain open. Walkthrough 1A, 1B, 2A and 2B accepted (4/8). Section 3A remains open. Overall MVP percentage and ETA are unverified.
