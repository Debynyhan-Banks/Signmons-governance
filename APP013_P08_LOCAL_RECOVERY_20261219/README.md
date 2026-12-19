# CallDesk 3A recovery decision

**December 19, 2026 · APP-013 / 3A / P08 / SA1 · Local engineering complete · External execution on hold**

Keep the same admitted 2B job. Stop repeating the quota probe. Resolve the account's policy once before preparing another attended window. Retain the five-second response limit and revocation checks. A fresh operation cannot safely start from the middle of checkout today.

The [approved card](CARD.md) covers four deliverables. All four are delivered here. The release remains **DISABLED**. R72 remains **AUTH_OUTCOME_UNKNOWN**. No new live evidence or product acceptance. Four of eight walkthrough milestones are accepted (50%). R1 newly closed remains 0/27. No scope deviation.

## 1. Why the late 401 is inconclusive

[R72](../APP013_P08_R72_CLOSEOUT_HANDOFF_20261129.md) recorded a request timeout with no HTTP status. [RL1](../APP013_P08_RL1_CLOSEOUT_HANDOFF_20261129.md) found one matching historical route and minute, 401 after 6.740539245 seconds. The record lacks exact attempt correlation and a guard failure category.

[Guard experiment](auth.mjs) uses the compiled RequestAuthGuard, AsyncLocalStorage, scoped diagnostic logger and native responseDeadline with a simulated Firebase verifier. It requires checkRevoked and checks five distinct attempts concurrently. The guard result describes authentication only.

| Controlled condition | Caller | Guard stage and outcome |
| --- | --- | --- |
| Fast valid | Accepted | AUTH_CONTEXT / ACCEPTED |
| Missing tenant | 401 | CLAIMS / MISSING_TENANT_IDENTITY |
| Wrong issuer | 401 | ISSUER_AUDIENCE / ISSUER_MISMATCH |
| 6,740 ms, still active at verification | Timeout | AUTH_CONTEXT / ACCEPTED |
| 6,740 ms, disabled at caller timeout | Timeout | SDK_VERIFY / USER_DISABLED, 401 |

[Coordinator experiment](cleanup.mjs) injects a delayed response through runChild with the existing synthetic database, identity and HTTP ports. The coordinator recorded AUTH_RUNTIME_READ / REQUEST / TIMEOUT, disabled and revoked the synthetic identity, confirmed application disablement, closed with no cleanup residuals, then received a late result. No second job read or journal change followed. The two experiments isolate a plausible race. They do not establish when Firebase evaluated the real account or why the historical request was slow.

For a future approved diagnostic use the exact operation, job, revision and GET request ID, correlate BEGIN and END by attempt, and retain only the allowed timing, stage and category. A late ACCEPTED result points to latency. USER_DISABLED requires checking the cleanup timeline. A claim error points to identity mapping. Missing or ambiguous correlation stays unknown. Never delay cleanup to force a pass.

## 2. Build comparison and minimum proposed change

| Evidence | October 20 P07 | December 19 SA1 |
| --- | --- | --- |
| Inputs | [Approved historical operation](../APP013_P07_REPAIRED_IMAGE_BUILD_PROPOSAL_20261020.md), app 465e12c, 576 files | [BQ19 candidate](../APP013_P08_SA1_BQ19_BUILD_REVIEW_20261219.md), app a33d0be, 416 entries, only two Node base references pinned, immutable builder |
| Common permissions | Existing signmons-build identity, bucket Object Viewer, repository Writer, project Logs Writer. All three independently removed | Same three planned memberships, plus verified temporary impersonation authority for the operator and separate effective permission checks for the Build identity |
| Submission | SDK submission at 22:00:29 UTC. Terminal success observed at 22:04:16, independent verification at 22:05:15 | Create-only upload, generation/hash readbacks, explicit Cloud Build create, 120 s queue and 1,200 s runtime. The 3,480 s window includes cleanup and purge. No submission |
| What it proves | Historical success for that source and access state only | BQ19 at 07:12:12 Eastern checked owner access. Build access stayed PENDING_POST_GRANT. [QP3](../APP013_P08_SA1_QP3_COMPLETION_20261219.md) at 07:33 returned HTTP 200 and an empty object. Purge verified 07:37:06. UNKNOWN / OMITTED_FIELD |

Backend evidence at f4df7fc lives under evidence/APP-013. Compare p07-repaired-image-build-result-20261020.md with p08-sa1-release-local-20261129/{transport,qualification,build,launch}.py. The current authenticated transport sends x-goog-user-project. Google requires [quota project permission](https://docs.cloud.google.com/docs/quotas/set-quota-project). The [Logs Writer role](https://docs.cloud.google.com/iam/docs/roles-permissions/logging) does not establish that permission. An empty [permission result](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/testIamPermissions) cannot identify the responsible policy. No proof of a specific IAM defect.

**Proposed ordering only.** [Offline comparison](build.py.txt) verifies the exact source digest and rearranges the existing method in memory. After the same synthetic membership grants and 420 s wait, mint once and check the repository and project before uploading. Recheck the token horizon before upload and before principal source readback. Preserve generation, byte, hash, identity, digest and independent grant cleanup checks. No backend change, new permission, or runnable release packet.

| Fixture | Existing uploads / submissions | Candidate uploads / submissions |
| --- | --- | --- |
| Success | 1 / 1 | 1 / 1 |
| Short owner coverage | 0 / 0 | 0 / 0 |
| Permission omitted or missing quota | 1 / 0 | 0 / 0 |
| Upload acknowledgment lost or source drift | 1 / 0 | 1 / 0 |
| Stale token after simulated delay | Outside comparison | 0 / 0 |

Only success reached synthetic BUILT. Every fixture ended with no owned memberships left. The reorder still requires grants and hence cannot replace the policy decision. Lost upload can leave a stored object. Never resubmit on uncertainty.

**Credential handoff.** [Historical timing model](../APP013_P08_SA1_BQ19_BUILD_CREDENTIAL_TIMING_20261219.json) left five seconds from independent purge to start and only 30 seconds of nominal slack for a 3,600 s lifetime. TR67 proved coverage through 07:30 only. The 07:41 candidate was never approved. BQ19 (08:39) and IT1-R4 (08:40) cannot be shifted or reused.

For separate review, combine minimum lifetime admission with the forward owner credential step before mutations. The previous TR67 config-helper discarded output. The current print-access-token parser expects a bare token. They are different interfaces. Do not append a helper flag to the token command or feed it JSON. A bounded helper followed by the existing token and matching cache check would need its own reviewed inventory, SDK pins, time and call budget. The synthetic model uses the real immutable cache reader on disposable records. At one second beyond purge the matching value passed. Equality, one second short, drift and failed helper stopped before grants. Independent closeout checked coverage again. No real SDK behavior or live handoff demonstrated.

## 3. What can be recovered

[Browser runner](payment.py) uses a temporary copy of the pinned connected fixture, real application services, local TLS PostgreSQL 16 and Chrome. The checkout provider, account, identity, manual payment and signing key are synthetic. A single USD 125.00 fixture deposit is used per isolated job. All browser test pages are restricted to loopback. No real Checkout was opened.

| Interruption | Observed result |
| --- | --- |
| Policy saved | [Replay](interrupt.mjs.txt) returned the same job version. Zero payments. Reload continued with the existing bridge. Fresh native entry rejected existing terms |
| Creation response lost after commit | The UI reported an uncertain result. Reopening a tab in the same context recovered the original pending session. One creation and one payment row |
| Manual completion simulated before delivery | Removed the synthetic open session. Recovery refused with 409. The gate stayed locked. Forged, foreign, unpaid, wrong mode, amount and currency could not settle it |
| Matching signed webhook | [Concurrent duplicate and replay](settle.mjs.txt) produced one transition. Reload, replay via a new service and a late failure left SUCCEEDED and UNLOCKED |
| Browser closed | Fresh context and reused bootstrap both returned 403. [Persisted readback](close.mjs.txt) after normal closure stayed unlocked. Forced browser exit while pending left one pending row and LOCKED, with bridge closed, synthetic endpoint disabled, actor disabled and no calendar operation |

The native recovery predicate still rejects prior terms or payment activity. Intermediate probes use the persisted row with the expected disabled actor projected. Final checks use the actual disabled row. A surviving session can recover a link. A complete restart needs a separately reviewed way to reconcile the existing request before any further action. Do not rebind, create another payment, replay a consumed operation or unlock from a redirect. A closed browser does not itself trigger cleanup in this test. The abrupt-exit fixture signals loss to the presenter, which allows the coordinator to close. Real crash detection and live event delivery remain unverified.

## 4. Decision and external work still required

**Next decision for Debynyhan Banks** — permit local preparation of a single read-only policy explanation for signmons-build@signmons.iam.gserviceaccount.com on project signmons for serviceusage.services.use. This is qualification only. Use the verified project number and exact principal, permission and resource in [Policy Troubleshooter v3](https://docs.cloud.google.com/policy-intelligence/docs/reference/policytroubleshooter/rest/v3/iam/troubleshoot). Check service availability and caller visibility first. Do not replay the old four-tuple controller or enable an API. Require a matching tuple and conclusive overallAccessState. If unavailable or incomplete, stop for an administrator's redacted explanation. If allowed, reconcile the request identity and quota header. If the only gap is a missing allow, review a time-limited binding for just the [supported permission](https://docs.cloud.google.com/iam/docs/custom-roles-permissions-support). Deny or boundary restrictions need their administrator. No role or binding is proposed for execution here.

| Subsequent checkpoint | Authority, owner and observable finish | Exposure |
| --- | --- | --- |
| Policy explanation | Owner approves exact read and authentication separately after local review. Cloud administrator resolves missing visibility. No granting or enabling | No spending authorized. Confirm any API and logging charges first |
| Build readiness | Engineering prepares reviewed ordering, credential handling and source pins. Owner approves any change to the execution model, each live credential check, temporary token-issuance renewal, any proved policy repair, fresh qualification and attendance without overlap. Verify project, billing, services, storage, registry, identity, policies, SDK and credential coverage through purge | SDK retries/cache changes possible. No new spend assumed or approved. Changes require separate least-privilege scope, expiration and independent readback |
| Build and cleanup | Separate owner grant and cost decision for exact three temporary memberships, storage upload, principal token and checks, one submission, status, reconciliation or owned cancellation, registry proof and independent cleanup. Require BUILT and verified absence of all owned grants. No automatic expiry for the three memberships | [Published compute rate](https://cloud.google.com/build/pricing) USD 0.006 per e2-standard-2 minute gives USD 0.12 for 20 minutes before credits. USD 1 proposed allowance remains unapproved and is no billing cap. Storage, image, transfer and log retention costs unknown |
| Staging qualification and release | Follow [R2](../APP013_P08_SA1_R2_RELEASE_COMPLETION_CARD_20261129.md) with fresh approved service, traffic, identity, secret-version, ACL and database readbacks. Separate owner approval for isolated tagged revision, temporary identity, seven versions and bindings, role and sessions, health, retirement and independent verification. Preserve normal traffic. Require DEPLOYED_RETIRED plus exact Build receipt before adoption | Cloud Run, database, logs, network, registry and secrets costs unknown. Establish allowance and residual retention first |
| Authentication only | Owner approves fresh isolated operation, required runtime and IAM activation, restricted key, temporary synthetic operator access, token exchange, protected same-job GET, scoped diagnostic/log reads, revocation, disablement, key deletion, retirement and independent purge. Exact future diagnostic window starts at least 900 s after deployment purge and lasts at most 4,500 s. No payment during this stage | Provider, logs and resource usage unknown. No automatic retry |
| Same-job Sandbox and acceptance | Resolve the full restart gap before risking another checkout. Requalify job, policy, account, destination, endpoint, API version, mode, signing secret and existing activity. Separately approve a compatible operation and release binding, any temporary access, Sandbox endpoint activation, manual test payment, matching signed delivery, readbacks, endpoint disablement and independent cleanup. Owner accepts only after persisted gate and negative/replay evidence | No real charge or refund. Confirm provider and infrastructure cost before proceeding. No booking, live billing, production data, deployment to production or marketing work |

All live windows require exact fresh evidence and approval. No appointment is scheduled. Current new spending authority is USD 0. No customer action. The next observable engineering result is a decision on the single quota permission, followed by reviewed access and timing evidence before any Build.

## Reproduce and review

1. Use the adjacent focused worktrees in [CARD.md](CARD.md) on the reviewed Mac with the installed Node 24.12.0 dependencies, Python 3.14, PostgreSQL 16, OpenSSL, Chrome and Playwright. The backend dependency is the local f4df7fc commit, four ahead of its remote at review. The governance push does not publish those pre-existing commits. Stop on source drift. No provider sign-in required.
2. From focused governance run `zsh APP013_P08_LOCAL_RECOVERY_20261219/verify.zsh`. It builds and lints a private source archive with a copy of node_modules, runs Jest from the focused checkout, then executes authentication, cleanup, Build comparison and browser tests. Temporary fixtures are removed. The legacy bridge dependencies also use the focused checkout's existing dist. No existing source manifest or operational decision is edited.
3. Compare the JSON lines with [results.json](results.json). Build arrays list upload count, submission count and final state in that order. Cache arrays list forward and independent results. A failed helper leaves only independent readback. Browser crash true means the presenter observed a simulated forced close while pending. Verify both the locked path and the settled path in the assertions.
4. In the focused backend run `npm run arch:check`, then under evidence/APP-013/p08-sa1-release-local-20261129 run `python3 -B -m unittest test_release test_qualification test_integration`. Run the governance checks listed in AGENTS.md and both whitespace checks. No external operator command is part of this review.

### Verification record

The combined local run on December 19 from 13:13:42 through 13:15:10 UTC exited zero. Build, lint, 2,706 Jest tests (three skipped), 86 native tests, five guard cases, one native delayed closeout, five credential cases, 13 Build comparisons and three TLS browser cases passed. The separate SA1 suites passed 96 tests. The BQ19 offline validator matched 891 SDK pins and the credential timing fixture refused equality, nonzero exit and late return. QP3 synthetic validation matched its saved JSON exactly. Governance passed 25 tests. No new live operation was attempted.

Earlier disposable-copy Jest runs missed scripts and Dockerfile and returned 500 where four existing rate-limit cases expected 429. The isolated copy cause for the status difference remains unknown. Those two suites passed all 73 tests from the actual focused checkout. The full suite passed there without altering expectations. The first tab recovery run used a page-owned context that closed with the tab. The final test uses an explicit context and separately checks stranger rejection and browser loss. An intermediate run ended before the payment runner existed. The complete rerun above supersedes these harness failures.

The backend's unrelated AGENTS.md, renewal artifacts and build state remain outside this change. Withdrawing this evidence requires only a governance revert. No cloud rollback is needed.
