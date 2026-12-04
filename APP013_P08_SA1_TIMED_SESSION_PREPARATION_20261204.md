# SA1 timed session preparation

APP-013 / 3A / P08 / SA1. Backend `64c506e12cbd8f199e431ff0ca6bee45f173f7b7`. The owner directed continuation from `4452cdf`. The remaining customer criterion is same-job Sandbox payment with a signed event clearing the payment gate. Current company credential coverage is unknown.

## Bounded credential check before the IAM change

The previous credential receipt verified only 40 minutes for an expired operation. The proposed TR55 check uses the existing company credential, one conditional SDK refresh at the 55-minute threshold and up to one immutable cache read. It requires validity strictly beyond qualification purge, 50 minutes after the lead-in starts. Limits are one 60-second CLI call with output discarded, up to three seconds of owned process cleanup, one eight-second cache check, zero direct HTTPS or remote SQL, and $0 additional allowance. SDK internal authentication requests remain unknown. Closeout is by minute 3 and owned local purge before minute 4. The existing SDK cache is preserved. A failed, late or uncertain result stops before IAM.

Reused the actual credential entry and checked 1,326 SDK pins. Synthetic coverage, exact-boundary expiry refusal, nonzero SDK exit, and one-use execution passed. Missing no-overlap confirmation refused before reservation or SDK dispatch. An initial synthetic test used the earlier fixture date in the template's own file references and stopped at entry. Corrected both date references and reran the fixture successfully.

## IAM repair and dependency order

The A7 package and operator now use separate explicit filenames. All reviewed request and cleanup logic still comes from IT1-R1. The renamed inputs passed 31 source pins, 882 SDK pins, 19 synthetic transaction cases, three full-entry cases and two reused process tests. The actual cloud gap remains the historical IT1 result of `getAccessToken=false` for the company principal. A fresh repair attempt revalidates the actor, role, account and policy before either potential IAM write and verifies the permission after the bounded propagation interval.

Let minute zero be the confirmed credential start. The plan places the IAM repair at minute 4 with purge by 26, qualification at 32 with purge by 50, and Build at 61 with purge by 119. The conditional IAM expiry is minute 120. The initial coverage proof serves repair and qualification. Build needs its separately approved credential check 90 seconds before Build to prove more than 58 minutes of validity from Build start. Each external action needs its own exact review and decision. If approvals or cleanup miss a cutoff, the corresponding downstream operation stays blocked.

The implementer can bind absolute times after the owner confirms a fresh two-hour window with no overlap. The first exact external decision covers the credential check. Success is verified coverage plus owned-root absence. The next separate repair decision binds the exact grant expiry and both possible writes. Release is DISABLED. AUTH_OUTCOME_UNKNOWN. Acceptance 4/8, 3A open, R1 newly closed 0/27. No scope deviation.
