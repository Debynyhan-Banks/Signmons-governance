# BQ20 · December 19, 2026 · Read-only qualification review

APP-013 / 3A / P08 / SA1 — December 19 BQ20 prepared and tested offline at backend 4736bd9. See APP013_P08_SA1_BQ20_FINAL_REVIEW_20261219.md. HOLD for Debynyhan Banks to decide one read-only qualification at 4:23 p.m. Eastern with continued attendance and no overlap through 4:41. No live approval, final plan or dispatch. Engineering must recheck source, exact decision, target, timings and cleanup. TR69 covered strictly beyond 4:41. IT1-R5 expires 5:46. Both consumed. No retry or late start. Automated qualification and current Build quota access UNKNOWN. No IAM change, upload, Build or spending. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted walkthrough 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## Decision boundary

The [section card](APP013_P08_SA1_BQ20_CARD_20261219.md) covers local preparation only. The [candidate](APP013_P08_SA1_BQ20_PLAN_CANDIDATE_20261219.json) has a null decision and no qualification receipt. Nothing is scheduled. The confirmed 3:50–5:50 p.m. Eastern session covers the proposal. Require a separate exact one-use owner decision before 4:23 p.m. Eastern with availability and no other operator through cleanup. Stop if approval, attendance, timing, evidence or resource checks fail. No fallback or reuse.

| December 19 Eastern | UTC | Limit |
| --- | --- | --- |
| 4:23 to before 4:24 p.m. | 21:23–21:24 | Admit one matching qualification only. |
| Before 4:38 | 21:38 | End provider reads. |
| Before 4:40 | 21:40 | Verify normal worker exit. |
| After 4:24 and before 4:41 | 21:24–21:41 | After exit, independently check call counts, exclusive lock, private files, removal and absence. |

At most 20 company CLI calls, 40 direct HTTPS requests, one conditional owner credential cache read, zero SQL, USD 0. SDK authentication, internal retries and persistent cache maintenance may occur. Internal request count is unknown. No operation retry, IAM write, quota assignment, Build account token minting, upload, Build, deploy, billing change, payment, extra spending or customer action. No downstream approval.

## Evidence and unresolved checks

- [TR69 result](APP013_P08_TR69_RESULT_20261219.json) and [cleanup](APP013_P08_TR69_LOCAL_CLOSEOUT_20261219.json) at `81e9cbd0d063c2b968a74a7d4e30c83aac62b05e` support the qualification horizon only. [R5 result](APP013_P08_SA1_IT1_R5_1555_RESULT_20261219.json) and [cleanup](APP013_P08_SA1_IT1_R5_1555_LOCAL_CLOSEOUT_20261219.json) at `0d7029c9623ae911e3add9a90c663bb44573ced2` verify one policy change, unchanged role, three effective permissions and local removal. Independent R5 process group absence was unmeasured. See the card for timestamps.
- The proposed check uses debynyhan@signmons.com and project signmons. Filtered environment fixes account, project, interpreter and logging. The live cache gate must reject unsafe configuration, missing owner, overrides or inadequate coverage. No real configuration or credential was checked here. Current access and service status remain UNKNOWN.
- Compare the [candidate](APP013_P08_SA1_BQ20_PLAN_CANDIDATE_20261219.json) against BQ19. New tool and dependent manifests, operation and target IDs, window, private purge and prospective expiry. Inventory still matches all 18 descriptors. Read account, pinned project and billing status, seven enabled services, Build account identity, effective owner permissions, policies, bucket, repository, target collisions, retention and public registry metadata. Owner repository permissions now include [tag read](APP013_P08_SA1_COORDINATED_20261219/TAG_CORRECTION.md). Test inputs cover typed CLI and HTTPS projections, duplicate, missing and null fields, malformed responses, denial and registry redirects. No change to customer data contracts.
- A valid live receipt would cover the single target below through 5:45 p.m. Eastern, one minute before grant expiry. This is a bound from the [coordinated offsets](APP013_P08_SA1_COORDINATED_20261219/README.md). It does not schedule a Build. The Build principal's own access remains pending separate verification. Do not infer quota access from the owner's permission. The same-job Sandbox payment, signed event and durable gate remain open.

## Offline verification

From focused governance with the sibling backend at `4736bd99b1c19811c71fba9f7c9ef09b345df0b4`, run only the [offline validator](APP013_P08_SA1_BQ20_LOCAL_VALIDATION_20261219.py.txt) before a live decision. It requires absence of the final plan, owner decision, result, closeout and temporary paths.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_BQ20_LOCAL_VALIDATION_20261219.py.txt | cmp - APP013_P08_SA1_BQ20_LOCAL_VALIDATION_20261219.json
```

[Saved evidence](APP013_P08_SA1_BQ20_LOCAL_VALIDATION_20261219.json) verifies source, two dependency manifests, 878 SDK file pins, derived target URL, synthetic environment and the exact operator binding with execution mocked. All 22 refusal checks passed. Of six fixture paths, only complete evidence qualified. Missing tag access, interrupted project read, identity failure, insufficient cache coverage and object collision returned QUALIFICATION_UNKNOWN without receipts. Synthetic roots purged and isolated closeout export verified. All 130 adjacent SA1 tests passed. No real credentials, provider calls or writes. Application lint, build, database and browser QA have no changed target.

Engineering must compare the reviewed files, both repository tips, actual time and validated inputs immediately before any separately authorized entry. The [operator template](APP013_P08_SA1_BQ20_OPERATOR_TEMPLATE_20261219.py.txt) has two pending placeholders for the exact decision commit and digest. Only the corresponding committed decision reference may replace the null decision. Require no existing attempt and the canonical operation lock. Use isolated Python with assertions enabled and bytecode disabled. The [independent closeout](APP013_P08_SA1_BQ20_CLOSEOUT_TEMPLATE_20261219.py.txt) needs confirmed worker exit, the exact final plan digest and an exclusively created empty private export directory. Keep only the sanitized result, call ledger, valid receipt if any and independent cleanup evidence. Preserve SDK cache and global release lock. Unconfirmed exit, receipt, cleanup or residuals mean stop. Never accept a provisional export alone.

| Binding | Value |
| --- | --- |
| Operation | `2712c4d6-ddcb-4e60-a2da-e5cf8dccf7a2` |
| Prospective target | `ad251c21-8d54-456b-bc21-90718c01014e` |
| Application source | `a33d0bedcc3b1386f5c0cbed438daa6bccadc716` |
| Runner manifest | `a006c7853be03883cd3f8a53320a257637e1ab4c54e0e4e4d68c2046f223a6c8` |
| Scope excluding decision | `82bca7532161893e1406b2c36bcc871b3b9f4a8b4ec2cdd7817f2b3fc7f468ed` |
| Candidate | `4ee6a28fdbe777e0bb87a5ee4b485e4ecfe18e4d5a9009e7a5e04f9f47d311d9` |
| Operator | `672c9f95301fa61d50c0322631c09faa9129bd3338407c9d5de546bb86bfc3b3` |
| Closeout | `1a7c37e0a83e9a5acef9bd4c83a041e28031eea26cdd50aabfb54d31a95c78bb` |
