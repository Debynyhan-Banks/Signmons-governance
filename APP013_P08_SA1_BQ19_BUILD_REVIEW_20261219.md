# December 19 BQ19 Build candidate review

APP-013 / 3A / P08 / SA1 — December 19 BQ19 Build candidate prepared and tested offline. HOLD for Debynyhan Banks to decide local QP3 preparation and synthetic tests against the current evidence. The old QP3 window expired. Build account serviceusage.services.use remains UNKNOWN. Owner coverage proven only for qualification through 7:30 a.m. Eastern. The 7:41 Build is unscheduled and unapproved. The handoff is unproven. BQ19 expires 8:39 and IT1-R4 expires 8:40. Do not slide deadlines or reuse consumed operations. No credential access, live permission check, IAM, upload, Build or spending. See APP013_P08_SA1_BQ19_BUILD_REVIEW_20261219.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted 4/8, R1 newly closed 0/27. No scope deviation.

## Decision

The [local card](APP013_P08_SA1_BQ19_BUILD_CARD_20261219.md) records the owner's approval after [qualification](APP013_P08_SA1_BQ19_COMPLETION_20261219.md) at governance `f94b717`. The next useful result is evidence of whether the Build account can use the project's quota. [QP2](APP013_P08_SA1_QP2_COMPLETION_20261218.md) was inconclusive. The [QP3 template](APP013_P08_SA1_QP3_REVIEW_20261218.md) has six unbound references and an expired clock. Recommend preparing its matching single-permission review locally before risking three grants and an upload. Check remaining time, owner credential coverage and attendance through independent cleanup. A live test would need its own exact decision covering short-lived token issuance. No live decision is requested here.

## Candidate identity and limits

The [candidate](APP013_P08_SA1_BQ19_BUILD_PLAN_CANDIDATE_20261219.json) uses the native external schema with a null decision. Native authorization refused it. Its [request](APP013_P08_SA1_BQ19_BUILD_REQUEST_TEMPLATE_20261219.json) still requires a verified object generation. No executable operator, authorization, source archive or deployed image was produced.

| Item | Value |
| --- | --- |
| [BQ19 receipt](APP013_P08_SA1_BQ19_QUALIFICATION_RECEIPT_20261219.json) target | `80a0efb7-1938-4977-b903-f84c731ace6c` |
| Tool / application | `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` / `a33d0bedcc3b1386f5c0cbed438daa6bccadc716` |
| Scope SHA-256 excluding decision | `6e0366979a7b4bcd858f269aea16e85aff8d3a68182e44f057a67c6144d8f300` |
| Candidate file SHA-256 | `5464fb087fbb4fa59307ef6385091d93f5a601bcd962a4fbea522d503fef5bae` |
| In-memory archive | 416 entries, 610,578 bytes after pinning two Dockerfile Node references. SHA-256 `14c3d37d4e96aea8fe980b00d0f5250612f75a435ddca951ba4985751f010956` |
| Shared ceilings | 40 CLI calls, 220 direct HTTPS requests, two cache reads, zero SQL. Internal SDK request count unknown. |

## Access, cost and cleanup if later approved

BQ19 verified the owner's access. The proposed Build would first require absence of each grant for `signmons-build@signmons.iam.gserviceaccount.com` before granting Storage Object Viewer on `gs://signmons_cloudbuild`, Artifact Registry Writer on `us-east5/signmons` and Logs Writer on project `signmons`. These grants lack automatic expiry. IT1-R4 concerns only the owner's temporary ability to obtain access tokens for that identity.

After a 420-second wait, the runner would upload once with a create-only condition, verify generation and bytes, and request one 600-second cloud-platform token. It then checks repository download and upload permissions, project logging and `serviceusage.services.use`, and source access as that identity. Keep those checks even if QP3 eventually passes. A missing quota permission blocked simulated submission after the upload. An uncertain upload could leave a retained object.

One submission would allow 120 seconds queued and 1,200 seconds running, including Docker build and push with the same image declared as output. At the [published default pool rate](https://cloud.google.com/build/pricing) of USD 0.006 per e2-standard-2 minute, 20 minutes of compute would be USD 0.12 before credits. **USD 0 authorized.** The candidate carries the prior review's proposed USD 1 contract maximum. It cannot enforce a provider spending cap. Free usage, transfer, scanning and total cost remain unknown. BQ19 observed seven days of bucket soft deletion, zero lifecycle rules and zero repository cleanup policies. Retained source, [images](https://cloud.google.com/artifact-registry/pricing) and logs could continue to cost money.

Reconcile uncertain submission without resubmission. Only cancel a verified owned Build. Require terminal success, source generation, step and registry digests and independent verification that all three owned grants are absent. Preserve later policy changes. Report uncertainty or residuals and stop adoption. Verify worker exit and owned directory removal while retaining safe evidence, the shared lock and SDK cache. Local cleanup leaves cloud artifacts in place. No deployment, billing change, payment, SQL or customer action.

## Fixed times under review

All times are Eastern on December 19. The [06:44 renewal plan](APP013_P08_SA1_IT1_R4_0644_PLAN_20261219.json) fixes the prospective start. [TR67](APP013_P08_TR67_RESULT_20261219.json) established coverage through 7:30 for qualification only. Actual expiry is unknown.

| Time | Required condition |
| --- | --- |
| Before 7:39:30 a.m. | Resolve quota access and review the precise operator, cost, cleanup, attendance without overlap and separate one-use decisions. |
| 7:39:30 to before 7:39:35 | Modeled credential admission with a 3,570-second minimum. Discard all SDK output. |
| 7:40:30 / 7:40:45 / 7:40:55 | Command, worker and independent purge deadlines. One conditional cache check after clean exit must establish expiry strictly beyond 8:39. |
| 7:41 / 8:01 | Proposed Build start and exclusive submission cutoff. Both native phases recheck the current credential and cache. |
| 8:26 / 8:32 / 8:38 | End forward work, normal cleanup and independent closeout. |
| Before 8:39 | Finish private purge before qualification ends. Minting grant and availability end at 8:40. |

The [timing model](APP013_P08_SA1_BQ19_BUILD_CREDENTIAL_TIMING_20261219.json) adapts TR67 in isolation with inert children and synthetic cache data. The 85-second deadline leaves five seconds for handoff. A hypothetical 3,600-second lifetime from 7:39:30 leaves only 30 seconds beyond purge. Real SDK latency and independent proof transfer remain unverified. The old four-minute procedure cannot fit. Require a tested bounded handoff before any live review. If time runs out, stop and reassess attendance and expired prerequisites. Never retry or move these operations automatically.

## Offline review steps

1. Compare the receipt target and both hashes above with the [evidence](APP013_P08_SA1_BQ19_BUILD_LOCAL_VALIDATION_20261219.json). Check the null decision, placeholder generation and zero authorized spending.
2. From the focused governance worktree run only the two offline validators below. Compare the first JSON by value. Compare timing outcomes ignoring elapsed seconds.

```sh
python3 -I -B APP013_P08_SA1_BQ19_BUILD_LOCAL_VALIDATION_20261219.py.txt
python3 -I -B APP013_P08_SA1_BQ19_BUILD_CREDENTIAL_TIMING_20261219.py.txt
```

3. Check all 891 Build SDK pins, six refusals and four simulated outcomes. Only success submitted. Insufficient coverage stopped before grants. Missing quota permission and uncertain upload stopped before submission. All synthetic roots were removed. The timing model checked 1,326 pins, accepted one second beyond expiry threshold, rejected equality and skipped cache reads on late or nonzero exit. It refused early purge, missing worker exit and purge at deadline.
4. In the focused backend under `evidence/APP-013/p08-sa1-release-local-20261129`, `python3 -B -m unittest test_release test_qualification test_integration` passed all 96 tests, including contention, interruption and recovery. The offline BQ19 validator reproduced its saved evidence. This change only adds governance, review fixtures and documentation. Application lint, build, browser and database QA have no changed target.

The same accepted 2B job still needs its Sandbox payment, matching signed event and durable gate. No walkthrough milestone changed.
