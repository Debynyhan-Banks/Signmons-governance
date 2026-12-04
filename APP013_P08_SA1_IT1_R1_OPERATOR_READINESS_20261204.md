# IT1-R1 operator locally validated

APP-013 / 3A / P08 / SA1. Backend e01ef47a39204acd8c232053b97d0a5e73fc2710. Entry review 461a86c, owner-approved IT1 design 9728269 and read-only IT1 result 30782b5. The owner said “proceed” to continue this inert preparation. The live operation plan and decision are absent. Package SHA256 a69054d462498eb8fa8d30dfacc714c1b721e9ad960b66284ab7b31642727312. The frozen design scope is unchanged.

The operator implements the exact single-permission role and one time-limited binding in the reviewed card. It reuses the IT1 company credential, pinned project, immutable account ID digest, typed role/policy response, source and SDK guards, and independent ownership checks. The role is an administrative object that persists. The sole conditional binding targets the company principal on the one build service account. An exact future decision must bind the UTC expiry and accept both potential writes. The binding permits OAuth token minting as that service account until its condition expires. The 600-second lifetime used later by the Build code does not reduce that IAM authority.

## Exact request and state handling

The two 30-second CLI invocations match IT1. On the full branch, the 12 direct calls are the five existing prerequisite reads, one role create, one role readback, one fresh version-3 allow-policy read, one service-account policy write, then final role and policy readbacks and one effective-permission check after 420 seconds. Each HTTPS request is limited to ten seconds and each call to 65,536 bytes. Zero SQL and zero direct cache reads. SDK internal refresh, retries and persistent cache effects remain as reviewed for the same CLI vectors. Internal SDK request count UNKNOWN. Direct retries and redirects are disabled. Additional allowance is $0 and is not a provider billing cap.

- Check the company project permissions, exact account ID and five effective account permissions. Stop on sufficient existing build access, changed actor/resource, unavailable role ID or conflicting policy. Apply no IAM write on these branches.
- Create only SignmonsBuildAccessToken with the exact GA role and one permission. Its description records the reviewed operation UUID. Require a matching typed create acknowledgment and an independent exact role readback before binding. A rejected or uncertain create ends forward work. Matching definition readback after a timeout is insufficient to establish ownership.
- Re-read policy with version 3. Compare it to preflight and stop on unrelated drift or an invalid etag. Apply the original etag and one exact conditional binding in a version-3 policy envelope, with updateMask bindings,etag. Preserve all unrelated fields, memberships, condition semantics and audit configurations. The operation UUID and approved UTC expiry determine the exact condition title and expression. A policy conflict or rejection ends the write attempt.
- After the one planned propagation interval, reread the role and policy. The final reads use the existing readback budget. A write timeout can leave state in place. If the exact role and semantic policy delta plus all three permission flags are verified, record verified access while retaining uncertain acknowledgment separately. If the exact grant is present but effectiveness has not propagated, record that distinction and stop. No automatic retry, overwrite, teardown or rollback. Google publishes eventual policy propagation, not a fixed seven-minute guarantee.

Raw user token, role/policy contents, numeric ID, etags, unrelated principals and error text are transient. Finite stage/outcome/reason labels, per-call status, exact permission flags, host-safe operation binding and process/cleanup fields are retained. All writes are separately reserved and counted. The one-use root/lock blocks duplicate entry and independent purge begins only after worker exit and expiry of admission.

## Review timing and additional build prerequisites

The operator validates one fixed repair start S, planned qualification and build starts and exact UTC expiry. Launch is before S+60. Role dispatch is before S+240 and policy dispatch before S+600. Final reads finish before S+1200. Local cleanup by S+1260, purge before S+1320. The planned qualification starts at least six minutes after the maximum repair purge. Build starts at least five minutes after the qualification's 18-minute purge. The maximum 58-minute Build purge ends strictly before expiry, which is at most S+7200. These bounds fit mathematically. Actual scheduling, credential coverage and approval for the downstream operations remain separate.

Two build-window dependencies remain unresolved before scheduling the expiring repair:

1. The installed gcloud identity projection can omit disabled for an unset field. The actual current Build preflight rejects omitted disabled with BUILD_IDENTITY_STATE, while explicit false passes and true refuses. The local installed-SDK projection test and inert Build gate witness reproduced this. IT1's retained enabled state and BQ8 do not prove whether the actual Build CLI response includes explicit false. Resolve current contract compatibility through a narrowly approved actual observation or a separately reviewed bounded correction; no backend or manifest change was made here.
2. Build requires the exact company cache token used by its CLI and proof of validity strictly beyond its 58-minute purge. TR54's previous 40-minute coverage is both shorter and stale. A timing budget alone does not establish credential lifetime or build admission. Stage the appropriate just-in-time credential review for Build and the successive qualification and build decisions before setting the binding activation and expiry.

These are prerequisites for using the grant during the planned build window. Repair execution is not scheduled. The owner/IAM administrator retains exact mutation and duration authority.

## Validation and handoff

31 current and committed source files and 882 installed SDK pins matched. Passed 19 transaction cases, three full-entry cases with current authority guards and synthetic transport, six additional wire/deadline cases and two reused process tests. Tests cover a known role collision, ambiguous create, fresh etag and policy drift, timeout, exact role/policy readbacks, account digest mismatch, delayed effective access, exact time condition, terminal refusal, interrupted write, one-use admission, held lock and independent exact purge. The full-entry check caught that closeout looked for the start in the decision instead of the bound plan. Fixed it, verified and removed the exact owned synthetic residue, and reran successfully. No actual configuration, credentials, cloud resources or IAM writes were accessed for local validation.

The operator template, closeout, execution package, assembly inputs and validation evidence are adjacent. The compiler and tests run with pinned Homebrew Python 3.14.2 using -I -B and temporary synthetic roots. See the frozen governance and architecture checks. Local cleanup and an expired binding are distinct; future role or binding removal requires separately scoped authority and a fresh policy read. No automatic provider cleanup occurs.

Completed the local repair operator and inert proof. Remaining are the downstream build contract and credential checks above, a concrete timed review, exact owner mutation approval and one live repair-and-verification attempt. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

References:
- https://docs.cloud.google.com/iam/docs/reference/rest/v1/projects.roles/create
- https://docs.cloud.google.com/iam/docs/reference/rest/v1/projects.serviceAccounts/setIamPolicy
- https://docs.cloud.google.com/iam/docs/access-change-propagation
