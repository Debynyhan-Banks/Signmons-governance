# APP-013 / 3A / P08 / SA1 · Supervised execution review

**December 27, 2026 · Local implementation complete · External HOLD · Release DISABLED · AUTH_OUTCOME_UNKNOWN**

Debynyhan Banks approved the consolidated local implementation in the [activation review](ACTIVATION_REVIEW.md). The [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) started at governance `470bf9c` and backend `80a29b4`. Governance `6e276b3`, `470bf9c` and this implementation each added zero connected observations. Stop and escalate to Debynyhan. No scope deviation.

## Decision

Accept this local implementation for a separately authorized attended activation, or keep the hold. Acceptance alone starts nothing. No further standalone rehearsal is proposed. The live entry still unconditionally refuses every call. A separate reviewed activation must identify the exact source, owner, human policy reviewer, custody of the private handoff key, verified timing through cleanup, and a non-overlapping operator. Require new, independent credential, renewal, qualification, read-only policy and Build decisions. No prior window, receipt, allowance or owner reply is reusable. The owner retains release acceptance.

## Implementation

- The integration lead connected the [single-stage supervisor](supervised_entry.py) to the committed decision reader, access workers, explicit human observation, native stages, verified process exit and evidence groups. A new decision never runs its successor. The local integration test explicitly supplies five separate fixture packets. A concurrent caller cannot use the same local supervisor lock. Prior claims, worker identity, operation and Build target, packet digests, completion groups and cleanup must all agree before the next entry.
- One implementer connected [native workers](supervised_native.py) to the staged qualification, Build, independent closeout and purge. The proof uses synthetic ports, fixed fixture clocks and disposable roots, with canonical purge redirected only inside the proof process. The unchanged staged source is `0a1e626`. The application input is `572bb3b`. A separate child reopens each sealed handoff. Forward execution cannot resume from cleanup.
- The second implementer delivered [policy and publication](supervised_records.py). The policy result must match the exact qualification reference and reviewed principal, permission, visibility and cleanup conditions, and must follow its authenticated forward claim. Private fixture publication installs a complete group once. Replaying, deleting or changing an earlier group blocks continuation.
- The disabled attended source prepares an exclusive authenticated local group of canonical result bytes after independent verification. The operator would still need to commit the complete evidence group separately. The program does not write to Git. External process and publication paths were inspected and tested for refusal only. The fixture and attended reference have distinct resource data and clocks. The staged Build consumes the actual synthetic qualification proof. The policy fixture uses the corresponding in-memory attended reference. Neither is connected evidence.

## Measured local result

Run the following from the focused governance root on the designated Mac with the [pinned detached checkout](STAGING_REVIEW.md) in place.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB supervised_entry.py --check
"$PY" -IB -m unittest discover -s . -p 'test_supervised_*.py'
"$PY" -IB supervised_entry.py --local-proof
shasum -a 256 supervised_results.json
```

Expect HOLD, 24 passing tests, and [manifest](supervised_results.json) SHA-256 `a85095860fe1b78f60252c8fbc8193c021878af764c7f09a74799776bc863019`. Compare the aggregate fields below. Elapsed times vary. Review [integration](test_supervised_entry.py), [native](test_supervised_native.py) and [record](test_supervised_records.py) cases.

| Fixture stage | Observed result | Local elapsed | Publication and reread included |
| --- | --- | ---: | ---: |
| Credential | Verified synthetic coverage and cleanup | 152 ms | 4 ms |
| Renewal | Synthetic replacement and readback, cleanup verified | 159 ms | 6 ms |
| Qualification | Staged proof receipt, independent purge | 348 ms | 10 ms |
| Policy | Post-claim fixture observation checked | 24 ms | 11 ms |
| Build | One simulated submission, matching source and registry digest, separate closeout and purge | 1,457 ms | 15 ms |

Five groups, nine verified worker exits, four purges and one independent Build closeout. Both disposable directories were absent at the end. Zero live calls. Only aggregate observations are retained.

The independent tester identified that a rehashed fixture revision could pass a lower-level check and that the prior last-second purge example excluded source validation. The worker now verifies the exact fixture revision before reservation. A new test rejects both zero and changed revisions with recomputed hashes. No fallback.

| Handoff | Measured seal plus worker | One measured source check | Remaining fixture time |
| --- | ---: | ---: | ---: |
| Qualification purge after exit at +2017, entry +2018 | 161 ms | 4,978 ms | 834,861 ms |
| Same purge deferred to +2857 | 161 ms | 4,978 ms | **−4,139 ms** |
| Build closeout at +6209 | 328 ms | 4,978 ms | 265,694 ms |
| Build purge at +6365 | 325 ms | 4,978 ms | 529,697 ms |

Offsets are synthetic seconds from credential entry. The earlier qualification cleanup starts after the verified result and admission cutoff. Its existing +2857 recording remains the upper bound for confirmation. The independent tester reproduced both signs of the margin and checked 100 timing boundaries. The illustrative calculation charges one measured source check plus the full local child and seal time. It excludes real provider and SDK latency, attended record replay, human review, and real publication time. No live timing guarantee. Policy still has a shared 60-second entry window. Build exit and independent entry must both precede +6480. Never wait for the last second.

## Verification and remaining limits

252 distinct tests passed, comprising 24 supervised, 21 activation, 26 operational including proposal, 25 attended, 28 integrated, 23 corrected, 18 operation, 15 operator, 11 planner, 10 staging, nine backend candidate, 13 Node diagnostic and 29 governance. The independent tester reran the combined checks after fixes. Saved checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired consistency and whitespace passed. Browser and database QA were inapplicable to unchanged UI and schema.

Incomplete exit, modified inventory, missing proof or interrupted publication must stop progression. Preserve consumed claims for separate reconciliation. No automatic native restart, retry, or rollback. Local file removal cannot resolve an uncertain remote write. No actual credentials, installed SDK checks, IAM, provider, deployment, production, SQL, payment, customer data, appointments or costs. Authorized spend is $0. Withdrawing the new files leaves the prior hold intact.

The next connected result is still a diagnostic Build with verified registry digest and cleanup. Separately authorized staging deployment, correlated protected GET and signed Sandbox proof on the same admitted job remain open. Walkthrough 1A, 1B, 2A and 2B are accepted (4/8). Section 3A remains open. Overall MVP percentage and ETA are unverified.
