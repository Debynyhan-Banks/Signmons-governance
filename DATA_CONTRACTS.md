# Data Contracts

## BookNow local test office

[APP-035 G03](TICKETS/APP-035.md#g03--prepare-the-eternity-test-office) · January 2, 2027 · Local preparation only · No saved records

**Office.** [The Eternity profile](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/b7c01d2a8abe4ff02ec259b17a62f7364f04ebd9/booknow/eternity-office.mjs) uses one local tenant, company `eternity`, Crew 1, local owner and connection identifiers, logical choice `eternity-booknow-test` and `America/New_York`. The label is Eternity-BookNow Test. No email, Google ID, credentials or real service terms. A private [in-memory store](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/b7c01d2a8abe4ff02ec259b17a62f7364f04ebd9/booknow/calendar-store.mjs) exercises the existing HVAC diagnostic recovery rules with temporary sample terms. Only read the current selection, disconnect or close. No exposure through the sample office catalog, booking or calendar editor. Opening another instance yields an independent selection version.

**Operator.** Running the [local summary](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/b7c01d2a8abe4ff02ec259b17a62f7364f04ebd9/booknow/eternity-calendar.mjs) prints the office, crew, zone, label, callback and unverified status and closes the store. It never listens. Calling the separate integration function requires a trusted office, a separately reviewed target and a web client. Check the seven profile fields before starting the [one-time check](#booknow-office-calendar-connection). Require the current version and an explicit secondary ID and expected data owner. Never derive Google identity from the local label. Disconnecting or closing the office invalidates the choice.

**Callback.** The [operator listener](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/b7c01d2a8abe4ff02ec259b17a62f7364f04ebd9/src/scheduling/booknow-calendar-connect.ts) binds only to IPv4 loopback at port 4219. Both consent and exchange use `http://127.0.0.1:4219/oauth2/callback`. A bind failure stops the attempt. No alternate port. Only disposable Cedar and Maple tests may explicitly choose port zero. The private start and result URLs retain their per-attempt nonce. Never register a start or result URL. No change to Firebase. The local address carries no evidence of Google registration.

## BookNow office calendar connection

[APP-035 G03](TICKETS/APP-035.md#g03--check-the-office-connection) · January 2, 2027 · Local operator only · No persistent data change

**Boundary.** A trusted caller supplies a web client ID and secret in memory, an office with `selectionForCheck(company)` and an independently reviewed [dedicated test target](#booknow-test-calendar-selection). The [fixed callback](#booknow-local-test-office) applies to operator checks. The [original entry point](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/29cff6fcda67b0268e9cd3caaf243b84c5afa373/src/scheduling/booknow-calendar-connect.ts) refuses to listen if the current selection and target differ. Require the reviewed data owner to be the expected signed-in account for this first test. No public controller, default client, account hint, environment lookup, automatic launch, scheduler integration or route from the unauthenticated examples.

**Browser.** Open only the generated IPv4 loopback link. A same-origin empty form POST starts sign-in or cancels. The callback requires the one-use random state and one code. Wrong or repeated state values cannot exchange a code. A matching callback consumes the state even on rejection. The result redirect removes query parameters. Pages use no-store. The listener closes after five minutes without completion or one minute after an outcome, or earlier when the caller closes it. The caller receives only an outcome and must keep the temporary URL and all OAuth inputs private.

**Google.** The [consent flow](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/29cff6fcda67b0268e9cd3caaf243b84c5afa373/src/scheduling/booknow-google-oauth.ts) requests online access with S256 PKCE, `openid`, `email` and `calendar.calendarlist.readonly`. Do not combine prior scopes. Require exactly these grants, accepting Google's userinfo.email spelling. Refuse a refresh token. Exchange once. Check the returned bearer against UserInfo for a verified email matching the reviewed address and a nonempty subject. Only then allow the same bearer to read one exact CalendarList entry. The existing checks for secondary ID, data owner, role, zone and deletion still apply. No event, free/busy, list enumeration or write request.

**Limits and outcomes.** The [reader](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/29cff6fcda67b0268e9cd3caaf243b84c5afa373/src/scheduling/booknow-google-http.ts) bounds decoded JSON to 16 KiB per response. Server calls reject redirects and do not retry. The provider sequence has a 20-second deadline including the eight-second calendar cap. The office reader runs outside provider calls. Recheck the selection at start, before exchange, before calendar access and after the read. A change or disconnect gives STALE. Calendar differences give MISMATCH. Failed account verification, an unreadable response or an office read failure during the attempt gives UNAVAILABLE. Cancellation or consent denial gives CANCELLED. MATCHED establishes metadata agreement at that point only. No reusable authorization, database row or booking results. A Google permission could survive a future sign-in. No provider revocation runs here.

## BookNow test calendar selection

[APP-035 G03 preparation](TICKETS/APP-035.md#g03--verify-the-test-calendar-selection) · January 2, 2027 · Local only · No route or schema change

**Office.** In recovery mode only, [selectionForCheck](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/aa712686add78fafd22f79da3062ff63dceef544/booknow/calendar-store.mjs) reads the approved primary service under the office lock. Require the current office’s owner or admin, HVAC diagnostic, standard service visit, rule A and Crew 1. Ignore draft terms. Require the latest active, connected and verified selection. Never seed calendar settings on a check. Return only tenant ID, company slug, crew, owner ID, connection ID, logical calendar ID, selection version and approved service zone. An absent choice, a disconnect or ineligible terms yield null. An access or integrity error stops the check.

**Inputs.** The [checker](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/aa712686add78fafd22f79da3062ff63dceef544/src/scheduling/booknow-calendar-check.ts) takes an independently reviewed target, a current office read and a tenant, owner and connection bound transport. The target repeats all eight selection fields, adds purpose `dedicated-test`, an explicit secondary Google calendar ID and expected data owner email. These inputs are server responsibilities. No user form, stored target, live transport or default credentials. No registration in the scheduler. The [reader](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/aa712686add78fafd22f79da3062ff63dceef544/src/scheduling/google-calendar-list-reader.ts) accepts only a narrow lowercase group calendar ID format. It encodes the ID and asks for kind, ID, data owner, access role, time zone, primary and deleted on that single entry. No event data. Release the office lock before calling the transport. One GET attempt, no redirect or retry, eight seconds for the request and body. Separate local lock waits apply.

**Outcome.** Return a single `outcome` field. Before sending, reject missing or changed selections, invalid targets and mismatched connections as INELIGIBLE. After sending, check the live local selection, target and connection again. A change gives STALE, including a switch back to the original choice under a new version. A failed office read, timeout, non-200 response or unreadable payload gives UNAVAILABLE. An object failing the [metadata rules](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/aa712686add78fafd22f79da3062ff63dceef544/src/scheduling/booknow-calendar-binding.ts) gives MISMATCH. MATCHED requires the exact CalendarList entry, data owner and service zone, writer or owner role, and absent or false primary and deleted flags. Never return raw metadata or error details. Store no verdict.

**Boundary.** Synthetic transports and offices only. A future live connector needs an independently verified account, explicit read authority and a bounded response size. A match proves neither test isolation nor permission to book. Recheck actual access before any later operation. Existing [confirmation](#booknow-opening-confirmation) still creates only a local sample event.

## BookNow opening confirmation

[APP-035 G02 confirmation](TICKETS/APP-035.md#g02--confirm-the-offered-time) · SCR-BN-005 through SCR-BN-007 · January 1, 2027 · Local fictional data

**Scope.** Reuse the [read-only check](#booknow-sample-openings), [overlap day](#booknow-shared-capacity) and [visit ledger](#booknow-test-visit). The shared example is Cedar’s Jan 5, 2027 9:30–10:30 a.m. Eastern heating diagnostic. Revision 2 costs $99 due at the visit. Use the standard residential household at 101 Sample Lane, 44113. Verify the current office context on every request. Reject private offers, other offices and alternate schedule, journey, comparison, guided or calendar modes for this review. The saved Jan 12 test visit remains independent.

**Read.** The setup server adds `BookNow-Opening-Review: 1` to a matching demo openings reply and the shared crew day GET. This identifies the available interface only. No field, URL or lookup reserves time. Under `/api/eligibility-demo/cedar-air/visit`, GET returns the visit, boolean availability, the day’s `epoch` UUID and nonnegative `dayRevision`. The server fixes the household and approved service. Only use the current review for agreement.

**Write.** Same-origin JSON POST `/confirm` takes exactly `intent` (new lowercase UUIDv4), `accepted: true`, service `revision`, `epoch` and `dayRevision`. Never accept client terms, time, crew or contact fields. In one SQLite write transaction recheck the current offer, eligibility, schedule version and whole trip using the [shared calculation](#booknow-scheduling-compatibility). Verify the booking, crew job, local event and matching capacity claim with the original intent and reference before committing. Protect travel until 11. A phone claim can consume the time without generating an online receipt. The office’s two capacity buttons and Run both remain simulations.

**Recovery.** A successful confirmation returns only `receipt`. Exact replay returns the verified original without a new write, even after pause. A paused, stale, occupied or changed review returns 409. Reject malformed input with 400. Unknown or inconsistent records prevent confirmation and reopening. After an uncertain result, read only. POST `/status` takes just the original intent and returns its receipt or null. GET `/office` returns matching booking, job and event records or null. Keep the intent out of replies and URLs. The tab saves only the intent and sample epoch for this submission, separately from the Jan 12 example.

**Lifetime.** The browser example lives in memory until the local server stops or the operator resets the overlap day. The existing revision-checked reset removes only that sample’s verified links and records together, rotates the epoch and restores the original phone work. Require a new review for the new sample. Wednesday is independent. A sample reset is never a real cancellation. No Google data, provider verification, notification, payment or external write.

## BookNow scheduling compatibility

[APP-035 G02](TICKETS/APP-035.md#g02--align-booknow-and-dispatch-openings) · January 1, 2027 · Local scheduling read

The [homeowner check](#booknow-sample-openings) and `SchedulingService.getBookNowOpenings` share a [server-side function](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/82109178c70f78a62da417591696596388da9f59/src/scheduling/crew-openings.ts). Keep the existing HTTP shapes, [crew controls](#booknow-shared-capacity) and CallDesk slot path. No new endpoint or write authority.

- **Resolve before reading.** The caller verifies the office, current approved service ID and revision, coverage, matching property and crew qualification. Only server-resolved terms and a verified office address may supply `ApprovedBookNowVisit`. The function checks field validity and agreement within the inputs. It cannot establish freshness or office access. Do not bind these objects directly from a request.
- **Eligible visit.** Use the approved standard residential heating or cooling diagnostic, rule A, fee in cents and duration in 15-minute increments. The address and service must share a ZIP. Keep the seasonal tune-up on office review. Requests consume no time.
- **Fresh crew day.** `CrewSchedule` must match company, calendar owner and service zone. Use the current clock, local date and hours, start interval, notice, travel, busy intervals, protected time, buffered jobs and effective online limit. The sample uses a zero limit during pause. The service returns no times when scheduling is disabled.
- **Read result.** Return date, zone and on-site UTC intervals only. Protect the full trip internally. Preserve the difference between a full day and a failed check. Neither a previous read nor the local capacity claim creates an appointment, job, payment or calendar event. Confirmation needs a separate fresh check.

## BookNow operations rehearsal

[APP-035 T29](TICKETS/APP-035.md#sprint-10--rehearse-operational-failures) · SCR-BN-023 · January 1, 2027 · Local QA

**Boundary.** `node booknow/operations-preview.mjs` on IPv4 loopback 4202 starts a fresh [pair of offices](#booknow-full-journey). The exercise creates one confirmed Cedar visit and one approved Maple request with no time reserved. Its origin serves GET `/operations.html`, `/operations.css`, `/operations.js` and GET or POST `/api/operations` only. No operator login, user input fields, real notifications or provider calls. Only use fictional records on a private device. Closing the launcher normally removes this exercise’s temporary directory. Keep interrupted runs separate. Never offer a public link.

**Command and result.** A same-origin JSON POST up to 512 bytes takes only `action` and the last reviewed `version`. Serialize reads and writes. Each completed action rotates the version. Return only `version`, `stage`, `calendar`, `paused`, `visit` (matched), `request` (preserved) and the ordered `trail` of event names. Never return office records, contact data, booking identifiers, dates, fees or raw exceptions. Keep responses uncached. The support trail lasts one process and records simulated assignments through the current stage.

| Action | Verified stage and effect |
| --- | --- |
| Initial GET | ready, Cedar service visits, open, empty trail |
| misroute | alert after a saved switch to Cedar overflow. First trail entry is detected. |
| pause | paused, Cedar only. Maple stays open. |
| escalate | escalated, simulate no reply and assign backup |
| acknowledge | acknowledged, backup accepts responsibility |
| rollback | restored, Cedar service visits selected under pause |
| verify | verified, original Cedar visit and Maple request checked under pause |
| resume | resolved, Cedar open, one visit and one separate request |

**Checks.** After detection each further event uses its stage name. Check the two local office summaries and calendar settings on each status read and before acting. Allow only the expected Cedar calendar or pause field and corresponding version to change. Read back each settings change. Keep the original job and event on Cedar service visits with one scheduled sample reminder. Maple’s approved request must still have no job or event. These separate reads cannot guarantee a single snapshot across two offices.

**Recovery.** Reject bad input (400), disallowed origin (403), stale, skipped or pending actions (409) and unverified records (503). During uncertainty hide prior claims and offer Refresh only. GET reconciles a pending change from the observed settings. Never repeat a write on refresh. If the settings are unchanged, keep the prior stage. A mismatch prevents a success claim. Check again before reopening, even after verification. No unattended monitoring, real routing, backup restore or authority for hosted operations. [Local results](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/8bad40382c53a1b3e7967a3ab76849337f845dc7/evidence/APP-035/t29.md).

## BookNow full journey

[APP-035 T28](TICKETS/APP-035.md#sprint-10--repeat-the-full-journey) · SCR-BN-022 · January 1, 2027 · Local QA

**Entry point.** `node booknow/full-journey-preview.mjs` serves GET `/full-journey.html` and `/full-journey.css` on IPv4 loopback port 4201. The guide contains six links and no data entry or collection API. Each company has a separate temporary loopback port and fixed local owner. Preserve [existing routes and office checks](#booknow-two-businesses). A path for the other company returns 404. A role or company in a URL cannot change the owner selected by the listener. Local users can open either example. Hosted authentication and company authorization remain unverified.

**Storage.** A fresh `tmp/full-journey-*` directory holds one setup database with SQLite application ID 28 and the existing office decisions. The `full_journey_ledgers` table pairs each company with a distinct device and inode identity for its sample visit file. Bind both in one transaction after successful initialization. Check the saved mode before setup initialization and under its lock. The initial read waits up to three seconds for a writer. Reject mixed modes, missing files or changed identities. A running office retains its file checks. Normal shutdown closes all three servers and removes the disposable directory. A forced stop can leave the directory for inspection. No copying between runs or migration of existing examples.

**Cedar & Air.** `cedar-air.sqlite.a` uses the [direct move](#booknow-rescheduling) and [outside change checks](#booknow-external-calendar-changes). Keep the Cedar response marker and conflict behavior. The $99 visit moves from January 12 to January 19 with a new code entry and agreement. Verify one booking, job, event and active sample reminder after the move. Cancellation keeps the reference and original record identities, closes the event and stops the reminder.

**Maple Air.** `maple-air.sqlite.c` uses request rule C. Disconnect, accept and approve one request without holding a time. Reconnect Maple overflow through [calendar recovery](#booknow-calendar-recovery). A new review can offer January 21 at $125. Reconnection never supplies customer agreement. No reservation, job, event or destination record for the pending customer decision. Keep Cedar move and outside edit controls unavailable. No extra fields or operations on the office APIs.

## BookNow access and recovery

[APP-035 T27](TICKETS/APP-035.md#sprint-9--check-accessibility-and-recovery) · SCR-BN-001, SCR-BN-002 and SCR-BN-020 · January 1, 2027 · Existing local interfaces only

**Homeowner and office.** The original Cedar & Air preview renders whole-hour Eastern slots. Availability starts tomorrow and skips Sundays. After confirmation, compare the returned date and time to the saved slot in the same tab, even after Eastern midnight. Match service, ZIP, listed price, simulated source, a valid preview reference and any previously known reference. Accept only confirmed or cancelled states. A cancellation reply must show cancelled. A fresh status read can still show a confirmed visit. Show the original reference and explain that cancellation was unsuccessful in that case.

**Unknown outcome.** Apply a ten-second request timeout. Disable repeated actions while the write is pending. On timeout, unreadable reply or inconsistent booking, withhold success. **Check status** sends only the existing read-only `POST /api/cedar-air/status` with the same intent. A mismatched read leaves another check available. A null result directs the reviewer to the office list before starting over. This cannot recover the in-memory office across a server restart. The browser draft and reference belong to the original tab.

**Guided setup.** Retain the existing ten-second timeout and saved revision rules. Keep the pending status outside the busy main region, disable the switcher and repeated submission while waiting and focus the affected step or error. **Refresh** reads saved setup, the approved visit when present and the office when rechecking a match. Never automatically repeat approval or confirmation. Temporary test profiles, clock substitutions and delayed replies exist only in browser QA. No new route, field, permission, storage format, provider call or contact.

## BookNow usability rehearsal

[APP-035 T26](TICKETS/APP-035.md#sprint-9--prepare-the-usability-review) · SCR-BN-021 · January 1, 2027 · Fictional examples only

**Read-only review materials.** `node booknow/usability-preview.mjs --review` binds IPv4 loopback on 4200. GET only for `/usability-review.html`, `/usability-guide.html` and `/usability-review.css`. The fragments `#homeowner`, `#office`, `#owner` and `#notes` select local views of the same document. No form submission, response endpoint, storage or automatic timing. Only a printed, blank template is provided. The moderator controls what is shown. The card links do not prove identity or restrict access to the guide.

**Temporary examples.** Without the flag the kit and three independent examples bind separate ephemeral loopback ports. A and B each use the original in-memory sample at 8 p.m. Eastern on January 11, 2027. Use the original Website query when opening a fresh tab. C uses a new instance of [guided setup](#booknow-guided-setup). The launcher does not reuse the owner’s saved directory or modify booking APIs.

| Example | Inputs and expected outcome |
| --- | --- |
| A homeowner | ZIP 00000 then 44113. A competing household uses its own intent. A rejected first time stays unavailable. An alternate confirmation keeps the first household’s intent and has a distinct reference. |
| B office | B receipt and B office share one origin. Duplicate the review before confirmation and submit the same request twice. Require the same reference, one Website appointment, then one cancelled record and restored capacity after cancellation from the original receipt. |
| C owner | Blank setup for Cedar & Air. Use a blue brand and $129 pay-at-visit diagnostic. Require matching preview terms, private approval, homeowner agreement and matching reference on the booking, job and local event. |

**Notes and retention.** Normal shutdown closes all listeners, discards A and B and removes only the launcher’s own temporary directory for C. Close the browser tabs to release their session state. A forced exit may leave a `tmp/usability-test-*` directory for inspection. No study records in the examples or repositories. After separate recruitment and session approval, define note access, use, deletion and withdrawal. Require informed consent before observation. Keep [participant results](BOOKNOW_PILOT_SCORECARD.md#proposed-usability-round) blank for rehearsals. Stop for wrong amounts, duplicates, false confirmations, lost capacity, cross-business exposure or real data.

## BookNow guided setup

[APP-035 T25](TICKETS/APP-035.md#sprint-9--guide-the-first-private-booking) · SCR-BN-020 · January 1, 2027 · Local review on 4199

**Identity and boundaries.** The process supplies the fictional Cedar owner or admin. Check role, active tenant and slug on every request, including assets and cached visits. The user-facing name and color never select a company. The page `/guided-demo/cedar-air` and the JSON endpoints below share one sample. Limit writes to the loopback origin and JSON bodies up to 4096 bytes. No other setup, cancellation, publication, provider or customer route on this listener. No real identity verification.

**Saved setup.** Use `/api/guided-demo/cedar-air` as the base. Return `{revision, draft, approved, step}` from each setup operation. Start with revision 0, eight empty strings and no approval. Every draft field must be present. Business name, service name, description and exclusions use the editor limits of 60, 80, 240 and 160 characters. Color can be blank or a six-digit hex color starting with #. Fee is text up to 16 characters so a partial entry can survive. Rule is blank or A. Calendar owner is blank or crew-1.

| Operation | Exact input | Effect |
| --- | --- | --- |
| GET base | None | Resume the first incomplete step. Check business name, then service name, description, exclusions, price and payment rule, then crew. Step 4 allows review. |
| PUT base | `{expectedRevision, draft}` with `businessName, color, serviceName, serviceDescription, exclusions, fee, rule, calendarOwner` | Append to the private draft history and advance its current revision in one transaction. No service approval. |
| POST `/approve` | `{expectedRevision, acknowledged:true}` | Require saved step 4. Lock the private offer, save service revision 1 and approve revision 2 in the same transaction. Compare the draft and both service snapshots on every subsequent read. |
| GET or POST `/homeowner` | Read or use the [existing journey](#booknow-complete-path) verify and confirm actions with the current version | Only after approval. Keep job and event IDs out of this response. Recheck eligibility, capacity and the [office pause](#booknow-shared-pause) on confirmation. Exact confirmation retries return one receipt. |
| GET `/office` | None | Require a current BOOKED result with a verified booking, job and local event. Return the journey office result plus `matched:true` and the fixed sample source `Website (sample)`. Compare the identifiers, terms, time, state and fee with the homeowner result before showing a match. |

**One test visit.** Approval accepts a numeric fee with one to four whole digits and optionally one or two decimal digits. Use integer cents. Trim text and default a blank color value to #176650. The fixed diagnostic uses rule A, 60 minutes, Crew 1, a sample home in 44113, America/New_York and January 12, 2027 at 9:30 a.m. The displayed code 246810 simulates verification. Confirmation also requires revision 2 and explicit homeowner agreement. No payment, message or live calendar write.

**Failure and recovery.** Reject bad input with 400, unauthorized context with 403, unavailable tenant or route with 404, wrong method with 405, stale edits or invalid transitions with 409 and incomplete approval with 422. Older drafts cannot replace a newer revision. An uncertain reply calls for a read. Preserve the entire stopped `tmp/booknow-s09/guided/` directory. In setup.sqlite the guided head must point to the latest revision. A read initializes visit.sqlite.a only after approval. Bind its local file identity before accepting any action. Unverified storage returns 503 or prevents startup. A partial initialization or replaced ledger requires inspection. No cross-machine restore or hosted transaction guarantee.

## BookNow concurrent changes

[APP-035 T24](TICKETS/APP-035.md#sprint-8--test-concurrent-changes) · SCR-BN-019 · January 1, 2027 · Cedar on 4198

**Scope.** An isolated copy of the [external calendar preview](#booknow-external-calendar-changes) uses the same routes, server controls, SQLite format and [rescheduling](#booknow-rescheduling) rules. One household, one occupied January 12 visit and one January 19 alternative. Both moves use the same valid offer, version and terms. The office edit or deletion and the cancellation use the same original reference and version. No new public route, schema, provider or notification.

**Commit order.** The office writer lock precedes the visit transaction. The first valid change determines what can still be applied. Read back the saved result after restart. A replay is never a fresh agreement on a different date.

| First committed change | Remaining requests on the original version | Saved result |
| --- | --- | --- |
| Move | An identical move returns the same receipt. The old cancellation and office change return 409 STALE. | Same reference and IDs on January 19. The January 11 sample email stops. One January 18 reminder remains scheduled. |
| Office edit or deletion | Customer actions return 409 CALENDAR_REVIEW. Repeated office action returns 409 STALE. | Original time held and no reminder. The office sees the mismatch. The homeowner sees a reference without either time. |
| Cancellation | Both moves and the office change return 409 STALE. Exact cancellation replay returns the canceled receipt. | Existing local records are canceled. No active reminder. Availability still depends on office rules. |

A pause blocks a new move. Resuming invalidates the old move offer. An existing visit may still be canceled using its current version during a pause. Its time stays closed while paused. A later replay of a previously committed move reads the cancellation without reviving it.

**Browser.** In this example a move, cancellation or simulated office change signals other listening tabs on the same origin to read their own saved state. Only the refresh instruction crosses tabs. Discard a response when another change was signaled during the request. Clear pending choices. Only the cancellation prompt for the currently displayed receipt can submit. A missing response hides the previous receipt and offers a GET through Refresh. Separate profiles and devices need Refresh. No cross-device push or automatic resubmission.

## BookNow external calendar changes

[APP-035 T23](TICKETS/APP-035.md#sprint-8--check-external-calendar-changes) · SCR-BN-018 · January 1, 2027 · Cedar only on 4197

**Boundary.** Reuse [rescheduling](#booknow-rescheduling) in its own local directory. The server selects this example and sends `BookNow-Calendar-Demo: 1` on Cedar journey pages and successful journey API responses. Setup has SQLite application ID 23. The separate simulated event lives in `external_events` in the visit database. Never upgrade a previous sample in place. No real Google calls, identities, reminders or appointments.

**Comparison.** A confirmation creates a matching event. Moving updates it. A normal cancellation records its removal. Check the original company, crew, calendar, connection, owner, destination version, job ID, event ID, reference and visit version on read under the office lock. A subsequent calendar choice cannot retarget this event. In the ordinary view only the office receives `external`, either null or an object with `status` MATCHED and ISO UTC `start` and `end` matching the job.

**Simulation.** Only POST `/api/company-demo/cedar-air/office` accepts exactly `action` (editEvent or deleteEvent), current `version` and booked `reference`. The server moves the simulated event one hour later or marks it deleted and clears both times. Deletion may also follow an edit. In the same transaction, stop the scheduled sample email, rotate the version and compare the saved result. Roll back on any mismatch. Keep the original booking, job, local event copy and slot BOOKED. This prevents a second assignment. Never infer cancellation from external deletion or write the local time back.

**Review.** For either discrepancy, homeowner GET returns only `state` REVIEW, `version`, `reference` and `notice` null. Office GET and simulation results add the original `calendarName`, local `records` (booking, job, event) and `external` (status EDITED with later times or DELETED with null times). Hide receipts, notices and customer actions. Same-origin tabs can request a new read via BroadcastChannel. No visit details travel on that channel. On uncertain replies use Refresh for a GET. Other browser contexts need a fresh read.

**Failure.** Malformed or wrong-view simulations return 400, forbidden role 403, unknown office 404 and stale simulation 409 STALE. Valid homeowner actions during review, including retries, return 409 CALENDAR_REVIEW. Missing, damaged or inconsistent records cannot establish deletion or availability. A missing or replaced setup or visit file during service blocks reads and writes with 503. Preserve the consistent stopped directory for recovery. This local exercise ends with office review. No automatic resolution or provider recovery is implied.

## BookNow rescheduling

[APP-035 T22](TICKETS/APP-035.md#sprint-8--reschedule-safely) · SCR-BN-017 · January 1, 2027 · One local Cedar example on 4196

**Scope.** Reuse the Cedar endpoints and ownership checks in [two businesses](#booknow-two-businesses) in a separate directory. Only the Cedar direct path is served. A new sample seeds the approved diagnostic and Cedar service visits. The setup database uses SQLite application ID 22. Never open an earlier comparison directory in this mode. The synthetic household starts with separate prior permission for one Basic email reminder. No contact address, text delivery, authentication provider, fee collection or external appointment.

**View.** Add `move` to both homeowner and office GET and POST results. Its fields are `moved` (boolean), `officeVersion` (UUID), `calendarVersion` (destination UUID or null), `alternative` (null or ISO UTC `start` and `end`) and `reminder` (null or email `channel`, ISO UTC `due` and SCHEDULED `state`). Offer January 19 only for a current, unmoved January 12 booking while the office accepts changes, access to the original calendar is verified and the crew is available including travel. Both visits run 9:30–10:30 a.m. Eastern, one week apart in this fixed example. Only the actual saved time appears in the receipt, sample notice and office records. No reminder before booking or after cancellation.

**Change.** POST to `/api/company-demo/cedar-air/homeowner` with exactly `action: "move"`, the visit `version`, `reference`, approved `revision`, displayed `officeVersion` and `calendarVersion`, offered `start`, `accepted: true` and the fresh six-digit sample `code` as a string. Check the trusted role, company, approval, sample household, prior booking and versions. Recheck service eligibility, hours, crew, travel, conflicting work, pause and destination under the writer lock. Retain the original event destination. Returning to that same calendar requires a fresh review. A different calendar cannot acquire the event. Keeping the current time sends no request.

**Atomic result.** In the existing visit transaction, stop the old reminder, update the same booking, job and event, insert the new reminder, rotate the visit version and record the consumed move and office and calendar versions. Do not store the code. Read back all records before commit. The appointment stays BOOKED. The booking reference, job and event IDs, fee, intent and original destination stay constant. Only the date changes. The `visit_reminders` table allows one SCHEDULED email per reference due 24 hours before that visit. Keep STOPPED rows for old dates. A subsequent cancellation stops the active reminder.

**Recovery.** A lost response means the result is unknown in the browser. Hide the old receipt and offer a read-only Refresh. An exact replay returns the verified current result, even after cancellation. No automatic retry, fallback time or second move. Refuse malformed or office moves with 400, forbidden context with 403, unknown company with 404 and stale, unverified, paused or unavailable changes with 409. Inconsistent data or failed write verification returns 503. Roll back the whole change on write or readback failure. This transaction covers only the local calendar substitute.

## BookNow two businesses

[APP-035 T21](TICKETS/APP-035.md#sprint-7--compare-two-businesses) · SCR-BN-016 · January 1, 2027 · Local comparison only

**Office selection.** The 4194 listener supplies the fixed Cedar owner and `cedar-air`. The 4195 listener supplies the Maple owner and `maple-air`. Match the path to the listener before serving a view. Check the trusted tenant, company and role even for a cached visit. These are local sample identities. Anyone with local access can open either example. Never expose this reviewer as hosted access control.

**Records.** The initial launch creates both approved services, calendars and visit ledgers in a fresh comparison directory. Both approvals use `primary`, revision 2 and “Heating & cooling diagnostic”. Only the selected office supplies the terms, schedule and Crew 1 destination. Cedar uses A, 44113, $99, 60 minutes Eastern and Cedar service visits. Maple uses C, 60601, $125, 90 minutes Central and Maple overflow. Each has one test household. The shared setup holds one `comparison_offices` row per tenant with unique company, UUID version, pause flag and saved approval. Verify that approval and an active calendar record under the setup lock. The visit files are `cedar-air.sqlite.a` and `maple-air.sqlite.c`. A missing visit file prevents that office from restarting. Do not create fresh setup over remaining visits or substitute a different ledger.

**Visit.** GET and POST `/api/company-demo/{company}/{homeowner|office}` use the [complete path actions](#booknow-complete-path) and [recovery checks](#booknow-calendar-recovery) for that office. Add `notice` to both views. Return null for READY and VERIFIED. REQUESTED and APPROVED show the request number and explain that no time is reserved. BOOKED uses the booking reference, local time and fee. CANCELLED uses the original booking reference and states that no payment is due. Generate text from the checked record on each read. No queue, delivery or consent inferred. Original event destinations survive a change of settings.

**Settings.** GET, PUT and POST `/api/calendar-demo/{company}` retain the recovery operations. Return `paused` and `officeVersion` alongside the calendar version. An additional POST accepts exactly `{action: "pause" | "resume", version, officeVersion}`. Require both current versions and a change of state. Rotate the office version and verify the stored change. Check approval, update and read back settings in the same transaction. Neither reconnect nor resume clears the other stop. Read current state after a missing reply.

**Failures.** Reject another office or missing route with 404, unauthorized roles with 403, unsupported methods with 405, malformed changes with 400 and stale decisions or blocked confirmations with 409. Inconsistent persisted decisions or failed verification return 503. Never offer a new time on uncertain state.

## BookNow calendar recovery

[APP-035 T20](TICKETS/APP-035.md#sprint-7--recover-a-disconnect) · SCR-BN-013 to SCR-BN-015 · January 1, 2027 · Isolated local reviewer on 4193

**Settings.** Extend [calendar selection](#booknow-calendar-selection) with a `connected` boolean. The initial test connection exists with no calendar selected. GET and PUT retain their previous meanings. POST to `/api/calendar-demo/{company}` accepts exactly `{version, action: "disconnect"}` for an active choice or `{version, action: "reconnect", calendarId}` during an outage. Recheck current owner or admin, tenant, company, connection, calendar owner, crew and the allowed choice under the setup writer lock. Return the full saved settings on success. Retain the previous ID only as a label while offline. Ordinary saves cannot reconnect. Reject a stale version or inapplicable action with 409 STALE, unexpected fields with 400, unauthorized role with 403, unknown company or choice with 404 and inconsistent data with 503. Read back after a missing response. Never retry automatically.

**Ordering.** Every change retires one selection and appends a fresh version including connection state in the verified snapshot. A disconnected version supplies no destination. The same writer lock protects confirmation. A visit committed before the outage keeps its original destination, reference, replay and local cancellation. A later confirmation receives 409 PAUSED. Returning to the same calendar still invalidates earlier agreements with 409 STALE. Recovery does not change the approved service rule, office decision or previous event.

**Screens.** The joined visit adds `bookingSuspended` for the connection stop independently of `paused` for the manual office switch. Either prevents new confirmations and sets availability false. The customer sees a generic pause. Only the office sees the calendar details. A request-only service still accepts requests and approval without holding a time. The diagnostic never becomes a request. No selection means no available time even if the connection is healthy.

**Office control.** Office day adds `calendarState` (ready, unselected or disconnected) and `calendarVersion`. A pause keeps the existing payload. Resume requires the displayed calendarVersion alongside action and the office version. Under the office lock reject a missing version with 400 and an outdated one with 409 before clearing the pause. Clearing a manual pause while still disconnected cannot restore calendar access. Reconnecting cannot override a manual pause.

Keep the simulated recovery data separate from other previews. The local catalog is fixed. No provider revocation, busy-time reconciliation, hosted role enforcement or real cancellation was exercised.

## BookNow calendar selection

[APP-035 T19](TICKETS/APP-035.md#sprint-7--bind-each-calendar) · SCR-BN-015 · January 1, 2027 · Synthetic local office

**Boundary.** Only the opt-in calendar reviewer on 4192 exposes these settings. The trusted local context supplies tenant, user and role. Recheck owner or admin and the company on every operation including a cached journey. Each company has one fictional connection and owner, Crew 1 and two permitted calendars. The running reviewer uses Cedar. Maple settings require a separate matching fixture. This server provides both sample views to the local reviewer without production authentication.

**Settings.** GET `/api/calendar-demo/{company}` returns `{company, businessName, crew, owner, connection, calendars, calendarId, version}`. The connection and owner are display labels. Each choice has an id and name. The first authorized read creates an unselected version, with null calendarId and no default write destination. PUT accepts exactly `{version, calendarId}` and returns the complete saved view. An unchanged current selection preserves the version. A change atomically retires the old selection and appends a fresh version, including a return to a previous calendar. No request can supply identity, role, owner, crew or connection. Unknown choice or wrong company returns 404, unauthorized role 403, invalid fields 400, obsolete version 409 and inconsistent stored facts 503. A stale, incomplete or missing save response requires an explicit refresh before another edit.

**At confirmation.** The [full journeys](#booknow-complete-path) retain the [shared booking pause](#booknow-shared-pause). Inside the same setup writer lock check the active tenant, business, crew, connection, owner, calendar and saved version against the synthetic catalog. Bind the final review to the current selection version or an unselected null. Changing the selection invalidates an outstanding agreement. Refresh and agree again. No calendar means no selectable time or booking. A request and office approval can still exist without a reservation. Preserve the service, eligibility, availability and pause checks.

**Receipt.** In the same visit transaction create exactly one `calendar_destination` for the event with eventId, company, crew, connectionId, ownerId, calendarId, version and name. On read, replay and cancellation match that event and version against the original company’s saved selection history. A mismatch blocks readback. A later choice applies only to new confirmations. Only the office journey response adds `calendarName`, null before selection or the original name once booked. The homeowner receives no calendar metadata. Keep setup and visit files together for the lifetime of this local example.

**Navigation and limits.** The setup catalog adds `calendar: true` and office day adds `calendarSetup: true`. The office day controls the pause. Route confirmation only through the two joined paths. Other standalone booking examples and the independent homeowner day are unavailable here. Earlier ports retain their own data and response formats. No Google access, external calendar event, provider availability check, disconnect flow or hosted tenant isolation is claimed.

## BookNow shared pause

[APP-035 shared pause](TICKETS/APP-035.md#sprint-6--shared-booking-pause) · SCR-BN-013 and SCR-BN-014 · January 1, 2027 · Local only

**Boundary.** The journey server uses a single Cedar office for [the day](#booknow-office-day) and [both complete paths](#booknow-complete-path). Both views require the trusted local owner or admin. Check the office before initializing and again during journey access. The office day adds `shared: true` to its office response only on this server. The standalone day on 4189 omits the flag and retains its independent records. No route, query, header or body parameter selects a pause policy. Earlier isolated exercises stay outside this control.

**Behavior.** Keep the existing day pause and resume inputs. A successful setting change rotates the office decision, including when the day is already booked. Repeating the current setting leaves it unchanged. The two journey views always return `paused` as a boolean. Preserve the saved state, request and reference. While paused report `available: false`, withhold a new appointment time on screen and refuse new confirmations with 409 PAUSED. An unscheduled request may be received or approved. It cannot reserve a time. Keep prior receipts readable, exact retries idempotent and cancellations possible.

**Fresh agreement.** Bind each unbooked final review (A VERIFIED and C APPROVED) to the current office decision in its stored snapshot. On the next successful access after a change, refresh its opaque version without losing verification, office approval or request history. A previously open review cannot book after resume even when the customer missed the entire pause. Return 409 STALE. Require an updated review, explicit agreement, matching current approval and available crew capacity. Booking the January 28 opening alone leaves both other reviews valid. Clients refresh on request, with no background updates or automatic retry.

**Persistence.** The journey setup database holds the office day and its three local ledger tables. Initialize them in one transaction on first authorized access to a legacy setup with SQLite `user_version` 0 and none of these tables. Version 1 requires all four. Missing or inconsistent data fails with 503 SETUP_UNAVAILABLE. The earlier volatile journey day cannot be recovered. Older pending agreements without a decision must refresh. Existing receipts keep their identifiers. Acquire the setup writer lock before the journey transaction and retain it through that transaction's commit. A confirmation already committed before the pause remains a booking. A later attempt observes the pause. Each service retains its separate file.

**Review copy.** `node booknow/journey-preview.mjs --shared-pause` runs a separate copy on 4191 in `tmp/booknow-s06/shared-pause/`. The ordinary journey command on 4190 uses the same logic with its own directory when restarted on this version. Keep each complete stopped directory with the matching code. Never have different versions write the same data. An older binary cannot interpret a new pending review. Only synthetic visits are supported. No hosted access, calendar or messaging evidence.

## BookNow complete path

[APP-035 T17](TICKETS/APP-035.md#sprint-6--verify-the-complete-path) · SCR-BN-014 · January 1, 2027 · Local review only

**Scope and source.** Port 4190 has a separate private setup and one test household. Both views run under the same trusted local Cedar owner or admin. These perspectives do not provide production authentication. The new server shows the journey link via `journey: true` in the Cedar catalog. A brand-new example seeds the two sample approvals using the editor’s save and approve methods. The browser suite starts with a blank office and performs those actions in the editor. Neither path reads the earlier setup on 4189.

**Service selection.** Require exactly one matching approved service per rule. Both are HVAC service visits in ZIP 44113, Eastern time, without extra intake questions. A uses a 60-minute diagnostic, Crew 1 and January 12, 2027. C uses a 75-minute seasonal tune-up, office contact and January 21. Only the sample office can offer Crew 1 on that request. Both start at 9:30 a.m. and use the existing eligibility, calendar conflict and travel checks for a fixed residential heating example. Read the approved business name, color, fee, service name, exclusions and revision from setup. On first access pin that revision and service ID. Ignore unsaved or unapproved changes. Take the setup writer lock before opening or updating the journey. A superseded or ambiguous approval prevents new steps. Keep earlier receipts readable and cancelable.

**API.** GET `/api/journey-demo/cedar-air/{a|c}/{homeowner|office}` returns `version` (opaque UUID), `rule`, `visit` ([visit fields](#booknow-test-visit)), `color`, `exclusions`, `state`, `reference` (BN or null), `requestId` (RQ or null), `available`, `current` and [`paused`](#booknow-shared-pause). The fixed time in the C fixture is hidden from the screen until approval. Office adds `records`, null until booked. It then contains `booking`, `job` and `event` with matching terms, time, reference and state. Job and event share the job ID. Event adds its event ID. Neither view returns the booking intent. Website is a sample source.

POST exactly `action`, the displayed `version` and the action fields below to the same path. Each successful transition rotates the version. Return the updated caller view.

| Action | Who and condition | Additional fields | Result |
| --- | --- | --- | --- |
| verify | Homeowner, READY | code as six digits matching the displayed sample | VERIFIED, no booking or consent to reminders |
| request | Homeowner, C VERIFIED | revision | REQUESTED with one request ID and no reservation |
| approve | Office, C REQUESTED | requestId | APPROVED with no reservation |
| confirm | Homeowner, A VERIFIED or C APPROVED | revision and accepted true | Recheck terms and capacity, then commit BOOKED with one booking, job and local calendar event |
| cancel | Homeowner, BOOKED | reference | Retain original identifiers and terms. Mark all three records CANCELLED in one transaction. Recheck availability. No replacement in this example |

**Recovery.** Exact retries of request, approval, confirmation or cancellation return the latest saved result. A late confirmation cannot reverse cancellation. Use GET after a missing or invalid reply. Reject invalid actions or input with 400, access and route violations with 403 or 404 and unsupported API methods with 405. Conflicts return 409 SETUP_REQUIRED, INVALID_CODE, PAUSED, STALE, REVIEW_CHANGED or UNAVAILABLE. Unreadable or inconsistent records fail closed with 503 SETUP_UNAVAILABLE. The displayed code is a synthetic check only. T13 separately tests attempts, help and reminder choice.

**Retention.** Keep `setup.sqlite`, `visit.sqlite.a` and `visit.sqlite.c` under ignored `tmp/booknow-s06/journey/` until explicitly removed. No reset, production authorization, address lookup, provider message, external calendar, real job, payment or deployment.

## BookNow office day

[APP-035 T16](TICKETS/APP-035.md#sprint-6--rehearse-the-office-day) · SCR-BN-013 · January 1, 2027 · Loopback only

One local Cedar owner or admin can switch between the office and a single preverified fictional homeowner. The two screens are review perspectives. They provide no production authentication or customer isolation. The server picks the company, crew, household, source, time and approved service. The day starts at 7 a.m. Eastern on Thursday, January 28, 2027. It uses an existing phone dispatch block including travel and one website request awaiting review. The sample Google source makes no claim of Google access.

- GET `/api/day-demo/cedar-air/{office|homeowner}` returns `version` (opaque UUID), `state`, `visit` and `reference` (null until confirmed). Visit fields are `company`, `businessName`, `serviceName`, `revision`, `feeCents`, UTC `start` and `end`, and IANA `timeZone`. These describe the test offer even when it cannot be selected. Only OPEN allows review. BOOKED takes priority over PAUSED, then UNAVAILABLE, then OPEN.
- Office also returns `paused`, `visits` (visit fields plus `customer`, `source` and `reference`) and `requests` (`customer`, `source`, `reference`, `serviceName`, `feeCents`, `contact` and UTC `due`). A request holds no time. The homeowner sees no office lists or other customers. The [shared reviewer](#booknow-shared-pause) adds `shared: true` to the office response.
- POST JSON to the office path with exactly `action` (pause or resume) and current `version`. A change rotates the version, invalidating all earlier reviews. A repeat of the current setting with the current version leaves it unchanged. Neither action alters existing visits or requests.
- POST JSON to the homeowner path with exactly `action` (confirm), `version`, approved positive integer `revision` and `accepted` (true). The sample diagnostic is $99 due at the visit. Check consent, terms, pause, version and crew capacity before a new booking. A missing capacity signal blocks booking. A repeat of the winning review returns its saved reference even after a pause. Success returns the caller's updated view.
- Rejected action data returns 400 INVALID_DAY. Conflict codes are 409 STALE, REVIEW_CHANGED, PAUSED or UNAVAILABLE. Refresh and review current terms. An unreadable or inconsistent day fails closed with 503 SETUP_UNAVAILABLE. After a lost or unclear reply, read the saved state before considering another submission.

The isolated SQLite file `tmp/booknow-s06/day.sqlite` persists until removed locally. One writer transaction coordinates version and pause with the booking, job and sample calendar event. A read verifies the fixed fixtures, saved decision and linked records. The demo has no reset button. Disposable tests use separate stores. No live identity, dispatch, calendar sync, message, payment or provider action.

## BookNow visit reminders

[T15](TICKETS/APP-035.md#sprint-5--test-reminder-changes) uses SCR-BN-012 on loopback. Recheck the local Cedar owner or admin on each page and API call. This single reviewer can try both plans. These are isolated test examples, with no production subscription or role checks implied. Each has one fictional, already verified and booked 9:30–10:30 a.m. Eastern diagnostic. The customer has already allowed email. Phone verification never enables reminder texts.

GET `/api/reminder-demo/cedar-air/{basic|plus}` returns `plan`, `reference`, `version`, `status` (BOOKED), UTC `start` and `end` with milliseconds, booleans `moved`, `email` and `text`, `reminders` and `followUp`. Each reminder has `channel`, `due` (24 hours before the visit) and `state` (SCHEDULED, STOPPED, FAILED or NO_REPLY). Each plan, channel and due time has at most one row. Basic has email only. Plus can opt in to texts. Both start with one email reminder and texts off.

POST to the same path with exactly `action`, the current UUIDv4 `version` and the additional fields below. The server checks the version inside the write transaction, verifies the saved snapshot against the reminder rows and changes the version for each mutation. Return the complete updated example.

| Action | Additional fields | Effect |
| --- | --- | --- |
| save | `email` and `text` booleans | Stop pending reminders for disabled channels. Basic rejects text opt-in. An explicit renewed choice can restore a stopped reminder for this time. Completed outcomes never requeue at that time. |
| move | None | Simulate an already completed one-week move. Basic shifts January 12 to 19 and Plus January 26 to February 2, 2027. Retire pending reminders for the old time and schedule each permitted channel once. |
| fail or noReply | `channel` (email or text) and exact UTC `due` | Record the outcome only on a current permitted scheduled reminder. Set office follow-up for this visit time. Neither outcome cancels a visit or schedules a retry. |
| reset | None | Replace only the selected example, its history, reference and version. Stale tabs cannot edit its replacement. |

Follow-up is FAILED if a current reminder failed, otherwise NO_REPLY for an unanswered one, otherwise NONE. Earlier outcomes stay in history after a move. A preference change cannot erase an outcome. The ignored `tmp/booknow-s05/reminder.sqlite` retains both examples across restarts. The reminder store cannot edit the booking ledger, the T13 preference or the T14 inbox. No destinations, timer, dispatch, charges, calendar edits or external clients. The sample change does not implement T22 rescheduling.

Return 400 INVALID_REMINDER for bad inputs, 409 STALE for a mismatched version or inapplicable action and a generic 503 for inconsistent records. Use GET to reconcile an uncertain result. Never replay a write automatically.

## BookNow request inbox

[T14](TICKETS/APP-035.md#sprint-5--route-office-requests) uses SCR-BN-011 on loopback. The local Cedar owner or admin context controls both views. It is rechecked on the page and each API request. The two synthetic requests assume a completed phone check and use the approved Cedar seasonal tune-up, revision 2, office review only. The server assigns Maya Chen and a January 20, 2027, 5 p.m. Eastern reply deadline for both Tuesday requests. This is a fixed next-business-day example with no general holiday rules. No caller-selected customer, contact, deadline, company or notification preferences.

- GET `/api/inbox-demo/cedar-air` returns `serviceName`, `available` and two `requests`. Each has `id`, `customer`, `contact`, `received`, `due`, `status`, `offer` and `reference`. All instants use UTC with milliseconds. The display uses Eastern time. The server supplies RQ-101 and RQ-102. REQUESTED has no offer or booking reference.
- POST to the same path with exactly `action: "approve"` and `id`. APPROVED stores a unique offer per request. The offer includes a server-generated UUIDv4 intent and the [test visit fields](#booknow-test-visit) for this service, company, revision, price and time. Neither approval nor review holds a slot. The offer is only actionable while the opening remains available. Approval can still be recorded after the opening is taken.
- POST with exactly `action: "confirm"`, `id`, the complete unchanged `offer` and `agreed: true`. Under one SQLite write lock, verify the saved request and offer, review rule C and recheck crew availability for 9:30–10:45 a.m. Eastern on Thursday, January 21 plus 30 minutes of travel. This one office assignment leaves the service off the instant calendar. Store agreement, the $129 pay-at-visit booking, job and local calendar event together. BOOKED has a matching reference. A repeat returns the current inbox without a second booking. No crew, job ID or event ID is returned.
- Invalid input returns 400 INVALID_INBOX. Unapproved or mismatched terms return 409 REVIEW_CHANGED. An occupied opening returns 409 OCCUPIED without canceling the losing request. Unverifiable records return 503 SETUP_UNAVAILABLE. Read again after an uncertain reply before making a new decision.
- The ignored `tmp/booknow-s05/inbox.sqlite` retains the sample approvals, agreement and visit records across restarts. Keep it separate from the phone check and all earlier previews. Both roles share the local tester’s context. No separate customer authentication, live verification, notifications, real data, calendar or payment.

## BookNow contact check

[T13](TICKETS/APP-035.md#sprint-5--verify-contact-choice) uses SCR-BN-010 on loopback. The server checks the Cedar owner or admin context on the page and on each API call. One simulated household uses a sample phone ending in 0142. The [diagnostic terms](#booknow-test-visit) apply to March 9, 2027. This separate day and store never authorize an earlier demo, live messaging, a real appointment or an office request.

**Transport.** POST `/api/contact-demo/cedar-air` with exactly an `action`, a lowercase UUIDv4 `intent` and any required fields below. The tab keeps only the random sample intent in session storage. Reject caller-supplied contact details, identity, verification status, time, price and extra fields. Do not return intents, job IDs or event IDs.

| Action | Extra fields | Server result |
| --- | --- | --- |
| `status` | None | Read without creating a contact. READY for a new example. A different intent after booking sees OCCUPIED without the receipt or reminder choice. |
| `start` | None | READY becomes CODE with three tries. Repeating start cannot restore attempts. No text is sent. |
| `verify` | `code` as six ASCII digits | Only from CODE. The displayed sample 246810 gives VERIFIED. An incorrect sample uses one try and the third failure gives LOCKED. Malformed input consumes no try. |
| `help` | None | ASSISTED ends this unbooked check. Display a sample phone conversation. No office submission or time hold. Starting over creates a new example with a different intent. |
| `confirm` | `accepted: true`, positive integer `revision` and explicit boolean `reminders` | Require VERIFIED, approved terms and current availability. Commit one matching booking, job, calendar entry and the visit-specific choice together. Return the same receipt on an identical replay. Refuse a changed choice or terms. |

**Results.** HTTP 200 returns `visit`, `state`, `remaining`, `reference` and `reminders`. READY has three attempts, CODE has one to three, all others zero. Only CONFIRMED exposes a reference and boolean reminder choice. Both fields are null otherwise. A verified phone alone grants neither a booking nor permission to send a reminder. Use a status read after a missing response.

Malformed input returns 400 INVALID_CONTACT. Forbidden or unknown scope returns 403 or 404. An unsupported method returns 405. Conflicts return 409 NOT_VERIFIED, STALE, REVIEW_CHANGED or OCCUPIED. Inconsistent saved records return a generic 503. Keep the ignored `tmp/booknow-s05/contact.sqlite` separate from setup and Sprint 4. The contact table stores the intent, state, remaining attempts and, on confirmation, the reference and reminder choice. No actual number or code is stored. The public sample code and per-example limit are for local UX checks only. They provide no real phone verification or abuse control.

## BookNow cancellation

[T12](TICKETS/APP-035.md#sprint-4--cancel-and-restore-time) uses SCR-BN-009 on the local setup server only. The server checks the active sample Cedar owner or admin on each page and API request. One reviewer can inspect the homeowner decision and the resulting office schedule together. The reference identifies a sample record. It grants no production access.

- GET `/api/cancel-demo/cedar-air/{scenario}` reads the current state. The independent cases are `open` on February 16, `lost` on February 23 and `busy` on March 2, 2027. Initialize three confirmed examples once in an empty fixture with matching jobs and calendar entries. Each uses the [test diagnostic](#booknow-test-visit) and crew rules on its own Tuesday. Never reseed a missing record. No GET cancels or rebooks.
- POST to the same path with exactly `action: "cancel"` and the original `reference` after confirmation. Reserve one attempt and mark the original pending before the calendar update. Target only its original event. Verify a canceled entry with matching company, crew, service, time, terms and identifiers before closing the job and releasing the hold together. Missing evidence keeps the time off the market. A second request for the original reads current status without canceling the replacement.
- POST with exactly `action: "check"` and the original `reference` to reconcile a pending visit. A lost reply requires this explicit check. No second cancellation attempt. Recalculate capacity only after verification, including travel, calendar and office work. In the conflict case another commitment overlaps the last minute of travel.
- POST with exactly `action: "replace"`, original `reference`, `accepted: true`, positive integer `revision` and fresh lowercase UUIDv4 `intent`. Require a new agreement. Recheck capacity inside the transaction. Create one new matching booking, job and local event at the same time. Return the saved result on a matching replay. Never accept a client price, date, identity or replacement reference as the cancellation target.
- HTTP 200 returns `scenario`, `visit`, `state`, `reference`, `available`, `attempts` and `replacement`. The original reference is constant. Only REPLACED includes a distinct non-null replacement reference. CONFIRMED starts at zero attempts. PENDING, CANCELLED and REPLACED report one reserved attempt. Only CANCELLED can offer the time, and only when `available` is true. A lost or invalid response clears old status until refresh.
- Malformed inputs return 400. Forbidden and unknown requests return 403 or 404. Incorrect API methods return 405. Conflicts return 409 with STALE, REVIEW_CHANGED or OCCUPIED. Unreadable records return a generic 503. Keep `tmp/booknow-s04/cancel.sqlite` and `cancel.sqlite.calendar` together. No reset or general rescheduling, live calendar, payment, notification or customer data.

## BookNow calendar recovery

[T11](TICKETS/APP-035.md#sprint-4--recover-missing-replies) uses SCR-BN-008 on the private loopback server. The server verifies the active sample Cedar owner or admin on every page and API call. This is an office exercise with a preview of homeowner wording. No message, address input, actual verification, external account or real booking. Earlier visits and approvals are independent.

- GET `/api/recovery-demo/cedar-air/{scenario}` reads the selected office state. The four sample Tuesdays use the [test visit](#booknow-test-visit) terms, duration, zone, eligibility and travel rules shifted by whole weeks. The server supplies the fee and identity. The fixed cases are `timeout` (January 19), `changed` (January 26), `save` (February 2) and `unknown` (February 9), all in 2027.
- POST to the same path with exactly `action: "start"`, `accepted: true`, a lowercase UUIDv4 `intent` and positive integer `revision`. Check the current service and crew day. A newly busy period makes the time unavailable without a booking, job or new event. Otherwise persist the pending reservation, unique reference, job and event identities and the sole authorized create attempt before trying the independent calendar. An intent replay reads the current state. Only the original reservation writer can send a create.
- POST with exactly `action: "check"` and the saved `reference` to read the existing calendar entry and check for conflicting work. Only a matching company, service, crew, approved terms, time, fee, reference and IDs can complete one office job. A successful check commits the job and confirmation together. Repeated checks after success cannot create additional jobs. A missing or conflicting result must never grant confirmation or release the hold.
- Success returns HTTP 200 with `scenario`, `visit`, `state`, `reference`, `held`, `attempts`, `checks`, `jobId` and `eventId`. Interpret the state before showing success. READY and UNAVAILABLE have no reference. PENDING and CONFIRMED occupy the time. Only CONFIRMED exposes job and event IDs. Attempts counts the single create authorization spent before calling the substitute. Checks counts explicit pending lookups. No intent is returned or stored in the browser.
- Invalid input returns 400, forbidden context or unknown scope 403 or 404, wrong API method 405, and a conflict 409 (`OCCUPIED`, `STALE` or `REVIEW_CHANGED`). An unreadable result must not leave an earlier confirmation on screen. **Refresh** issues a GET only. Never automatically repeat a write.
- The office uses ignored `tmp/booknow-s04/recovery.sqlite`. The calendar commits separately to `recovery.sqlite.calendar`. Keep both across restarts. No reset, cancellation, real calendar, customer contact or payments. The unknown example deliberately keeps its hold until evidence can be verified. The exercise does not establish live calendar behavior.

## BookNow test visit

[T10](TICKETS/APP-035.md#sprint-4--confirm-a-test-visit) uses SCR-BN-007, an isolated Cedar & Air review and office view on the loopback setup server. The server supplies the sample office identity and verifies it on every page and API request. The office view is accessible to the local reviewer. No public office access model is implied. The demo has one test visit on January 12, 2027. It never consumes the [capacity demo](#booknow-shared-capacity) or changes saved offers.

- GET `/api/visit-demo/cedar-air` returns `visit` and boolean `available` without reserving time. The visit includes company slug, business and service names, approved revision, fee in cents, UTC start and end with milliseconds and service time zone. The server fixes Cedar’s sample household, diagnostic, crew, approval and day. Only sample terms apply. The phone check is simulated.
- POST `/confirm` under that route requires exactly `intent` (a lowercase UUIDv4), `revision` (positive integer) and `accepted: true`. Never take a client price, address, phone, time, crew, calendar or company. A new submission checks service eligibility and availability including travel in a SQLite write transaction. The booking, job and local calendar entry must all match before commit. Each stores its own company, service, crew, fee, revision, times, zone, job ID and shared reference. The booking and event also share the event ID. Only the booking stores the intent.
- A verified success returns 200 with `receipt`, the visit plus a reference. The same intent and revision return the same receipt. A competing intent receives 409 `OCCUPIED`. A stale review receives 409 `REVIEW_CHANGED`. Input errors return 400, access or unknown route errors 403 or 404 and incorrect API methods 405.
- POST `/status` takes just the original intent and returns its verified receipt or null. The tab retains only this test intent in session storage. Reload and **Check status** perform reads only. GET `/office` returns `records` with booking, job and event, or null before confirmation. The job and event include the job ID and the event includes the event ID. The intent is never in a reply or URL.
- Read the three tables in one snapshot. Partial or mismatched data blocks the receipt, office match and reopening. Unexpected failures return 503 `SETUP_UNAVAILABLE`. The ignored `tmp/booknow-s04/test-visit.sqlite` persists across restarts. No reset, cancellation, outbound notice, payment, third-party calendar or real appointment. This substitute shares one transaction with the booking. Recovery across separate systems remains unproven.

## BookNow shared capacity

[T09](TICKETS/APP-035.md#sprint-3--shared-capacity) adds a single fictional Cedar & Air crew on SCR-BN-006. The office demonstration owns two independent days. Its Tuesday state also feeds the [homeowner demo's read-only check](#booknow-sample-openings). Private service approvals, other companies, the earlier standalone request and booking previews and external calendars are independent.

- The setup server supplies Cedar's active sample owner or admin context on page and API calls. Only `/capacity-demo/cedar-air` and `/api/capacity-demo/cedar-air/{scenario}` participate. Scenario is `overlap` or `limit`. Use loopback, no-store and the setup server's origin and JSON checks. All times, durations, limits, crew assignment and sources come from the server.
- GET returns `scenario`, `epoch` (identifier for this sample day since reset), `revision`, booleans `paused` and `blocked`, `winner` (null, first or second) and two `choices`. Each choice has `id`, `source`, UTC ISO `start` and on-site `end`, and a reason for unavailability or null. The winner uses its own time. Show its status separately from why the other choice is unavailable.
- POST a claim with exactly `action` set to `claim`, `choice` set to `first` or `second`, and `epoch`. Under a SQLite write transaction, load the latest day, recheck every candidate against the scheduling rules and save the winning capacity once. A claim cannot rely on a previous read. A phone visit respects occupied and protected time, but the online pause and cap apply only to online work. Include travel when checking overlap. Pending requests do not hold time.
- POST an office change with exactly `action` (`pause`, `resume`, `block`, `unblock` or `reset`), `epoch` and the last observed nonnegative integer `revision`. An effective change advances the revision. Reset restores the chosen fictional day, rotates its epoch and restarts the revision at zero. Never remove the original visit. Reject a new block overlapping existing work or travel. Pausing preserves earlier claims.
- GET returns the snapshot directly. A valid POST returns `code` and the current `state`. Success is 200 `CLAIMED` or `UPDATED`. Conflict is 409 `OCCUPIED`, `LIMIT`, `PAUSED`, `BLOCKED`, `CONFLICT` or `STALE`. Unknown writes require a fresh read before another action. Never silently retry. Malformed actions return 400, unauthorized or unknown scope 403 or 404, wrong methods 405 and storage failures 503. Responses contain no customer details or calendar identifiers.
- The running preview keeps the two days in an isolated in-memory database until the server stops. Concurrency tests use disposable local files for independent connections. There is no public claim endpoint, production storage, appointment, customer submission, verification step, event or payment.

## BookNow sample openings

[T08](TICKETS/APP-035.md#sprint-3--calculate-openings) extends SCR-BN-005 on the same private loopback server. It never calls a calendar or creates a reservation. The data represents one synthetic service day.

- POST `/api/eligibility/{company}/openings` or `/api/eligibility-demo/{company}/openings` takes exactly the seven [eligibility check](#booknow-service-eligibility) fields. Recheck the host office, current approval, ZIP, property, urgency, service and crew after reading the body. Clients cannot supply time, schedule, crew, duration or a previous decision. The rules for private and demo data remain separate.
- A current decision other than `ELIGIBLE` returns only `decision`. No schedule is read. For an eligible visit resolve the assigned crew in the selected company and its configured zone. A new read is required on every check. Return only `decision`, `date` (YYYY-MM-DD local service day), `timeZone` (IANA) and `openings` ordered by start. Each contains `start` and `end` as UTC ISO instants with millisecond precision. The end is the on-site end. Never expose crew identifiers, blocked times, customer records, submission details or a booking token.
- Compare instants across calendar busy periods, already buffered office work and protected time. Intervals include the start and exclude the end. The complete visit plus travel must fit crew hours and avoid every block. Use the approved on-site duration, a local start grid and elapsed minimum notice. Count online jobs by service-local start day against the daily cap. Phone jobs occupy their own times. Unscheduled requests consume neither time nor quota. Skip ambiguous or missing starts and visits that cross a clock change. Unresolvable shift boundaries stop the check.
- A complete day with no fitting visits returns `openings: []`. Missing, inconsistent or invalid schedule data returns 503 `SCHEDULE_UNAVAILABLE`. A missing or changed approval returns 409 `REVIEW_CHANGED`. Apply the same malformed-input and access errors as T07. Clear old times on a recheck, failure or edit. No persistence, hold, confirmation, customer contact or later booking authority.

## BookNow service eligibility

[T07](TICKETS/APP-035.md#sprint-3--service-eligibility) uses SCR-BN-005 on the private Node 24 setup server. Both page and API require the same server-supplied sample owner or admin and active company as SCR-BN-004. No external address validation or real data. Test inputs only.

- GET `/api/eligibility/{company}` returns `offers` with service ID, latest approval revision, public-facing service and brand fields, duration, fee, visit type, trade, template and rule. Never include unapproved drafts, tenant IDs, owner IDs, assignment, allowed ZIP or answers. Empty means no approved offer.
- GET `/api/eligibility-demo/{company}` serves fixed approvals from disposable memory. The page and every API call require the original active Cedar preview host context, including cached reads. The allowlist has three identities. `cedar-air` has a diagnostic and tune-up, `oak-valley` a tree estimate and `clover-pest` a pest inspection. The new demo names do not select private offices. Unknown names return 404. No private setup change can add an offer to a demo or vice versa.
- Offer IDs are distinct across the three demos. Each uses ZIP 44113 with its own address choices. A service from another demo returns 409 on any of the three POSTs. A foreign address with otherwise valid inputs returns `ADDRESS_UNVERIFIED`. Evaluate the selected route’s approved terms every time. A matching service ID and revision in two different routes do not transfer the terms or decision.
- POST `/zip` under the selected route accepts only `serviceId`, positive integer `revision` and five-digit string `zip`. Match the approved ZIP and the server’s sample area. Return `ADDRESS_REQUIRED` with the available synthetic address IDs and labels, `OUT_OF_AREA` for a mismatch or `ADDRESS_UNVERIFIED` for missing coverage. The ZIP alone cannot qualify a visit.
- POST `/check` repeats those three inputs plus `addressId`, `propertyType` (RESIDENTIAL, COMMERCIAL, MANAGED), `urgency` (STANDARD, URGENT) and `system` (HEATING, COOLING, OTHER). Use OTHER for non-HVAC. Recheck the current approval and ZIP. Require a known, confirmed fixture address for that company and ZIP. Its property type must agree. Only standard residential visits proceed. Reject unresolved or inconsistent data. Never accept free-text addresses, contacts, client prices or caller-selected crews.
- `ELIGIBLE` is limited to Cedar’s Crew 1 in Eastern time, the approved diagnostic template, service visit, A, heating or cooling and ZIP 44113. Eligibility allows a later capacity check only. It cannot establish availability. `OFFICE_REVIEW` requires explicit C and an office contact for a compatible visit. Include estimates here. Unsupported A services, including tune-ups, never become requests by inference. All other outcomes stop before time selection.
- All three POSTs are read-only and stand alone. Return 400 for malformed input, 409 for a superseded or missing approval, 403 or 404 for unavailable access and 503 for a storage error. A draft alone keeps the previous approval intact. All responses use no-store. Never persist the submitted choices or issue an eligibility token. Revalidate before any future scheduling action.

## BookNow intake and estimate visits

[T06.3](TICKETS/APP-035.md#sprint-21-trade-templates) extends [the multiple service contract](#booknow-multiple-services) for private setup only. The server supplies the same sample office on the loopback route. Approval versions the settings. It never creates an appointment.

- GET `/api/setup/{company}/catalog` returns `trades` and `questions`. Each template ID maps to two prompts with a versioned `id`, `label` and finite `options` including “Not sure”. Preserve approved wording and options under their existing IDs. A new version requires keeping the old definitions readable.
- Each PUT draft must include `visitType` (`service` or `estimate`) and `questionIds`, zero to two distinct IDs from the selected template in catalog order. The server rejects missing, repeated, out-of-order and unrelated IDs. Service visits keep their existing rule choices. An estimate always uses office review (`C`) with no calendar owner. Drafts may lack a request contact. Approval requires `office`. The fee applies only to the estimate visit and can be zero. Work needs a separate quote.
- Both fields follow the existing service revision and acknowledgement checks. Exact earlier saved shapes read as service visits with no questions, with no rewrite. Additional services retain the same isolation as the original. A malformed partial record is unavailable.
- Only configuration belongs in the saved revision. The preview uses optional synthetic answers in page memory. Changing selection, changing a question or reloading clears them. There is no answer endpoint. Reject answer payloads. The sample summary does not transmit information to an office. Phone verification, live intake, requests, payment and scheduling are outside this check.

## BookNow multiple services

[T06.2](TICKETS/APP-035.md#sprint-21-trade-templates) extends the same private, loopback-only SCR-BN-004. The earlier one-offer contract describes T06.1. Its company access, template requirements and approval rules continue to apply per service. No external data or account.

- GET `/api/setup/{company}/services` returns the authorized office’s `services` array, first the original `primary` offer and then other services in creation order. Each state includes company, service ID, revision, draft and latest approval. The office controls and company assignment do not appear in the homeowner preview.
- The original resource remains `/api/setup/{company}`. For an additional service append `/services/{id}`, where the ID is a lowercase UUIDv4 generated once for that new service. GET reads the selected service. PUT requires exactly `serviceId`, `expectedRevision` and `draft`. The ID must match the resource. Revision zero creates a new service once. A repeated creation cannot insert another version. After losing a response, reload the selected ID before considering any new entry.
- A draft extends the template fields with required customer-facing `serviceName` (1–80 characters) and `serviceDescription` (1–240). Each name must be distinct from other current drafts and latest approvals in that company after Unicode normalization, case and whitespace handling. HTTP 409 `DUPLICATE_NAME` preserves the edit for correction. The selected service supplies the starting business name, color, ZIP, time zone and trade for a new offer. Later edits apply only to that offer.
- POST `/approve` on either resource requires service ID, expected revision, trade ID, template ID and explicit acknowledgement. GET `/approvals/{revision}` is scoped by company and service. A prior visit reference must retain all three keys. A stale revision cannot overwrite or approve another version. Approval remains private.
- Keep original SQLite rows unchanged. Resolve older exact shapes as the primary offer and derive missing display text from the versioned template. Store new revisions for additional services in `setup_service_revisions`. The local fixture persists until removed. No production migration or public service selection is involved.

## BookNow trade templates

[APP-035 T06.1](TICKETS/APP-035.md#sprint-21-trade-templates) extends SCR-BN-004. The current resource remains one private draft per company. The earlier Sprint 2 contract below governs identity, revision checks, approval, storage and retention except for the following extensions.

- GET `/api/setup/{company}/catalog` requires the same office context as the setup resource. The response is a list of trades and their example services. Trade fields are `id`, `label` and `templates`. Each template has a versioned `id`, `name`, `description`, suggested `durationMinutes` and `exclusions`. No company details, default prices, calendar connections or booking permissions in this catalog.
- New drafts include `tradeId` and `templateId` alongside the original fields. Require an exact pair from the catalog. Never accept arbitrary service labels or infer a choice from a missing identifier. Only an existing stored record with the exact earlier shape maps on read to `hvac` and `diagnostic-v1`. Its original stored terms remain unchanged. Add new template versions when changing the customer-facing offer and retain prior versions for earlier references.
- The editor requires an explicit service after a trade change. Changing service clears the fee, rule, assignment and acknowledgement. The draft keeps company details and uses the new suggested duration and exclusions until edited. No saved revision changes before submission. A blank fee and an explicit zero are distinct.
- Approval requires `expectedRevision`, `acknowledged: true`, `tradeId` and `templateId`. Reject invalid input with 400. Reject a different valid pair or stale revision with 409. Retain the approved version during edits. If the saved service cannot be resolved, do not substitute another offer. Reload old tabs before editing.
- The template is a description of one private visit. Neither a selected trade nor a private approval establishes service eligibility, calendar availability, provider access or Google qualification. Multiple services, custom questions and estimate appointments remain separate work.

## BookNow Sprint 2

The [S02 setup](TICKETS/APP-035.md#sprint-2--business-setup) covers one private heating and cooling diagnostic per sample business. Use fictional data only. The local server supplies one trusted fixture context for its lifetime. A request may name a resource but cannot choose the caller, role or tenant. This models the existing organization profile checks. Real login, membership verification and production storage remain unproved.

- Read `/api/setup/{company}` as an owner or admin of the active organization, with a user ID, valid tenant UUID and no impersonation. The page `/setup/{company}`, edits, approvals and history share that scope. Reject missing access with 403 and other companies or missing versions with 404. The CLI binds to Cedar. Tests use Maple too. No identity switch is exposed in the browser.
- PUT the expected revision and the whole draft. Start at revision zero. Save the business name, six-digit hex brand color, five-digit ZIP, one of four supported US time zones, whole fee cents, minutes in quarter-hour increments, exclusions and explicit service choices. No logo, personal contacts, arbitrary service IDs, addresses, payment data or credentials. A missing rule or responsible party can be saved for later review.
- POST to `/approve` under the same resource with the current revision and explicit acknowledgement. Only complete saved terms qualify. A means pay at the visit with a designated crew calendar. C routes to the office for review with no time held. Neither is preselected. Unrelated assignments are invalid. B and deposits are deferred. No caller verification or calendar access occurs.
- Advance the revision once per successful save or approval. Refuse stale versions with 409. Never implicitly retry. An edit leaves prior approved terms intact. GET `/approvals/{revision}` under that company for the exact earlier snapshot. Future visit references must retain both company and approval revision. The test uses an in-memory example. This fixture creates no visits.
- Serve same-origin requests on IPv4 loopback. Keep the private drafts and approval history in ignored local SQLite storage until the reviewer removes that fixture. Tests use disposable databases. Approving cannot publish, reserve time, send messages, start billing or change either previous demo.

## BookNow Sprint 1

The [S01 preview](TICKETS/APP-035.md#sprint-1-review) uses a separate loopback process and an ignored, local SQLite fixture. Each server binds its own fictional company. The interactive preview uses `cedar-air`. Tests also use `maple-air` against the same file. No body, path or query chooses a company. A local reviewer can operate both sides of the demo. This design provides no authenticated office access.

- Save exactly one explicit `C` rule for `tuneup` per company before submission. Repeating the save preserves the rule. Other service and rule values are invalid.
- Accept only a tab-scoped UUIDv4 intent, service, sample ZIP `44113` and simulated source (`direct`, `website` or `google`). The rule and request share a company and service. Insert once per company and intent. An identical replay returns the first receipt. Reject changed content. No personal details, appointment, slot, charge or outbound notification.
- Status reads only the original intent under the bound company. The office receives references and synthetic details without intents. An unavailable or unverified receipt shows no success. Refresh and reload are read-only. The local file persists until removed, independently of the tab. Tests use disposable files. The accepted booking demo below remains process-local.

## BookNow pilot · APP-035 1A

Isolated loopback only. The route determines the merchant (`cedar-air`), and the demo uses a fictional household. Never accept a name, street, phone, raw referral token or payment information at the booking endpoint. Check only the synthetic five-digit service ZIP. Supported source labels are `website`, `google` and `direct` for simulated attribution only. Client-supplied source has no authority. Redact query data from logs. No tracker, messaging, provider, charge, production write or real appointment.

A generated intent is stable per browser tab until a new booking. One immutable combination of service, ZIP and slot can create at most one synthetic booking per intent. A competing intent cannot reserve an occupied slot. Repeat submissions return the existing record. No confirmation on unknown outcome. Receipt reload and explicit status checks use a read-only lookup of the tab’s original intent. Never repeat the mutation on a status check, enumerate the office list from the customer view or substitute another receipt after restart. A missing record directs the reviewer to check the demo office view. Cancellation frees the slot without reactivating that intent. Server state lasts for the preview process. Session storage may hold only the synthetic draft, reference and normalized source in that tab. No cross-device or authenticated recovery is implied. The office view shares the local simulation only.

The [post-pilot professional setup decision](PRICING_AND_FEES_POLICY.md#booknow-professional-setup) is inactive. It creates no plan, entitlement, setup charge or invoice field. A setup checklist or test booking never proves agreement to purchase a service. The [commercial verification rules](#commercial-verification-rules) remain in force.

## BookNow subscription terms

**BookNow v1 · January 1, 2027 · Inactive.** The [approved price table](PRICING_AND_FEES_POLICY.md#booknow-subscription-terms) governs planning for [APP-035](TICKETS/APP-035.md#booknow-subscription-terms). For each plan the six-month and annual totals represent one upfront payment for the full term. Monthly equivalents are for display. A default annual view cannot establish consent to subscribe.

The free pilot creates no subscription, price ID, usage entitlement, payment or renewal. Booking and messaging limits remain unapproved. Existing billing contracts and verification rules stay unchanged. Revisit implementation only after the [authorized live pilot launch](TICKETS/APP-035.md#stripe-after-pilot-launch) and separate approval.

## Current: R07 owner-approved — R08 private setup next

Owner said "i reviewed and approved proceed" after reviewing the linked consolidated packet and role addendum. R07 adoption in APP013_P06_R06_REVIEW_PACKET.md binds backend3ee0d07/governancef80db1b, exact role SQL, five purpose resources, additive permissions, restricted USD99 profile/policy, fixed child/category/address-account and disabled-release targets. Approved operating envelope USD2.70 plus up to USD0.30/month retained-secret exposure; prior holds remain. This is actual owner approval, not self-approval or a changed requirement.

R08 disposable control-plane reset qualification completed2026-09-16 08:42–08:50EDT. Owner performed one canary reset; metadata/statistics show password ALTER1row/1call with SCRAM password field, no explicit LOGIN token; NOLOGIN/NOINHERIT/no elevation/memberships0/limit0/past expiry preserved. Positive CREATE control1row. Canary172125 and temporary pg_stat_statements1.12/OID172081 removed with guarded cleanup; independent role/extension/view absence verified. Real runtime163840 unchanged/disabled/limit10; trackingtop/utilityon unchanged. This supports the bootstrap-then-control-plane-reset candidate, not provider-wide secret-free logging or authentication proof: sensitive verifier retention was observed, never exported; final plaintext was not inspected. Prior rawSQL literal FAIL remains valid. No real runtime assignment/activation authorized. Next is review of this measured method and explicit residual-risk/credential-custody acceptance before any real-role execution; no repeat diagnostic, new helper, vendor-contact gate or section. R08-R12five; packages5/60,walkthrough3/8 unchanged; ETAunvalidated. No scope deviation beyond expressly approved disposable qualification.

Original12 + approved U01 + approved U02 =14; R01-R07/U01/U02 closed9, R08-R12 remain5. Packages5/60(8.3% tracked plan), walkthrough3/8(37.5%), P06unaccepted, ETAunvalidated. No added task or scope deviation. Next observable result is R08 verified limited-role/private-material setup, not another implementation section.

## Historical: R06 read-only qualification partial — no activation

Consolidated draft: governance APP013_P06_R06_REVIEW_PACKET.md pins verified existing image/targets, five proposed secret resources, scoped access, restricted99USD policy, proposed0.70verification/2.00infrastructure/0.30monthly-secret allowances and stop/closeout boundaries. NOT an executable approval request: exact tenant/category setup/CAS/audit mapping, IAM diff, stable metadata bindings and final cost controls remain unresolved. No provision/deploy/run authority or task-count change. Registry image and Twilio token version1 metadata refreshed; no payload accessed.

R06 database-liability check now complete for the isolated child:0address operations,0held address micros,0request claims. Prior phoneUSD0.50/local GoogleUSD0.20 holds remain separate and retained. Current Cloud Run metadata preserves traffic/disabled flags;13existing secret resource names, no proposed P06 purpose resources yet. Infrastructure worksheet now includes regional compute, logs, storage and secret costs with assumptions; final exact bindings/authorization and release allowance remain to assemble before R07. See latest evidence section; no new task, provisioning or billing action.

Latest R06 readbacks: Google Address Validation enabled; effective validate_address_requests quotas5/minute and10/day. Old staging operator disabled with unchanged validSince; runtime service-account resource policy bindings empty. Project ancestor list contains only signmons; direct runtime project role is Firebase Auth Viewer. Usable runtime serviceusage.services.use authority is not established; Policy Troubleshooter API is disabled and was not enabled. Include exact least-privilege authorization in R07 review, never infer a grant from API enablement. See backend evidence/APP-013/p06-r06-qualification.md. No scope/count change or paid request.

Owner supplied Eternity rules: USD99 regular initial diagnosis deposit; USD150 replaces it for all after-hours emergencies including Sunday. Hours America/New_York: Mon-Fri07:00-19:00, Sat09:00-17:00, Sunday emergency-only. No guaranteed emergency dispatch; otherwise collect for business-hours follow-up. See governance ETERNITY_PILOT_OPERATING_RULES.md. Business-input questions are resolved; runtime policy approval/provisioning is not. Existing fixed policy cannot select after-hours replacement and enabling both amounts would sum them. Owner explicitly approved the regular-visit-only first controlled test using one USD99 deposit. This resolves the test-scope decision, not R07/R08 setup or R10 run authority. Read-only refresh confirmed both prior Google holds totalUSD0.20 and old stagingPhoneTokenSigner remainsDISABLED. No emergency-pricing implementation or added task approved.

R06 refreshed isolated child tenant metadata, prior phone reservation and Cloud Run/Neon resource metadata. Tenant is SUSPENDED, approved organization/payment timestamps are absent and service category count is zero. One prior phone hold reserves USD0.50; retain it. Public rates are planning inputs, not account-specific invoice evidence. See backend evidence/APP-013/p06-r06-qualification.md for exact observations and remaining checks.

R06 remains open. Existing Safari account/service readback now confirms Signmons SMS enabled, Fraud Guard on, United States SMS monitored and other listed country/voice traffic disabled; sign-in blocker cleared. Exact business fee/deposit and operating-hours/after-hours values are now supplied as recorded above; no fictional defaults or runtime activation inferred. Backend evidence/APP-013/p06-r06-qualification.md contains the proposed policy field map and participant notice. Remaining implementer work: Google/exception/liability refresh and final infrastructure-cost/binding qualification. Do not activate, reset holds, send, provision or deploy. Missing setup belongs to existing R07/R08 approval boundaries, not another coding task.

Original12+approved-addedU01=13; R01-R05 andU01 locally closed6, R06-R12open7. Packages5/60(8.3% tracked plan),walkthrough3/8(37.5%),P06unaccepted,ETAunvalidated. No scope deviation. No further task added.

## Historical: U01 locally complete — R06 next

Owner explicitly approved R05 design and the one added U01 local-synthetic tool task. U01 three exits complete: protected numeric-version bundle/provenance, guarded transactional activation/revocation/readback, and synthetic failure/review proof. Backend evidence/APP-013/p06-u01-operator-tool.md records exact interfaces and limitations. No live secret, activation, deployment or provider action. Only project-number metadata read; existing runtime image unchanged.

Validation:2359application tests pass/3existing skips;16Node tests pass; real disposable PG18 with26migrations and eight grouped checks passes; build/lint/architecture and governance gates pass. Created databases removed, owned clusters stopped. Local tool is review-ready, not live qualification or whole-P06 acceptance.

Original12+approved-addedU01=13; R01-R05 andU01 locally closed6, R06-R12open7. No further added task. Packages5/60(8.3%),walkthrough3/8(37.5%),P06unaccepted,ETAunvalidated. No scope deviation beyond expressly approved U01.

Next existing R06 is read-only run qualification: refresh tenant/integration/category/organization/payment policies, exception identity, provider ownership/restrictions/rates, prior liabilities and participant notice/eligibility; set finite caps and itemize verification/infrastructure costs. R07 reviews the exact release/configuration diff; R08/R10 gate provisioning/run authority. No additional U01 subsection proposed.

## Historical: R05 design review — U01 proposed, not approved

Owner proceeded after R04 evidence. R05 source qualification and three design checklist items are documented in APP013_P06_R05_DESIGN.md: exact startup JSON/numeric provenance, runtime revision/origin/window and two durable approval digests. Recommend preserving runtime via a separately versioned private delivery bundle. Existing approval writers are synthetic fixtures only; do not use them live.

U01 proposes one bounded staging operator tool for protected bundle preparation and transactional activation/revocation/readback. No implementation, secret access, provider/cloud/database mutation or release this turn. Owner must approve design and the explicit added task before coding.74existing focused Jest tests pass; documentation gates recorded in backend p06-r05-design-review.md. Scope deviation proposed, not implemented.

Ledger remains R01-R04closed4/12,R05-R12open8; R05design3/3 documented but review pending. Approved-added0,proposed-added1. If owner accepts R05 and U01: original12+added1=13,closed5,remaining8 (U01 plus R06-R12). Packages5/60(8.3%),walkthrough3/8(37.5%),P06unaccepted,ETAunvalidated. Smallest decision: approve U01 for local synthetic implementation only; external execution still separately gated.

## Historical: P06 baseline v1 approved — R01 locally complete

Owner approved P06 baseline v1 (12 fixed tasks). R01 local synthetic migration rehearsal is complete: real Prisma7.10 old13→all26 upgrade, preserved fictional rows, catalog parity, no-op replay, constraints/immutability and deliberate lock-timeout stop/cleanup passed. See backend evidence/APP-013/p06-migration-upgrade-rehearsal.md. Closed R01; open R02–R12 (11 tasks), no added tasks. Next R02 is target/consumer/recovery qualification, not migration execution. R05 secure injection remains an explicit unresolved design. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), P06 unaccepted; ETA unvalidated. No staging/cloud/provider action or scope deviation.

## Historical status below — superseded where inconsistent with the reconciliation

## Current: P06 item 3 release packet drafted — not executable

Migration plan prepared: all 13 pending SQL files reviewed as one staging change set in APP013_P06_STAGING_MIGRATION_PLAN.md; no SQL applied/changed. Existing consent revision and nullable-location behavior, dependencies, lock/failure/recovery risks and staged approval gates documented. Next: synthetic upgrade rehearsal and verified recovery/target inputs before migration execution approval. Still two fixed P06 items; no acceptance increase or scope deviation. Backend evidence: p06-staging-migration-plan.md.

Latest schema check (owner-authorized, read-only): staging has 13/26 expected migration records, 14 missing tables and SmsConsentRecord.revision missing; applied checksums match, no unfinished records. No credential output/customer reads/database changes. Exact evidence: backend p06-staging-schema-readonly.md. Next is review of the 13 existing migrations as one staging-only change proposal, not execution. Image built/not deployed; two fixed items remain, accepted 5/60 and 3/8 unchanged. No scope deviation.

Current build result supersedes blockers below: owner-approved scoped grants and one build succeeded7298b5b6; verified image digest ea47a8371a04f773a5c51fc4f939250b7045eba92d3cbbeb68e49ceb0240be35 from source53037fb. Three temporary grants removed/read back; build account remains enabled. About147s, estimated computeUSD0.0382 plus storage/logging/other charges, not invoice. No deployment/provider call; Cloud Run baseline/tags unchanged. Item3 still needs schema/config/cost/injection qualification and owner release review; item4 separate run. Accepted5/60 and3/8 unchanged. Exact evidence in activation packet and backend release-packet-review. No scope deviation.

Newest: expressly approved account re-enable succeeded without permission changes. One approved fresh build submission failed source-read403 before build creation; no retry/image/deployment. Build account remains enabled. Read-only inventory found no direct build project/bucket/registry grants; proposed scoped source-read, registry-write and log-write grants require owner approval, as does any next attempt. Exact source objects and proposal in activation packet/evidence. Two fixed items remain; no acceptance or scope change.

Latest: owner approved the USD1 one-attempt build; submission stopped after source upload because existing signmons-build service account is disabled (readback confirmed). No build ID/image/compute execution or retry; uploaded 882435-byte source object retained. No IAM change or deployment. Project owner must approve re-enablement/identity decision and a fresh retry; prior approval does not cover either. Exact evidence in APP013_2B_ACTIVATION_PACKET.md and backend p06-release-packet-review.md. Fixed item3 blocked, item4 unchanged; no scope deviation or acceptance increase.

Qualification update: inherited numeric secret metadata and existing build path/rates verified without payload access. Packet now requests owner approval for one immutable-source image build, existing resources, 1200s timeout, no retries/deploy/provider calls, USD1 operational allowance (not hard billing cap). Build compute at the published rate is USD0.312 for20 minutes; storage/logging/transfer/tax are separate. No build executed; schema and new private-material injection remain unqualified for release. Two fixed items remain; no acceptance change.

P06 fixed item 3 release packet is drafted in APP013_2B_ACTIVATION_PACKET.md, not complete or executable. Source backend 53037fbd118cc4547061dfaf373c45b20a05962b; items 1 and 2 locally complete. Fresh read-only staging metadata confirms old candidate 00065-guw/image 25e194ac, normal traffic 100% app013bounds, all six safety flags false and no new controlled startup variables; customer-purpose secret metadata filter returns no entries. Draft separates disabled candidate (no new intake material needed) from enabled run and records unresolved image/provenance, numeric secret/schema qualification, protected material injection and itemized cost gates. No build, deployment, secret access/configuration, IAM, real tenant query or provider call. Two fixed items still remain: 3 exact packet/owner review, 4 approved capped run/acceptance; no added package. Documentation-only checks; earlier 2,359 runtime tests are not new results. Evidence: backend evidence/APP-013/p06-release-packet-review.md. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks plus external waits unchanged. No scope deviation.

## Historical: P06 checklist item 2 locally complete — default-disabled startup

Fixed owner-facing checklist item 2 is locally complete: main now awaits default-disabled startup, binds exact server runtime facts and separately injected material, reads only the two packaged assets, and mounts before CORS/parsers/listen. Absent/disabled configuration reads no intake secrets/resources/assets; malformed enabled configuration refuses startup with sanitized errors. The same eight HTTPS browser cases now run through this startup helper with real services/disposable DB and synthetic external providers; 24 synthetic phone and 10 synthetic address invocations, zero live calls. Full 2,359 tests (3 skipped), build/lint/architecture/schema, both zero-finding audits and complete DB/browser gates passed; evidence/APP-013/p06-startup-wiring.md. Remaining fixed checklist: 3 exact release packet/owner review; 4 separately approved capped staging test/acceptance. Two concrete tasks remain, no new package or rolling section. No deployment, real secret access or provider configuration. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 checklist item 1 locally complete — loaded browser journey

Fixed owner-facing checklist item 1 is locally complete: actual browser code request/wrong-correct CHECK, draft/address and job through the loaded runtime, real HTTPS mount/services/disposable DB, synthetic external ports only; no pre-provisioned phone proof. Eight cases at 390/1440 cover accepted lost-ack exact retry, outside, unknown, correction and close/reload; 24 synthetic phone and 10 synthetic address invocations across those cases. Full 2,342 tests (3 skipped), build/lint/architecture/schema, both zero-finding audits and full DB/browser gates passed; evidence/APP-013/p06-loaded-browser-journey.md. Remaining concrete checklist: 2 default-disabled startup wiring; 3 release packet/review; 4 approved capped staging test/acceptance. This reports three concrete tasks, not three broad sections or new packages. Main still unbound; no real provider calls/deployment. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), provisional low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 controlled session close — partial runtime checkpoint

P06 controlled session close locally connected to loader and existing page. Explicit tenant-bound cleanup reuses close-before-purge; controlled close does not authorize sweeps/reference purge. Server bootstrap advertises close availability; page uses existing end/forget flow only with that capability. Actual DB tests prove foreign refusal, closure survives failed purge, retry purges verification payload, closed session refuses verification, holds retained. Six connected browser close cases at 390/1440 preserve jobs and clear private fields; uncertain pending submission retains existing local-clear behavior. Full 2,341 tests (3 skipped), build/lint/architecture/schema, both zero-finding audits and DB/browser gates passed; evidence/APP-013/p06-session-close.md. No live calls/secret actions/deployment. Remaining wiring: actual browser phone-code-to-job flow using loaded binding and default-disabled startup/asset registration. Same three P06 items; accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 runtime loader — partial runtime checkpoint

P06 explicit runtime loader now locally implemented: strict envelope/injected keys, current ACTIVE tenant controlledRuntimeApproval digest and DB expiry, actual current authority readers, consent/fingerprint/durable phone/address/shared-budget service composition, frozen binding and local retirement. No main/environment/secret-store registration. Guarded DB test exercises loader, actual protected START and synthetic durable START/CHECK, approval revocation and retirement; zero live calls. This caught/fixed controlled CHECK incorrectly forwarding fresh opt-in to the durable core; START-only opt-in preserved. Full 2,338 tests (3 skipped), build/lint/architecture/schema, both zero-finding audits and complete local DB/browser gates passed; evidence/APP-013/p06-runtime-loader.md. Remaining wiring: controlled session close, actual same-page phone-code-to-job journey through loaded binding, and default-disabled startup/asset registration before release review. Same three P06 items, accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 approved email fingerprint — partial runtime checkpoint

Owner approved the dedicated fingerprint security design; disabled implementation now tested. DedicatedEmailConsentFingerprint uses copied private 32-byte HMAC key, purpose/version/tenant/normalized-mailbox separation and irreversible local retirement; runtime envelope requires dedicated numeric fingerprintKey and fingerprintKeyVersion with cross-purpose resource-alias refusal. Actual adapter replaces the connected local harness fingerprint fixture function (synthetic bytes only). Full 2,336 tests (3 skipped), build/lint/architecture/schema, both zero-finding audits and connected database/browser gate passed; evidence/APP-013/p06-email-fingerprint.md. No secret provision/read, deployment or sending. Design-review pause below is resolved; next remains runtime loader/current readers and actual same-page phone START/CHECK/close-to-job proof. Three remaining P06 items unchanged; accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 runtime configuration and ingress — partial runtime checkpoint

Loader entry inspection: paused before implementation for the separately required mailbox-fingerprint security review. Only fixture adapters exist; production key lifecycle/domain separation remains explicitly gated by APP013_CUSTOMER_SESSION_SECURITY_PLAN.md. Proposed dedicated versioned adapter/reference repair is recorded, not approved, in APP013_P06_RUNTIME_WIRING_CARD.md. Owner approves design for disabled implementation; actual key provisioning remains release-gated. No new acceptance section, no runtime code change or live action; same three remaining P06 items.

P06 runtime configuration and managed-ingress boundary locally implemented under approved runtime card items 1/3. Exact immutable runtime/packet/tenant/window/budget/secret-version validation and process-local ingress seal; request headers cannot grant TLS authority. Absent configuration remains closed; invalid enabled configuration throws sanitized refusal. No loader, secret fetch, provider client, main registration or deployment. Full 2,331 tests (3 skipped), build/lint/architecture/schema, both audits (zero findings) and existing connected database/browser gates passed; evidence/APP-013/p06-runtime-config-ingress.md. Remaining item 2: server composition loader/current readers and actual same-page browser START/CHECK/close-to-job proof (existing browser harness still prepares phone proof beforehand). Items 3/4 release/run separately gated. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 phone-spend admission — partial runtime checkpoint

P06 controlled phone-spend admission locally implemented and connected to actual durable verification in synthetic database/browser harness. Strict current tenant approval digest, participant/session/packet binding, account lock, prior held liabilities and replay checks; no old-hold reset. Full 2,326 tests (3 skipped), build/lint/architecture/audits and connected database/browser gates passed; evidence/APP-013/p06-phone-spend-admission.md. No live policy/rate/setting or activation. Remaining item 2: runtime config/loader/managed ingress and browser START/CHECK/close-to-job proof. Items 3/4 release/run separately gated. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 shared request limits — partial runtime checkpoint

P06 shared HTTP request limits locally implemented under approved runtime card. PostgreSQL append-only reservations and packet locks survive process loss; authenticated session caps, idempotent release and immutable policy checks; no schema migration or provider-spend authority. Full 2,324 tests (3 skipped), build/lint/architecture/schema/audits and guarded independent-process database tests passed; evidence/APP-013/p06-shared-request-limits.md. Main remains unbound. Remaining item 2: controlled phone monetary admission, runtime loader/managed ingress and actual browser START/CHECK-to-job proof; items 3/4 release/run separately gated. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 same-origin assets — partial runtime checkpoint

Owner approved same-origin backend assets and PostgreSQL-backed shared admission/budgets. Remote P06 source card and preserved local phone-boundary work reconciled without replacing either history. Same-origin asset delivery now locally tested: exact /customer-intake and /customer-intake.js, two Docker-packaged assets, no-store/CSP, default-disabled main mount. Full 2,321 tests (3 skipped), build/lint/architecture, zero-vulnerability audits and existing connected 390/1440 database/browser gate passed. See backend evidence/APP-013/p06-same-origin-assets.md and APP013_P06_RUNTIME_WIRING_CARD.md. P06 item 2 remains partial: PostgreSQL shared limits/phone admission, runtime loader/managed ingress, browser phone-code-to-job proof still required. Next implement the approved shared limits; no new approval needed for routine in-scope work. Release/paid run remains separately gated. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), low-confidence 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.

## Historical: P06 controlled phone boundary — partial runtime checkpoint

P06 item 2 partial checkpoint: optional controlled customer verification boundary implemented, unregistered/default-disabled. Existing /customer-session/verify can use a mandatory server-authorized durable executor without enabling fixture ports; strict US/notice/input validation and privacy-safe receipt, no admission authority. 2,318 tests passed (3 skipped), lint/build/architecture and zero-vulnerability audits; no new live or connected database/browser claim. See APP013_P06_RUNTIME_CARD.md and backend evidence/APP-013/p06-phone-boundary.md. Runtime loader/managed ingress and same-page browser START/CHECK-to-job proof remain in item 2; release/run gates remain items 3/4. Accepted 5/60 (8.3%), walkthrough 3/8 (37.5%), provisional 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged. No scope deviation.
## Parallel planning checkpoint: P06 runtime-wiring card source-complete — implementation decision required

P06 item 2 pre-code inspection is complete in `APP013_P06_RUNTIME_WIRING_CARD.md` from backend `d07ff354` / governance `3c37077`. It maps exact loader, managed-HTTPS, controlled phone, shared admission/budget, same-origin page, lifecycle, retention and test boundaries. Source inspection found the P05 page is test-only and absent from the runtime image, no same-origin BFF is recorded, the browser budget is process-local, and existing phone admissions are fixture-only or tied to the closed fixed-session staging runner. No fixture seam may be promoted. Smallest owner decision: approve the recommended backend-served same-origin assets plus PostgreSQL-backed shared admission/budget and controlled customer admission adapter, or name an existing external BFF/load-balancer path. After that approval, implement and prove the same-page local phone-to-job flow; P06 items 3 release and 4 paid run remain separately gated. Documentation only; no code/runtime/schema/cloud/provider/customer change. Accepted packages 5/60 (8.3%), walkthrough 3/8 (37.5%); provisional 4–8 weeks at 25–30 collaborative hours/week plus external waits unchanged, low confidence. No scope deviation implemented.

## Historical: P06 entry packet reconciled — activation disabled

P06 preparation authorized by owner continuation after correction repair 3667cda/7be5f00. Existing APP013_2B_ACTIVATION_PACKET.md now has a reconciled four-item checklist: entry complete; connected runtime wiring, exact disabled release approval, and capped live run/closeout remain. Read-only staging readback confirms unchanged baseline traffic and six disabled candidate flags. Code is not deployed: loader, managed-ingress qualification and non-fixture customer phone-code wiring remain. No blanket Google support-wait gate, no new package or paid/release authority. Backend evidence/APP-013/p06-entry-packet.md. Next: exact source/interface/test card for existing wiring gap, then local same-page proof. Accepted packages 5/60 (8.3%), walkthrough 3/8 (37.5%); provisional 4–8 weeks remaining at 25–30 collaborative hours/week plus external waits, low confidence; update at ten accepted packages. No scope deviation.

## Historical: approved Google correction-sequence repair

Owner accepted P03 and P05 locally ("i reviewed p05 and p03"): accepted remaining-plan packages are 5/60 (8.3%), not whole-app completion; walkthrough stays 3/8 (37.5%). Current work is the owner-approved bounded Google correction-sequence repair within APP-013/2B; see APP013_GOOGLE_CORRECTION_CARD.md. Google support supplied technical guidance, not legal clearance. First-response-ID chaining now uses short-lived process memory with missing/expired-state refusal; no new package, county fallback, durable provider content or live activation. Locally review-ready: 2,301 tests passed (3 skipped), build/lint/architecture, zero-vulnerability audits, full disposable database/browser journey including eight connected scenarios passed. Backend evidence/APP-013/google-correction-sequence.md; four finite card items complete, owner review of this repair next. P06 remains the next planned activation packet, separately release/resource/cap gated. The five-package timing audit supports a provisional 4–8 weeks remaining at 25–30 collaborative hours/week, low confidence and external waits separate; this is judgment-based, not a measured deadline. Re-estimate at ten accepted packages. No scope deviation.

## Historical: P05 locally review-ready — connected browser proof passed

P05 locally review-ready (R), not owner-accepted or live-enabled. Final item 4 passed eight connected browser scenarios: accepted/post-commit failed acknowledgment exact replay, outside refusal, uncertain transport, and explicit correction then admission at both 390/1440. Same journey page, actual HTTP mount/transport/composition/current reader/writer and disposable PostgreSQL; phone proof prepared through real durable service with synthetic SDK, address fetch synthetic. No positive admission or draft response mocks. Four browser-created jobs, zero duplicate jobs; whole operator harness 11 fictional jobs, 24 synthetic phone calls, 14 synthetic address calls, zero live calls. No storage/overflow/page errors; reload clearing and truthful not-booked receipt checked. Full 2,294 tests (3 skipped), build/lint/architecture, zero-vulnerability audits, existing database/browser and 12 UI regressions passed. evidence/APP-013/p05-connected-browser.md. All four existing P05 local checklist items addressed; owner review next, no added section. P06 remains planned, with managed ingress/resources/caps/release/live acceptance separately gated. Accepted packages 3/60 (5%), walkthrough 3/8 (37.5%), low-confidence 60–84 productive-day baseline unchanged; no full timing sample. No scope deviation.

## Historical: finite Release A delivery plan prepared

Owner-requested bounded planning audit is in MVP_DAILY_DELIVERY_PLAN.md: 60 numbered remaining work packages mapped to existing acceptance, with one-day targets, evidence/reuse, dependency gates, 24-day explicit rework allowance and separate external waits. Proposed low-confidence planning range is 60–84 productive days for the integrated owner pilot, not commercial Release B; no package/criterion accepted by planning. Walkthrough stays 3/8 (37.5%); remaining-plan starts 0/60 and is not whole-app percent. Current execution remains APP-013/2B, P01 exact engineering card, then existing sequence; do not add rolling sections or repeat settled product decisions. Backend evidence/APP-013/daily-delivery-audit.md. No scope deviation, runtime/release or provider action.

## Historical: terms-first minimal job-record design adopted

Owner approved the published-terms field review. APP013_2B_IMPLEMENTATION_CARD.md now excludes permanent Google county/verdict/responseId/coverage proof and verification assertions from the controlled job record; preserve attributable customer data and minimal internal job-action metadata. No fixture proof promotion, runtime implementation or legal clearance. Exact remaining interpretation is the minimal job-action/policy record under the derived-content restriction; service activation and request-scoped transaction/replay mapping also remain. Backend evidence/APP-013/terms-first-job-record.md. Existing 2B only; 3/8 (37.5%) unchanged. No scope deviation.

## Historical: automatic-intake priority policy approved

Owner approved STANDARD as the operational default for routine eligible automatic intake, existing life-safety escalation guidance and exception-only human review; no automatic dispatch or safety-assessment claim. APP013_2B_IMPLEMENTATION_CARD.md records the decision and required tests. Backend evidence/APP-013/automatic-intake-priority-policy.md. Product priority is settled; do not ask again. Exact service activation and permitted final evidence lifecycle remain before integrated implementation. No runtime change or new acceptance. Existing 2B; 3/8 (37.5%) walkthrough unchanged. No scope deviation.

## Historical: nullable location implemented and locally validated

Owner-approved 2B schema slice is review-ready: optional Google place ID and coordinates, both job writers use null for unknown location, no historical data rewritten. Backend evidence/APP-013/nullable-property-location.md records the migration, writer regressions, 2,151 passing tests (3 skipped), build/lint/architecture and targeted disposable PostgreSQL preservation/uniqueness checks. No staging/production migration or automatic admission activation. Service/urgency policy and permitted final evidence lifecycle remain next inside existing 2B; no new section. Approved schema amendment only; no additional scope deviation. Walkthrough remains 3/8 (37.5%), not overall MVP completion.

## Historical: automatic write path mapped; nullable-location decision needed

APP013_2B_IMPLEMENTATION_CARD.md maps submit response validation, distinct service authority, tenant automation policy, audit/receipt versioning and transaction/replay boundaries. Source inspection found required PropertyAddress location fields currently filled with random place ID and zero coordinates. Recommended explicit schema proposal: make googlePlaceId/latitude/longitude nullable for unknown location, preserve existing values, prepare local migration/tests only after owner approval. No schema/runtime change yet. Urgency-policy and permitted final evidence lifecycle remain open; automatic admission is not implementation-ready. Existing 2B only; proposed schema deviation disclosed before implementation; walkthrough 3/8 (37.5%) unchanged. Backend evidence: evidence/APP-013/2b-service-admission-mapping.md. Next owner decision is the narrow nullable-field proposal, not another approval of automation.

## Historical: automatic admission acceptance adopted; implementation pending

Owner authorized adoption after exact-text review of APP013_2B_AUTOMATIC_ADMISSION_CHANGE.md at 872795c. The frozen contract now requires automatic Signmons job creation after explicit customer submission and trusted current verification/tenant-policy checks; human review is exception-only, never a proof bypass. Original baseline plus the immutable two-replacement amendment remains enforced. No runtime activation, merge or live job creation. Next: complete the existing 2B service-authority and transient-evidence/transaction/audit mapping; Google-only retention and release gates remain. Approved scope amendment only; no additional scope deviation. APP-013/2B Now; accepted walkthrough 3/8 (37.5%) unchanged, not whole-MVP completion. Backend evidence: evidence/APP-013/2b-automatic-admission-amendment.md.

## Historical: automatic admission amendment ready for exact-text review

Owner approved automatic Signmons job creation for eligible customer-submitted intake, with human review only for exceptions. APP013_2B_AUTOMATIC_ADMISSION_CHANGE.md records the demonstrated operator-only gap, exact old/new protected acceptance text, service-authority boundaries and tests. Direction approved; frozen text/baseline adoption and runtime implementation are not yet done. Review this amendment, then reconcile the existing 2B card through the guarded adoption workflow. Google-only retention/recovery and activation gates remain. Scope-change direction explicitly approved; no new section or downstream authority. APP-013/2B Now; 3/8 (37.5%) walkthrough unchanged. Backend evidence: evidence/APP-013/2b-automatic-admission-amendment.md.

## Historical: Google-only data adaptation; narrow admission lifecycle remains

APP013_2B_IMPLEMENTATION_CARD.md now specifies the owner-approved Google-only direction: customer-confirmed draft separate from allowlisted short-lived candidates, attribution, deletion and recovery without proof resurrection. Alternative-provider work is not selected. The unresolved item is the exact county/validity-to-admission evidence lifecycle, not blanket permission for all Google use. Runtime identity/release gates remain; no implementation or activation claimed. Backend evidence: evidence/APP-013/2b-google-data-adaptation.md. APP-013/2B Now; accepted walkthrough 3/8 (37.5%), not whole-MVP completion. Frozen criteria and section IDs unchanged. No scope deviation.

## Historical: 2B activation packet proposed, not executable

APP013_2B_ACTIVATION_PACKET.md records existing service/origin/isolated identity reuse, proposed purpose-bound key names, one-session request/cost envelope and separate configuration/release/run gates. Preparation approval is not activation or spend approval. Retention, runtime authorization, implementation/tests and immutable execution references remain open. Backend evidence: evidence/APP-013/2b-activation-packet.md. Review this packet; no additional demo or acceptance section. APP-013/2B Now; 3/8 (37.5%) unchanged. No scope deviation.

## Current: 2B ingress/body design mapped; activation and retention remain

APP013_2B_IMPLEMENTATION_CARD.md records verified Cloud Run edge TLS and locked Nest 11.2.3 parser ordering. Proposed narrow pre-parser handler preserves other routes and webhook raw bytes; it must supply its own context/error protections. No implementation or live security acceptance. Exact reviewed managed-ingress/tenant/operator/key configuration and Google retention remain entry gates before full card approval. Backend evidence: evidence/APP-013/2b-bootstrap-qualification.md. APP-013/2B Now; 3/8 (37.5%) unchanged. No scope deviation.

## Current: 2B bootstrap boundary qualified in source; configuration gates open

APP013_2B_IMPLEMENTATION_CARD.md records the bearer-guard/browser-header incompatibility and proposed same-origin server binding with separate operator authentication. Trusted Cloud Run ingress, pre-parse body integration, exact activation/key mapping and Google-derived retention remain gates; no code or activation follows automatically. Backend evidence: evidence/APP-013/2b-bootstrap-qualification.md. Intelligence documentation is merged on governance main at 4e34d4b; application branch is not merged. Fresh isolated worktrees preserve prior folders after missing Git links. APP-013/2B Now; 3/8 (37.5%) unchanged. No scope deviation.

## Current: 2B source-mapped design drafted; entry decisions remain

APP013_2B_IMPLEMENTATION_CARD.md maps actual fixture-only admission/freshness, phone-only composition, unregistered protected intake, address ledger and shared parser boundaries to a finite integrated patch/test plan. Retained Google-derived evidence permission and exact protected bootstrap/runtime mapping remain unresolved; design is not implementation-ready and no code follows automatically. No new demo, live call or acceptance. Main safeguards merged at governance 59b6b91/backend 8f571c3; product feature branches preserved. APP-013/2B Now, 3/8 (37.5%) unchanged. No scope deviation.

## Current: fixed execution contract; planning before coding

APP013_REMAINING_EXECUTION_CONTRACT.md is the current section-planning and status reconciliation. Preserve the five remaining IDs 2B → 3A → 3B → 3C → 3D; correction screens are internal 2B work, not new sections. Next is completing 2B's exact real-source/session/retention/patch/test contract before more implementation. County GIS is not a gate; prior phone/Google tests are closed and not current admission proof. Older blocked-entry, Next-empty and source/retention assumptions below are historical where superseded by the Google-only policy and approved intelligence queue. No standalone demo or automatic new live test. APP-013 sole Now; accepted 3/8 (37.5%) unchanged. This documentation correction grants no external/release authority.

## Current: transient correction connection review-ready

Backend evidence/APP-013/transient-correction-connection.md records the shared real-response parser to temporary loopback correction screen connection. Synthetic browser/script checks and backend gates pass; no new live test. Confirm/edit/cancel never revalidate, persist a selection, or authorize admission. The inspection runner discards selections. Existing spent packet and both holds remain locked. Next: current-session corrected-address/admission integration and evidence gates; new live execution needs a separately reviewed packet/window/allowance. APP-013/2B Now; walkthrough 3/8 (37.5%) unchanged, not whole-MVP completion.

## Current: controlled semantic connection ready, unexecuted — 2026-09-12

Backend evidence/APP-013/google-semantic-connection.md connects shared in-memory address/county review to a separate fixed one-shot packet. Existing connectivity claim preserved; private enum-only presentation, no provider-content retention or downstream authority. Local review bindings are not real tenant/admission proof. Next requires explicit ONE semantic request/USD 0.10 allowance/current 15-minute window approval; no automatic send or retry. APP-013/2B Now; 3/8 (37.5%) unchanged.

## Current: transport-free transient address parser extracted — 2026-09-12

Backend evidence/APP-013/transient-address-review.md records reviewGoogleAddressResponse, reusing existing semantics without a fixture transport or provenance claim. Fixture wrapper stays disabled/fixture-only; county evaluator reuses the shared parser. No provider call/storage/route/release. Next is controlled semantic-test composition with fresh execution approval, not another connectivity test; prior response is unavailable and retained claim must remain. APP-013/2B Now; 3/8 (37.5%) unchanged.

## Current: documented Google wire semantics corrected — 2026-09-12

Backend evidence/APP-013/google-wire-semantics.md records official example support for three-digit county codes and a protobuf-default correction: omitted USPS poBoxOnlyPostalCode is accepted as false, while optional metadata.poBox remains UNKNOWN when absent. Other address/county/unit/authority guards unchanged. No second paid request or live inspection; retained connectivity claim untouched. Next is permitted transient semantic/correction handling before separately approved semantic testing, not another connectivity request. APP-013/2B Now; 3/8 (37.5%) unchanged.

## Current: default-disabled one-shot runner implemented — 2026-09-12

Backend evidence/APP-013/google-address-one-shot.md records local exclusive durable claim before the existing transport, one packet/request, bounded approval window/liability, timeout/no-retry and content stripping. No CLI/route/credential/live call. This local claim does not promote the fixture database ledger or enforce distributed/account budgets. Exact credential, private input and stable protected claim directory remain qualification gates; no executable live test claimed. Next is that bounded connection/qualification, not another evaluator or waiting exclusively on support. APP-013/2B Now; 3/8 (37.5%) unchanged; no live authority.

## Current: disabled Google coverage evaluator implemented — 2026-09-12

Backend src/communications/google-service-area.ts reuses the existing Google address adapter for fictional in-memory coverage proposals. Default disabled; explicit FIXTURE_ONLY mode, current confirmation bindings, unit/physical-address checks and consistent structured Ohio county evidence required. All downstream authority stays false. No route registration, provider I/O, persistence, schema or UI change. Evidence: backend evidence/APP-013/google-service-area.md.

County GIS is not a launch gate. Next remains qualification of actual Google field formats/signals and permitted transient/derived-field handling before controlled live composition; fixture three-digit codes are hypotheses, not provider acceptance. No additional generic evaluator or automatic live activation. APP-013/2B Now; 3/8 (37.5%) unchanged, approved queue unchanged, phone test closed.

## Current: owner-approved Google-only service-area policy — 2026-09-12

GOOGLE_ONLY_SERVICE_AREA_POLICY.md is authoritative for the MVP coverage-source change. Independent CEGIS physical-site/road qualification and a county GIS reply are no longer mandatory launch gates. Earlier requirements below are superseded only on that point; historical evidence remains unchanged. Google-based business coverage is not parcel certification. Require consistent structured county/state/country evidence, valid confirmed physical address/unit and current bindings; missing/conflicting evidence stays UNKNOWN with draft preserved.

No Google-derived durable-field permission is inherited from the old CEGIS receipt. Retention clarification, live budgets/notices, implementation and real admission acceptance remain open. Next bounded work is an authority-neutral, default-disabled Google service-area evaluator with fictional local negative tests and no provider calls, persistence or admission authority. APP-013/2B Now; 3/8 (37.5%) walkthrough acceptance unchanged; approved queue unchanged. Phone test remains closed. This checkpoint changes documentation only, not runtime or production configuration.

## Current: default-disabled phone-only execution — 2026-09-12

Backend commit: ad909c895a92b76b4a3b7bfbc5de2f40e3e10365, pushed to codex/app-013-transactional-messaging (PR #21); no merge or deployment.

Owner reviewed PHONE_ONLY_STAGING_TEST_PACKET.md and approved implementation. Backend now registers authenticated staging-only operations/stop endpoints composing existing durable verification with exact operator/tenant/session/participant binding, database approval digest/expiry, account-serialized retained phone liabilities (USD 0.50/three starts outer ceiling; one START/five CHECKs per approved session), pre-dispatch approval locking and stop. Default disabled; no provider, config or release action. Prior fixture replay requires a qualified staging hold. All downstream authority remains false; address calls/job admission stay off.

Evidence: backend evidence/APP-013/phone-only-execution.md. Build/lint/architecture/Prisma passed; 2,069 Jest tests passed, three existing skips; zero production dependency findings; local HTTP refusal/no-store tests and disposable PostgreSQL concurrency/replay/uncertainty/stop tests passed with substituted SDK, plus existing address checks. No UI change or browser acceptance claim. Local database removed.

Next bounded action: read-only exact release/configuration packet (reviewed image/revision, isolated session/tenant, Firebase operator, private participant, current US-only/Fraud Guard, notice/consent, fee bounds, keys/retention handling and UTC window), then explicit configuration/deployment and capped-send approval. Do not send, deploy or enable from this implementation approval. Google case 75382710 responseId retention and county qualification remain pending for full admission. APP-013/2B stays Now; approved queue unchanged; walkthrough 3/8 (37.5%), no new milestone or whole-MVP estimate.

## Current: phone-only staging readiness — 2026-09-12

See PHONE_ONLY_STAGING_TEST_PACKET.md: owner-approved preparation, not send or release approval. Existing verification component is inactive; normal staging traffic and latest-ready revision differ. Next bounded work is the default-disabled phone-only execution connection with atomic phone limits, not another generic fixture service. Exact tenant/operator/private participant binding, rate bounds and UTC window remain execution gates. Address calls and job admission stay disabled. Google case 75382710 was observed New/P4; response and county qualification remain pending. APP-013/2B stays Now, approved queue unchanged, walkthrough 3/8 (37.5%); no new milestone. Documentation-only checkpoint, no runtime or provider change.

## Current: atomic staging budget review — 2026-09-12

Backend e791fd3 implements optional inactive stagingReview in the existing address ledger. Current TenantOrganization.settings.stagingAddressBudgetReview { enabled, packet } and database usage are read under account/tenant/session and tenant SHARE locks. Trusted runtime digest/identity/rate configuration must match the stored packet and policy. Reviewed operations have a distinct digest-bound identity; no fixture promotion. Exact replay subtracts only its own existing hold/count in the prospective check, not storage. Revoked approval blocks claim; zero authority outputs preserved.

Evidence: backend evidence/APP-013/staging-address-reservation/README.md. Six new local PostgreSQL checks and 24 existing ledger/execution groups passed; 2,039 Jest tests passed, three skipped; build/lint/architecture/Prisma and zero-vulnerability production audit passed. Governance consistency, eight regressions and whitespace passed. Disposable local database created, migrated and removed; zero providers. No UI/browser QA applicability.

Review-only atomic budget boundary is implemented, not live accounting/activation. Actual approved rates/caps/identities/test packet and a trusted production approval/rate-loading workflow remain absent. Aggregates represent ledger holds, not external account invoices/usage. No approval authoring route or rate source added. Next bounded action: read-only exact staging packet/configuration readiness; do not invent prices or build another generic fixture service. Google response-ID retention and county qualification remain separate blockers; no Google case submission/reply asserted.

APP-013/2B Now; approved Next queue unchanged; walkthrough 3/8 (37.5%), not whole-MVP completion. No new milestone, provider/config/IAM/secret change, charge, external message, merge, deployment, production migration or customer action.


## Current: staging address budget policy validator — 2026-09-12

Owner approved independent budget-gate implementation while Google response-ID retention remains unresolved and county qualification is pending. This supersedes the next-revalidation recommendation for current work only. No support-case submission/reply is asserted.

Backend 974f18c adds a pure inactive STAGING_REVIEW_ONLY packet validator: independently approved digest, current server account/project/service/runtime/tenant/session, paid USD liability/rate version, approval window and session/rate expiry, account/tenant/session caps and inclusive usage. Missing/disabled/mismatched/stale/altered/invalid/exhausted values refuse. No default rates/caps or real approved packet; synthetic tests only. POLICY_READY grants no dispatch, admission or delivery authority.

Evidence: backend evidence/APP-013/staging-address-budget/README.md. 38 new tests; 2,039 passed / three skipped across 107 passing suites, one skipped. Build/lint/architecture/Prisma and zero-finding production audit passed. Governance consistency, eight regressions and whitespace passed. No UI/schema/dependency/database changes or browser QA claim.

Next bounded implementation: trusted current approval/rate/usage loading and validation under the existing atomic reservation lock, including revocation/concurrency/replay evidence. Pure validation is not an enforced live budget, and fixture records must not be promoted. Actual approved address caps/rates/test packet and provider/release approval remain gates. County UNKNOWN and Google retention clarification remain separate. No provider call, config/IAM/secret change, charge, external message, deployment, production migration or customer action.

APP-013/2B remains sole Now; approved Next APP-017 → APP-018 → APP-019 → APP-015 → APP-016 → APP-033 unchanged. Walkthrough accepted 3/8 (37.5%); no new milestone or overall MVP percentage/ETA.


## Inactive OAuth address transport (2026-09-12)

Internal GoogleAddressOAuthTransport accepts only the existing US/OH GoogleAddressRequest, with enableUspsCass true and no session token, recipients or arbitrary endpoint. Default DISABLED acquires no credentials. Explicit test composition uses injected OAuth/fetch ports; no production registration exists. INVALID_INPUT and UNAVAILABLE expose no errors or provider content. RESPONSE carries a transient bounded JSON object for future semantic evaluation; it grants no verification, county membership, consent, spending, or admission authority. No raw response storage/logging or new database contract. Future live composition must reserve the operation budget, handle uncertain outcomes without blind retries, enforce retention, and separately qualify current county proof. OAuth uses Cloud Run ADC rather than a downloaded key; IAM and release approval remain separate.

## P2 policy-bound capture evidence — approved implementation mapping, 2026-09-12

Implemented locally in backend 6c9f660, review-ready. Nine capture groups and 1,955 tests passed; evidence/APP-013/policy-bound-sms-capture/README.md maps all gates and reproduction. Source scope additionally includes consent row identity/status so deletion/recreation cannot silently match only revision in the normal application comparison; production deletion/key-rotation protocols remain unqualified. Signed session possession is not phone/identity verification. No live-mode grant relation or protected UI/transport release is implemented.

Owner approved the next P2 section. Add inactive SmsPolicyCapture: UUID, tenant/conversation/session scope, immutable policy version FK and head revision, legacy-compatible tenant phone HMAC and explicit hash-key version label, observed SmsConsentRecord revision (missing=0), encrypted prompt snapshot, original issue/expiry, optional captured timestamp and same-tenant audit FK. Composite FKs enforce policy/conversation/audit tenancy. Record mode is constrained to DRY_RUN in both code and database; no production mode, fixture import, SmsConsentRecord grant, customer flag update, queue or provider dependency exists. This is production-shaped provenance proof, not live consent authority.

No FK to SmsConsentRecord is used because a never-consented recipient has no row. The logical relation is tenant + stable phone HMAC + observed revision, read under the existing shared recipient advisory lock. The configured key is unchanged; its opaque version label is injected explicitly and binds encrypted evidence. Key rotation, deletion/recreation of consent rows and production retention remain unqualified release gates. Existing legacy opted-in records are not promoted or treated as new policy-bound evidence.

Application-only PROMPT/CAPTURE accepts exactly sessionToken, action, phone, promptId, accepted. PROMPT must be empty promptId/false; CAPTURE uses an existing UUID. No client policy, revision, tenant, URL, mode or authority field. Order: verify session credential and tenant context, lock recipient, lock active tenant/session/conversation/customer, then read current registry under policy lock. Bind current customer identity/update, token instance, full reviewed policy content/version/head revision, suppression status/row identity/revision and hash-key version into encrypted immutable snapshot. STOP refuses; skip does not revoke or grant. Prompt cap 256 per session; expiry is earliest five minutes, credential/session or policy deadline.

Capture and exact receipt retry revalidate current sources under these locks. First capture and audit commit together; retry returns original receipt without another audit. Recheck database time, session credential/lifecycle and current registry attestation after writes so expiry/revocation during work rolls back. No live route/DI registration or UI switch. Production-shaped evidence remains separate from both FixtureSmsConsentPrompt and live SmsConsentRecord; release cannot be enabled by removing a response flag.

## P2 suppression serialization — approved bounded implementation, 2026-09-12

Implemented locally in backend 64942c0, review-ready. Seven local suppression groups and 1,945 tests passed; migration only in disposable database, removed after proof. See backend evidence/APP-013/sms-consent-serialization/README.md for validations, corrected harness failures and exact remaining P2 boundary. No production migration or activation.

The owner's P2 approval is implemented first at the shared recipient-write boundary. Add SmsConsentRecord.revision (positive integer, default 1; database trigger increments on every update, including change-back). Existing rows are legacy records, not policy-bound capture evidence. No fixture promotion or live capture route is added. The production evidence/registry bridge remains the next P2 section and must define its evidence relation before implementation.

Keep the existing HMAC-SHA256 key and exact tenantId:normalized-E164 input unchanged. Export a shared hash helper and transaction-scoped recipient advisory lock using tenant and hash, never plaintext phone. All existing consent writers acquire this lock before record reads, customer updates and audit writes. Future capture must acquire it before session/customer/policy locks, snapshot the persisted revision and revalidate it before capture. Missing row is revision 0; deletion/key rotation is not authorized by this section.

START's prior-opt-out check moves inside the same transaction/lock as its update and audit. Legacy verbal opt-in cannot overwrite an existing opt-out (including retry); restoration remains the existing explicit START flow, not a stale verbal assertion. STOP/explicit decline still writes suppression. This preserves existing initial verbal consent compatibility without treating it as new policy-bound capture authority. Existing outbound eligibility behavior otherwise remains unchanged; no new provider calls or queue writes. No promise of provider-event chronological ordering without stable event identity; that remains a bridge/release gate.

## P1 tenant SMS policy registry — approved implementation mapping

Implemented locally in backend 5e771c3, review-ready. Application read() returns current version/revision/state for owner/admin recovery after an unknown commit; it does not claim capture eligibility. readForCapture(tx, tenantId, expectedBinding?) requires same-tenant owner/admin or trusted webchat_integration context, no impersonation, and holds the policy lock through the caller's transaction. Public projection contains no actor/audit/tenant configuration details. P2 owns its connection to verified customer-session capture; P1 does not switch the existing intake or change live consent consumers.

Each saveDraft creates a replacement immutable version and immediately sets DRAFT, so prior eligibility is unavailable until new review; no silent fallback to an older policy. Suspension remains possible after the allowlist is withdrawn. Database triggers reject version edits/deletes; future retention/account deletion needs explicit qualification, not ad hoc deletion. All migrations in this section ran only in a disposable local database. Final evidence: 1,941 tests, six registry groups, fourteen existing durable/browser groups; prior runner exit 139 passed on rerun and remains documented.

Owner approved P1 with “i agree proceed”. Add inactive TenantSmsPolicyVersion (immutable tenant-bound public content, canonical digest and creation time) and TenantSmsPolicyHead (one current version per tenant, integer revision, lifecycle state and last audit reference). Composite foreign keys enforce tenant identity. Replacing a draft creates a new version and increments the head; reviewed content is never overwritten. State changes and privacy-safe audit commit together under a tenant policy lock with expectedRevision checks.

Application methods, not public routes: saveDraft accepts exactly expectedRevision and content; transition accepts exactly expectedRevision, target and evidenceRef. Content binds legalSender, purpose=APPOINTMENT_UPDATES_V1, supportEmail, disclosure/disclosureVersion, privacyUrl/privacyVersion, termsUrl/termsVersion, effectiveAt and expiresAt. Dates are canonical UTC strings, expiry follows effectiveness. A server-owned tenant URL allowlist governs exact HTTPS URLs; no network fetch or caller-supplied allowlist. Owner/admin context is mandatory; impersonation refuses.

DRAFT→REVIEWED→PUBLISHED_VERIFIED→CAPTURE_ELIGIBLE, or SUSPENDED from an existing state. Publication transition requires a trusted injected, exact tenant/version/digest/evidence/deadline-bound attestation, explicitly fixture-only in P1; real publication is refused. Reader rechecks current active tenant, state, dates, allowlist, content digest and publication attestation while holding the same head lock. It returns only public content plus opaque version/revision binding, fixtureOnly=true, liveCaptureEnabled=false and deliveryAuthorized=false. Expected binding revalidation rejects replacement/suspension. No route, DI registration, live consent write or delivery connection is added. P2 owns real-consent integration; fixtures are not promoted.

## SMS production policy/source reconciliation — 2026-09-12

PILOT_SMS_ACTIVATION_READINESS.md is the owner-requested readiness map from backend c081fb0. It distinguishes completed durable fixture proof from proposed P1 tenant policy registry, P2 production consent/suppression integration and existing 3C controlled-send acceptance. No API/schema/enum or release flag is created in this planning section. The four customerSmsPreferences event booleans are not publication/consent approval; fixture evidence cannot update SmsConsentRecord. Existing live consent consumers require an explicitly reviewed bridge and shared revocation protocol before activation. P1 additive field/DTO/schema mapping remains a pre-implementation deliverable; no production data action is authorized.

## Approved durable fixture SMS evidence section — 2026-09-12

Implemented locally in backend c081fb0; not released. State revision is database-incremented on every update and bound into encrypted prompts, preventing change-then-restore replay. Actual customer phone and updatedAt also bind capture, under the shared customer/session locks. Database time is rechecked after writes; expiry rolls back both audit and capture. Missing/closed lifecycle refuses even receipt replay. State/prompt ciphertext envelopes include tenant/conversation/session scope; prompts include ID, credential binding, displayed policy and original timestamps.

Five fixture captures/five audits and fourteen database check groups demonstrate concurrency, reconstruction, rollback, unconfirmed commit, deadline crossing, current source/recipient, opt-out, corrupt state and composite-FK tenant isolation. Fixture records cap at 256 per session including expired records; only disposable fixture teardown removes them in this section. No production retention duration is inferred. Shared validation preserves the separate memory-only adapter; it is not silently made durable.

Owner reviewed 852e766 and approved continuation. Add inactive FixtureSmsConsentState (tenant/conversation/session-bound encrypted current fictional policy) and FixtureSmsConsentPrompt (encrypted displayed policy and credential binding, original issue/expiry, first captured timestamp and audit reference). Composite foreign keys enforce scope. These are explicitly separate from live SmsConsentRecord and Customer.consentToText and cannot authorize delivery.

The existing local-only sms port may await the durable implementation. Session/organization/customer eligibility locks precede the fixture-state row lock; current policy/recipient/revision and opt-out are resolved under that transaction. Capture timestamp and audit commit atomically, exact replay keeps the original receipt, and absent/expired/closed/changed/corrupt state refuses. Captured evidence remains in the isolated fixture database across service reconstruction; no production retention schedule or policy lifecycle is activated. Migration execution is restricted to a newly created disposable local database. No public route registration or provider calls.

Receipt adds storage=DURABLE_FIXTURE only for this adapter; fixtureOnly=true, liveConsentRecorded=false and deliveryAuthorized=false remain mandatory. Browser copy must distinguish persisted test evidence from the prior memory-only model. Privacy/terms remain fixed fictional local pages. Production lifecycle, public policy approval and release remain gated.

## APP-013 inactive fixture SMS consent port — 2026-09-12

Local-only POST /customer-session/sms accepts exactly sessionToken, action (PROMPT/CAPTURE), E.164 phone, promptId and accepted boolean. Existing protected browser transport authentication, origin, canonical body, tenant credential and budget checks apply. Port requires fixtureLoopback=true plus an injected fixture model; no production DI/controller registration is added.

PROMPT requires empty promptId/accepted=false and trusted current fixture policy matching tenant/session/phone. Response binds an opaque prompt to credential identity, phone revision, version, sender, disclosure and deadline. Fixed /fixture-sms-privacy and /fixture-sms-terms are fictional local pages, never approved public URLs. CAPTURE must match the same current source and unexpired prompt; opt-out refuses. Exact successful retry retains its original recordedAt. Decline does not mutate suppression; browser skip writes nothing.

Every result declares fixtureOnly=true, liveConsentRecorded=false, deliveryAuthorized=false. The original memory-only model retains at most 256 in-memory prompts, expiring within five minutes or session deadline; its restart loses evidence and refuses old prompts. The separately selected durable adapter is specified above. Neither creates a production consent type or downstream sending grant. These prove fixture subsets of PILOT_SMS_POLICY_CONFIGURATION_CONTRACT.md, not its production lifecycle.

## Section 2A current-proof admission (inactive local composition)

CurrentProofSource is a trusted FIXTURE_ONLY transaction collaborator, never an HTTP/browser payload or an external call under a database lock. It resolves request/session-bound phone, confirmed address and county evidence plus current revisions, coverage/freshness policy and approved payment version. The consumer compares exact reviewed phone/address, US eligibility, US/OH/39035 IN_AREA, current revisions and all three proof deadlines against database time. Current organization approval must match freshness policy; payment approval and complete supported terms must match the tenant's actual approved payment policy. No ZIP fallback or review-only snapshot grants authority.

CustomerIntakeContinuationService optionally consumes this source inside its existing human-reviewed admission transaction. Job creation, minimal references, county/policy versions, consumption/deadline timestamps, approved payment provenance, consent association and audit commit together. No raw provider payload or additional durable customer-input digest is written. The payment provenance snapshot does not apply job charge terms or authorize payment. Existing contact/address NOT_VERIFIED and booking/delivery false remain correct for fictional evidence; currentProof.realVerificationAccepted is false.

An authenticated operator may retrieve the exact existing receipt after session cleanup, under the same session lock and original unexpired review deadline, actor/decision/organization/digest checks. That path does not consume proof again. No-prior-job admission always repeats the ordinary active lifecycle check before any write. Missing, closed, expired or uncertain source evidence cannot be replaced with browser flags.

Application boundary: existing customer-intake-journey page uses protected customer-session transport with server-held fictional integration context; existing operator-intake-review page uses CustomerIntakeReviewController with a fixture-only auth-guard override and separate operator context, never customer credentials. These are actual local route/controller paths, not production identity activation. fixtureAdmissionAvailable permits review of historical address snapshots only when the source is configured; approval still re-resolves proof. No new standalone form, provider or production registration. Controlled source/identity acceptance belongs to 2B.

## Section 1B fixture lifecycle and retention (inactive)

New protected sessions atomically persist collectedData.verificationLifecycle: exact version 1, original signed expiresAt epoch milliseconds, closedAt/purgedAt nullable epoch milliseconds. Shared tenant/session lock checks the database clock and refuses malformed, closed or expired lifecycle. Legacy sessions without this marker are not adopted by cleanup. No migration or production scheduler is registered.

Optional loopback fixture POST /customer-session/end accepts only sessionToken under existing origin, transport, tenant and request-budget protections. Returns CLOSED, cleanupPending boolean, fixtureOnly true and deliveryAuthorized false. Closure/audit commit separately before purge; failed purge cannot restore proof eligibility. Exact valid-token retry is idempotent. Busy/unconfirmed local clear and page exit do not claim acknowledged server closure; server expiry remains authoritative.

VerificationCleanupService.sweep is trusted fixture-owned, explicit-tenant and cursor-bounded (default 50, maximum 100). Startup/periodic reconciliation closes due/non-ongoing sessions before retryable purge without browser credentials. Purge atomically removes verificationOperations/localPhone/localAddress payloads and only matching protected_intake_turn_v1 session/version 1 or 2 content for abandoned, unsubmitted, unlinked conversations. Submitted review/job content, consent, unrelated data and event/audit envelopes remain. Deletion occurs at the existing fifteen-minute session expiry or earlier closure, satisfying the seven-day ceiling. Unknown legacy/malformed records require review, not guessed deletion.

Correction fixture owns at most 64 separate tenant/conversation/session entries, each bounded by signed expiry and 24h. Server sweeps remove closed/expired entries and fence in-flight responses; restart holds no candidate cache and observed durable operations cannot redispatch. No shared/distributed production cache or durable customer-input digest added.

Ninety-day reference purge uses the latest authoritative cancellation audit timestamp, CANCELLED state, zero heldMicros and null attemptId. Only AddressVerificationRequest aliases are deleted with an atomic audit. Core AddressVerificationOperation rows, accounting/request counters, monetary holds and audits remain. Uncertain/observed/reserved/dispatched operations do not qualify; no phone settlement exists, so no phone accounting reference purge is inferred. Restoration evidence is an expired-snapshot simulation, not backup-media erasure or production restore certification.

## Section 1A fixture proof freshness (inactive)

Approved ceiling is 1,800,000 milliseconds from the successful observed check, bounded by original session expiry and any earlier authoritative expiry. Existing customer sessions remain fifteen minutes. VerificationFreshnessPolicy requires explicit FIXTURE_ONLY mode, fixed lifetime, version, noticeVersion, sourceVersion and businessPolicyVersion. Proof binds tenant/session, respective revision, original checkedAt, confirmedAt and expiresAt. Exact expiry/future time, missing policy, changed scope/version or invalid timing refuses. No real authority follows from a current mock proof.

Durable phone ledger entries optionally contain freshnessPolicy and proof in the existing encrypted verificationOperations envelope. Legacy entries remain readable but no replay mints proof for an old approval. New configured START/CHECK policy must match; observation rechecks policy under the session lock, stores database-epoch timestamps only on approved success, and cannot overwrite prior null revocation. Browser verify body keys are unchanged; STATUS and REVOKE require empty operationId/code/startOperationId/noticeVersion, requested=false and current sessionToken/phone. They invoke no provider. Response is fixtureOnly=true, state=FRESHNESS, proof={state:CURRENT|NOT_CURRENT,checkedAt:number|null,expiresAt:number|null}; all existing phone/booking/delivery authority flags stay false. Successful CHECK/replay also projects current freshness when configured. Revocation is sticky, audited and serialized with observation; audit failure rolls back. No budget hold is released.

Address correction candidate and confirmation receipts add original checkedAt/expiresAt and confirmation adds stable confirmedAt. Confirmation does not renew validation. Trusted correction binding uses active session plus current approved organization/policy instead of coarse conversation.updatedAt, so unrelated phone ledger writes cannot revoke the address; exact address intent/revision remains separately bound. Local policy reads organizationProfileV1.approved.approvedAt under the caller's session lock; no customer-supplied version grants authority. Correction remains addressVerified=false, county=UNKNOWN, admissionAuthorized=false, deliveryAuthorized=false.

No module/controller production registration, migration or live provider initialization. Old-reader rollout for new optional encrypted metadata, cleanup/restore/retention and real-proof atomic job consumption remain 1B/2A/2B gates. Ninety-day reference retention is not approved by 1A. Source/network contracts and accounting amounts are unchanged.

## VO-2 mock execution and conservative recovery

Approved execution-policy version VO2_FIXTURE_8S_3_ATTEMPTS_30S fixes an eight-second absolute deadline, at most three new operations/session and thirty-second spacing, within existing account/tenant/session money/request limits. Exact aliases/retries do not create a new operation. Database epoch time anchors creation/deadline; no month reset erases prior liabilities. Nullable executionDeadline is set on a new VO-2 claim to min(now+8s, policy expiry, session expiry); old VO-1 claims cannot invoke VO-2 work. Existing VO-1 policy hashes stay compatible when execution policy is absent.

Internal completion requires exact attempt and current session/intent/policy. Only DISPATCH_CLAIMED can transition to OBSERVED/UNCERTAIN; late output cannot publish a candidate or overwrite prior recovery. Executor snapshots request identity, invokes an explicit fixture callback outside transactions, aborts on timeout, refuses invalid/backward local time and never redispatches an orphan/lost acknowledgment. Observation is not verified eligibility or billing settlement. No raw provider response is durable.

The unregistered operator recovery method accepts exactly operationId, attemptId and evidenceId. Trusted owner/admin context, active tenant/account, elapsed deadline and server-resolved exact-attempt evidence are mandatory. Decision is RETAIN_LIABILITY only; actor/evidence/attempt audit is atomic and replay-bound. No refund, new send, proof or actual charge inference. Real evidence source and operational UI remain unimplemented.

Correction fixture body is now exactly action,candidateId,confirmed,input,requestId,revision,sessionToken: propose has a UUID requestId; confirm/conditional clear use empty requestId. Protected transport remains fixture-only. Existing browser keeps the exact pending request on UNCERTAIN, retains draft and disables confirmation; successful lost-response retry can reuse only a current process-local candidate. Transient copies expire at session/24h; distributed cleanup/freshness/retention remain VO-3. Stable fictional account limits survive fixture service reconstruction; no live account binding is implied. All verification/admission/delivery/dispatch authority stays false and county UNKNOWN.

## VO-1 inactive address-operation ledger

Service input is exactly action (reserve/claim/cancel), requestId UUID and sessionToken. Verified credential must match trusted webchat integration context; existing locked session must be ongoing. Account ID comes from explicit fixture construction; immutable intentId, revision and approved FIXTURE_ONLY policy come from a trusted read under that lock, never request claims. Production binding is not implemented. No address text or customer-input digest is accepted or persisted; callers must issue a new immutable intent reference/revision on edits.

AddressVerificationOperation retains Signmons account/tenant/conversation/session/intent/operation UUIDs, revision, policy-only hash, createdAt, heldMicros and optional claim attempt UUID. AddressVerificationRequest maps bounded logical request aliases to one operation. State is RESERVED, DISPATCH_CLAIMED or CANCELLED; OBSERVED/UNCERTAIN are schema-reserved for later work, not exposed transitions. Database checks prevent zero-cost claimed rows, claimed state without attempt, and cancelled rows with retained cost. Audits contain Signmons operation and transition only. No Google payload/identifier, code, bearer, address/unit or phone field.

Atomically lock account then tenant then existing customer session, check integer cost/request caps at all three scopes, reserve/create/audit, and commit. One claim wins; replay/restart cannot reclaim, and every receipt including the winner has dispatchAuthorized/addressVerified/admissionAuthorized/deliveryAuthorized false, fixtureOnly true, county UNKNOWN. Only RESERVED can cancel/release cost; request allowances and unresolved holds do not reset across months. No settlement, replenishment, provider I/O, scheduler, production retention/cleanup or admission path. New schema migration is approved only for disposable local tests; no production application authority.

## Local correction browser contract (2026-09-11, inactive fixture only)

Optional protected transport operation `/customer-session/correction` accepts exactly `action,candidateId,confirmed,input,revision,sessionToken`. Verified customer credential and existing trusted integration/origin/header/budget checks precede dispatch; no production registration. Propose uses empty candidateId, revision 0, confirmed false and bounded Google input. Confirm uses the exact candidate ID, server-issued revision, explicit true and unchanged original input. Conditional clear uses the same candidate/revision, input null and confirmed false; disconnect can prevent acknowledgment, so expiry remains mandatory. Fixture replies always keep deliveryAuthorized/addressVerified/admissionAuthorized false, fixtureOnly true and county UNKNOWN. Only permitted postal-display fields are returned; no raw provider content.

The single-customer fixture locks an active customer conversation and binds its current updatedAt plus trusted tenant/session/expiry. This lock surrounds only an immediate injected synthetic provider response, never a real provider request. State is memory-only; replacement, session/version mismatch, closure or expiry refuses old confirmation. The browser clears on edits/reset/pagehide and expiry, does not store candidates in browser storage, and does not rewrite the draft or create durable proof. This is not the future real-address receipt or a production concurrency/cleanup implementation.

## Conditional real-address and county-proof receipt (planning only)

The approved source/retention audit defines the future minimal contract; it is not a registered runtime schema. Google Address Validation uses direct server-side submission with `regionCode: US` and `enableUspsCass: true`; accepted premise/subpremise and USPS DPV signals still require explicit customer confirmation/correction. No Google response, verdict, coordinate, Place ID or correction flag is durable.

The future durable receipt contains only `version`, Signmons `operationId`, trusted tenant/session references, `addressRevision`, `customerConfirmedAt`, `validationCheckedAt`, `coverageCheckedAt`, `expiresAt`, tenant `coveragePolicyVersion`, source name/version, keyed `sourceSnapshotDigest`, canonical county GEOID and `coverageOutcome` (`IN_AREA | OUT_OF_AREA | UNKNOWN`). It contains no address text, unit, coordinate, Google identifier or raw CEGIS record identifier. The provider-operation cache is end-user scoped, excluded from logs/analytics/backups and expires at the earlier of session expiry or 24 hours; admission must recheck unchanged current proof outside its database transaction.

County source is conditional Cuyahoga CEGIS `Addressing_Sites_Streets` service item `facc7d99a6ec40a5b01f5240455b9e6d`, layers 0/1, WKID 102722/latest 3734. Positive classification requires a unique exact current physical site record with consistent US/OH/county plus a current linked road whose left/right county values agree. Every conflict, boundary road, noncurrent/validation-error or unknown record, unsupported point/capture type, missing unit/link, stale source or outage is `UNKNOWN`. Cuyahoga County is GEOID `39035`; ZIP, postal county, Google administrative label, source absence and routing fallback never establish coverage. Exact rules/matrix: GOOGLE_ADDRESS_MVP_CONTRACT.md. No runtime implementation or acceptance is recorded.

## Approved Cuyahoga County pilot boundary

Owner approved all of Cuyahoga County, Ohio for Eternity's U.S.-only pilot. The planned coverage decision requires trustworthy country/state/county evidence for a validated service address: reliable inside is IN_AREA, reliable outside is OUT_OF_AREA, unresolved/conflicting/imprecise evidence is UNKNOWN with assistance. ZIP-only tests and routing fallback cannot authorize county coverage. See REAL_VERIFICATION_ADMISSION_PLAN.md for requirements and acceptance cases.

This is documentation only. No provider/boundary source selected, tenant provisioned, service-area record changed, real customer data accessed, website modified or live activation authorized. Backend runtime remains 5fb4f36. Next: specify provider-compatible verification settings and authoritative county-resolution criteria before approving a bounded implementation. APP-013 sole Now; Next empty; FE-014 paused. Progress unchanged: APP-013 50% scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall percentage/ETA established.

## Approved U.S.-only Eternity pilot direction

Owner approved the real-verification/admission requirements and approval checklist, specified U.S.A.-only operation, and selected Eternity Mechanical Services as the pilot business. See REAL_VERIFICATION_ADMISSION_PLAN.md for the approved contract, remaining decisions and separate implementation/live-test/release gates. This is planning approval, not permission to configure providers, spend, alter real customer data or modify Eternity's website.

Backend runtime remains 5fb4f36; no application change or new acceptance. Next: resolve pilot tenant/environment, supported U.S. destinations/address types, proof timing/limits, retention/notice and cost/recovery decisions into an implementation-ready contract. APP-013 sole Now, Next empty, FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No defensible overall percentage/ETA.

## Combined organization/address review proof (2026-09-10, prior checkpoint)

Backend checkpoint 5fb4f36 on codex/app-013-transactional-messaging, PR #21; incremental 588c9f7..5fb4f36. Exact review and reproduction: backend evidence/APP-013/organization-address-thread/README.md.

The existing real owner save/approval, deterministic approved company FAQ answer, same-session fictional address selection and saved encrypted review now run together. The operator response displays the exact company approval version beside historical address coverage. Unapproved company draft edits preserve review; a new approval invalidates the old review. Snapshot-bearing requests still cannot authorize job admission. Only three proof scripts, board and evidence changed; no production source/API/data-contract behavior change.

Seven combined checks plus prior regression passed. Full backend 1753 passed / three existing skips, 92 passing suites; build/lint/architecture/Prisma/syntax/diff and two zero-finding audits. Desktop/mobile visually reviewed; disposable database removed. Customer answer now comes from the real approved-profile path, not a scripted reply collaborator. Operator screenshot adapter calls the real role-scoped read service; parent actual-controller proof remains separate. Zero live provider calls and no new jobs in this combined fixture.

Remaining gates are explicit in the evidence: real phone access proof and rate/legal/account binding, reconciliation/recovery/shared abuse controls; real address source/validation/cost/retention semantics; exact current proof consumption before admission; and remaining owner/live pilot acceptance. Existing CONTACT_NOT_VERIFIED and ADDRESS_NOT_VERIFIED blockers remain. The $50 phone ceiling is not spend authorization and does not fund address-provider calls. Existing pg deprecation remains. No new provider/configuration, schema/package/migration, real data, IAM/secrets, billing, live sends/charges, merge or deployment.

Stop for review. Next proposed bounded section: a review-only real-verification-to-admission readiness contract and approval checklist. Do not add another local fixture feature or automatically enable a provider or admission path. Separate explicit scope is required for provider selection, live testing/spending/configuration or implementation. APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted, not 0% built. No defensible overall engineering percentage or ETA.

## Saved local address handoff (2026-09-10, prior checkpoint)

Backend checkpoint 588c9f7 on codex/app-013-transactional-messaging, PR #21; incremental 8a0178a..588c9f7. Exact review and reproduction: backend evidence/APP-013/address-handoff/README.md.

The saved customer review request now retains the fictional address/unit/coverage snapshot encrypted beside the draft. Fresh exact session/transcript/address revision, candidate/query/unit and catalog-area checks run within the existing save transaction; snapshot and audit commit together or roll back. Exact replay requires the same snapshot and current eligibility. Operators see historical local information, not current verification. Snapshot-bearing requests cannot enter job admission; existing non-snapshot admission behavior and verification blockers remain unchanged.

Contract: optional addressSelection on POST /customer-session/submit has exactly candidateId, query, revision and unit, and requires fixtureLoopback plus an injected transactional read collaborator. Existing v1 review payload permits optional encryptedLocalAddress; decrypted bounded snapshot must match draft.address and retains all-false authority flags. Operator reads expose addressSnapshotCurrent:false and admissionAuthorized:false, with disabled urgency/acknowledgment/approval controls. Policy changes may refuse replay after a prior commit; refusal copy preserves the reference and uncertainty rather than falsely claiming rollback. The saved snapshot is not a full historical policy document or real geographic proof. APP-013 owns replacing the local seam only under a separately approved proof/admission contract.

Evidence: 22 new unit cases; full backend 1753 passed / three existing skips, 92 passing suites. Build/lint/architecture/Prisma/syntax/diff and two zero-finding audits passed. Seven-group browser/database handoff proof plus prior regression passed; mobile/desktop screenshots reviewed, disposable database removed. Customer fixture now uses real local transcript/draft/review services with scripted replies. Operator screenshot adapter calls the real role-scoped read service; no new production-auth/controller acceptance claim. Parent retains its actual-controller proof separately.

One concurrent test process exited 139; the isolated full rerun passed. The new handoff test group uses a fresh local request-budget model after preceding stress tests, never resetting monetary holds or adding a production bypass. Existing pg deprecation and real provider/cost/retention/recovery decisions remain open. No schema/package/migration, production registration, provider configuration, real data, master address/job creation in the new fixture, live sending/spending, billing, merge or deployment.

Stop for review. Next proposed bounded section: combine existing approved-organization context and this saved address handoff in one local steel-thread proof, documenting remaining real-verification/admission gates without enabling them or adding a provider. Proposal only; separate implementation approval required. APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted, not 0% built. No defensible overall engineering percentage or ETA.

## Local address draft connection (2026-09-10, prior checkpoint)

Backend checkpoint 8a0178a on codex/app-013-transactional-messaging, PR #21; incremental c5e4f6d..8a0178a. Exact review and reproduction: backend evidence/APP-013/address-draft/README.md.

Selected fictional address and customer-stated unit now enter the existing read-only draft preview, sourced server-side and checked against the exact active session, address revision, candidate/query/unit and current catalog/service-area fingerprint before and after preview. UNKNOWN and OUT_OF_AREA remain visible snapshots, not permission. Local address mode hides/guards submission; existing admission and verification blockers are unchanged.

Contract: optional addressSelection on POST /customer-session/draft contains exactly candidateId, query, revision and unit, requires explicit fixtureLoopback and injected address port. The original draft request remains unchanged without that field. Local address action review uses the existing eight-field envelope and reads without mutation/audit. Response localAddress is fixtureOnly with address/booking/delivery authority false. Joined address must satisfy the existing draft length bound. Separate read transactions provide a snapshot, not atomic admission or continuously current policy; any later consumer must revalidate. APP-013 owns replacing this fixture seam under a separately approved proof-transfer contract.

Evidence: eight new transport cases; 1731 backend tests passed / three existing skips; build/lint/architecture/Prisma/syntax/diff checks and two zero-finding audits. Eleven-group address browser/database summary, desktop/mobile screenshots and parent regression passed; disposable database removed. Address fixture uses real address/session/database/transport but scripted transcript preview; parent separately covers real continuation preview. No production/live acceptance claimed.

No schema/package/migration, production registration, provider configuration, real data, master address/job creation, booking/send permission, billing, charges, merge or deployment. Unit remains customer-stated; pg deprecation and real provider/cost/retention/recovery decisions remain open.

Stop for review. Next proposed bounded connection: retain the explicitly non-authoritative local snapshot in the existing saved operator-review handoff with fresh revision/policy checks, without clearing verification blockers or changing job admission. This is not approval to implement the proposal or release. APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted, not 0% built. No defensible overall engineering percentage or ETA.

## Local address selection and coverage (2026-09-10, prior checkpoint)

Implemented optional local customer address suggestions, explicit candidate/unit confirmation and separate configured ZIP coverage using encrypted session state and existing active ServiceArea rows. Exact revision/replay, atomic audit, and whole-area/catalog fingerprint checks refuse stale selection or configuration. Missing/inactive/malformed/unsupported geography is UNKNOWN; explicit valid nonmatch is OUT_OF_AREA. Existing routing fallback is unchanged.

Evidence: backend evidence/APP-013/address-journey/README.md, eight-group browser/database summary and mobile/desktop/UNKNOWN screenshots. Fourteen new policy cases; full backend 1723 passed / three existing skips; build/lint/architecture/Prisma/syntax and two clean audits. Real audit rollback, concurrent correction once, forged session/tenant refusal and policy insertion invalidation tested; parent regression retained. Disposable database removed.

Fictional catalog only; no provider, production registration, schema/package/migration, master-address/job creation, real data, booking/send authority, billing, charges, merge or deployment. Selected address remains separate from the customer-stated draft; unit is not independently validated. Result is a snapshot, not live geographic authority. Existing pg warning and production recovery/retention/provider decisions remain open.

Stop for review. Next proposed connection: carry selected fictional address/unit into local draft review with exact revision and current policy revalidation, without real verification or admission/booking authority. APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No defensible overall engineering percentage or ETA.

## Address and service-area source map (2026-09-10, prior checkpoint)

Completed the approved inspect/map section; see ADDRESS_COVERAGE_CONNECTION.md (repository-root path). Current structured address fields are placeholders in protected admission; CustomerCoverageCheck has no application consumer found under src. Existing active ZIP configuration is reusable, but routing's no-rule covered:true fallback and formatted-text ZIP extraction cannot establish validated customer service coverage. No routing behavior changed.

Next proposed implementation is one connected local address suggestion/selection/confirmation and explicit configured-ZIP coverage result in the existing customer journey, using fictional injected data and session-scoped evidence. Address/unit and area-policy changes invalidate stale results; missing geographic authority remains UNKNOWN. No new provider, master-address backfill, job/admission mutation or booking/send permission. The $50 phone budget does not authorize address-provider spend.

Backend evidence: evidence/APP-013/address-coverage-map/README.md. Documentation-only audit at backend 77c2744 / governance b37ae9b, following remote refresh. Existing backend 1709 tests passed / 3 skipped; build/lint/architecture/Prisma passed. No runtime/UI changes, new browser QA or provider acceptance claimed. No merge, deployment, migration, live calls, charges, real data, IAM/secrets or billing.

Stop for review of the source map and six local acceptance cases before implementation. APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No defensible overall engineering percentage or ETA.

## Local customer verification journey (2026-09-10, prior checkpoint)

Connected the approved consent/budget controls to the existing optional local customer page: trusted test notice and unchecked acknowledgment, exact-number binding, mocked START/CHECK, wrong/correct code, lost-response exact retry, correction invalidation and draft-preserving refusal. Local-only POST /customer-session/verify reuses the existing origin/session/tenant/request-budget boundary and requires explicit fixture binding and port injection. All phone/booking/delivery authority remains false.

Evidence: backend evidence/APP-013/verification-journey/README.md, seven-group verification-journey-summary.json and desktop/mobile/refusal screenshots. 11 new unit cases; full backend 1709 passed / 3 existing skips, lint/build/architecture/Prisma/syntax checks and two zero-finding audits. New browser helper uses real session/durable/budget services and mocked Verify adapter, scripted surrounding reply, two START/two CHECK invocations, zero live calls and no new jobs. Parent organization/admission/browser/local-phone/durable-budget regression also passed; disposable database removed.

The exported notice matches the saved fixture consent copy; example.test Terms/Privacy are placeholders, not production legal acceptance. Unknown outcomes permit only exact retry; correction does not erase saved requests or refund costs, and replacement verification within the session remains unavailable. $50 ceiling/$25 and $40 threshold policy unchanged; fictional $25 flow prices only, no settlement/monthly replenishment or alert delivery implemented. No production registration, schema/package/migration, provider configuration, live spending/sending, billing, real data, merge or deployment.

Stop for owner review. Next proposed MVP section: inspect/map existing address-validation and service-area evidence into the same customer journey, reusing current contracts; no provider setup or live calls. Phone live activation still needs approved real rate/account/service binding, legal notice, reconciliation/retention, shared abuse controls, recovery, alerts and separately approved capped testing. Application proof transfer remains open.

APP-013 sole Now; Next empty; FE-014 paused. APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted, not 0% built. No defensible overall engineering percentage or ETA.

## Approved verification budget and opt-in (2026-09-10, prior checkpoint)

Owner approved a $50 USD per-organization monthly verification ceiling, internal alerts at $25/$40, explicit approval for higher limits, and no automatic cost-bearing starts beyond the ceiling. This is an internal phone-verification safeguard, not a customer charge, paid-plan entitlement, approved live spend or guarantee of profitability. Review actual usage, conversion and subscription economics after the first pilot month.

Implemented one inactive consent/budget admission connection before durable verification invocation. Explicit request and trusted notice version are bound to session/phone digest; shared tenant lock and atomic audit reserve the fictional whole-flow upper bound before START. CHECK uses the original held reservation; exact replay does not reserve twice. Missing opt-in/pricing or insufficient balance refuses. Unknown outcomes retain cost; approved provider outcomes grant no application authority.

Proof is fixture-only, with $25/$30 fictional whole-flow costs for boundary tests, never actual provider prices. Current model uses USD integer micro-units and UTC month labels. All reservations remain HELD, including older-month liabilities; there is no settlement, release or automatic monthly reset yet. Alert threshold crossings are recorded, not delivered. No production rate source, provider binding, configurable override UI or real customer consent UI is claimed.

Evidence: backend evidence/APP-013/verification-budget/README.md and fourteen-group database summary. Full backend 1698 passed / 3 existing skips; 22 new tests, lint/build/architecture/Prisma and two zero-finding audits. Existing browser regression and disposable PostgreSQL concurrency/rollback proof passed; database removed. No new UI, module registration, schema/package/migration, provider configuration, live sending/spending, billing, real data, merge or deployment.

Stop for review. Next bounded outcome: connect the explicit notice/code request and budget-refusal states to the existing local customer journey using mocked verification, not another disconnected backend slice. Before live activation, finish rate/account/service binding, reconciliation/retention and abuse controls, alert delivery, customer recovery and separately approved capped testing. Address/coverage and admission proof transfer remain open.

APP-013 sole Now, Next empty, FE-014 paused. Progress unchanged: APP-013 50% recorded scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No defensible overall engineering percentage or ETA.

## Durable verification reservation and observation (2026-09-10, prior checkpoint)

Implemented inactive session-bound reserve/invoke/finalize around the Verify adapter, with no transaction spanning the mocked provider call. Encrypted bounded ledger and atomic audits preserve attempt identity. Exact replay returns the saved result or unresolved reservation without invoking again; changed payload refuses. Check SID comes from the matching saved start, not the customer. Failed finalization retains unknown invocation count and UNRECONCILED potential cost; no automatic reservation reclaim or resend.

Evidence: backend evidence/APP-013/durable-verification/README.md and nine-group database summary. 18 new unit tests; full backend 1676 passing / 3 existing skips; lint/build/architecture/Prisma, two clean backend audits and existing full browser regression passed. Disposable database removed. No new UI, actual delivery, process-kill or reconciliation claim; all authority flags remain false and local phone fixture stays separate.

One START/five CHECK local bound is not a production budget. Reserve/observe audit rows share attempt ID and must not be counted twice. Rate/account/service binding, OTP opt-in, shared traffic limits, monetary cap, recovery and admission proof transfer remain open. Next after review: durable verification opt-in and usage-budget admission prerequisites, mocked/inactive; no live sends or configured costs. No schema/package/migration, production registration, real data, merge/deploy, IAM/secrets/billing or charges.

APP-013 sole Now, Next empty, FE-014 paused. Progress unchanged: APP-013 50% scope coverage / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall engineering ETA.

## Inactive Verify adapter and cost boundaries (2026-09-10, latest review-ready)

Owner approved the Twilio recommendation and requested competitive/profitable pricing awareness. Implemented one unregistered injected-client adapter: strict tenant/account/service/phone/SID binding, SMS start/check mapping, sanitized outcomes and no automatic retries. APPROVED is provider evidence only; all application authority flags remain false. No live client/configuration, provider calls, UI/route/persistence changes, secrets, billing or charges.

Evidence: backend evidence/APP-013/twilio-verify-adapter/README.md. 42 new tests; full backend 1658 passed / 3 existing skips, lint/build/architecture/Prisma and two clean backend audits. Installed SDK tested with network-free HTTP client; maxRetries:0 defaults to 3, so autoRetry:false is the effective guard. No new browser/UI QA claim; none required for inactive adapter-only change.

Usage output records attempted SDK calls and UNRECONCILED billing, not billable SMS or implemented cost enforcement. VERIFICATION_UNIT_ECONOMICS.md defines per-tenant/cohort costing, versioned rate inputs, failure/retry attribution, reconciliation and margin-planning requirements without setting prices or margins. Missing cost is unknown, not zero.

Stop for review. Next bounded connection: durable request reservation/finalization and deduplicated usage observations using mocked provider outcomes. Opt-in, spend circuit breaker, recovery, live activation and admission transfer remain gates. APP-013 sole Now, Next empty, FE-014 paused. Percentages unchanged: APP-013 50% scope / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall engineering ETA or production authority.

## Phone verification provider recommendation (2026-09-10, latest review-ready)

Completed the bounded provider/source review. Recommend Twilio Verify v2 provider-generated SMS codes, subject to owner review; see PHONE_VERIFICATION_PROVIDER_DECISION.md for official sources, comparison, costs, recovery and activation gates. Existing SDK supports create/check; no dependency or account change needed for an inactive adapter. Critical differences from fixture: provider default 10-minute code, same-code resend, ambiguous 404 after approval/expiry/exhaustion, explicit OTP opt-in, and no Verify support in standard test credentials.

Next after review: inactive injected-client Verify adapter and contract tests, with no production registration, provider calls or secrets. Durable network reservation/finalization and authenticated recovery must follow before real-recipient acceptance. No provider configuration, live sends, charges, real data, IAM, billing, merge or deployment authorized. Directory plugin was unavailable; official-document fallback used without installation.

Documentation only, no new runtime/acceptance claim. APP-013 sole Now, Next empty, FE-014 paused. Progress unchanged: APP-013 50% scope coverage / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall engineering ETA.

## Local phone-code journey (2026-09-10, latest review-ready)

Implemented the approved first local phone slice: request/check/resend/clear/status in the existing fictional customer browser, encrypted durable session-bound state, exact version/retry handling, atomic audits and database-backed per-destination request/attempt limits. Explicit number change revokes prior test proof without staff verification. Lost-response retry writes once. Deterministic code 123456 is a labeled fixture; FIXTURE_VERIFIED never grants phoneAccessAuthorized, bookingAuthorized or deliveryAuthorized. No job verification flag or admission authority changes.

Evidence: backend evidence/APP-013/local-phone-verification/README.md, ten database proof groups, browser summary and mobile/desktop screenshots. 1616 backend tests (18 new), 170 UI tests, lint/build/architecture/Prisma, four clean audits and full local browser/database proof passed. Initial sandbox socket refusal and advisory-lock void-result issue were resolved and final gates passed; existing toolchain/pg warnings remain. Fictional database removed; original dirty checkouts preserved.

Local QA policy only: 5-minute challenge, 10-minute test proof capped by session, 30-second resend cooldown, 3 requests/5 checks per session and per tenant/destination over one hour. No approved production thresholds or provider semantics inferred. Optional transport is fixture-only, with no module/controller registration, package/schema/migration changes or live sending. No provider, real data, merge/deploy, IAM/secrets/billing or charges.

Stop for review. Next is the real verification provider contract/selection and activation plan, not silent activation; define actual delivery/check semantics, costs, limits and channel behavior before production evidence or admission transfer. Address/coverage and existing human-reviewed admission remain distinct unfinished connections. APP-013 sole Now, Next empty, FE-014 paused. Progress unchanged: APP-013 50% scope coverage / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall engineering ETA.

## Automated verification contract mapping (2026-09-10, latest)

Completed the approved source audit; see AUTOMATED_VERIFICATION_CONNECTION.md. Existing Twilio transport is not customer OTP; intake address fields are placeholders, not validated locations; routing fallback is not coverage proof. Proposed first implementation is a connected local customer phone request/check/resend/correction flow with durable session-bound evidence and no live sending. Provider contracts, explicit expiry/abuse policy and the later admission proof transfer remain to be resolved. Existing operator admission is not silently removed.

Documentation only; no runtime or acceptance change. APP-013 sole Now, Next empty, FE-014 paused. Progress remains APP-013 50% recorded scope / 0 of 12 accepted, onboarding 50% local / 0 of 6 accepted, pilot 0 of 12 accepted. No provider activation, charges, real data or release. Stop at mapping review before implementation.

## Approved automated verification MVP decision (2026-09-10, current)

Owner approved an automated normal verification path: phone one-time code, address autocomplete/validation, automatic configured service-area checks and existing verified-payment/availability gates. Mandatory operator contact/address confirmation is superseded; human help is for exceptions. Phone access is not identity, payment is not verification, and neither grants messaging consent. Existing human-reviewed admission is not silently removed. Current requirements, acceptance cases and approval boundaries: CALLDESK_MVP_PLAN.md, section "Approved automated verification MVP decision".

Documentation only; implementation and provider acceptance remain open. Next is to inspect/reuse contracts and bound the automated connection, including expiry, retry, abuse controls and invalidation on changed details. No provider selection/configuration, live code sending, charges, production action or release authorized. APP-013 sole Now, Next empty, FE-014 paused. Percentages unchanged: APP-013 50% scope coverage / 0 of 12 accepted; onboarding 50% local / 0 of 6 accepted; pilot 0 of 12 accepted. No overall engineering ETA.

## Local reviewed preferred service window (2026-09-10)

Unregistered POST /preferred-window-review/save accepts exactly jobId UUID, canonical expectedUpdatedAt, trimmed preference (1–500 plain-text characters; no control/format characters or unknown/not-provided placeholders), acknowledged:true. Verified non-impersonated owner/admin/dispatcher and active tenant supply actor/scope. Shared tenant lock then job lock; exact undeleted CREATED human-reviewed job, no payment record, Calendar history or scheduling fields. Unknown/foreign/advanced state refuses.

Atomically update preferredTimeText, clear preferredWindowLabel and add policySnapshot.preferredWindowReview {version:1,actorId,digest,expectedUpdatedAt,updatedAt,source:CUSTOMER_STATED_OPERATOR_REVIEW,availabilityChecked:false}; USER audit uses that metadata without preference text. Preserve other policy/pricing, status, serviceWindowStart/End and calendarEventId. Source text is customer-stated and operator-reviewed, not independently verified or parsed into availability. Current exact same-actor/version/text replay returns original receipt without another write; fresh-version corrections produce a new review/audit. Stale/different actor or advanced job refuses. Previous exact-version payment/admission commands are not silently rebased.

Receipt: jobId, updatedAt, preference, source, availabilityChecked:false, bookingAuthorized:false, deliveryAuthorized:false. Authorized private readiness projection additionally returns preferredServiceWindow; removal of the missing preference blocker never establishes a booking. UI edits reset acknowledgment, freezes uncertain pending input for explicit retry, clears private state and reloads readiness after save. New route/service are local-only; no provider, payment, booking, confirmation, production registration or schema changes. Evidence: backend evidence/APP-013/preferred-window-review/README.md.

## Approved local payment policy and job binding (2026-09-10)

Explicit owner-approved prerequisite, not inferred policy authority. TenantOrganization.settings.organizationPaymentPolicyV1 is {version:1,draft,approved:null|{draft,actorId,approvedAt}}; tenantId comes from verified context and tenant updatedAt provides optimistic versioning. Draft fields exactly currency:usd, serviceFeeRequired:boolean, serviceFeeCents:positive integer|null, depositRequired:boolean, depositPolicy:{kind:none}|{kind:fixed,amountCents:positive integer}, emergencyFeePolicy:{kind:none}, paymentGateMode:fail_closed, webhookValidationRequired:true. Required amount range 1..100000000 cents; disabled fee must be null and disabled deposit none. No manual overrides, percent deposits, emergency surcharge or non-USD policy in this slice. This is the local fixed-policy subset of the conceptual PaymentPolicy contract below.

Unregistered GET/PUT /organization/payment-policy and POST /organization/payment-policy/approve: active-tenant owner/admin without impersonation. Save exactly expectedUpdatedAt/draft; approve exactly expectedUpdatedAt/acknowledged:true. Validate stored envelopes, preserve other settings and approved snapshot on draft edits; conditional tenant update and privacy-safe audit commit atomically. Approval snapshots have a monotonic ISO approvedAt identity; not merely an incremented UI flag.

Unregistered POST /job-payment-policy/apply input exactly jobId, expectedUpdatedAt, approvedAt, acknowledged:true. Owner/admin only. Shared tenant lock then job lock; current approved identity/digest, exact CREATED undeleted human-reviewed job, no existing terms/pricing/payment/scheduling/Calendar history. Attach gate flags and USD pricing (serviceFeeAmountCents,depositAmountCents,currency), preserving other policy fields. paymentPolicyBinding holds version:1, actorId, approvedAt, digest, expectedUpdatedAt, updatedAt and canonical approved draft snapshot. No preferred-window, verification, booking/status or payment mutation. Job update and audit atomic.

Exact same-actor/input replay requires unchanged job version, matching bound terms/pricing and still-current approval; returns same receipt with policyBound:true, paymentInitiated:false, bookingAuthorized:false, deliveryAuthorized:false. Existing terms, reprice/replacement, changed approval, any payment/scheduling history refuse. New approval never silently updates prior jobs. Job/history recovery after supersession and system-wide adoption by existing creation paths require separate review. Local UI uses explicit saved-policy and job acknowledgments, memory-only state and exact pending retries; these controls grant no production activation or charge authority. Evidence: backend evidence/APP-013/organization-payment-policy/README.md.

## Local CREATED-job booking readiness (2026-09-10)

Unregistered POST /booking-readiness/preview accepts exactly jobId UUID. Identity/tenant guards, sanitized private/no-store responses; service requires non-impersonated owner/admin/dispatcher and active tenant. In a repeatable-read PostgreSQL READ ONLY transaction, load undeleted tenant job/customer with tenant-correct address/category/payment and refuse non-CREATED states. Reuse intake snapshot assessment without transcript/history reads or audit writes and existing payment-gate evaluator; count unfinished Calendar operations. No provider/cipher/customer token dependency.

Return jobId, jobUpdatedAt, CREATED status, snapshotOnly:true, assessment BLOCKED or REQUIRES_BOOKING_VALIDATION, blockers, payment state/reason, confirmation UNAVAILABLE/eligible:false/APPOINTMENT_NOT_FINALIZED with explanatory text, bookingAuthorized:false and deliveryAuthorized:false. Both depositRequired and serviceFeeRequired must be explicit booleans before payment state is known. Otherwise UNKNOWN/PAYMENT_POLICY_UNRESOLVED regardless of the legacy evaluator's missing-policy fallback. This is diagnostic conservatism, not a new booking/payment policy or verification mechanism. Missing intake facts and human review, unverified contact/address and unfinished Calendar operations block. A clean diagnostic does not establish current policy, pricing, service area, availability or booking authority.

No confirmation content is fabricated for an unbooked job. Existing finalized-event/recipient/current-consent/mailbox/expiry checks remain required and are not bypassed. Operator fixture opens the newly admitted job in memory, uses readable labels and clears stale/error/identity-change state. No general history or post-reload job recovery added. Details and executable proof: backend evidence/APP-013/booking-readiness-preview/README.md. No schema/module/production activation.

## Local browser submission and operator decision transport (2026-09-10)

Inactive same-origin customer transport adds POST /customer-session/submit with exactly sessionToken, requestId, expectedRevision, draft, confirmed:true. Existing origin/Fetch Metadata/marker/content/body/budget and integration-scope checks apply. Optional review port must exist; validates seven-field draft, UUID/revision and rechecks credential expiry. Response projects only requestId, state:PENDING_REVIEW, original expiresAt, jobCreated:false, bookingAuthorized:false, deliveryAuthorized:false.

Customer fixture enables submission only under explicit local data-review-submit composition, after read-only preview. Exact pending request is retained through uncertainty; customer sees a reference and original deadline. This is submission authority, not job creation.

New unregistered CustomerIntakeReviewController exposes local POST /intake-review-request/read and /approve, delegating unchanged exact service contracts below. RequestAuthGuard and TenantGuard plus sanitized private/no-store errors; explicit fixture guard substitution in the proof is not production identity acceptance. No production module registration or shared rate-limit activation. Operator fixture holds its own bearer only in memory, loads by reference, displays draft/version/deadline and requires urgency plus acknowledgment before approval. Exact decision is locked across uncertainty and retried only by explicit action. Reload/clear loses private retry state without undoing committed work. Closed read returns refusal, not an admitted-status lookup. UI directs human history review; automatic renewal/replacement and post-expiry recovery are not implemented.

Browser proof: separate customer/operator contexts, server-side lost-response injection after commit on both operations, one CREATED job, no customer credentials in operator requests, role/foreign/closed refusal, no storage, mobile fit and no page errors. No booking/delivery authority or external provider action. See backend evidence/APP-013/browser-review-admission/README.md.

## Token-free durable review admission (2026-09-10, unregistered local method)

admitReview accepts exactly requestId (UUID), expectedOrganizationApprovedAt (canonical ISO), review {urgency:EMERGENCY|HIGH|STANDARD,reasonCode:OPERATOR_REVIEWED_INTAKE,acknowledgeCustomerStatements:true}. Trusted non-impersonated owner/admin/dispatcher context supplies tenant/actor. No customer token verification, issuance or reconstruction; no input draft/customer/tenant/actor override. Existing customer-submitted encrypted review is the only draft source. Legacy scripted/unbound reviews cannot enter this organization-bound path.

Reread the durable review under shared tenant/session locks; require original unexpired deadline, active scope, current approved organization version and exact bound transcript/draft. An existing tenant category is required. Shared persistence atomically writes customer/address, CREATED job, CREATED_FROM link, optional immutable consent association, privacy-safe audit and COMPLETED/JOB_CREATED conversation. Job policy intakeAdmission retains version:1 for existing projection compatibility and adds requestId, organizationApprovedAt, organizationDigest; its opaque digest is computed from a version-2 admission input including request, tenant/actor, transcript/draft, human review and organization binding. Existing event remains unchanged; policy/audit link is the durable outcome, not a new request-state row or database FK. Final deadline check can roll back all writes.

Return requestId, state:ADMITTED, organizationApprovedAt plus existing admission receipt fields (jobId,status,urgency,transcriptRevision,humanReviewed:true,consentEvidence:BOUND|NOT_RECORDED,jobCreated:true,bookingAuthorized:false,deliveryAuthorized:false). Historical grant/decline/revoke association never means current send authority. No evidence is permitted as NOT_RECORDED.

Exact same-actor/decision/request replay may return the recorded still-CREATED, undeleted job only within the original deadline, with matching approval, urgency, digest and link/consent outcome. Changed actor/decision/version, expired state or advanced job refuses rather than creating another job. Pending readReview still refuses after conversation close; this is not a general admitted-status API or post-deadline recovery mechanism. Shared helper preserves legacy admitDraft customer-token checks. No production route/module/UI, schema, migration, provider or release change; future UI must expose uncertainty honestly and not resubmit as a fresh request.

## Approved organization-bound intake turns (2026-09-10, inactive local connection)

continueOrganization accepts exact sessionToken/interactionId/message, with existing credential/message bounds and no caller-selected tenant, profile or history. Under shared tenant/session locks it loads only the active tenant's validated approved organizationProfileV1. Deterministic exact FAQ match or approved fallback is used; no collaborator/model/tool call. Tabs/newlines are normalized only for FAQ matching, not stored input. Draft-only organization edits do not affect the approved snapshot. Final encrypted turn commit rechecks the approved snapshot digest under the shared tenant lock.

protected_intake_turn_v1 payload version 2 adds exact organizationApprovedAt (canonical ISO approval timestamp) and organizationDigest (SHA-256 of canonical validated approved snapshot) to existing sessionId/revision/encryptedInput/encryptedReply/type/version. Legacy version 1 remains readable only in scripted mode; all turns in organization mode must be version 2 and agree on the still-current approval. Missing/malformed/new approval, mixed history or attempted mode switch refuses. Reapproval with the same facts but a new approval identity also invalidates the old session. No automated rebase, renewal or recovery; original expiry remains.

Existing review request version 1 retains transcriptDigest covering the bound turns. submitReview and readReview validate current organization-bound history; readReview adds organizationApprovedAt without exposing a customer bearer, organization facts or digest. Operator read remains nonmutating, no credential methods and no job authority. Exact turn replay is allowed only while original session/history/approval remain valid. All source profile facts stay inert and cannot override booking/payment/category/consent policy. This does not connect the live tenant runtime to the new profile.

No production transport/module/UI registration in this slice. Local fixture uses existing protected browser transport with continueOrganization as its continuation port. Service-level submission/read are not browser action acceptance. Older readers refuse version-2 turns; any future deployment requires explicit version-compatibility review. Next request-to-job admission must preserve organization binding and stale-state refusal; no job/consent outcome is added here.

## Organization setup profile v1 (2026-09-10, source registered; not deployed)

GET/PUT `/organization/profile` and POST `/organization/profile/approve` or `/preview` require existing RequestAuthGuard/TenantGuard plus service-verified non-impersonated owner/admin of an active tenant. Tenant/actor authority never comes from the body. Private/no-store responses and existing sanitized error filtering apply.

PUT exact body: expectedUpdatedAt (canonical ISO timestamp), draft. Draft exact fields: companyName (120), timezone (80, valid Intl timezone), hours/services/fallback (500 each), greeting (200), tone warm|concise, faqs (1–10). FAQ exact fields: question (200), answer (1000), source (200). Text is trimmed, nonempty and excludes controls; question matching is case-insensitive exact text after trim; duplicate questions refuse. Descriptive timezone/services/hours are not changes to canonical tenant timezone, routing, scheduling, payment or cancellation policy. No automatic conflict comparison.

TenantOrganization.settings.organizationProfileV1 contains version:1, draft, approved:null or {draft,actorId,approvedAt}. Existing settings are preserved. Write compares the exact tenant updatedAt and updates the JSON plus a strictly increasing updatedAt and privacy-safe USER audit in one transaction. Approve exact body is expectedUpdatedAt + acknowledged:true and copies the saved draft, not client content. Draft edits preserve approved content. Audit records action/version/timestamps/actor, not facts or FAQ text. A conflict or unknown outcome requires reload; no automatic replay/approval claim. Malformed stored profiles refuse. No new migration or immutable history archive.

Preview exact body: expectedUpdatedAt + question. Reads the approved snapshot at the observed version or refuses. Returns approvedAt, mode:DETERMINISTIC_PREVIEW, matched, requiresHumanFollowup, answer, source, actionsAuthorized:false. Unmatched questions return owner-authored contact instructions; no callback/job is created. FAQ text is inert data and never a tool instruction; owner content review still required. No live AI or customer runtime wiring. Service snapshots return runtimeConnected:false. Source routes are registered but no deployment or provider activation is authorized.

Current source/evidence: backend evidence/APP-013/organization-setup/README.md. Fixture identity is not production auth acceptance. Approved-version withdrawal/archive/retention and customer-journey binding are not implemented; further review required before live usage.

## Purpose

Define canonical request/response/event/data shapes so frontend, backend, and governance stay aligned.

## Global Contract Rules

- Contract-first: define schema before implementation.
- Backward compatibility by default.
- Breaking changes require versioning + migration note.
- Validate ingress payloads at boundary.
- Persist canonical IDs for lead/demo/job flows.

## FE-007 Marketing Lead Capture Contract (Required)

Endpoint:

- `POST /api/marketing/lead-capture`

Request body:

- `email` (required, string, normalized lowercase)
- `firstName` (optional)
- `lastName` (optional)
- `businessName` (optional)
- `phone` (optional, E.164 when provided)
- `industries` (optional, string[])
- `callsPerWeek` (optional, enum/string)
- `notes` (optional)
- `consentToContact` (required, boolean)
- `consentTextVersion` (required, string)
- `utm` (optional: source/medium/campaign)
- `referrerUrl` (optional)

Success response (`202` or `201`):

- `leadId` (required)
- `status` (required: `accepted` | `queued`)
- `createdAt` (required, ISO-8601)

Validation error (`400`):

- `errorCode` (required)
- `message` (required)

## FE-008 Try-Demo Contract (Existing, Retained)

Endpoints:

- `POST /api/marketing/try-demo`
- `GET /api/marketing/try-demo/:leadId`
- `POST /api/marketing/try-demo/status`

Required invariants:

- `leadId` returned from submit is pollable on status endpoint.
- Status transitions are deterministic and auditable.

## Persistence Contract

`marketingLead` is canonical storage for both:

- contact-capture leads,
- try-demo leads.

Required persisted fields for FE-007 minimum:

- `id`, `email`, `consentToContact`, `consentTextVersion`, `createdAt`

## Business Rules Source Of Truth (Locked)

- Source of truth: **DB config**.
- JSON is allowed only as onboarding template seed.
- UI form builder is a management layer over DB config (not the source of truth).

## Scheduling + Calendar Contract (Locked)

- Google Calendar integration is a hard MVP requirement.
- Scheduling payloads must carry timezone and preferred window.
- Booking creation must record calendar sync result status.

## Emergency Fee Policy Contract (Locked)

Emergency fee behavior is conditional by:

- trade/category,
- time window.

Required policy output shape:

- `isEmergency` (boolean)
- `emergencyFeeApplied` (boolean)
- `emergencyFeeCents` (number)
- `reasonCode` (string)

## Tenant Brand Voice Contract (Locked)

Per-tenant single voice profile:

- `brandTone`
- `greetingStyle`
- `forbiddenPhrases`
- `escalationLanguage`

## Dispatch Mode Contract (Locked)

- Starter: manual dispatch
- Growth: recommended dispatch
- Pro/Enterprise: optional auto-dispatch

Decision payload must include:

- `mode`
- `recommendedAssigneeId` (nullable)
- `reasonCodes` (string[])

## KPI Contract (Top 5 MVP)

1. `leadToBookingRate`
2. `paymentLinkCompletionRate`
3. `missedCallRecoveryRate`
4. `emergencyCaptureRate`
5. `firstResponseLatencyP95Ms`

## Verification

- Contract tests for FE-007 and FE-008 endpoints.
- CI validation for route/CTA/API mapping docs.
- Evidence in ticket completion notes.

## BE-003 Server-to-Server Webchat Triage Contract

Endpoint:

- `POST /api/integrations/webchat/triage`

Authentication and tenancy:

- The tenant website calls its own server-side proxy; browser code never receives the Signmons credential.
- The proxy sends `Authorization: Bearer <integration secret>` over HTTPS.
- Signmons stores only a SHA-256 credential hash in configuration and resolves `tenantId` from the matched credential.
- The request body cannot supply or override `tenantId`.

Request body:

- `sessionId` (required, 4–64 safe identifier characters)
- `message` (required, 1–1000 characters after normalization)

Reply response:

- `status: "reply"`
- `reply` (string)

Life-safety response:

- `status: "safety_escalation"`
- `reply` (deterministic emergency guidance)
- `requiresHumanHandoff: true`
- `emergencyServicesRecommended: true`

Tool response:

- Existing tenant-scoped `job_created` response may be returned only after required fields validate and the configured tool budget permits it.

Contract rules:

- The assistant must disclose that it is automated and is not a technician.
- It must not diagnose equipment, promise an appointment or arrival, publish a fee, or upsell unless an approved tenant policy expressly allows that behavior.
- Gas odor, carbon monoxide, fire, smoke, sparks or immediate electrical danger must be intercepted before the AI provider is called.
- Rate limits apply per resolved integration tenant.
- Direct browser CORS access is not part of this contract.

## BE-007 Tenant Lead-Source Report Contract

Endpoint:

- `GET /reports/lead-sources?from=<ISO-8601>&to=<ISO-8601>`

Authentication and tenancy:

- Firebase bearer authentication is required in production.
- The authenticated tenant claim is authoritative; the request cannot supply or override `tenantId`.
- Only `owner`, `admin` and `manager` roles may read the report.

Date rules:

- `from` is inclusive and `to` is exclusive.
- Both values must be valid ISO-8601 timestamps with explicit timezone offsets.
- `to` must be later than `from`; the range may not exceed 366 days.

Response:

- `period`: normalized UTC `from` and `to`.
- `totals`: raw counts for `created`, `booked`, `completed`, `cancelled`, `attributed` and `unattributed`.
- `rates`: `leadToBooking` and `bookedToCompleted`, returned with their raw denominators in `totals`.
- `bySource`: privacy-safe channel/source/medium/campaign groups with the same counts and rates.
- `topLandingPages`: normalized site paths and job counts.

Metric lineage:

- Created: `Job.createdAt` falls inside the requested period.
- Booked: accepted lineage exists (`acceptedAt`) or current status is `ACCEPTED`, `IN_PROGRESS` or `COMPLETED`.
- Completed: completed lineage exists (`completedAt`) or current status is `COMPLETED`.
- Cancelled: current status is `CANCELLED`.
- Attribution: bounded values from `Job.policySnapshot.leadAttribution`; missing values are grouped as `unattributed`.

Privacy rules:

- The report must not select or return customer names, phone numbers, addresses, free-text descriptions, conversation contents, calendar event IDs or appointment-management credentials.
- Reporting credentials must remain server-side and must never be embedded in browser JavaScript.
- Rate values are ratios from `0` to `1`, rounded to four decimal places.
- Responses use `Cache-Control: private, no-store`.

## APP-003 Audited Job Completion Contract

Endpoint:

- `POST /jobs/:jobId/complete`

Authentication and tenancy:

- Firebase bearer authentication is required in production.
- Tenant and actor identity come only from verified request context.
- The pilot permits `owner` and `admin` roles.

Transition rules:

- `ACCEPTED -> COMPLETED` and `IN_PROGRESS -> COMPLETED` are allowed.
- `COMPLETED -> COMPLETED` is an idempotent replay and does not create a second audit entry.
- Created, offered, declined, expired and cancelled jobs cannot be completed through this endpoint.
- Missing and cross-tenant jobs return the same not-found boundary without revealing another tenant's data.

Success response:

- `jobId`
- `status: "COMPLETED"`
- `completedAt` (ISO-8601)
- `changed` (`true` for the first transition; `false` for idempotent replay)

Audit rules:

- The first transition and its `AuditLog` record commit in one database transaction.
- Audit action: `job.completed`.
- Metadata may contain only the prior status and completion timestamp.
- Customer names, contact details, addresses, descriptions, calendar identifiers and management credentials are prohibited from the response and audit metadata.

## APP-007 Urgency Classification And Escalation Review Contract

Endpoints:

- `GET /jobs/urgency-review`
- `GET /jobs/urgency-review/:jobId`
- `POST /jobs/:jobId/urgency/override`
- `POST /jobs/:jobId/escalations`

Authentication and tenancy:

- Firebase bearer authentication is required in production.
- Tenant and actor identity come only from verified request context; request payloads cannot supply or override either value.
- `owner`, `admin` and `dispatcher` roles may review urgency, record authorized overrides and initiate an internal escalation.
- Missing and cross-tenant jobs return the same not-found boundary.

Urgency rules:

- Canonical urgency values are `EMERGENCY`, `HIGH` and `STANDARD`; `HIGH` must not be collapsed into `STANDARD` during persistence.
- The review response includes a concise operational rationale, trigger reason codes, the decision source and a confidence note. It must not expose hidden model reasoning or imply diagnostic certainty.
- The response includes an escalation-path preview and a chronological history of urgency overrides and escalation delivery attempts.

Override request:

- `urgency` (required: `EMERGENCY` | `HIGH` | `STANDARD`)
- `reason` (required, normalized string, 10-500 characters)

Override rules:

- The job update and `AuditLog` entry commit in one database transaction.
- Audit action: `job.urgency_overridden`.
- Idempotent same-value overrides do not create duplicate audit entries.
- Audit metadata may contain only prior/new urgency, normalized reason, decision source and timestamp.

Escalation request and result:

- An escalation request notifies the tenant's configured internal operations recipients through configured channels; customer recipients are out of scope.
- Every attempt is audit logged with action `job.urgency_escalated`, including privacy-safe channel, recipient group, outcome and timestamp.
- A configured-provider failure is returned as a recorded failed outcome and must not be presented as delivered.
- If no notification channel is configured, the request is audit logged with a `not_configured` outcome.

Privacy and safety:

- Review-list and audit responses must not contain customer phone numbers, email addresses, street addresses, full transcripts, calendar identifiers or appointment-management credentials.
- Urgency classification is an operational routing aid, not a diagnosis or emergency-services determination.

## APP-008 Dispatch Board And Technician Assignment Contract

Endpoints:

- `GET /jobs/dispatch-board`
- `GET /jobs/dispatch-board/:jobId`
- `POST /jobs/:jobId/assignments`
- `POST /jobs/:jobId/assignments/cancel`
- `POST /jobs/:jobId/escalations` (shared APP-007 operation)

Authentication and tenancy:

- Firebase bearer authentication is required in production.
- Tenant and actor identity come only from verified request context; request payloads cannot supply or override either value.
- `owner`, `admin` and `dispatcher` roles may view and operate the dispatch board.
- `tech` and `read_only` roles cannot assign, reassign, cancel assignments or initiate dispatch escalation.
- Candidate technicians and jobs must be selected within the verified tenant boundary. Missing and cross-tenant jobs return the same not-found boundary.

Board response:

- Active jobs are returned in one of `NEW_REQUEST`, `READY_TO_ASSIGN`, `ASSIGNED` or `ESCALATED`.
- `ASSIGNED` takes precedence when a job has a current technician; an unassigned escalated job is `ESCALATED`; scheduled/accepted work is `READY_TO_ASSIGN`; remaining active intake is `NEW_REQUEST`.
- Dispatch-inactive (`DECLINED`, `EXPIRED`, `COMPLETED`, `CANCELLED`) and soft-deleted jobs are excluded.
- Each summary may contain only job reference, queue, service category, urgency, status, service window, current assigned technician name/role, and timestamps.

Recommendation response:

- Recommendation version is `dispatch-v2` after APP-010 and includes a bounded `routing-v1` policy trace.
- Candidate ranking is deterministic and uses enabled service capability, proficiency, operator-maintained availability, overlapping availability blocks and active assignment count.
- A recommendation is decision support only; CallDesk does not automatically dispatch the job.
- The response exposes bounded reason codes and plain-language operational factors, never hidden model reasoning or diagnostic claims.
- Operators may select a non-recommended or otherwise ineligible active candidate only with a normalized 10-500 character override reason.

Assignment request:

- `technicianId` (required UUID)
- `expectedUpdatedAt` (required ISO-8601 timestamp used as the optimistic concurrency token)
- `reason` (optional for the current recommendation; required, normalized and 10-500 characters for reassignment or recommendation override)

Assignment-cancellation request:

- `expectedUpdatedAt` (required ISO-8601 timestamp)
- `reason` (required, normalized string, 10-500 characters)
- Cancellation clears only the technician assignment. It does not cancel or close the customer job.

Concurrency, idempotency and audit:

- Assignment writes must match both tenant and `expectedUpdatedAt`; a stale token returns conflict and creates no audit event.
- Assigning the already assigned technician is idempotent and creates no duplicate audit event.
- Job update and audit event commit in one database transaction.
- Audit actions are `job.assigned`, `job.reassigned` and `job.assignment_cancelled`.
- Audit metadata may contain only prior/new technician identifiers, recommendation version and reason codes, override flag, and normalized operator reason.

Privacy and safety:

- Board, detail, recommendation and assignment-history responses must not contain customer names, phone numbers, email addresses, street addresses, job descriptions, transcripts, calendar identifiers, payment credentials or appointment-management credentials.
- Assignment history exposes actor identifiers for internal accountability but no actor contact information.

## APP-009 Technician Mobile Job Workflow Contract

Endpoints:

- `POST /jobs/technician-links/:technicianId`
- `GET /technician/jobs`
- `GET /technician/jobs/:jobId`
- `POST /technician/jobs/:jobId/status`

Link issuance and access:

- Only authenticated `owner`, `admin` and `dispatcher` operators may issue a link for an active technician in the verified tenant.
- The credential is an HMAC-signed, versioned bearer token scoped to one tenant and one technician, with an explicit issue time, expiration and nonce.
- The token is returned only in the URL fragment so normal HTTP requests do not send it as a route or query value.
- Link lifetime is bounded to 1-168 hours; production requires a dedicated secret of at least 32 characters.
- Signature validation is constant-time and canonical. Missing, malformed, tampered, future-issued and expired links return the same unauthorized boundary.
- Every read and write revalidates that the technician remains active with role `tech` in the signed tenant.

Technician list and detail:

- A technician may read only non-deleted jobs currently assigned to their tenant-scoped user identity.
- The list groups assigned work into `today`, `upcoming` and the most recent 90 days of `completed`, using the tenant timezone.
- List summaries include job reference, service category, service address, service window, urgency, technician status, available actions and update token.
- Assigned-job detail may additionally include customer contact fields, access notes, issue summary and preferred-time text required for field service.
- Responses use `Cache-Control: private, no-store` and never expose another technician's assignments.

Status actions and transitions:

- Supported actions are `accept`, `decline`, `on_my_way`, `in_progress`, `complete` and `cannot_take`.
- `ASSIGNED` permits accept, decline or cannot-take.
- `ACCEPTED` permits on-my-way, in-progress, decline or cannot-take.
- `EN_ROUTE` permits in-progress or cannot-take.
- `IN_PROGRESS` permits complete; `COMPLETED` is terminal.
- Decline and cannot-take release only the technician assignment so dispatch can reassign the open job.
- Accept, in-progress and complete update the shared job lifecycle fields used by dispatcher workflows.

Concurrency and audit:

- Every mutation requires `expectedUpdatedAt`; a stale value returns conflict and creates no audit event.
- Replaying the already-current technician status is idempotent.
- The job write and audit event commit in one database transaction.
- Audit actions are `job.technician_accepted`, `job.technician_declined`, `job.technician_en_route`, `job.technician_started`, `job.technician_completed` and `job.technician_unavailable`.
- Audit metadata is limited to prior/new technician status, assignment-release flag and an optional normalized note of at most 500 characters.

## APP-010 Routing Rules, Service Areas, And Availability Contract

Endpoints:

- `GET /jobs/routing`
- `POST /jobs/routing/rules`
- `POST /jobs/routing/rules/:ruleId`
- `POST /jobs/routing/service-areas`
- `POST /jobs/routing/service-areas/:serviceAreaId`
- `POST /jobs/routing/technicians/:technicianId`
- `POST /jobs/:jobId/routing/evaluate`

Authentication and tenancy:

- Production requires verified Firebase operator identity. Only `owner`, `admin` and `dispatcher` roles may read or change routing configuration.
- Tenant and actor identity come only from verified request context. Rule, service-area, service-category and technician identifiers are resolved inside that tenant boundary.
- Missing and cross-tenant resources use the same not-found or invalid-reference boundary.

Routing configuration:

- A routing rule has a tenant-scoped name, active state, deterministic integer priority, optional service category, optional service area, optional urgency, time scope, availability/on-call requirements and emergency escalation targets.
- Lower numeric priority wins. Rules are evaluated deterministically by priority and stable identifier.
- ZIP service areas contain normalized US postal codes and may be activated or deactivated without deleting their audit history.
- Technician controls include base availability, on-call state, service capabilities and bounded availability blocks.

Evaluation and enforcement:

- Evaluation version is `routing-v1`; the combined dispatch recommendation is `dispatch-v2`.
- Business hours are evaluated in the tenant timezone. Until tenant-specific hours are introduced, the baseline is Monday-Friday, 8:00 AM-6:00 PM.
- Once applicable active rules exist, the service address must match an active configured service area. Out-of-area work is ineligible for normal recommendation.
- Availability, schedule-conflict and on-call requirements are enforced before a candidate is eligible. An authorized human override remains possible only with the existing normalized reason requirement.
- Emergency rules may return owner/administrator and on-call escalation targets. The output is decision support and does not autonomously notify, diagnose or dispatch.
- The response exposes bounded reason codes and plain-language factors, not hidden model reasoning.

Audit:

- Configuration actions are `routing.rule_created`, `routing.rule_updated`, `routing.service_area_created`, `routing.service_area_updated` and `routing.technician_updated`.
- Explicit evaluations create `routing.rule_evaluated`; assignment audits embed the exact bounded `routing-v1` trace used by `dispatch-v2`.
- Configuration writes and their audit event commit in one transaction.

## APP-013 Legacy CREATE Technician/Lifecycle Safeguard

- Shared job-calendar-guard now serves dispatch, technician workflow and direct completion. Dispatch behavior is unchanged by the helper rename. Existing unfinished-journal hold plus Job.status ACCEPTED/either reserved window endpoint/no nonblank Calendar reference defines this narrow legacy hold.
- Technician list/detail use existing calendarSyncPending:true with availableActions:[]; authorized technician details remain visible and labeled provisional. All six actions and target-state no-op replays reject with existing office-review 409 before writes/audit/intent. Signed-link/active-tech/current-assignment/tenant/deletion authority remains first.
- Direct completion selects booking reference/window and holds an unconfirmed ACCEPTED reservation before completion. Both technician and completion writes compare exact observed booking fields/status/version; technician also matches the submitted expectedUpdatedAt. Existing assignment, tenant, deleted and no-unfinished predicates remain. Version advance/audit/intent atomicity is preserved.
- An ABORTED CREATE journal with an unconfirmed local reservation remains held. Ordinary terminal history/completion replay and unscheduled/in-progress behavior remain compatible; no blanket claim that nonblank references or terminal journal status prove provider state. Already-IN_PROGRESS or terminal Job rows are not newly reclassified without evidence.
- Evidence: 684 backend tests including ten new cases, 45 real field snapshots/270 mutation-no-op refusals/nine direct-completion refusals/two competing-write cases, prior 15 migrations/11 actual crashes. UI runtime unchanged; 60 tests/14 pages, five synthetic browser suites and four zero-finding audits pass. No new crash case or live provider acceptance.
- Historical inventory/repair, explicit reader/worker/office-review ownership, authorized CREATE orchestration, post-read/provider races, reschedule/cancel and SENDING recovery remain open. No migration outside disposable local fixtures, real-data action, provider configuration/activation, merge or deployment. Backend `7026d0824607938b7ea1ff1f46e3f9e81045cf53`; evidence: readiness-report.md and legacy-field-summary.json.

## APP-013 Legacy CREATE Dispatch Safeguard (Earlier)

- Dispatch pending policy now includes ACCEPTED jobs with either reserved window endpoint and no nonblank Calendar reference, even without an unfinished journal. Summary/detail use existing calendarSyncPending:true, ESCALATED classification and CALENDAR_SYNC_PENDING candidate reason; all candidates are ineligible and recommendation is null. The operator may inspect provisional local details but must not treat them as confirmed.
- Assignment/reassignment/override and assignment cancellation refuse with existing office-review 409 before same-technician/unassigned no-op success. Tenant/undeleted lookup precedes the hold; missing/cross-tenant/deleted lookups retain not-found behavior. No new response fields, job status, schema or migration.
- Both conditional mutation writes match observed status, reference, window endpoints and observed updatedAt plus submitted expectedUpdatedAt, tenant, deletedAt:null and no unfinished journal. Exact field matching rejects an intervening unconfirmed reservation even if a competing write preserves the timestamp. It does not serialize all job/provider changes or prove external Calendar state.
- Six new unit cases (674 total) and real PostgreSQL evidence cover eighteen legacy snapshots/54 mutation refusals, tenant/deleted boundaries and two competing commits between read and write; held rows/audits remain unchanged. Existing 15 migrations/11 process-crash cases pass; no new crash case or provider call.
- UI runtime unchanged; synthetic desktop/390px assigned/unassigned/full/partial fixtures preserve provisional banner and disabled assignment controls, while operations escalation remains available. Technician link generation, routing evaluation/audit and other screen actions are not newly guarded. Five browser suites, 60 UI tests/14 pages and four clean audits pass; no live acceptance.
- Remaining legacy technician/lifecycle guarding, discovery/repair, authorized CREATE reader/worker/review ownership, external races, reschedule/cancel and SENDING recovery remain open. No real-data repair/deletion, provider configuration, activation, merge or deployment. Backend `8450113ebfb30a478a72ce476f9491dcda2e3114`; evidence: readiness-report.md and legacy-dispatch-summary.json.

## APP-013 Legacy CREATE Messaging Safeguard (Earlier)

- The shared transactional message evaluator returns CALENDAR_PENDING for an undeleted ACCEPTED job with either reserved service-window endpoint and no nonblank Calendar reference, even without an unfinished journal. Null/empty/whitespace references and partial windows are covered; missing/deleted records remain MISSING first. A terminal journal marker alone does not release an unconfirmed reservation.
- Existing manual queue and durable capture reject pending work. Intent recovery checks pending before hash mismatch, defers 60 seconds without spending failure budget, and keeps PENDING with calendar_sync_pending. Exhausted owner retry cannot reset or audit the held intent. Pre-send delivery checks before decrypt/consent/provider, conditionally releases only its unsent claim to QUEUED, refunds the claim attempt and defers 60 seconds. No unknown/already-sent SENDING reset is added.
- Existing public error/status shapes and state hashes are unchanged. Notification center renders the existing On hold for Calendar review label, without provider/journal details; pending work has no retry button. Unscheduled departure compatibility and terminal cancellation policy are unchanged. Once the legacy predicate no longer applies, ordinary state/hash/consent gates still apply; a stored reference is not independent Calendar proof.
- Local evidence: twelve new unit cases, 668 total tests, 36 real database reference/window/template combinations, nine transaction rollbacks and 36 stale/incompatible post-settlement refusals. All 15 migrations/11 prior crash cases, UI 60 tests/14 pages, five browser suites and four zero-finding audits pass. No new crash case or live acceptance claimed.
- Hold may persist indefinitely pending separately authorized repair. Global legacy dispatch/technician safeguards, reader/worker/review ownership, Calendar repair, post-read/provider races, reschedule/cancel and SENDING recovery remain open. Runtime change is only the shared messaging predicate; no schema/dependency/provider configuration, real-data change, activation, merge or deployment. Backend `a8154f74c55a347f1e888e745ee9fe3634eecd6d`; evidence: readiness-report.md and legacy-message-summary.json.

## APP-013 Soft-Deleted Customer-Management Access Safeguard (Earlier)

- loadAppointment selects id/tenantId/deletedAt:null and defensively rejects a deleted returned row. Already-deleted, missing and cross-tenant management records share existing HTTP 400 with Appointment not found, before journal/legacy-state disclosure, activity lookup or any of seven management actions. Token signature/expiry and expected tenant validation remain first; no public deletion metadata or new error code.
- Customer action/payment handlers clear stale booking data on 400 as well as existing 409. Missing/deleted refusal replaces booking controls/details with the existing error panel; payment failure closes the blank popup without checkout navigation. Other 400 validation failures also conservatively clear the snapshot. No payment-policy, provider or retention change.
- Twelve added unit cases verify query predicate, deleted/missing equality, all actions, no downstream activity and five lifecycle states. Three real PostgreSQL active/terminal fixtures succeed before deletion, then reject all actions for deleted/missing/cross-tenant identities (63 refusals) without changing rows or producing audit/intent/message. 656 backend tests/55 suites, lint/build/architecture/Prisma, 15 disposable migrations/11 prior crashes pass; no new crash case.
- UI 60 tests, lint/type/build/14 pages and five desktop/mobile harnesses pass. Extended browser checks cover initial refusal, stale action cleanup and payment popup closure; 30 customer/dispatch requests and 22 synthetic POSTs, zero external requests/page errors. All four backend/UI audits remain zero. This is local synthetic proof, not live provider/browser integration acceptance.
- Deleted-at-load boundary is closed, but deletion after the read can still race with in-flight responses/actions. No client push revocation, global locking, new deletion endpoint, real-data deletion, hard-delete, token rotation or automatic repair is added. Legacy dispatch/technician/message guards, authorized CREATE recovery ownership, reschedule/cancel and SENDING recovery, external races and acceptance remain open. Backend `e7024c1d87a84de3d602994c02a31af313b0f05c`; readiness report and deleted-booking-summary.json contain exact commands/limits. No production migration, provider action, merge, deployment or activation.

## APP-013 Legacy CREATE Customer-Management Safeguard (Earlier)

- Signed management-token/tenant authority and existing unfinished-journal checks run first. An ACCEPTED job with either reserved window endpoint and no nonblank Calendar reference now returns fixed office-review 409 for all seven management actions, before provisional serialization/activity lookup or downstream calls. No new success-state enum or public journal/Calendar field is added.
- Covers view, confirm, request_reschedule, continue_payment, availability, reschedule and cancel for that narrow legacy state. Unscheduled payment recovery, cancelled/completed historical viewing and finalized booking behavior remain unchanged. This is a customer management boundary guard, not a change to payment policy or automatic repair.
- Fourteen unit cases cover actions/partial windows/blank references/compatibility. The three prior PostgreSQL CREATE failure fixtures add 21 action refusals, tenant checks, absence of journals and exact row/no-success-side-effect proof. 644 backend tests, lint/build/architecture/Prisma, disposable 15 migrations/11 prior crash cases and 60 UI tests/14 pages pass. All four audits remain zero.
- The extended synthetic browser harness verifies legacy hold on initial load and removal of old details/actions after conflict at 1440/390 pixels; all five harnesses pass, zero external requests/page errors. Rendered UI code is unchanged; this is not live provider/backend/browser integration proof.
- Snapshot races, dispatch/technician/message handling of unjournaled reservations, legacy repair and authorized CREATE reader/worker/review orchestration remain open. Inspection found loadAppointment lacks an explicit deletedAt predicate; soft-deleted management-link access remains a separate remediation before acceptance. No new journal activation, schema/migration, provider action, real data, merge or deployment. Backend `d1a18ff15309d4c551e05e584031d173ea8d4cfd`; readiness report and legacy-create-customer-summary.json contain exact proof/limits.

## APP-013 Legacy Initial CREATE Uncertainty Safeguard (Earlier)

- Existing initial confirmation retains its tenant/session/signed-slot/eligibility/availability and conditional reservation checks. After a reservation succeeds, any insert exception now keeps the reservation/newer job state, does not reset to CREATED or clear the window and does not run finalization or emit a confirmation. Existing HTTP 503 now directs office review instead of choosing another appointment. No success response field, payment policy, schema, module registration or provider adapter changes.
- Diagnostic logging emits fixed appointment_calendar_insert_review_required plus tenant/job identity only, no raw provider/credential/body error. Logger failure cannot replace the safe response. There is no compensating Calendar call, reinsert, new journal, durable event ID, retry worker or automatic release.
- All post-reservation insert failures are conservatively held, including pre-dispatch credential failure/definite rejection. Slots may require manual review even when Calendar created nothing. Existing same-window replay rejects missing finalization; different-window conditional claim cannot reuse the held job. This does not add a global guard to other legacy job mutation paths or a new review UI/repair authority.
- Fifteen added unit cases plus three actual PostgreSQL failure cases verify no rollback/newer-edit overwrite, no success audit/intent/message and no same/different signed-choice reinsertion from fresh service instances. Synthetic lost acknowledgment includes an in-memory provider event before the throw; no real Calendar request. 630 backend tests, all local gates/15 migrations/11 prior process-crash cases, 60 UI tests and five synthetic desktop/mobile browser harnesses pass. All four backend/UI audits remain clean. No new process-crash or live webchat/provider acceptance claim.
- Backend `fd68377c5f151ab08ccdf32712167f269432b862`; readiness report and create-uncertainty-summary.json record exact steps and limitations. Authorized CREATE journal orchestration/reader-worker/review ownership, legacy visibility/repair, reschedule/cancel and SENDING recovery, external-state races and acceptance remain open. No production operation, real data, migration outside disposable fixtures, provider configuration, merge, deployment or activation.

## APP-013 Scoped Google/UUID Compatibility Checkpoint (Earlier)

- Exact-parent gaxios 6.7.1, google-gax 4.6.1 and teeny-request 9.0.0 overrides select uuid 11.1.1 rather than 9.0.1; exactly one lock entry changes. Major transitive-library exception only: no Firebase/Google parent upgrade, runtime application/API/auth/payment/provider, UI/static-hosting, schema or migration contract change. Prior overrides stay intact.
- Fourteen native checks automatically wrapped by Jest verify CJS/ESM resolution, v4 IDs, v3/v5/v6 integer buffer bounds and exact writes, actual gax request-ID and gaxios/teeny multipart paths via synthetic transports, and unchanged Firebase initialization/malformed-token refusal. Small installed 9.0.1 v3/v5 buffers reproduced silent partial writes; no v6 baseline or public CallDesk exploit claimed. No sockets, credentials or real provider requests in these fixtures.
- All three inspected consumers use zero-argument v4. UUID v11 timestamp-options/state, types and packaging changes are not assumed universally compatible. APP-013 owns all three exact-parent exceptions: re-review on any parent/Firebase change or new UUID API use; remove once native patched resolution and consumer/bounds/application/PostgreSQL/browser gates pass. No upstream Google endorsement or full provider integration acceptance is claimed.
- Backend 615 tests, lint/build/architecture/Prisma and disposable 15-migration/11-crash suite pass; zero provider calls and database absence verified. UI 60 tests, lint/type/build and five desktop/mobile synthetic browser harnesses pass unchanged. Backend full/omit-dev and UI full/omit-dev audits all pass with zero findings; prior eight moderate findings are absent. Current audit success is not comprehensive security or APP-013 acceptance.
- Backend `606a803b3153e160d4f45e3a88d154bd9c0330cd`; readiness report and google-uuid-audit-summary.json contain exact proof/limits. Authorized CREATE orchestration/recovery ownership, external-state races, reschedule/cancel and SENDING recovery, prior override/in-place-API limitations, future upload limits/error mappings, acceptance and release gates remain open. No production operation, provider configuration, real data, merge, deployment or activation.

## APP-013 Scoped Prisma Merge Compatibility Checkpoint (Earlier)

- Exact-parent `@prisma/config@7.10.0 -> deepmerge-ts: 8.0.2` override replaces 7.1.5, with one lock entry changed. Intentional major library exception only: no Prisma/client/adapter, Nest/Express, runtime application/API/auth/payment/provider, UI/static-hosting, schema or migration contract change. Prior overrides stay intact.
- Installed 7.1.5 baseline reproduced stack RangeError with two tiny self-referencing objects; patched cycle checks pass. Twelve native tests automatically wrapped by Jest verify consumer resolution and ordinary deepmerge use, cycles, record/array compatibility, changed Map behavior, in-place aliasing limits, real CJS/ESM Prisma config loading and invalid/missing config rejection. Synthetic files/objects; no loader DB connection or seed execution.
- This exception is scoped to the inspected Prisma c12 merger using ordinary deepmerge. Tests pin that consumer and exclude in-place/unsafe entrypoints. v8 changes Map merging and custom types; current CallDesk config uses plain records/strings, not Maps/custom callbacks. An exploratory deepmergeInto immutability assertion failed because aliases may persist; the retained limitation test and separate ordinary-deepmerge immutability proof prevent a blanket safety claim.
- APP-013 owns this exception. Re-review on every Prisma/config change; remove when native resolution is patched and cycle/config/PostgreSQL/application/browser gates pass. No upstream Prisma endorsement of this major override is claimed. Existing mysql2/Multer/PostCSS retirement gates remain.
- Backend 614 tests, lint/build/architecture/Prisma and disposable 15-migration/11-crash suite pass; zero real provider calls and database absence verified. UI 60 tests, lint/type/build and five desktop/mobile synthetic browser harnesses pass unchanged. Backend full/omit-dev audits 4 high/8 moderate -> 0 high/8 moderate; UI clean. High-only gate passes, but Firebase/Google/uuid and full-audit failure remain unaccepted.
- Backend `d05eb9a82355359a8cfa9ee48bf4cd10bb1a5c72`; readiness report and prisma-merge-audit-summary.json contain exact proof/limits. Authorized CREATE orchestration/recovery ownership, external-state races, reschedule/cancel and SENDING recovery, future upload limits/error mappings, acceptance and release gates remain open. No production operation, provider configuration, real data, merge, deployment or activation.

## APP-013 Scoped Nest/Multer Compatibility Checkpoint (Earlier)

- Scoped `@nestjs/platform-express@^11.2.3 -> multer: 2.3.0` override replaces 2.2.0; only the Multer lock entry changes. No Nest/Express major upgrade, application/API/auth/payment/provider, UI/static-hosting, Prisma/schema or migration change; prior overrides remain intact.
- Twelve native tests automatically wrapped by Jest cover Nest consumer resolution, ordinary/invalid fields, explicit index limit, async file-size limits across four upload methods, exact-limit acceptance, real disk descriptor close/unlink and Nest interceptor compatibility. Invalid sparse append is caught without iterating/serializing the array; no old-version negative reproduction or resource-exhausting load test. Disk-layer stream failure is not full network-abort acceptance.
- Future upload activation remains gated: explicit fieldArrayIndexLimit plus field/file size/count/depth controls and 4xx mapping for new Multer errors. Nest 11's new array-index error remains a plain Error, verified by the fixture. No upload handlers were found in current application source; no new endpoint or global upload middleware is enabled. Version upgrade alone does not guarantee bounded array parsing.
- APP-013 owns the override: re-review on any Nest change (test pins reviewed 11.2.3); remove when native resolution is patched and multipart/application/browser gates pass. Existing mysql2/PostCSS retirement conditions remain.
- Backend 613 tests, lint/build/architecture/Prisma and disposable 15-migration/11-crash suite pass; zero real provider calls and database absence verified. UI 60 tests, lint/type/build and five desktop/mobile synthetic browser harnesses pass unchanged. Full backend audit 9 high/8 moderate -> 4 high/8 moderate; omit-dev 4 high/8 moderate; UI clean, zero critical. Multer/Nest findings absent, remaining Prisma/deepmerge-ts and Firebase/Google/uuid unaccepted.
- Backend `ace10ff7ed892c49ee1824ebd988ee1dcf3d01f8`; readiness report and multer-audit-summary.json contain commands/evidence. Authorized CREATE orchestration/recovery ownership, external-state races, reschedule/cancel and SENDING recovery, remaining acceptance and release gates stay open. No production operation, provider configuration, real data, merge, deployment or activation.

## APP-013 Scoped Prisma/mysql2 Compatibility Checkpoint (Earlier)

- Scoped `prisma@^7.10.0 -> mysql2: 3.24.4` override replaces the 3.15.3 pin. Six lock entries change: mysql2/lru.min updates, sql-escaper addition, sqlstring/denque/seq-queue removal. Prisma/client/adapter 7.10.0 and PostgreSQL schema remain unchanged; no application/API/auth/payment/provider/UI/static-hosting contract or new migration.
- Ten native Node fixtures automatically wrapped by Jest exercise resolution, default cleartext-auth refusal, explicit opt-in compatibility, prototype-plugin refusal, real packet parser sync/async inflation bounds/order/malformed input and public SQL formatting. At most 18 KB synthetic data, no sockets or real credentials. No full TLS enforcement, old-version negative reproduction, MySQL/Studio live acceptance or large-payload stress claim.
- APP-013 owns the temporary override. Review on any Prisma update; tests intentionally require Prisma 7.10.0. Remove when native resolution is reviewed/patched and protocol/PostgreSQL/application/browser gates pass. No cleartext option, provider setting or new connection is configured.
- Backend 612 tests, lint/build/architecture/Prisma and disposable 15-migration/11-crash suite pass, zero real provider calls and fixture absence verified. UI 60 tests, lint/type/build and five desktop/mobile synthetic browser harnesses pass unchanged.
- mysql2 findings absent. Fresh baseline already 9 high/8 moderate due new Multer/Nest findings. Final backend full 9 high/8 moderate, omit-dev 8 high/8 moderate; existing deepmerge risk additionally propagated to @prisma/client in final audit. UI audits clean, zero critical. Changing audit metadata/aggregation is recorded, not a net count-reduction or acceptance claim. Multer/Nest, Prisma/deepmerge-ts and Firebase/Google/uuid remain open.
- Backend `54b613f922ffecc84652c6bee81b1952b44d24f3`; readiness report and mysql2-audit-summary.json hold exact evidence. Authorized CREATE orchestration with upstream guards and explicit recovery ownership remains next functional scope; additional dependency sections must be explicitly selected. No merge, deployment, production migration, external sends, real data or activation; release gates remain open.

## APP-013 Backend Lint-Tool Compatibility Checkpoint (Earlier)

- Four backend dev-only lock entries change: @humanfs/node 0.16.8, required @humanfs/core 0.19.2 and @humanfs/types 0.15.0, brace-expansion 1.1.18. No manifest, runtime application/API/DTO/auth/payment/provider, UI/static-hosting, schema or migration contract change; no override or SDK downgrade.
- Five native Node tests automatically wrapped by Jest verify import-only humanfs resolution, lock agreement, direct file and contained file/directory symlinks remaining links, normal copying and bounded brace/minimatch behavior. Preserving links is not a sandbox; no top-level directory-link, filesystem-race or large-input performance claim. The maintainer advisory and reviewed patched-version metadata differ; installed source/fixtures support only the documented bounded behavior.
- Backend 611 tests, lint/build/architecture/Prisma and disposable 15-migration/11-crash fixture pass; zero real provider calls, database removed and absence verified. UI 60 tests, lint/type/build and all five desktop/mobile synthetic browser harnesses pass unchanged.
- Backend full audit improves 5 high/9 moderate -> 4 high/8 moderate; omit-dev still 4 high/8 moderate, unaccepted. UI full/omit-dev remain zero. Prisma/deepmerge-ts/mysql2 and Firebase/Google/uuid dependency work remains separately scoped; no automatic audit-suggested major downgrades. Known-audit cleanliness is not comprehensive security or acceptance.
- Backend checkpoint `9eb43e5e8ec3eab1d6ab85c4b5a06ef3b1959165`; readiness report and backend-toolchain-audit-summary.json contain commands/evidence. Authorized CREATE orchestration with upstream guards and explicit recovery ownership remains next functional scope. No activation, external sends, real data, provider/configuration, production migration, merge or release; prior approval gates remain open.

## APP-013 UI Development-Tool Compatibility Checkpoint (Earlier)

- Eight UI dev-only lockfile entries across ajv, brace-expansion, flatted, js-yaml, minimatch and picomatch move to compatible reviewed releases within existing majors. No manifest/new override, backend dependency, application-source/API/DTO/auth/payment/provider or static-hosting contract change. Next/React and the existing scoped PostCSS override are unchanged.
- Sixteen new tests verify installed/locked consumer resolution, configuration/schema parsing, cyclic cache data, prototype-reference refusal and both glob-library generations. ESLint still flags deliberately invalid synthetic source; no lint suppression. No large attack payload, customer data or deployed exploitability test.
- UI lint/type/build (14 pages), 60 tests and all five desktop/mobile browser harnesses pass. Backend 610 tests, architecture/Prisma and 15-migration/11-crash local suite pass with zero real provider calls; database removed.
- Full and omit-dev UI audits now report zero findings. Backend remains 5 high/9 moderate, omit-dev 4 high/8 moderate, unaccepted. Audit cleanliness is scoped to current known advisories, not a security guarantee or functional acceptance. Existing support-lifecycle/deprecation warnings and PostCSS override retirement ownership remain.
- Backend checkpoint `d12ba7c3f62ba119ddcb02a27a7d2d9293f7f6d7`; APP-013 readiness report and toolchain-audit-summary.json contain exact commands and evidence. No merge, deployment, provider configuration, external sends, real data, production migration or activation; prior recovery and release gates remain open.

## APP-013 PostCSS Compatibility Checkpoint (Earlier)

- UI only: exact `next@15.5.25` scoped override selects PostCSS 8.5.28 instead of Next's 8.4.31 pin; no other resolved package or application-source/API/DTO/auth/payment/provider contract changes. Static hosting and Next/React remain unchanged.
- Eight regression tests resolve PostCSS through Next's CSS build consumer, checking manifest/install/lock, source-map disclosure boundaries and normal adjacent/inline/explicit maps, plugin transformation and safe closing-style serialization. Three synthetic disclosure tests failed on the previous version and pass on the patch; no real customer/secret files or public exploit tested.
- UI 44 tests, lint/type/build (14 pages) and all five desktop/mobile browser regressions pass. Backend 610 tests, architecture/Prisma and local 15-migration/11-crash suite pass; zero real provider calls and test database removed.
- UI full audit 5 high/1 moderate remains unaccepted; omit-dev now zero. Backend unchanged 5 high/9 moderate, omit-dev 4 high/8 moderate. Zero critical. No implication that development/build dependencies or functional recovery risks are accepted.
- APP-013 owns the temporary override: re-review on the next framework change; remove when the native Next dependency is reviewed/patched and tests/build/browser gates pass. Exact-version scope avoids silently applying the exception to a different framework. No broad audit-fix or future-major authorization.
- Backend checkpoint `6c467a12eb0dabc651addb9784c7e7c9aaa0795d`; details: APP-013 readiness report and postcss-audit-summary.json. No migration outside local fixture, production action, merge, deployment, provider configuration, real data, external send or activation. Prior functional/release acceptance gates remain open.

## APP-013 UI Framework Compatibility Checkpoint (Earlier)

- Next/eslint-config-next 15.5.25 and React/React DOM 19.2.8 replace the prior Next 14/React 18 runtime. React 19 types are aligned; exact installed/manifest/lock agreement is tested. No backend dependency, API/DTO, auth, payment, provider or data contract changed.
- Hosting remains static `ui/out`, without a Next-server rewrite. The web manifest explicitly exports `dynamic = "force-static"` to preserve static generation under Next 15; start_url remains `/app/technician`. Six home anchors migrate to Next Link with prefetch disabled; local browser navigation passes. Secure-link rejection, Calendar holds, retry uncertainty and payment-return copy retain prior semantics.
- UI 36 tests, lint/type/build (14 pages), 22 desktop/mobile route checks, 12 home navigations, static manifest and four prior synthetic workflow browser regressions pass. Backend 610 tests, architecture/Prisma and 15-migration/11-crash local fixture pass; no real provider calls.
- Fresh audit UI 1 critical/9 high/1 moderate -> 0 critical/6 high/2 moderate. Omit-dev 1 high/1 moderate remains via PostCSS/Next; backend unchanged 5 high/9 moderate, omit-dev 4 high/8 moderate. Remaining findings unaccepted. Critical advisory's Windows-server condition does not match checked-in static hosting; no live exposure or deployed remediation claim.
- Backend checkpoint `5ac324c0cd9b9cd108e8074ba2578feeed94d597`; evidence/commands: APP-013 readiness report and framework-audit-summary.json. No merge, deployment, provider configuration, migration outside disposable local fixture, external sends, real data or activation. Prior functional recovery gates remain open.

## APP-013 qs Dependency Compatibility Checkpoint (Earlier)

- Backend locked qs 6.16.0 replaces 6.15.3; no API, DTO, business policy, runtime application code, UI or provider SDK change. Loopback tests use Nest's rawBody/extended-form parser to verify exact callback bytes, ordinary nested forms and Unicode/plus handling. No real callback acceptance is claimed.
- Twelve installed-code regression tests cover the two maintainer-reported library defects and consumer resolution. Runtime dependency presence does not establish an exploitable application route. Backend full audit is now 5 high/9 moderate (qs absent), omit-dev 4 high/8 moderate; UI 10 high/1 moderate. Remaining findings are not accepted.
- Evidence and reproducible clean-install/audit/test commands: backend APP-013 readiness report and qs-audit-summary.json. No activation, merge, deployment or production action; authorized CREATE orchestration and recovery ownership remain pending.

## APP-013 Job Policy Calendar Guards (Review-Ready)

- Urgency overrides and payment exception APPROVE/REVOKE reject any unfinished CalendarOperation (finishedAt null), using only existence, before same-value urgency replay or financial entitlement processing. They return the existing office-review 409 without job/audit/provider side effects.
- Urgency replaces the direct policySnapshot update with tenant/job/deletion/server-observed updatedAt/no-unfinished-operation compare-and-set. Payment exceptions retain client expectedJobUpdatedAt and add current status/no-unfinished-operation predicates. Both advance updatedAt monotonically and audit only the successful mutation in its transaction.
- A competing urgency/payment snapshot or Calendar reservation cannot be overwritten using an older observed job version. A committed policy mutation invalidates older reservation inputs. Existing unrelated snapshot fields remain intact. This does not introduce a client-reviewed-version field to urgency requests or globally lock asynchronous payment/subscription state.
- Existing required-payment/manual-override/advanced entitlement, exception revocation, closed-job and verified-payment rules remain unchanged. No payment status, amount, fee, Checkout, webhook, subscription or provider configuration mutation. Existing operations escalation remains available while urgency overrides are held; no escalation provider action is part of this acceptance proof.
- Local proof: 598 backend tests, 30 UI tests; 12 journal action/status combinations, both read/write race orders, competing policy snapshot preservation, tenant/deletion isolation and actual audit rollback. Prior 11 process-crash cases still pass. Synthetic urgency conflict browser QA at 1440px/390px verifies no false success and available escalation; payment exception remains API-only proof.
- Requires the prior journal-table migration, still approval-gated. Inactive execution remains unregistered; authorized scheduling orchestration and fresh upstream policy/payment/availability validation, reader/worker ownership/recovery/review and provider-race handling remain prerequisites. Dependencies and remaining acceptance remain open. Exact evidence/commands: backend APP-013 readiness report.

## APP-013 Lifecycle and Technician Calendar Guards (Review-Ready)

- Any CalendarOperation with finishedAt null holds generic completion and all six technician status/assignment-release actions before idempotent replay, audit or departure-intent work. Uses the existing existence-only relation and office-review 409; terminal history removes this hold only, not ordinary lifecycle/authorization rules.
- Generic completion matches the observed tenant/job/undeleted/status/updatedAt snapshot and no unfinished operation in its transactional update. Its concurrent-completed fallback also verifies the hold before returning a replay. The public completion request shape is unchanged; this is internal observed-version concurrency control.
- Technician mutations retain signed-link verification, active technician/tenant/assignee/deletion and client expectedUpdatedAt controls, adding current job status and no-unfinished-operation predicates. Both mutation paths explicitly advance updatedAt monotonically; audit and existing departure intent remain transactional. No payment or urgency policy behavior is modified.
- Technician summary/detail add calendarSyncPending boolean without provider/journal metadata. The existing bounded assigned-job list includes unfinished cancelled reservations; tenant/assignee/deletion/take-200 boundaries remain. Held and terminal jobs expose no availableActions. List grouping and customer-contact visibility retain existing semantics.
- Field UI labels held work provisional, instructs no travel/start/status mutation, hides every field action even if stale actions accompany the hold, and clears old detail after mutation 409. This is synthetic desktop/390px proof, not live-phone or provider acceptance.
- Local evidence: 588 backend tests, 30 UI tests, 15 disposable migrations, 12 action/status combinations, deterministic reservation-before-mutation-CAS and reverse ordering, audit rollback, terminal/departure regression and prior 11 actual process crashes. Zero real provider calls; new screenshots/harness and exact commands in backend APP-013 readiness report.
- Prior journal table remains a runtime prerequisite. Executor/journal/reconciler remain unregistered; legacy live scheduling is unchanged. Policy-version coordination, authorized orchestration, reader/worker ownership/retry/review, reschedule/cancel recovery, post-preflight races, dependencies and acceptance remain open. No activation/migration/release authority is granted.

## APP-013 One-Shot CREATE Execution (Inactive)

### Reader Attempt-Ownership Safeguard (2026-09-08)

- An unfinished PENDING CREATE belongs to the executor. Reconciliation validates tenant/action/terminal state, then returns existing pending result without job/provider access, expiry classification, journal/job changes, audit, intent, enqueue or send. Apparently matching evidence cannot bypass the durable attempt latch. The executor retains its existing expiry/review policy; the reader does not scan or expire pending rows.
- UNCERTAIN/APPLIED remain eligible for existing strict read-back proof, not automatic insertion. These statuses do not prove that execution has ended: active-attempt/recovery-reader coordination is still required before a worker is activated. No rearm, replacement event ID, lease, retry worker, route, module registration or live scheduling switch is introduced.
- A stale PENDING snapshot can return pending after concurrent execution finalizes; it cannot alter the newer receipt. A fresh lookup returns historical already_finalized. Unsupported/cross-tenant/held/terminal handling and exact evidence/version transactions remain unchanged.
- Evidence: five new unit cases (689 backend total), four replayed early-reader database scenarios followed by exactly one synthetic execution, one delayed-reader/concurrent-executor case, all 15 migrations/11 prior crashes. Read-back fixtures now traverse the real durable execution latch before synthetic reconciliation. Four clean audits, 60 UI tests/14 pages and five browser suites pass. No new crash case or provider call.
- Backend `ab88f68bd63a746c49bb9e8fad1081d29b8518b1`; readiness-report.md and create-reader-ownership-summary.json. This is an inactive ownership-boundary fix, not legacy repair, active-request fencing, authorization integration or release.

- Internal executor accepts tenant/operation identity only for an already-authorized persisted CREATE reservation; there is no route/worker/module registration or public scheduling-flow switch. Existing upstream tenant/auth/payment/signed-slot/availability protections must be preserved by eventual integration.
- Exact PENDING journal version plus matching undeleted ACCEPTED job/claim version/window/label/no-event/unassigned/no-technician-status are claimed atomically. Job version and journal claimedUpdatedAt advance together; journal transitions UNCERTAIN before any POST. UNCERTAIN is a durable at-most-one-attempt latch, not a retry lease or proof of network dispatch. Unknown commit acknowledgment prevents insertion.
- Concurrent calls/restarts on UNCERTAIN/APPLIED return pending without insert/read; FINALIZED reports historical completion, NEEDS_REVIEW/ABORTED stay held. No rearm/replacement ID exists. Future window and observed current journal/job versions are rechecked before the one attempt.
- Creator POST uses saved Calendar/event ID and private tenant/job/signmonsCalendarOperationId markers, exact absolute window/time zone, fixed reference summary, default/opaque/private event and disabled default reminders. No customer content/attendees/conference/management token. Encoded target, eight-second HTTP timeout, redirects refused and no automatic retry. All statuses/bodies, including 2xx/409, are discarded and errors are not exposed. Provider notification/ID guarantees are not overstated; see official reference in backend evidence.
- Every returned/thrown insert outcome then requires existing matching read-back reconciliation before atomic journal/job/intent/audit finalization. Missing evidence remains held; unknown outcomes never release reservations, roll back Calendar or authorize reinsert. A crash before actual POST can intentionally require office review. Separate recovery orchestration is not implemented here.
- Original execution checkpoint audited competing technician/lifecycle/urgency/payment-policy writes. The subsequent lifecycle/technician guards above address those two entry points; policy coordination, authorized scheduling orchestration, reader/worker ownership/retry/review, prior migration and retention remain activation prerequisites. Current checks do not globally serialize all mutations or prevent a post-check external race. No financial-policy changes or provider actions in either checkpoint.
- Objective local proof: 570 backend tests, 29 UI tests, 15 disposable migrations, two new process exits before/after synthetic insertion (11 total), concurrent single attempt, lost insert/commit acknowledgments and read-back-only recovery; zero real provider calls. No new API/schema/dependency or release authorization.

## APP-013 Unfinished Calendar Consumer Guards (Review-Ready)

- A job is held while any related CalendarOperation has `finishedAt: null`, including PENDING, UNCERTAIN, APPLIED and NEEDS_REVIEW. Relation selection takes one ID only; missing selection fails closed. Only existence affects consumer policy; provider identifiers, journal details and raw errors are not returned.
- Existing initial confirmation and all signed `POST /appointments/manage` actions (including view and payment recovery) return 409 with an office-review message before exposing provisional details or performing actions. No success-state enum is added. UI removes previously displayed booking details after action/payment conflict. Changed customer response audits use a transaction with exact tenant/job/version/no-unfinished conditional update and monotonic version advance.
- Legacy initial reservation, reschedule/cancel claim/restore/finalize and dispatch mutation predicates require no unfinished journal. Initial reservation also matches observed updatedAt. These are bounded row/version protections, not global serialization of every job/technician endpoint.
- Dispatch summary/detail add `calendarSyncPending: boolean`. A held job uses ESCALATED before assigned/payment/window queue classification; locally CANCELLED unfinished work remains in the tenant-bound undeleted list (existing 200-record limit). Candidates are ineligible with CALENDAR_SYNC_PENDING, no recommendation or assignment override; assignment/cancellation/no-op replay fail 409. UI labels local data provisional and disables assignment controls.
- Transactional message selection includes unfinished existence; CALENDAR_PENDING is distinct from MISSING/INCOMPATIBLE and checked before stale digest comparison. Existing hashes exclude journal state. Manual admission, intent recording and owner retry reject pending work. Enqueue recovery preserves PENDING and failure count, emits fixed `calendar_sync_pending`, and defers 60 seconds. Delivery detects this before decrypt/consent/provider, conditionally releases SENDING/attempt ownership to QUEUED, refunds only the unsent claim and defers 60 seconds. Direct claims honor nextAttemptAt. No reset of possibly sent/unknown work is added.
- Terminal journal history removes only this hold; ordinary lifecycle/hash/consent/version gates still apply. Inactive CREATE reconciliation finalizes the journal before recording its intent in the same transaction, so these guards do not block proven atomic finalization.
- Requires the prior journal-table migration at runtime; no new migration or activation. Existing legacy/unrecorded crash gaps, post-check provider race and SENDING pre-release crash gap remain. Before any journal writer activation, review competing technician/job mutation entry points, guarded CREATE integration, recovery ownership/retry/review and retention. Reschedule/cancel recovery, dependencies and acceptance remain open; no release/provider/production authorization.
- Evidence: backend APP-013 readiness report; 535 backend tests, 29 UI tests, 12 real action/status combinations in the disposable 15-migration suite, prior nine process crashes, and desktop/390px synthetic browser proof with zero provider calls.

## APP-013 Local Human-Reviewed Intake Admission (2026-09-10, inactive)

Latest split-review foundation adds two unregistered methods. Customer submitReview accepts exactly sessionToken/requestId/expectedRevision/draft/confirmed:true. It verifies the customer credential and current ongoing, unlinked, protected WEBCHAT transcript. One protected_intake_review_v1 CommunicationEvent/content plus CUSTOMER audit commits under the shared session lock. Payload contains encrypted canonical draft, session scope identifier, transcript revision/digest and original credential expiry, never the bearer token. One request per conversation; exact unexpired replay returns the same receipt, changed/replacement requests refuse. No new schema/migration or database-immutable record constraint.

Operator readReview accepts exactly requestId and requires verified non-impersonated owner/admin/dispatcher context. It loads the event in that tenant, rechecks durable shape/ciphertext/expiry and current protected session/history under locks, then rereads the record. It never calls customer credential verification/issuance or reconstructs a bearer. Private output is request ID, expiry, validated draft, transcript revision, PENDING_REVIEW and explicit human-review/no-job/no-booking/no-delivery flags; session/conversation identifiers and tokens are omitted. Operator transport must supply verified identity; no route/UI is registered here.

Original 15-minute session deadline caps review; this is not a new review SLA, credential renewal or production approval lifetime. New transcript, closed/deleted scope, expiry or malformed/foreign record refuses. Customer edits can invalidate the one pending request; replacement/withdrawal/recovery and per-request revocation/retention are unfinished. Records use application locking and strict type boundaries, not newly enforced database immutability. Reads are not admission approvals or durable operator decisions. Existing combined admitDraft remains inactive and unchanged; token-free operator admission is the next separate section, followed by intake-review UI integration. No job/consent binding, Calendar/payment/provider or sending effect occurs from submit/read.

- `CustomerIntakeContinuationService.admitDraft` remains unregistered. It accepts exactly sessionToken, expectedRevision, the existing seven-field validated customer-stated draft and review. Review is exactly urgency (`EMERGENCY` | `HIGH` | `STANDARD`), fixed reasonCode `OPERATOR_REVIEWED_INTAKE` and acknowledgeCustomerStatements:true. Caller tenant/actor/job/consent/payment/booking/delivery fields refuse.
- Verified request context must be a non-impersonated owner/admin/dispatcher with tenant matching the protected customer-session credential. The credential remains required and is rechecked under and after persistence locks. This local combined authority is not an approved production endpoint, browser flow or dual-credential transport.
- One database transaction uses the existing tenant/session/conversation lock, requires ONGOING protected WEBCHAT ownership, exact gap-free transcript revision and zero prior conversation job link. The issue category must already exist in that tenant catalog; admission never creates a category or guesses support.
- Customer upsert, customer-stated unverified address, CREATED job, CREATED_FROM link, optional `AppointmentEmailConsentBinding`, `job.customer_intake_admitted` USER audit and Conversation COMPLETED/JOB_CREATED close commit together. The job has no preferred window. Pricing snapshot is empty; no payment row, Calendar operation, dispatch state, SMS/email intent, queue/provider action or notification is created.
- Job policy records property/service intent, website-chat attribution, `OPERATOR_OVERRIDE` urgency with `HUMAN_INTAKE_REVIEW`, and intakeAdmission version/digest/revision/fixed review/unverified contact-address/email-choice facts. Audit/policy binding contain no customer name, phone or address. Ordinary customer/job/address records contain the reviewed statements for existing operator intake review.
- Existing consent evidence, including decline/revoke, is associated through the immutable one-time scope/job binding in the same transaction; `BOUND` is not current permission or delivery authority. A session without evidence records `NOT_RECORDED` and no binding. Closing the session prevents later protected transcript/draft, capture or prompt mutations.
- Exact same-actor/request replay with the same unexpired credential and unchanged original CREATED admission returns the same privacy-safe receipt. A one-way SHA-256 exact-request digest prevents changed draft/review adoption; it is internal and not a bearer capability. Concurrent identical requests serialize to one job/link/audit. Later lifecycle state requires ordinary job reads, not receipt replay.
- Failures after writes are reported as unconfirmed and require exact replay; transaction rollback covers binding/close failures. Customer/contact/address remain unverified and human urgency is operational classification, not diagnosis. Production split ownership, transport/retention, preferred-window/payment/Calendar handoff, notification/email delivery/status/recovery and owner acceptance remain open.
- Evidence: backend `1e145d1858c95453d4548b706115b1558c5e31c5`, `evidence/APP-013/customer-intake-admission/`. Nineteen new unit cases; 1471 backend/170 UI tests, nine new PostgreSQL groups, 19 migrations/19 prior process crashes, prior browser regressions and four clean audits pass. No production action or APP-013 acceptance checkbox.

## APP-013 Local Customer Session and Consent Response (2026-09-09, inactive)

Latest integrated journey adds read-only /customer-session/draft model dispatch accepting exactly sessionToken/expectedRevision/draft. Draft has exactly customerName (1-120), phone (international + and 8-15 digits), address (1-200), description (1-400), issueCategory, propertyType and serviceIntent from the existing intake vocabulary. Strings must be trimmed and control-free. No urgency, email, tenant, job ID or authority overrides. It is format-validated customer-stated data, not identity/contact/address verification, model extraction, a complete CreateJobPayload or saved job.

previewDraft rechecks current protected active/ongoing/unlinked ownership, exact transcript revision 1-20 and credential expiry under the same lock. It reads the session's latest historical email choice or NOT_RECORDED without making consent mandatory. Private receipt is projected draft/transcriptRevision/emailChoice plus urgencyAssessment:NOT_PERFORMED, requiresHumanReview:true, jobCreated:false, bookingAuthorized:false, deliveryAuthorized:false. No writes or admission authority; a later transcript makes the request stale, and a returned snapshot is not a future mutation credential.

Fictional integrated browser composes existing capture/prompt/respond with conversation and explicit draft review. Grant requires separate mailbox confirmation; decline and no-email skip both continue to draft. Skip creates no capture or consent evidence. Capture/response uncertain outcomes retry exact pending input only; the steps are individually durable, not one distributed transaction. Description carries forward without another question; customer supplies/reviews contact/category/property/service fields. Draft input errors permit correction, but auth/stale/expiry refusal clears private state. No job, Calendar/payment/provider, urgency decision or sending is connected.

Latest browser continuation adds the inactive /customer-session/continue model dispatch with exact sessionToken/interactionId/message and the existing server/origin/credential/body/budget gates. The optional injected continuation service is never registered in production; absent authority refuses. Success projection is reply/revision/deliveryAuthorized:false only. Fictional browser pending input is immutable across explicit same-ID retries; no automatic retry, editing or new submit while outcome is unknown. Network/timeout/429/503/malformed success retain pending state; request/auth/409 refusals clear private state, with no renewal or adoption. Clear/page exit/expiry invalidates the client generation so late responses cannot appear in a new session. Abort does not undo server writes. New local fixture only; see APP013_CUSTOMER_BROWSER_TRANSPORT.md.

Latest transcript continuation: unregistered CustomerIntakeContinuationService accepts exactly sessionToken/interactionId/message. The unexpired credential owns an ongoing, protected, active-tenant/undeleted WEBCHAT conversation without any job link. Input/reply are nonblank, at most 2000 characters; history caps at twenty turns. Strict protected_intake_turn_v1 encrypted input/reply pairs have exact session metadata and gap-free revisions, no plaintext fallback. Legacy caller-ID history is excluded and legacy readers exclude protected pairs.

Scripted-only reply computation runs outside transactions. Ownership, expiry and history digest are rechecked under the shared session/conversation lock before atomic CommunicationEvent/content plus privacy-safe CUSTOMER audit. Event status is RECEIVED, never SENT. Exact interaction/message replay returns only reply/revision/deliveryAuthorized:false; changed input and globally occupied foreign/legacy IDs refuse. Lost acknowledgment requires the same interaction/message and same unexpired credential; no automatic retry or credential renewal. Concurrent computations may duplicate, not persisted pairs. This is application serialization, not database immutability/retention or provider exactly-once. No browser dispatch, AI/tool adapter, booking, consent or delivery integration. Evidence: customer-intake-continuation/.

Latest browser-boundary continuation: unregistered CustomerConsentBrowserTransport requires a fixed origin/tenant and verified server integration context, TLS/socket identity (explicit loopback HTTP fixture exception), exact Origin/Host/Fetch Metadata including Sec-Fetch-Dest:empty and a custom JSON header. Cookies/public integration Authorization, cross-site/same-site/missing metadata, query credentials and noncanonical paths refuse. Non-start operations additionally verify customer-session tenant before the existing protected service. No deployed route is added.

Headers and streamed/final bodies are bounded; fatal UTF-8, compact JSON and exact operation fields refuse duplicate/ambiguous input. Budget is mandatory; the injected local fixed-window model caps starts/total/per-peer/in-flight work and consumes failed admitted attempts. It resets on restart and is not shared across replicas. All modeled outcomes are private/no-store with fixed errors; diagnostics contain only fixed operation/status. Browser success projection omits internal evidence IDs and extra service fields. No automatic retry. Full protocol and production BFF/TLS/proxy/access-log/parser/distributed-limiter limits: APP013_CUSTOMER_BROWSER_TRANSPORT.md.

Latest continuation: fresh bootstrap writes collectedData.customerSessionVersion:1, never adopts or upgrades old sessions. Legacy ensureConversation and email observe/requestOnce refuse any present marker, including malformed values, before downstream work; unmarked sessions preserve prior behavior. Shared customer-session lock requires exact marker 1 plus active tenant/undeleted scoped customer/WEBCHAT conversation/session under session advisory and row locks. Marker is application-owned JSON, not a database-immutable boundary; privileged SQL, old-writer rollout and retention still require review.

Unregistered CustomerConsentCaptureService.capture accepts exactly sessionToken/email with a normalized standalone address. Credential verifies before database and again under/after persistence locks. One encrypted capture and CUSTOMER privacy-safe audit commit together; same-address replay does not rewrite ciphertext/time/audit, replacement or malformed existing state refuses. Missing/expired/raw-ID/wrong-tenant/session credentials refuse. Capture is not consent, mailbox verification or sending. Prompt/respond now also require the protected marker.

Expired/lost session handling has no automatic renewal/adoption or historical appointment recovery. Clear private form/token, then explicitly start a new scope; office help is needed for existing appointments. Same unexpired credential can retry identical capture after an uncertain acknowledgment; reload loses the memory-only token. This is modeled in a fictional browser fixture only. Production BFF/HTTPS/origin/CSRF/abuse/redaction and full credential-bound AI intake remain unimplemented. No schema, active route/configuration/key, collection or send activation in this continuation. See APP013_CUSTOMER_SESSION_SECURITY_PLAN.md and latest handoff.

- Owner explicitly approved local credential-model implementation/testing. CustomerConsentCredentials and CustomerConsentResponseService remain absent from production modules/controllers/config. No schema/migration change.
- Verified business integration can bootstrap only a new random session/conversation/customer in one transaction. Existing webchat sessionId and integration key are not customer credentials. Session tokens bind tenant/conversation/session/jti/issue/expiry and a fixed customer-consent purpose.
- Dedicated injected 32-byte signing keys; explicit active key ID and at most two accepted versions, no environment/default/shared-key fallback. Strict canonical token framing/signature and claim shape. Local default TTLs: 15-minute session, at most 5-minute prompt capped by the session, exact expiry refusing; no renewal.
- Prompt binds the session-token identity, hash of randomized encrypted mailbox capture, fixed approved prompt digest and expected initial revision. It privately returns the displayed address/text only after current scoped state validation. A GRANTED response requires separate boolean mailboxConfirmed:true; DECLINED does not infer permission.
- Response revalidates current tenant/conversation/customer/session/capture under locks, creates the exact CUSTOMER receipt and invokes the immutable evidence store in the same transaction. Expiry is checked after evidence persistence to force rollback on an elapsed deadline. Same prompt/choice is idempotent, changed choice and competing prompt after completion refuse; no repeated completed question.
- Current receipt return is only historical identity/revision plus deliveryAuthorized:false. Scope/job binding remains separate and unchanged. No mailbox verification, event-time grant reference, event expiry enforcement, positive eligibility, queue or sending is connected. Historical events remain unchanged.
- Local browser uses fictional mailbox/keys, memory-only credentials and no-store responses. It is not real customer authentication rollout, secure-cookie/BFF/CSRF/abuse acceptance or full credential-bound AI intake. Legacy paths now refuse protected model sessions; historical unmarked intake is not retrofitted. Production secret loading/rotation, fingerprint adapter, transport/recovery integration, suppression/regrant and retention compatibility are unfinished.
- Key/transport plan and next boundary: [APP013_CUSTOMER_SESSION_SECURITY_PLAN.md](APP013_CUSTOMER_SESSION_SECURITY_PLAN.md). Backend customer-consent-session/ evidence: 44 unit tests, 18 database checks and grant/decline browser proof at 1440/390 widths. No production actions.

## APP-013 Inactive Consent Evidence Foundation (2026-09-09)

- Migration 20260909210000_add_appointment_email_consent_evidence supplies AppointmentEmailConsentScope, AppointmentEmailConsentEvidence and AppointmentEmailConsentBinding. No backfill or production migration. Scope is unique by tenant/conversation and tenant/session; immutable original intake-customer identity is separate from the immutable bound job-customer snapshot.
- Append-only GRANTED/DECLINED/REVOKED evidence is ordered by positive, gap-free revision under a scope row lock. The highest revision is the versioned current-state projection, not a mutable Customer flag. Source audit and tenant/interaction uniqueness deduplicate receipts; CHECKs constrain purpose/prompt/decision/fingerprint shape; database triggers reject UPDATEs.
- Unregistered transaction-local store accepts IDs, not caller-provided consent/address/expiry overrides. It reads only session/intakeEmail from the conversation, requires WEBCHAT/active tenant/undeleted scoped customers, exact structured metadata and a new CUSTOMER audit in the same transaction. Receipt replay returns its historical ID/revision and deliveryAuthorized:false; it never returns current permission or decrypts private data for the caller.
- A same-transaction audit establishes persistence linkage, NOT external customer authentication. The new local-only CustomerConsentResponseService validates a separate server-issued session credential plus exact mailbox/prompt token and creates that receipt atomically. It remains unregistered, with no live key loader or production route; existing address-only capture, SMS or owner approval cannot supply authority. Production bootstrap/transport and legacy intake protection remain required.
- A required fingerprint port has no production implementation/key/configuration; absence refuses before database access. The fixture injects a fictional tenant-scoped HMAC. Production key lifecycle/rotation/domain separation must be reviewed before adapter implementation or activation; no secret is created/reused here.
- One-time bindJob uses caller-owned transaction and tenant/conversation/scope/job locks, exact session and unique CREATED_FROM links in both directions; FK parent locks prevent competing link inserts during the decision. Ambiguous/wrong-tenant/deleted/different-job binding refuses. Both grant and decline histories may be associated with a job; association is not permission.
- Independent conversation/job/audit deletions are RESTRICTed while evidence references exist; root scope deletion cascades fixture-owned children. There is no active root-delete/purge API. Before release, review tenant deletion ordering, 90-day retention, legal holds and suppression/idempotency tombstones. Rollback/exception propagation remains mandatory for future transaction callers.
- D2 verification, D3 deadlines, D4 lifecycle/retention execution, customer suppression surfaces, event-time grant references, positive eligibility, credentials and durable admission are not implemented in this section. Old finalized events remain unchanged and ineligible. No sends or production actions.
- Proof: backend consent-evidence/database-summary.json and validation-summary.json; 29 unit cases, 24 local database checks and unchanged production-caller/eligibility boundaries. See the latest readiness report for fresh regression evidence and exact review commands.

## APP-013 Finalized Email Eligibility Diagnostic (2026-09-09, inactive)

Approved design with inactive evidence foundation only: [APP013_EMAIL_CONSENT_EXPIRY_PROPOSAL.md](APP013_EMAIL_CONSENT_EXPIRY_PROPOSAL.md). D1-D4 remain approved; the schema/recorder/job-binding checkpoint below does not authenticate customers or enforce expiry. Existing diagnostic behavior is unchanged and historical events remain blocked. Verification challenge/transport, fingerprint key lifecycle, retention/hold compatibility and positive admission remain gated; no sending or purge is authorized.

- AppointmentEmailEligibilityService.evaluate accepts only {intentId: UUID}; verified owner/admin user and tenant context, without impersonation, is required before any query. Submitted tenant, kind, recipient, consent, expiry or other override is rejected. No controller, module, worker or production caller is registered.
- Use PostgreSQL RepeatableRead with SET TRANSACTION READ ONLY; bounded 2-second acquisition/5-second transaction. Event/current-state query and retained-recipient resolver share one MVCC snapshot. Review time is explicitly projected in UTC. No write, lease, deduplication reservation, audit, credentials, composition or sending.
- Require a version-1 RECORDED supported immutable event and matching tenant/job/customer/intake-session/current job version, ordered minute-aligned window, current lifecycle/reference hash, active tenant and undeleted job/customer, no unfinished Calendar operation. Validate source audit action/actor/job/tenant/finalized version and matching SMS receipt. CREATE_READBACK requires its matching finalized CREATE operation; cancellation requires its bound immutable pre-clear window/hash snapshot. Missing or inaccessible event returns uniform 404, read failures sanitized 503.
- Event-time PERMITTED and currently valid enabled same-event preference are both necessary. BLOCKED/INVALID historical events never become eligible merely because preferences later change. Then reuse the retained encrypted-intake recipient resolver on the same transaction: exactly one valid CREATED_FROM conversation/session association, valid captured mailbox; no customer-master fallback or recipient override. Missing/declined/ambiguous/corrupt capture refuses; no address is returned from eligibility review.
- Every result is {resolution:blocked, eligible:false, deliveryAuthorized:false, snapshotOnly:true, reason}. Fixed reasons distinguish invalid/stale event, pending Calendar work, event/current policy blocked/invalid and unavailable recipient. If those checks pass, reason is CONSENT_AUTHORITY_UNAVAILABLE with blockers [CONSENT_AUTHORITY_UNAVAILABLE, EXPIRY_POLICY_UNAVAILABLE]. The optional binding contains intent/tenant/job/kind, job/settings/conversation versions, conversation ID, UTC review time, recipientSource:conversation_intake and ownershipVerified:false. These are private operational data, not a bearer capability or send token.
- No production trusted email-consent source or configured event-expiry enforcement exists. The inactive evidence store is not registered or consumed here; approved D1-D4 and synthetic receipts are not actual customer authority. An address, owner review, tenant permission or SMS consent is not substituted. No positive path, configured TTL or active collection is introduced.
- A consistent snapshot is deliberately allowed to become stale after its transaction. Concurrent policy/recipient revocation proof shows the current diagnostic stays internally coherent and blocked; a fresh read sees revocation. Future atomic admission/dispatch must recheck all authority and cannot trust this diagnostic as authorization. Durable queue/idempotency, consent, expiry, credential binding, transport and recovery remain separate unfinished work.
- Evidence: backend email-eligibility/ and readiness-report.md; 42 new tests, 1232 backend/170 UI tests, 23 reads with eleven-table invariance, actual read-only write refusal and cross-connection revocation race; 18 existing local migrations/19 crash regressions pass. Zero admitted events/providers/production actions; no schema or UI changes.

## APP-013 Reschedule/Cancellation Email Events (2026-09-09, recording only)

- AppointmentEmailIntent now supports APPOINTMENT_CONFIRMED, APPOINTMENT_RESCHEDULED and APPOINTMENT_CANCELLED, immutable state RECORDED/version 1. CREATE_READBACK is permitted only for initial confirmation; reschedule/cancellation use existing customer Calendar-acknowledgment finalizers. Existing source-audit and tenant/job/kind/version uniqueness, UPDATE rejection and retention cascades remain. No event backfill, addresses, raw Calendar IDs, bodies, credentials or transport.
- AppointmentCancellationSnapshot is a separate immutable pre-clear claim record, NOT finalization or send authority: composite tenantId/jobId/claimedUpdatedAt primary key; previousUpdatedAt, customerId/intakeSessionId, prior window, SHA256 Calendar reference and creation timestamp. Canonical active tenant/job/customer plus exact original job version and no unfinished Calendar operation are required. Snapshot insert and cancellation CAS commit together; failure preserves the original window. CHECKs require an ordered window, advancing claim version and valid hash; UPDATE is rejected; job/tenant hard-retention cascades delete snapshots.
- Cancellation claim/restore/finalization advance versions monotonically. Restore or abandoned execution leaves a historical snapshot, never an email event. Finalization audit adds claimedUpdatedAt and finalizedUpdatedAt. Its current-transaction xmin, customer actor, tenant/job/action, matching SMS kind, exact finalized job version and current state must match. Cancellation also joins the exact earlier claim version and unchanged customer/session while requiring cleared windows/reference; it projects the preserved prior window/hash. Reschedule projects the new active window/hash. No caller-supplied window or historical audit reconstruction.
- Cancellation online replay now requires metadata.finalizedUpdatedAt equal to the current job version. Old unversioned cancellation audits do not qualify. Pre-migration in-flight cancellations have no claim snapshot and cannot create a new finalized event; office review is required, not invented history. This compatibility boundary must be reviewed before any release.
- Apply forward migration 20260909200000_extend_appointment_email_events after the initial email-intent migration and before separately approved code rollout. Nothing is applied in production here. Snapshot storage failure prevents the provider call; post-acknowledgment event storage failure rolls back local finalization, not Calendar, and remains a recovery/review condition.
- Preference disposition is captured independently for each event, including blocked/invalid events. It is not permission, consent, a queue or a delivery claim. Future admission must bind event-time/current policy, consent, expiry and fresh tenant/job/recipient/credential authority, without automatically replaying historical events. Existing composition and recipient readers remain inactive.
- Proof: backend email-change-intents/ and readiness-report.md; 1190 backend/170 UI tests, 18 local migrations/19 crash cases including six new claim/finalization exits, 12 fresh-process reads, real snapshot/FK/receipt refusals and rollback/concurrency tests; zero provider calls. This does not solve external Calendar uncertainty or activate delivery.

## Earlier: APP-013 Initial Confirmation Email Intent (2026-09-09, recording only)

- This bounded section covers initial confirmation in the existing acknowledgment finalizer and inactive CREATE read-back finalizer. Reschedule/cancellation intent capture remains open; cancellation must preserve its old window before clearing current fields. No backfill from historical audits/current jobs.
- AppointmentEmailIntent records an immutable initial-confirmation event, not a delivery queue item: tenant/job/customer/intake-session identity, exact finalized job version, exact window, hashed calendar reference, source audit, optional matched CREATE operation, observed tenant-settings version and default-off email preference disposition. Fixed version 1/kind APPOINTMENT_CONFIRMED/state RECORDED. No email address, body, management credential, raw Calendar reference or provider request.
- Record only inside the same transaction as job finalization, existing SMS intent and appointment.initial_confirmed audit. Audit gains finalizedUpdatedAt matching that exact job version; PostgreSQL xmin must match the current transaction, refusing older committed receipts. A tenant/job/version-bound audit and matching unfinished-operation-free canonical state are required; CREATE read-back additionally requires its FINALIZED CREATE journal. No successful event can survive local rollback. Source audit and job-version uniqueness prevent duplication; database UPDATE rejection preserves snapshots. FK cascades permit existing job/tenant/audit retention deletion.
- The record captures the event even when preference is blocked/invalid, to distinguish a finalized event from delivery eligibility. It is never automatically replayed or sent when preferences change. Future admission must enforce event-time and current policy, consent, fresh tenant/job/recipient authority, deduplication, expiry and safe credentials. Recording does not solve provider acknowledgment loss or pre-finalization crashes.
- Forward migration 20260909190000_add_appointment_email_intent is supplied/tested locally and must precede any code release. Production migration/release require separate approval. No delivery worker/API/preview registration. Preference disposition is a snapshot, not authorization or proof of consent. Pre-migration confirmed jobs have no intent; no historical backfill is performed. Local persistence failure rolls back local finalization, not the external Calendar action, and remains a review/recovery condition.

## APP-013 Customer Email Event Preferences (2026-09-09)

- Approved bounded continuation: independent confirmation/reschedule/cancellation customer-email controls, default off. GET/PUT /communications/customer-email-settings use verified owner/admin tenant context, reject impersonation, and require an active tenant. No tenant or recipient is submitted. PUT accepts only canonical expectedUpdatedAt and exactly three boolean events: APPOINTMENT_CONFIRMED, APPOINTMENT_RESCHEDULED, APPOINTMENT_CANCELLED.
- Persist only TenantOrganization.settings.customerEmailPreferences = {version:1, events}; preserve SMS and unrelated root settings. Missing policy yields source default and all false; malformed policy yields invalid and all false. Invalid root settings cannot be overwritten. Unknown stored policy versions/fields require review rather than silent downgrade. Save uses tenant/version/status compare-and-swap and an atomic privacy-safe communication.customer_email_preferences_updated audit; stale writes return 409, uncertain writes require reload, never automatic retry.
- Response: {updatedAt, source:default|saved|invalid, events, recipientRole:customer, deliveryAvailable:false}. No customer address, raw settings, credential, email body or provider state. Both success/error responses are private/no-store. UI offers an explicit channel selection, requires review acknowledgment, clears stale responses on channel/token/session changes, and describes email switches as preferences only.
- No delivery consumer is connected to these preferences in this section. Permission is not consent, mailbox verification, finalized event proof or sending authorization. Existing SMS policy/worker behavior remains unchanged. No migration, provider setup, outbound calls, queue activation or credentials.

## APP-013 Appointment Email Recipient Snapshot (2026-09-09, inactive)

- Internal class `AppointmentEmailRecipientService.resolve({jobId, kind, expectedJobUpdatedAt})`, not an HTTP route, module provider or worker. Kind is confirmed/rescheduled/cancelled; UUID job and canonical millisecond UTC version required. Verified request context must have user, tenant UUID and owner/admin role with no impersonation. Submitted tenant/email overrides are ignored. Context fixtures do not prove Firebase/HTTP authentication.
- Exactly one parameterized SQL statement reads the current tenant-owned undeleted job, active tenant and undeleted job customer. It rejects version mismatch and any unfinished same-tenant/job CalendarOperation. Active review requires ACCEPTED, nonblank calendar reference and ordered minute-aligned windows; cancellation requires CANCELLED, null calendar reference and both windows null.
- Recipient comes only from exactly one CREATED_FROM conversation/job link with matching tenant columns, undeleted conversation/source customer and exact intake session binding. The conversation customer may be the original placeholder and need not equal the final job customer. ABOUT/FOLLOW_UP are not recipients. Multiple origins, even an invalid second origin, fail closed. No Customer.email fallback, newest-email selection or transcript/root-JSON projection.
- Only the intakeEmail subfield from a valid binding is projected. Version-1 captured state, bounded canonical authenticated-cipher envelope and normalized single mailbox are required; absent/declined/malformed/corrupt capture refuses. Decryption occurs after scope, lifecycle and ambiguity checks. Errors are fixed and input-free; no query/cipher cause is returned.
- Output is `{resolution:"recipient_resolved", sensitivity:"customer-private", snapshotOnly:true, deliveryAuthorized:false, tenantId, jobId, kind, jobUpdatedAt, recipient:{email, source:"conversation_intake", conversationId, conversationUpdatedAt, ownershipVerified:false}}`. This private payload must not reach logs, analytics, operator preview/history or a public endpoint. It contains no ciphertext, management credential or calendar payload.
- This is structural recipient resolution, NOT send eligibility, verified mailbox ownership, consent, event finalization, payment eligibility, provider truth or send-time freshness. Confirmed/rescheduled kind is caller-selected; current Job cannot distinguish their event identities. Legacy cancellation clears references/windows before provider finalization; cleared fields cannot prove deletion. A separately bound immutable finalized event must supply cancellation's previous window; never invent it or use an old audit as a current receipt.
- Future integration must establish independently configured email policy, required permission/consent, finalized event identity/snapshot, revalidated recipient/job versions, privacy-safe credential binding and durable idempotent admission/delivery/recovery. Resolver remains inactive. No schema, migration, existing API or delivery behavior changes.

## APP-013 Appointment Email Composition Contract (2026-09-09, inactive)

- Pure internal composeAppointmentEmail(snapshot, actions?) and previewAppointmentEmail(snapshot); no route, module registration, database, provider, logger or runtime consumer. Caller supplies verified canonical tenant/job state in any future integration; this function cannot establish authority, freshness, payment, consent or delivery eligibility.
- Snapshot: kind confirmed/rescheduled/cancelled; UUID tenantId/jobId; bounded control-free brandName/serviceType; E.164 supportPhone; status CONFIRMED/CANCELLED matching kind; calendarOperationPending exactly false; nonempty active calendarEventId or null on cancellation; canonical UTC-millisecond windowStart/windowEnd/updatedAt. Window endpoints must be ordered and minute-aligned to match displayed precision; updatedAt may retain milliseconds (calendar DTSTAMP uses seconds).
- Active actions require already-authorized absolute HTTPS managementUrl, explicit server-approved bare allowedManagementOrigin, exact /appointment/manage path, no userinfo/query, canonical URL spelling and 20-2048-character base64url/dot-compatible fragment. No signing, token verification, origin discovery or real credential issuance. Future verified adapter must bind origin/credential/recipient to the same tenant/job.
- Output: fixed templateId appointment_email:<kind>:v1, version 1, subject, HTML/text and sensitivity customer-private. Customer output may contain the bearer link and must never enter operator previews, logs or analytics. Escaped HTML; no external image/script/tracker; fixed input-free errors. Future MIME encoding/sending remains out of scope.
- Operator preview receives no action parameter, projects explicit display fields without accessing unrelated properties, returns previewOnly true, no private URL or calendar payload. This is not a role/auth boundary or protection against a caller deliberately placing secrets into display fields.
- Active messages show brand, full job reference, service type, full Eastern date/time endpoints including DST zone, fallback phone and private-link warning. Calendar attachment appointment.ics is RFC 5545 content with UTC dates, stable tenant/job-derived hashed UID, private class, escaped text and UTF-8 75-octet folding. No management action, customer contact/address, raw IDs, organizer/attendee/alarm or METHOD is copied into the calendar. It is a calendar copy, not synchronized scheduling; client duplicate/replacement behavior is not guaranteed.
- Cancellation rejects an actions argument, requires null event reference, labels the prior window and offers no management link/calendar attachment; advises removal of any saved copy.
- Evidence: backend email-composition/summary.json and browser-summary.json. 55 focused tests, 1075 backend/159 UI tests, local desktop/mobile rendering and fictional download, zero providers. No email-client/Calendar-import/live delivery acceptance. Existing 16-migration/11-crash disposable regression passes independently of this inactive renderer. No schema/API contract changes elsewhere.

## APP-013 Optional Customer Email Capture Contract (2026-09-09, review-ready)

- Existing authenticated/integration-scoped triage flow; no new endpoint or tool argument. Service scope is verified tenant plus ensured conversation ID and session ID. New serialized conversation creation rejects legacy duplicates/deleted sessions; no automatic repair/backfill.
- `Conversation.collectedData.intakeEmail` is version 1 with `status: asked | declined | captured`, `askedAt: ISO timestamp | null`, and `encryptedEmail` only for captured status. Uses existing AES-256-GCM ConversationMemoryCipher/key. Other JSON preserved; invalid state fails closed. No plaintext email in audit/status responses or new public job field. Customer master is unchanged; existing tenant-scoped ConversationJobLink associates intake data with the job.
- Accept exactly one syntax-valid ASCII mailbox in a standalone message or supported explicit email phrasing. Reject ambiguous/multiple/control-separated/invalid/unconfirmed mentions rather than guessing. Preserve local-part case and lowercase domain. No mailbox ownership or delivery verification. First captured address is immutable through this workflow; decline can later become captured on a clear volunteered address. Correction/master-contact reconciliation remains separate.
- Transaction-scoped advisory locks keyed by tenant/session serialize first conversation creation and email transitions. Capture/ask/decline and privacy-safe conversation.email_* audit commit together. Unknown commit outcome produces fixed unconfirmed error; retry reads committed state without duplicate capture. Locks do not serialize entire model turns or other writers.
- At-most-once optional prompt reservation before ready-residential/model create_job finalization; volunteered email skips question, skip/invalid/missing address adds no required job field, life safety bypasses capture. A reserved prompt can be lost before display; no exactly-once client-delivery guarantee. Persistent state is independent of bounded/closed transcript memory.
- Model receives only capture status in authoritative state instruction; email questions, echo, invented email/tool argument or delivery claim are forbidden. Runtime guard replaces email-bearing ordinary model replies with the next required intake question. This local proof does not establish all live model/language behavior.
- New real PostgreSQL concurrency, rollback/lost-ack, separate-process restart and AiService/JobsService/log/cipher/link composition proof; model/tenant prompt/notification sink synthetic, zero provider calls. 1020 backend/159 UI tests pass. Backend 00337a756a177d3752204acfb082c2bf774d431f, evidence/APP-013/email-capture/summary.json. No new schema/key/provider configuration, customer email delivery, migration outside fixture, production or release action.

## APP-013 Technician Notification Inbox Contract (2026-09-09, review-ready)

- `GET /technician/notifications` uses existing `x-technician-link` HMAC bearer credential; no operator/JWT/tenant-header fallback. Real link verification and ACTIVE TECH membership in the signed tenant precede reading. New controller registered in JobsModule source only, private/no-store errors/success, 30 reads per 60 seconds under existing throttler.
- One parameterized SQL statement joins AuditLog entityId to Job id as text and equal tenantId, then current assignedUserId/assignedUserTenantId to active TECH User. Signed tenant equality and undeleted job predicates are explicit. No requested job/technician/tenant IDs can widen access. Another active technician, tenant, unassigned/deleted job, non-Job audit or unknown action is excluded.
- Allowlist: job.assigned, job.reassigned, job.urgency_escalated, appointment.initial_confirmed, appointment.customer_rescheduled, appointment.customer_cancelled, job.technician_accepted, job.technician_en_route, job.technician_started, job.technician_completed. Reads existing committed audit records; no new event writes or provider calls.
- Returns `{snapshot:true,asOf,lookbackDays:90,limit:100,hasMore,items:[{id,jobId,action,occurredAt}]}`. Query takes 101, returns 100, timestamp-desc/ID-desc order, excludes future/older-than-90-day records. No audit metadata, actor details, customer contact/address/body, payment, provider or secure-management fields selected. Row/time cap is not a query-cost guarantee; production query-plan/load review remains.
- Current-assignment visibility is evaluated at the SQL read, not event creation. Earlier activity on currently assigned jobs may be shown; after reassignment/unassignment/deletion it disappears on refresh. This is a recorded job-activity snapshot, not proof of delivery, read state or present booking truth. No unread counts, read/dismiss persistence, timeline recovery or push/SMS/email notification.
- Existing technician workspace embeds explicit refresh/clear panel with same in-memory link. Fixed parser/labels, GET-only no-store transport, no cookies/storage or token in request URL. Clear or token change aborts/discards old results using non-secret session generation; unauthorized session stays disabled until replaced. Fifteen-second read timeout/error requires explicit refresh; server work can continue after client abort.
- Local evidence: aa5baddc925755c5db7ea786236f6c1de7a6bac9; 995 backend/159 UI tests; actual React browser/CORS/Nest/HMAC/SQL disposable-PostgreSQL proof (13 GET/13 OPTIONS), zero provider calls/inbox mutations. Real HMAC uses fictional fixture key/technicians; no deployed or production-scale acceptance. APP-013 remains Now and broad acceptance criteria unchecked.

## APP-013 Customer Messaging Settings Contract (2026-09-09, review-ready)

- Owner/admin GET/PUT `/communications/customer-messaging-settings`, server-verified tenant context, private/no-store responses and sanitized errors; source registration only. GET limit 30/minute, PUT 5/minute under existing throttling architecture.
- Persistence uses existing `TenantOrganization.settings.customerSmsPreferences`: exact `{version: 1, events: {APPOINTMENT_CONFIRMED: boolean, APPOINTMENT_RESCHEDULED: boolean, APPOINTMENT_CANCELLED: boolean, TECHNICIAN_ON_THE_WAY: boolean}}`. No schema migration. Missing policy in a valid object means legacy event eligibility; malformed root/property/version/events fails closed. Saving invalid root settings refuses instead of discarding unrelated data.
- PUT body exactly `{expectedUpdatedAt: canonical ISO timestamp, events: all four booleans}`. Tenant timestamp CAS plus strictly advancing timestamp preserves unrelated JSON keys; `communication.customer_sms_preferences_updated` USER audit with policy/version/timestamps commits in the same transaction. Stale or lost CAS refuses 409; unknown commit outcome is 503/unconfirmed and requires explicit reload.
- GET/success PUT returns only updatedAt, source (legacy/saved/invalid), and four enabled fixed rendered templates with key/body/template identifiers/version. Branding/timezone from this tenant; date and technician are fixed fictional examples, never customer or booking references. UI projects safe fields, has no custom text/channel/provider controls and stores tokens only in page memory.
- Both manual/lifecycle queue admission and fresh pre-send validation enforce the saved preference. Suppressed intent is STALE; suppressed queued record is DEAD_LETTER with fixed `suppressed_tenant_preference`. Re-enabling alone never replays records or starts workers. Consent, opt-out, quiet hours, provider eligibility and Calendar controls remain separate. Disabling cannot recall an in-flight provider call or remove the check-to-provider race.
- Local evidence: 989 backend/145 UI tests, actual browser/CORS -> isolated Nest guard/service -> disposable PostgreSQL with synthetic identity verifier; two saves, one stale refusal, tenant/role isolation, atomic rollback/concurrency and all-four-template suppression. Zero provider calls, no deployed/live acceptance. Backend 7d2a4eef0dee30447bee59e526d45a2f335c3299, evidence/APP-013/customer-messaging-settings/.

## APP-013 Subscribed Review Panel Composition (2026-09-09, inactive)

- CalendarReviewSessionPanel accepts an externally owned CalendarReviewHttpSession, subscribes to every descriptor transition with useSyncExternalStore and passes its non-secret snapshot into the existing keyed panel. No token prop, default fetch/origin, storage or app-route registration. Parent must bind on every identity/tenant/token change and clear/dispose on logout.
- Optional onClearSession callback preserves standalone reader compatibility; the composed panel clears both private client snapshots and the transport credential. Unmount cancels that panel's reads without destroying a potentially shared session. Remount starts with blank references/data; cleared/denied sessions remain denied.
- Backend a42f0a42660cb148734e67e81985a4765cc5bfae: actual browser-to-loopback proof, 20 GETs/20 preflights/19 synthetic reads, six observed cancelled connections and no stale publication after server completion. Firebase verifier and Prisma are read-only doubles, not real identity/database acceptance. Exact-origin noncredentialed CORS and CSP are fixture-only, not deployed settings. No interception/response fulfillment; server authority, no-store/privacy bounds and snapshot/request-only meanings remain unchanged.
- No mutation/recovery control, active module/route/worker, real-data/provider/production/release action. After review the agreed next step is APP-013 acceptance-gap assessment and user-facing workflow prioritization, not another automatic remediation section.

## APP-013 Review HTTP Adapter/Session Binding (2026-09-09, inactive)

- CalendarReviewHttpSession is an inactive seam, not an app route or composed UI. Constructor requires trusted origin and injected ReviewFetch; no default URL/fetch. Only HTTPS or explicit loopback HTTP; URL credentials/query/fragment/non-root path refuse. Origins must come from approved deployment configuration, never editable user input.
- bind({bearerToken, role}) rotates a non-secret generation every time, including same-token bind. Tokens are private in-memory fields; getSnapshot/subscribe exposes only sessionKey/role/read. Blank/malformed/runtime-invalid tokens and unsupported display roles erase prior credentials. clear/dispose/rebind invalidate old readers and cancel pending work. Parent integration must subscribe and replace/clear panel/client on every descriptor change; it remains unwired.
- Reader maps resource job|operation|requests and canonical UUID to exactly the three reviewed GET paths. Only Accept and bearer Authorization headers; credentials:omit, cache:no-store, redirect:error, referrerPolicy:no-referrer. No cookie/admin/dev/tenant header fallback, request body, arbitrary path or mutation method. Parent role is not authority; existing verified server role/tenant guards remain mandatory.
- Transport deadline 15 seconds across headers/body, with abort and generation checks. Success requires exact response URL/no redirect, JSON content type, no-store header, <=256 KiB declared/streamed bytes, valid UTF-8 and parsed JSON. Existing client validates/project-maps the result. Non-200 bodies are cancelled and omitted; failures are fixed non-private errors, no retry/polling. 401/403 erases credentials and rotates denied state while cancelling siblings. Abort cannot retract an already-received GET or guarantee distributed cancellation.
- Evidence 39a2c9b20a136c428979d027cc8bd45a70cc178f: 36 new adapter/session tests/135 UI total; real native-fetch loopback proof across adapter/client/parser/Nest/guards/context/service/filter, 16 GETs/15 read queries. Firebase verification and Prisma reads are synthetic. Real HTTP tenant/auth refusal, safe 503/manual refresh and in-flight tenant replacement pass with zero provider/mutation requests. Existing backend 962 tests and disposable 16-migration/11-crash regression pass. Browser suites remain separate unchanged regressions, not adapter browser/CORS acceptance.
- Prior pointer/table/step placement mistake repaired without changing active scope. Governance docs-consistency-check now includes execution-placement validation; four cases reject the exact swap, missing/duplicate status rows and broken numbering. Exact evidence/commands: backend readiness-report.md and calendar-review-http-session-summary.json.
- No component wiring, active route/module/worker, backend runtime/schema/dependency/provider configuration, production migration/backfill, real data/payment/message/secret/IAM/billing action, merge or deployment. Next proposed section is inactive subscribed panel/session composition with synthetic browser-to-loopback HTTP proof; live acceptance and recovery actions remain gated.

## APP-013 Read-only Review UI/Client Contract (2026-09-09, inactive)

- Unlinked CalendarReviewPanel accepts a non-secret opaque session-generation key, role and injected ReviewReader; there is no app route/navigation import, default HTTP adapter, token input/decoding or browser storage. Parent owner/admin role is only a display gate. Future integration must bind the reader to existing verified bearer/tenant authority and change the generation key on every credential/user/tenant transition. Never pass a bearer token as sessionKey.
- ReviewReader input: resource job|operation|requests, canonical lowercase reference UUID, AbortSignal. Result: HTTP-style status and unknown body. No mutation/provider method. Three independent manual views use idle/loading/ready/error states. New reads clear old view data; identity/role/reference/reader changes cancel pending work and clear views. Duplicate same-view clicks are ignored; unique pending ownership discards stale completions even if cancellation is ignored.
- Timeout 15 seconds; no automatic retry or polling. 401/403 clears all snapshots, cancels siblings and denies the current session key; reference edits cannot restore it. Other errors remain view-local, preserving explicitly separate partial snapshots. Fixed safe copy never renders raw errors. A failed read is not a recovery request or outcome.
- Parser requires exact snapshotOnly/requestOnly flags, UUID reference correspondence, supported actions/statuses/kinds, canonical timestamps, candidate/state consistency, boolean hasMore, no duplicate IDs and <=100 records. hasMore requires 100 returned records. Private/extra keys discarded via explicit projection. Unknown/malformed data fails closed; no clock-derived upgrade of server timing hints.
- UI labels empty/truncated limits, request-only history and separate-read semantics. Journal FINALIZED is not a current booking receipt; ABORTED is not proof of provider absence. No hold/recovery/execute/retry button. UTC versions/boundaries are observed snapshots, not permissions/countdowns/leases.
- Evidence 0e276f9f005afd4a3ab78e3d3fff140f1ff99179: 39 new focused UI tests/99 UI total, 14-page unchanged export, actual unlinked React component at 1440px/390px with real timeout/late discard, privacy/partial/error/access/keyboard/storage/200% root-text checks and zero external/mutation requests/errors. Four screenshots; desktop ready/mobile ready/mobile partial visually inspected. Backend 962 tests and unchanged real DB regression (16 migrations/11 prior crashes) plus four clean audits. Underlying HTTP auth/DB and component reader remain separate test seams, not integrated real Firebase/deployed acceptance.
- Source preview uses existing TypeScript/webpack in a loopback-only temporary bundle; no package, hosting, production route, schema or provider change. Current evidence/review commands: backend readiness-report.md and calendar-review-ui-summary.json. Next proposed section is inactive read-only HTTP adapter/session binding with isolated cross-layer tests; activation/mutations/live acceptance remain approval-gated.

## APP-013 Protected Read-only Review HTTP Boundary (2026-09-09, inactive)

- CalendarReviewController is test-composed only and absent from every application module. Declared GET routes: /scheduling/calendar-review/jobs/:jobId/operations; /scheduling/calendar-review/operations/:operationId; /scheduling/calendar-review/operations/:operationId/recovery-requests. No live routing, UI, mutation transport or worker is enabled.
- RequestAuthGuard -> TenantGuard -> CalendarReviewAccessGuard; trusted verified user/tenant and normalized owner/admin only. Existing production-mode bearer verifier checks revocation and configured issuer/audience. Developer headers refuse when development auth is disabled. No new auth mapping or credential/configuration action. UUID path validation plus service validation; any query parameter is 400. Body/custom headers cannot supply tenant, actor, scope, limit or service arguments.
- Delegates only to existing CalendarReviewStateService listForJob/read/listRecoveryRequests; DTOs/caps/filtering/ordering unchanged. Unknown/cross-tenant job history is empty; exact operation/request history is uniformly 404 before audit access. Snapshot-only hints are not authority/receipts/provider truth; request-only history is not execution or success evidence. Separate reads are not atomic or exhaustive.
- Cache-Control: private, no-store on success and controller-handled errors. Scoped CalendarReviewHttpFilter delegates to existing SanitizedExceptionFilter; HTTP error body is only statusCode plus existing generic message. Authentication 401, role/developer-header 403, malformed/query 400, absent operation 404, query/projection 503 and throttle 429 are tested. Internal refresh guidance is not returned verbatim; consumers must handle errors without claiming success.
- Class throttle: 30 requests per 60,000ms for each existing local route/IP tracker; both existing global guards are included in tests. Global guards precede auth, so this is not a verified-tenant-wide or distributed quota. Future composition must retain context middleware, auth dependencies, LoggingService and throttler setup; no infrastructure configuration is changed here.
- Evidence d1512b459a20db2a0cda5c74d8ed92ddd227f301: 45 new isolated HTTP tests/962 backend total, synthetic Firebase and database doubles with real guards/context/service/filter. Existing underlying real PostgreSQL suite separately passes all 16 migrations/11 prior crashes and readiness/history proofs, with zero real provider calls and cleanup verified. UI/browser regression and four clean audit results in backend readiness-report.md and calendar-review-http-summary.json. No new real-auth/deployed HTTP/HTTP-to-real-DB/process-crash or visual-inspection claim.
- No schema/dependency/provider configuration, production migration/backfill, real-data or payment action, message, secret/IAM/billing change, activation, merge or deployment. Review UI/acceptance, mutation transport/receipt semantics, clock/provider assumptions, customer/payment handoff, legacy repair and migration/release ordering remain gated.

## APP-013 Recovery Readiness and Request History (2026-09-09, inactive)

- Existing internal CalendarReviewStateService job/exact snapshots add recoveryReviewCandidate:applied_create|uncertain_create|null and recoveryReadbackNotBefore:ISO|null. Unfinished CREATE/APPLIED is a local review candidate; UNCERTAIN uses shared persisted readbackNotBefore or updatedAt+grace fallback. Future/invalid boundaries and unsupported/held/terminal/finished records cannot be candidates. Raw readbackNotBefore is now selected solely to derive these bounded hints; no target/window/customer/payment records are selected.
- New listRecoveryRequests({operationId}) reuses trusted user/tenant owner/admin checks and UUID validation before queries. Exact tenant-bound operation existence precedes audit access (missing/cross-tenant uniformly 404). Audit filters: tenantId, entityType CalendarOperation, exact entityId, actorType USER and the APPLIED/UNCERTAIN readback-request action allowlist.
- Select only audit id/action/createdAt. DTO items: requestId, kind:applied_create|uncertain_create, requestedAt canonical ISO. Never load or serialize actor identity, metadata, trace IDs, related customer/payment/provider records. Order createdAt DESC/id DESC; query cap 101, return cap 100, hasMore plus snapshotOnly:true/requestOnly:true. No pagination or complete-history guarantee.
- Request history proves only matching request rows at its query snapshot, not execution, success, provider state or absence of earlier recovery. Readiness is not permission/current job eligibility or receipt. Separate state/history reads are not one atomic snapshot. Existing mutation services independently recheck role/ack/version/status/deadline/evidence. Unknown query/projection errors are bounded 503, without retry/cache/private diagnostics.
- Evidence 911df72a3f77ef3caa42477f72fc3bacb1cfa27d: 30 new cases/917 total/59 focused; real 101-row cap/tie ordering/five-filter decoys, timing/clock rollback, unchanged reads and actual lost-admission-ack request-only visibility; 16 existing local migrations/11 prior crashes, UI/browser gates/four clean audits. No new migration/process crash or Firebase/HTTP/live acceptance. Exact commands: backend readiness-report.md and recovery-readiness-history-summary.json.
- No route/module/worker registration, mutation/recovery/provider call or production action. Protected read-only API boundary, UI/acceptance, mutation transport/receipt semantics, clock/provider assumptions, customer/payment handoff and migration/release ordering remain gated.

## APP-013 Reviewed UNCERTAIN CREATE Recovery (2026-09-09, inactive)

- Additive nullable CalendarOperation.readbackNotBefore via 20260909190000_add_calendar_readback_deadline; no backfill. Null rows retain persisted updatedAt + 10-second grace. Executor/eight-second write deadline unchanged. First admitted UNCERTAIN review persists the pre-existing read boundary; admission never shortens or restarts it. New field remains absent from public/review-state DTOs.
- CalendarUncertainRecoveryService.recover({operationId, expectedUpdatedAt, acknowledgeReadback}) is inactive/internal. Trusted user/tenant context, normalized owner/admin, UUID, canonical exact reviewed timestamp and true acknowledgment required. Only current UNCERTAIN CREATE/unfinished state with finite elapsed read boundary can be admitted. Client tenant/actor/deadline/target/evidence ignored; future RequestAuthGuard/TenantGuard required.
- Exact-version admission updates only updatedAt/readbackNotBefore and atomically writes USER appointment.uncertain_create_readback_requested. Metadata: jobId, reasonCode:UNCERTAIN_CREATE_REVIEWED, acknowledged:true, reviewedUpdatedAt, admittedUpdatedAt, readbackNotBefore. Job/status/event/window/claimed version/unfinished hold preserved; request audit is not completion.
- Acknowledged admission passes its exact server version to reconciliation. Shared persisted/fallback deadline is checked again before job/provider access; clock rollback returns pending without read. Existing evidence/job/future-window/CAS rules remain. On later unavailable read, persisted deadline renews the existing read-failure backoff; admission never renews it.
- Audit failure rolls back. Unknown admission acknowledgment returns bounded 503 and never reads/retries. Fresh explicit review after refresh can recover without resetting the original deadline. Same-version admission is single; newer explicit reviews can supersede in-flight reads with one finalization/intent. Version ownership is not exclusive read lease. Internal status only, no public receipt/automatic takeover/writer/clear.
- Evidence 1e389842494a730e21568d885b4db280a5fd0e44: 42 new cases/887 total/79 focused, real exact-boundary and future-deadline refusal, clock rollback, deadline-preserving lost acknowledgment/fresh-service recovery, backoff, audit rollback and ownership races; 16 local migrations/11 prior crashes, UI/browser gates and four clean audits. No new process-crash or Firebase/HTTP/provider acceptance. Evidence: backend readiness-report.md and uncertain-create-recovery-summary.json.
- Migration applied only to disposable local fixtures; release migration/order needs separate approval. Forward-clock/cross-host skew and delayed provider completion remain assumptions, not solved by this change. Readiness/request-audit visibility, protected review API/UI, customer/payment handoff, legacy repair and acceptance remain gated. No activation/production action.

## APP-013 Reviewed APPLIED CREATE Recovery (2026-09-09, inactive)

- CalendarAppliedRecoveryService.recover({operationId, expectedUpdatedAt, acknowledgeReadback}) is inactive/internal. Existing trusted user/tenant context and normalized owner/admin role precede queries; UUID, exact canonical timestamp and explicit true acknowledgment are required. Future invocation requires RequestAuthGuard/TenantGuard; no submitted tenant/actor/target/evidence authority or new route/UI.
- Only tenant-bound current APPLIED CREATE with finishedAt null is admitted. Conditional exact-version update advances only journal updatedAt and atomically creates USER appointment.applied_create_readback_requested. Audit metadata: jobId, fixed APPLIED_CREATE_REVIEWED reasonCode, acknowledged:true, reviewedUpdatedAt, admittedUpdatedAt. Job/status/target/window/claimed version/unfinished hold remain unchanged. Audit means request, not completion.
- Only acknowledged admission invokes existing reconciliation with server-derived tenant/operation/admitted expectedUpdatedAt. Optional reconciler version precondition refuses stale state before job/Calendar reads; existing callers unchanged. PENDING/UNCERTAIN/held/terminal/unsupported work is not admitted, and existing UNCERTAIN grace is not bypassed. Existing matching-evidence and job/journal finalization CAS remain authoritative; no Calendar writer or message processing.
- Admission audit failure rolls back; unknown admission acknowledgment is fixed 503 with no read or retry. After admission, stale entry/exception/unknown result is fixed refresh-required 503. Result allowlist is internal status only: finalized/already_finalized/pending/needs_review, not public booking receipt. No compensation/rearm/clear or automatic repeat.
- Version ownership is not an exclusive provider-read lease: a newly refreshed explicit review can supersede an in-flight read. Same-version concurrency admits once; different explicit versions may each record a request, but finalization CAS prevents duplicate confirmation/intent. Lost admission acknowledgment leaves APPLIED/new version plus request audit; only a fresh explicit review may proceed. Unavailable/unverified evidence retains UNCERTAIN/NEEDS_REVIEW.
- Evidence 52e3e25fbe6749a694d78f29e8af2f7b361c0360: 35 new unit cases/845 total/70 focused, real audited read-back and concurrency, rollback/lost acknowledgment, fresh-service explicit recovery, pre-read newer hold and in-flight superseding-review races; 15 migrations/11 prior crashes, UI/browser gates and four clean audits. No new process-crash/Firebase/HTTP/provider acceptance. Review commands: backend readiness-report.md and applied-create-recovery-summary.json.
- UNCERTAIN ownership/persisted grace, request-audit visibility, protected review API/UI, customer/payment handoff, post-read/provider/payment/clock risks, legacy repair/retention and acceptance remain gated. No activation or production action.

## APP-013 Privacy-Safe Calendar Review State (2026-09-09, inactive)

- CalendarReviewStateService.listForJob({jobId}) and read({operationId}) are internal and inactive. Existing trusted user/tenant identity plus normalized owner/admin role precede all queries; references must be UUIDs. Future invocation requires RequestAuthGuard/TenantGuard. No submitted tenant/actor authority, route, UI, worker or new authentication mechanism.
- Per-job history selects at most 101 rows ordered createdAt DESC then id DESC, returns at most 100 items plus hasMore and snapshotOnly:true. No pagination/tenant-wide inventory. Exact composite tenant/operation refresh is independent of the history cap. Missing/cross-tenant detail is 404; unknown/cross-tenant job history is empty. Empty history is not proof of no legacy/provider work.
- Database select allowlist: id, jobId, action, status, createdAt, updatedAt, finishedAt. Explicit DTO: snapshotOnly:true, operationId, jobId, action, status, canonical ISO createdAt/updatedAt, nullable ISO finishedAt, pendingHoldReviewCandidate. No private target/event/window/text, claimed job version, tenant/related customer/payment/policy record or token is loaded or serialized.
- pendingHoldReviewCandidate means only observed CREATE/PENDING/unfinished; it is not authority, orphan detection, provider truth or booking confirmation. Caller must separately acknowledge and invoke the existing exact-version hold; any later execution/version change can invalidate the snapshot. All other actions/statuses have a false hint and retain historical metadata. Reads are uncached, have no writes/audit/provider/recovery effects, and return fixed refresh-required 503 on unknown query/projection failure.
- Evidence 880658a68a8d8078bb6c614abd21c9e35c04bd4f: 29 new unit cases/810 total; real 101-row cap/tie ordering/exact refresh, unchanged read snapshots, reviewed-hold refresh and committed-attempt stale-hold refusal; 15 migrations/11 prior crashes, UI/browser gates and four clean audits. Synthetic contexts/provider seams are not Firebase/HTTP/live-owner acceptance. Exact review commands: backend readiness-report.md and review-state-projection-summary.json.
- Point-in-time/capped history is not a global hold inventory, current Job receipt or recovery authorization. Attempted-operation ownership, protected review API/UI acceptance, customer/payment handoff, post-read/provider/payment/clock risks, legacy repair/retention and release remain separately gated.

## APP-013 Reviewed PENDING CREATE Containment (2026-09-09, inactive)

- CalendarPendingReviewService.hold is an unregistered internal owner/admin review action. Verified request context supplies tenant and actor; caller-provided identity fields are ignored. Acknowledgment must be true, operation ID a UUID, and reviewed updatedAt an exact canonical timestamp. Future invocation requires existing RequestAuthGuard/TenantGuard; no authenticated route or UI is introduced.
- Only exact current tenant-bound PENDING CREATE/unfinished version may move to NEEDS_REVIEW. Conditional status/version competes with executor ownership: hold-first blocks its attempt, executor-first refuses the stale hold. No timeout/abandonment inference; review can intentionally stop an unattempted operation even when a request is still preparing to execute it.
- Only journal status/updatedAt and one USER appointment.pending_create_held audit change atomically. Job, claimed version, saved event/window and unfinished uniqueness lock remain. Metadata: jobId, fixed PENDING_CREATE_REVIEWED reasonCode, acknowledged:true, reviewedUpdatedAt; no provider/customer/payment payload. Audit failure rolls back; unknown acknowledgment returns fixed refresh-required 503 without retry. Stale/repeated/attempted/terminal/unsupported work is 409; no clear/rearm/reinsert.
- Evidence 91aae55f7b7d0bda9344ee50a76cb4d46583614b: 27 new unit cases/781 total; real context-role/tenant/ack/version/action/status proof, concurrent single audit, audit rollback/lost-commit acknowledgment, both executor race orders and fresh stopped-executor refusal. 15 migrations/11 prior crashes, five unchanged browser regressions/four clean audits pass. Auth/provider seams are synthetic, not Firebase/HTTP/live-owner acceptance.
- Containment is not provider-absence proof, repair, restart execution, terminal resolution or release authority. Service remains unregistered/unrouted/unscheduled. Review-state projection, attempted-operation recovery ownership, customer handoff, provider/payment/clock races, legacy repair/retention and acceptance remain open. Exact evidence: backend readiness-report.md and pending-create-review-summary.json.

## APP-013 Guarded CREATE Fresh Receipt (2026-09-09, inactive)

- The inactive journaled booking service returns the existing appointment_confirmed/job/appointment/managementToken shape only after a fresh signed tenant/job/session-scoped receipt read. Exact signed window, nonblank server-expected event ID, ACCEPTED/undeleted job and no unfinished journal are required. New execution also requires the exact tenant-bound FINALIZED CREATE journal, finished timestamp and matching saved event/window; settled replay instead matches its observed job version/event.
- Executor finalized/already_finalized is no longer a sufficient response. Preflight replay data/token is discarded and read again. Pending, review-needed, unknown outcomes or failed receipt reads become fixed office-review 503, never a success-shaped response or stale token fallback. Preflight/claim refusals remain bounded. This changes only the unregistered internal path, not an active endpoint.
- Receipt reading has no provider, availability, mutation, finalization, audit, notification, payment or recovery side effect. Existing mapped JobRecord/appointment/token fields are retained; no new journal/policy/payment payload is exposed. This proves current local settlement at the query snapshot, not external Calendar freshness or a lock against subsequent changes.
- Evidence 10d64d1fc8cb7844ee5188e2d3126004df888a7c: 12 added unit cases/754 total, real canonical receipt/replay/private token checks, seven post-finalization job/journal changes and one replay-version race refusing stale output while retaining winners/committed intent/audit, plus independent authority/proof refusals. 15 migrations/11 prior crashes, five synthetic browser suites and four clean audits pass; zero real provider calls.
- No module/route/worker activation, provider configuration or payment-policy change. Recovery/office-review ownership and PENDING restart handling, customer payment handoff, post-claim/provider/clock risks, retention/legacy repair and acceptance remain open. Exact evidence: backend readiness-report.md and guarded-create-receipt-summary.json.

## APP-013 Guarded CREATE Composition (2026-09-09, earlier/inactive)

- New internal JournaledAppointmentBookingService accepts the existing signed booking input and calls the exact shared SchedulingService preparation path used by legacy confirmation. Tenant/job/session/signed-slot, enabled/lifecycle/journal/service/payment and availability guards precede reservation. Preparation includes private canonical data, is not serialized by any route and is not durable authority.
- Canonical job/version/window/label plus server Calendar/time-zone configuration feed CREATE journal reserve; no caller-supplied operation ID/payment assertion/Calendar target is consumed. Journal canonical payment/version checks remain independent. Only an acknowledged new operation reaches the one-shot executor.
- Lost reservation acknowledgment stops with fixed office-review 503; no reserve retry, inferred-ID lookup, legacy fallback, compensation or insert occurs. Pending/review/execution error retains the durable reservation; customer replay cannot take over existing unfinished work. PENDING restart and recovery/office-review ownership remain separate activation prerequisites.
- Internal statuses finalized/already_confirmed/pending/needs_review are not a public receipt contract. Finalized means executor read-back finalization or historical receipt; replay is the existing settled admission snapshot. No public claim of current Calendar state or new message/operations-notification processing is added.
- Evidence a092344f816a114333c12911d6e5da331100384e: 14 new unit cases/742 total; real composed signed-request success/replay, thrown insert acknowledgment with read-back, unavailable/absent holds, lost reservation acknowledgment, payment change and concurrent one-attempt/intent/audit. 15 local migrations/11 prior process crashes, five synthetic browser suites and four clean audits pass. No provider calls.
- New service remains unregistered/unrouted/unscheduled; live legacy confirmation uses shared admission only. Public-receipt mapping, customer handoff, explicit recovery/office-review ownership, post-claim/provider/clock risks, retention/legacy repair and acceptance remain open. No activation or release authority. Exact commands: backend readiness-report.md and guarded-create-composition-summary.json.

## APP-013 Journal CREATE Payment Admission (2026-09-09, inactive)

- The internal journal transaction now re-evaluates canonical shared payment policy for CREATE from the tenant/job/undeleted/exact-version snapshot and related payment ID/status/updatedAt. Locked states refuse before job/journal writes. Caller assertions and browser returns are not authorization; upstream request/slot/availability/payment guards remain mandatory.
- Successful-payment admission adds a payment ID/tenant/SUCCEEDED/version relation predicate to the job claim. No-requirement/approved-exception decisions retain the job-version guard. This is statement-snapshot protection only; no payment lock, post-claim revocation handling, amount validation or payment-provider mutation is added. Existing shared default/exception semantics are unchanged.
- RESCHEDULE/CANCEL payment behavior is unchanged. No payment details are persisted in the journal. Job claim and journal insert remain atomic, and insert failure rolls both back without changing payment rows. Repeat reserve is refused, not a new operation or a success receipt.
- Evidence bb8859431fbb90525940fe41cc6278d6d659995c: 17 new unit cases/728 total; ten real unpaid refusals, three allowed/repeat-refusal cases, four committed payment/policy races, paid insertion rollback; 15 local migrations/11 prior crashes, five synthetic browser suites and four clean audits. Fixture setup alone mutates fictional payment/policy rows; no real provider calls.
- Inactive/unregistered service only. Guarded CREATE integration and explicit execution/recovery/office-review ownership, customer handoff, post-claim/provider/clock risks, legacy repair/retention and acceptance remain open. No activation, migration outside the disposable fixture or release. Exact commands: backend readiness-report.md and journal-payment-admission-summary.json.

## APP-013 Initial CREATE Payment Admission (2026-09-09)

- Before a new reservation through the existing signed initial-confirmation entry point, SchedulingService evaluates persisted job policy and related payment using the shared payment-gate reducer. Required unpaid states return fixed office-review 409 before Calendar availability or writes. Tenant/job/session authority, unfinished-state/lifecycle/service/slot validation remain first.
- Existing finalized same-window replay stays read-only and is not retroactively blocked or charged. NOT_REQUIRED and existing approved manual-exception semantics remain compatible; this changes enforcement location, not amounts, pricing, exception/refund policy or payment-provider behavior.
- When SUCCEEDED is the basis for admission, reservation update requires observed payment ID/tenant/status/updatedAt plus existing job-version/unreserved/journal conditions. Committed refund/version/replacement before the statement snapshot prevents reservation. No runtime payment write occurs; later concurrent payment changes are not globally serialized.
- Evidence: 303765149af178082146b386e30c7faa9e630b92; eight new unit cases/711 total, ten real unpaid refusals, three allowed/replay paths, three committed-payment races with exact preservation and tenant/session checks. All 15 migrations/11 prior crashes, unchanged UI/browser gates and four clean audits pass. Fixture-only payment mutations, zero real provider calls.
- No journal integration/worker activation or checkout UI is added. Customer payment handoff acceptance, post-claim races, guarded CREATE integration and legacy recovery remain open. Evidence: readiness-report.md and initial-booking-payment-summary.json.

## APP-013 CREATE Active-Attempt Coordination (Inactive)

- PENDING remains exclusively owned by the authorized executor and cannot be read, expired or held by reconciliation. The executor conditionally advances the exact journal/job claim to UNCERTAIN before the provider seam; only that winning caller may attempt the persisted CREATE ID.
- Fresh UNCERTAIN returns pending before job lookup, Calendar access or persistence until ten seconds after the persisted attempt timestamp. The executor passes an absolute attemptDeadline at that same timestamp plus eight seconds; database claim/lookup latency consumes this budget. At expiry the executor conditionally holds without insertion. The Google creator rejects invalid/exhausted deadlines before credentials, uses only the remaining duration for AbortSignal and rechecks wall-clock expiry after credential/header loading before fetch. A delayed timer alone cannot authorize a late POST; client abort is not proof of provider-side cancellation.
- When the adapter exits, the executor conditionally advances UNCERTAIN to APPLIED before read-back. APPLIED means the client attempt is quiescent and recovery may read; it is not proof that the event exists or that Calendar accepted the insert. Matching identity/window/version evidence remains mandatory.
- Unknown APPLIED-write acknowledgment reloads current state. A crash before handoff leaves UNCERTAIN; after grace, read-only reconciliation may inspect the saved target and finalize or hold it. No path retries CREATE, generates a replacement event ID, rearms UNCERTAIN, clears the reservation or treats absence as permission to insert.
- The ten-second grace is coupled to the reviewed eight-second creator bound. Changing the adapter or either constant requires re-review of active-reader concurrency, delayed authentication, process-crash and provider-uncertainty proof before activation. This is not a retry lease, eventual-consistency guarantee, distributed Calendar/PostgreSQL transaction or global scheduling lock.
- These services remain unregistered, unrouted and unscheduled. Authorized CREATE integration must preserve tenant/auth/payment/availability guards and explicit executor/recovery/office-review ownership; no standalone recovery activation is permitted by this contract.

## APP-013 CREATE Persisted-Deadline Safeguard (Inactive, 2026-09-09)

- Backend `3238c40ac959832c9d9bb808860bf8520c404f47` corrects the former adapter-relative timeout origin. No timing constants, schema, public API, module registration or live scheduling switch changed. The deadline is private internal input, absent from provider JSON and public output.
- Eleven new unit cases (703 total) and two clock-advanced real PostgreSQL commit/lookup cases pass; expired work retains the claimed job, event identity and unfinished hold without creator/reconciler/audit/intent work. Existing APPLIED handoff, 15 migrations/11 prior process crashes, five browser suites and four clean audits pass.
- This is not a distributed fence or provider absence guarantee. Clock skew/suspension, post-dispatch processing, authorized integration and explicit recovery/office-review/retention policy still need review before activation. Evidence: backend readiness-report.md and create-absolute-deadline-summary.json.

## APP-013 CREATE Calendar Read-Back Reconciliation (Inactive)

- Owner reviewed journal foundation and approved continuation. Narrow `CalendarEventReader` and Google GET-only implementation feed `CalendarCreateReconciliationService`; neither is registered, scheduled or routed. No Calendar write or public API is added. All provider observations in acceptance tests are synthetic.
- Reconciliation looks up CREATE operation by composite tenant/operation identity, then requires the exact current undeleted ACCEPTED local reservation/version/window/label with no Calendar reference. FINALIZED returns a historical `already_finalized` receipt, not a claim of current Calendar state. ABORTED/NEEDS_REVIEW are not rearmed; unsupported actions fail closed.
- Matching evidence requires saved event ID, private tenant/job/`signmonsCalendarOperationId` markers, confirmed single blocking timed event, nonempty bounded ETag and exact start/end instants. Offset-free/all-day/recurring/nonblocking/nonstandard/mismatched events are rejected. Arrival window must not have begun; this is rechecked inside finalization. Existing unjournaled/legacy events cannot be adopted.
- Journal FINALIZED/finishedAt/version, job Calendar reference/version, canonical confirmation SMS intent and `appointment.initial_confirmed` system audit commit atomically. Audit actor SYSTEM_AI/`calendar-reconciliation` distinguishes recovery from customer action; metadata contains journal/intent IDs, fixed evidence code and ETag SHA-256 hash only. No immediate enqueue/send/notifier runs.
- Provider GET is encoded to the saved Calendar/event target, uses read-only scope, redirects fail and the HTTP call has an eight-second timeout. Only allowlisted identity/time/version fields escape the adapter. 404/410 mean unverified, not safe absence; other HTTP/auth/transport/JSON failures mean unavailable. No raw errors, payloads or credentials are logged/returned.
- Missing/conflicting/past-window evidence or changed local claim is NEEDS_REVIEW; unavailable provider/persistence outcomes are UNCERTAIN/pending. Holds retain the unfinished-job uniqueness lock. Conditional original journal status/version blocks late reads/failures from replacing newer completion/review decisions. Commit acknowledgment loss re-reads the receipt; failed writes roll back all four records. A later manual Calendar edit can still diverge after the observation; no distributed atomicity claim.
- Local proof includes three new process exits after synthetic read, before finalization commit and after acknowledged commit, in addition to six reservation crash cases. Nine total crashes, 15 existing local migrations, real rollback/concurrency/late-read/ack-loss checks and zero provider calls passed. Full commands and limitations are in backend APP-013 evidence.
- Activation remains prohibited until journal-aware customer/dispatch/message pending guards and guarded CREATE writer (saved ID plus operation marker), bounded worker ownership/retry policy, review controls and retention policy are reviewed. Reschedule/cancel reconciliation, historical repair, dependency remediation and live acceptance remain open; prior journal migration and any provider configuration/release require separate approval.

## APP-013 Calendar Operation Journal Foundation (Inactive)

- Owner approved the Calendar reconciliation/crash-resilience recommendation on 2026-09-08. This checkpoint supplies persistence and local fault proof only; no API, worker, provider adapter or SchedulingModule consumer is activated.
- `CalendarOperationJournalService.reserve` atomically creates a PENDING journal and conditionally claims CREATE/RESCHEDULE/CANCEL local state. It requires exact current tenant/job version, undeleted compatible lifecycle and observed window/event; versions advance monotonically. CREATE accepts only an unreserved CREATED job; RESCHEDULE/CANCEL require ACCEPTED with a complete ordered window and event ID. Upstream auth/payment/signed-slot/availability checks remain mandatory before eventual integration.
- Each record stores trusted server Calendar ID/time zone, stable generated 32-hex CREATE event ID or the existing target, previous status/event/window/label, desired window/label, expected/claimed job timestamps and creation/update times. A cancellation retains the target even after its local claim clears it. Calendar identifiers and scheduling text remain private server-side; no public serialization, raw provider payload, management credential or message body is introduced.
- Migration `20260908180000_add_calendar_operation_journal` adds composite tenant/job foreign keys and SQL checks for action snapshots, ordered windows/versions and terminal status/time agreement. The partial unique index on tenant/job where finishedAt is null blocks multiple unfinished operations, including UNCERTAIN and NEEDS_REVIEW. Status values are PENDING, UNCERTAIN, APPLIED, NEEDS_REVIEW, FINALIZED and ABORTED; this service only creates PENDING. No terminal transition or force-unlock is offered.
- Journal insertion and local claim commit together or neither commits. A journal means intended work, NOT Calendar success. No notification intent, successful-appointment audit, external request, automatic retry or rollback is performed. Hard-deleting a referenced job or tenant is restricted, including completed records; approved archival/privacy deletion policy is a prerequisite before activation.
- Local tests exercise all 15 migrations and six process exits: before/after commit for each action. They prove local atomicity and persisted restart evidence, not provider-side recovery. Existing scheduling callers still bypass this inactive foundation, so prior Calendar ambiguity/pre-finalization risks are NOT closed.
- Next approved direction remains bounded APP-013 journal-aware integration/reconciliation: preserve request guards, persist external version/ownership evidence, read before retry, protect concurrent external writes, atomically finalize journal/job/audit/SMS intent, and surface unresolved cases for office review. No full Calendar/PostgreSQL atomicity, historical repair, live acceptance or production migration is claimed.

## APP-013 Transactional SMS Lifecycle Contract (Review Checkpoint)

- `POST /communications/sms/transactional` accepts a job UUID, one of four versioned template keys, and an idempotency key under verified owner/admin/dispatcher tenant context. Recipient and content are resolved server-side.
- Missing, cross-tenant and soft-deleted jobs return the same not-found response before rendering or queue access.
- Cancellation messages require stored `CANCELLED` job status. Other templates reject cancelled or completed jobs with HTTP 409.
- Confirmation/reschedule messages require a persisted calendar event and a complete, ordered service window. Technician-on-the-way messages require a current assignee and stored `EN_ROUTE` technician status. Unsupported state returns HTTP 409 before queue creation.
- After Calendar acknowledges initial insertion, database finalization conditionally matches the tenant/job ACCEPTED reservation and atomically persists the calendar reference, confirmation SMS intent and `appointment.initial_confirmed` customer audit containing intent linkage only. Queue/operations-notification/logging failure after that commit cannot undo booking. Cancellation/reschedule finalization is defined below; neither uses direct post-commit scheduling queue calls now.
- Failed/ambiguous finalization after acknowledged insertion retains the reservation for office review rather than deleting the calendar event or releasing the slot. Same-window retry without a stored reference cannot claim success or insert again; finalized replay does not capture a second intent. Closed/deleted requests cannot reopen through initial confirmation. Calendar/database atomicity and pre-finalization crash reconciliation remain unsolved; the existing pre-acknowledgment calendar-error rollback is unchanged and does not resolve unknown provider outcomes. An absent intent cannot be repaired from this screen.
- A changed technician `on_my_way` records a `SmsEnqueueIntent` inside the job/audit transaction. Intent-write failure prevents that transaction committing; post-commit queue/logging/provider failure cannot reverse committed status. No-op status replays create no new intent. Intent identity includes tenant/job/template plus canonical state hash; on-the-way hashes include `technicianStatusUpdatedAt` to distinguish departures.
- Immediate and scheduled intent processing remain gated by `smsDeliveryEnabled`. A conditional 60-second claim expires after crashes; retries reuse the existing canonical queue identity. Recovery rejects changed/deleted/incompatible snapshots as `STALE`, backs off policy/configuration/queue failures and stops as `FAILED` after five failures. `QUEUED` indicates acknowledged enqueue, not delivery. Earlier on-the-way hashes without the departure timestamp fail closed; appointment hashes are unchanged.
- Cancellation retains a pre-Calendar local CANCELLED claim, now matching original tenant/job/version, undeleted state and calendar/window. No cancellation intent is captured until external deletion acknowledgment. Finalization conditionally matches the claimed version and atomically advances the job version, records `APPOINTMENT_CANCELLED` intent and `appointment.customer_cancelled` CUSTOMER audit with only intent linkage. The explicit version advance is monotonic even within one clock millisecond. Changed/cross-tenant/deleted claims cannot finalize; intent/audit/commit failure rolls back those writes.
- After acknowledged Calendar deletion, finalization failure returns office-review-required and never restores an active appointment. Post-finalization worker, operations-notification or logging failure cannot reverse cancellation. A CANCELLED replay requires tenant-bound finalization audit; otherwise legacy/in-flight/crash-stranded records require office review. A finalized replay creates no new Calendar request/intent/audit. No historical backfill or repair UI is added.
- Calendar and the database remain non-atomic. The existing pre-acknowledgment compensation is retained but matches the exact claim version; it cannot overwrite a later finalized cancellation. An unknown deletion outcome or process loss before finalization still needs manual reconciliation, and errors do not promise the event remains scheduled. The customer view still reflects local status, not independent Calendar proof. Absent intents cannot be recovered by the notification center.
- Rescheduling claims the new local reservation only if original tenant/job/undeleted ACCEPTED status, calendar/window and exact version match. After Calendar PATCH acknowledgment, finalization matches the claimed version/window and atomically advances the version, records `APPOINTMENT_RESCHEDULED` intent and `appointment.customer_rescheduled` CUSTOMER audit. Existing `previousAppointmentLabel` and `appointmentLabel` are retained; `notificationIntentId` and `finalizedUpdatedAt` are additive audit metadata. All claim/finalization/compensation versions advance even within one clock millisecond.
- Same-window reschedule replay requires tenant/job audit matching exact current `updatedAt`; local dates alone do not prove completion. Pending/legacy/changed snapshots fail closed to office review, including unrelated edits that conservatively invalidate the proof. Finalized replay makes no new Calendar call/intent/audit. Finalization failure after acknowledged PATCH keeps the new local reservation and never rolls Calendar back; intent/audit writes roll back together. Later worker/operations-notification/logging failure cannot undo finalization.
- Reschedule pre-acknowledgment compensation still exists but matches the exact claimed version/window. Unknown Calendar outcomes, crashes before finalization and concurrency between independent external operations are not reconciled automatically; errors do not guarantee the original time remains. Local customer status is not independent Calendar verification. No global external-operation serialization, historical backfill or absent-intent recovery is included.
- Durable capture covers initial appointment finalization, post-Calendar cancellation/reschedule finalization and technician departures. Owner/admin retry of exhausted intents is defined below; this does not override suppression or replay a queued/dead-letter event. Intent recovery permits these four current templates only, validating the recorded state hash before queue insertion. Cross-system pre-finalization gaps remain explicit.
- Lifecycle queue identity is derived from the template key plus a SHA-256 digest of template-relevant canonical state. The durable queue key remains tenant-keyed and one-way; duplicate lifecycle execution reuses the same event.
- Transactional queue records retain the state digest. Immediately before provider access, the worker reloads the composite tenant/job record and verifies current lifecycle, recipient, tenant brand/timezone, schedule and relevant technician state against that digest. Missing, incompatible or changed state is dead-lettered before send; transactional records without verifiable state metadata fail closed.
- Send-time validation narrows but cannot eliminate the check-to-provider race; external delivery is not atomic with a later concurrent lifecycle mutation. Remaining automatic assignment, other technician, payment and dispatcher events stay APP-013 work.
- `GET /communications/sms/history` returns bounded tenant/job history without message bodies, recipient phones or provider identifiers. Existing BE-008 consent, quiet-hour, encryption, idempotency and delivery controls remain authoritative.
- `/app/notifications` reads history with `limit=100` and optional UUID job filter, plus separate enqueue-intent and capability reads. History status filters/counts apply only to loaded history, not tenant-wide totals. Sent is explicitly delivery-unconfirmed; failed/dead-letter entries require attention. This view cannot detect an absent intent; only the exhausted-intent recovery below is supported.
- Operator credentials stay in page memory; token/job changes and session clearing invalidate pending responses and clear records. Generic errors do not render raw server payloads. The server remains authoritative for tenant/role access; no developer-auth or provider mutation control is added to this screen.
- `GET /communications/sms/enqueue-intents` is read-only/no-store under the same owner/admin/dispatcher tenant boundary. It returns the latest 100 intent IDs, job IDs, template key, status, attempt count, bounded error code, next-attempt time, linked communication-event ID, creation time and `updatedAt` (additive retry-concurrency timestamp). It omits state hashes, recipients and content. The notification center consumes it with independent loading/error state; successful history survives intent-read failure and vice versa.
- Intent job/status filters operate locally within the latest 100 tenant records, not a server-side job query. Copy/counts label this subset; an empty result cannot establish complete notification coverage. Initial confirmation, reschedule, cancellation and technician departure intents exist; backfill/reconciliation remain absent. Pending may reflect disabled delivery, a claim or backoff; next-attempt time is not a promised send. QUEUED is acknowledgment, not delivery; STALE/FAILED are stopped for review. Token/job edits and session clearing invalidate all reads, including late capability responses.
- `GET /communications/sms/capabilities` is authenticated, tenant-bound, private/no-store and throttled at 30 requests per 60,000 ms. It returns only `{ "canRetryEnqueueIntent": boolean }`: owner/admin true, dispatcher false; other roles denied. It shares the POST role policy and is a UI hint, never authorization for a later write. Failed/missing/non-true responses keep controls unavailable; the UI does not decode claims or use developer headers.
- The UI offers review only for supported FAILED/five-attempt/unlinked intents with a canonical listed timestamp and verified capability. Review displays job/intent/template/version and requires a fixed reason choice plus an unchecked-by-default acknowledgment of possible later SMS. Cancellation sends nothing. One submission is allowed in flight; its reviewed snapshot is cleared immediately, and every outcome requires a new manual load before another review. A 15-second timeout, network/server or malformed-success response is uncertain: the server may have accepted. No automatic resubmission occurs. Token/job/session edits suppress late POST messages but do not undo a request accepted server-side. This screen cannot force STALE recovery, send directly or replay dead letters.
- `POST /communications/sms/enqueue-intents/:intentId/retry` is owner/admin only, private/no-store and throttled at 5 requests per 60,000 ms using the existing process-local tracker. It accepts only `acknowledgeRetry: true`, `reasonCode` (`CONFIGURATION_REVIEWED`, `CONSENT_POLICY_REVIEWED`, `TRANSIENT_FAILURE_REVIEWED`) and exact canonical UTC-millisecond `expectedUpdatedAt`; tenant/actor derive from verified claims. Returns 202 `{ "status": "pending" }`, not queued/sent/delivered.
- Retry eligibility: same-tenant FAILED intent at five failures, no acknowledged communication-event link, current reviewed timestamp, supported template and compatible unchanged canonical job digest. Missing/cross-tenant is 404; ineligible/state-changed/stale/concurrent/repeated submission is 409; malformed input/extra fields is 400. Conditional reset to PENDING/zero attempts/current due time and `communication.enqueue_intent_retry_requested` USER audit commit atomically. Audit records fixed reason/template codes, IDs, prior failure count, acknowledgment and reviewed timestamp; no free-text reason/message/recipient/state hash. Existing identity/digest are preserved.
- Retry only re-arms work; it never calls the queue or provider directly. Once enabled, the normal worker may subsequently send subject to current state, consent, quiet hours and identity controls. A review reason is not consent and cannot enable delivery. Each cycle retains the five-failure bound and needs another fresh owner/admin review to reset again. Stale intents cannot be forced; existing queue/dead-letter events are not replayed. Review is a snapshot, with worker/pre-send checks remaining authoritative for later mutations. Live retry use and acceptance remain separately approval-gated.
- Intent tenant/job and tenant/communication-event references are composite-FK enforced. Migration `20260908120000_add_sms_enqueue_intents` must precede deployment through a separately approved release; only disposable-local migration proof exists at this checkpoint.

## GOV-008 High-Ticket Domain Contracts (High-Level)

### TenantBrandProfile

Required fields:

- `tenantId`
- `greeting`
- `tonePreset`
- `forbiddenPhrases` (string[])
- `serviceFeeLanguage`
- `escalationLanguage`
- `closeoutLanguage`
- `updatedAt`

### BusinessRuleSet

Required fields:

- `tenantId`
- `version`
- `rules` (typed object)
- `status` (`draft` | `active`)
- `updatedBy`
- `updatedAt`

### DispatchPolicy

Required fields:

- `tenantId`
- `dispatchMode` (`manual` | `recommended` | `auto`)
- `serviceAreaRules`
- `skillRoutingRules`
- `afterHoursRules`
- `fallbackEscalationRules`

### SchedulingWindow

Required fields:

- `tenantId`
- `timezone`
- `businessHours`
- `afterHoursPolicy`
- `bufferMinutes`

### Appointment

Required fields:

- `appointmentId`
- `tenantId`
- `jobId`
- `scheduledStart`
- `scheduledEnd`
- `assignedTechnicianId` (nullable)
- `status`
- `calendarSyncStatus`

### CustomerProfile

Required fields:

- `customerId`
- `tenantId`
- `name`
- `primaryPhone`
- `addresses` (array)
- `consentFlags`
- `lastInteractionAt`

### RevenueEvent

Required fields:

- `eventId`
- `tenantId`
- `eventType`
- `eventTimestamp`
- `sourceFlow` (`voice` | `sms` | `chat` | `manual`)
- `jobId` (nullable)
- `leadId` (nullable)

### NotificationPolicy

Required fields:

- `tenantId`
- `eventType`
- `recipientType` (`owner` | `dispatcher` | `technician` | `customer`)
- `channels` (array of `sms` | `email` | `push`)
- `templateId`
- `retryPolicy`
- `quietHoursPolicy` (nullable)
- `updatedAt`

### PaymentPolicy

Required fields:

- `tenantId`
- `serviceFeeRequired` (boolean)
- `serviceFeeCents` (nullable)
- `depositRequired` (boolean)
- `depositPolicy` (typed object)
- `emergencyFeePolicy` (typed object)
- `paymentGateMode` (`fail_closed` | `manual_override`)
- `webhookValidationRequired` (boolean)
- `updatedAt`

## GOV-017 Subscription Commercial Contracts (Locked)

### PricingPlan

Required fields:

- `planId` (`starter` | `growth` | `pro` | `enterprise`)
- `publicMonthlyPriceCents`
- `publicAnnualMonthlyPriceCents` (nullable for enterprise)
- `fairUseCallCapacity` (nullable for enterprise; nonfinancial plan-suitability guide)
- `maxLocations` (nullable)
- `maxActiveVehicles` (nullable)
- `maxTechnicianSeats` (nullable)
- `status` (`active` | `legacy` | `draft`)
- `effectiveFrom`
- `effectiveTo` (nullable)

### SubscriptionEntitlement

Required fields:

- `tenantId`
- `planId`
- `billingMode` (`subscription_only` | `fixed_enterprise`)
- `monthlySubscriptionPriceCents`
- `annualSubscriptionPriceCents` (nullable)
- `featureEntitlements` (versioned typed object)
- `capacityEntitlements` (versioned typed object)
- `status` (`trial` | `active` | `past_due` | `paused` | `cancelled`)
- `effectiveFrom`
- `effectiveTo` (nullable)

Rules:

- No entitlement may define setup, per-call overage, booked-job, emergency-capture, revenue-share, or basic per-invoice Signmons fees.
- Every active paid-plan entitlement includes the basic Stripe payment-before-booking gate after the Signmons Money release gate. The gate is fail-closed whenever the tenant's governed payment policy requires a booking fee or deposit.
- Growth and higher entitlements may add advanced deposit/preauthorization rules, exception approvals, partial-payment policy, and payment recovery controls; they do not own exclusive access to the basic gate.
- Capacity is nonfinancial and cannot alter an invoice automatically.
- A plan change requires explicit tenant acceptance and a new effective entitlement version.

### UsageMetricEvent

Required fields:

- `usageMetricEventId`
- `tenantId`
- `eventType` (`ai_call_handled` | `sms_sent` | `sms_received` | `booking_confirmed` | `emergency_escalated` | `active_technician_observed` | `location_observed`)
- `sourceEventId`
- `jobId` (nullable)
- `occurredAt`
- `quantity`
- `excludedFromCapacity` (boolean)
- `reasonCode`

Rules:

- Usage metrics support operations, plan-suitability warnings, forecasting, and product analytics only.
- A usage metric carries no billable amount and cannot create a Signmons invoice line item.
- Duplicate, spam, silent, blocked, failed-test, and approved-test events must be excluded with an auditable reason code.

### SubscriptionInvoiceRule

Required fields:

- `tenantId`
- `planId`
- `invoiceCadence` (`monthly` | `custom`)
- `fixedSubscriptionPriceCents`
- `roundingMode` (`none` | `nearest_cent`)
- `trialPolicy` (`none` | `time_limited`)
- `creditPolicy` (typed object)
- `prorationPolicy` (typed object)
- `disputeWindowDays`
- `effectiveFrom`

### Contractor Customer Billing Contracts (Reserved for APP-020)

These contracts govern a tenant contractor billing its homeowner/business customer. They are separate from `SubscriptionInvoiceRule`, which governs Signmons billing the tenant.

`ServiceEstimate` required fields:

- `tenantId`, `estimateId`, `estimateNumber`, `customerId`, `propertyAddressId`, `jobId`
- `status` (`draft` | `sent` | `approved` | `declined` | `expired` | `converted` | `voided`)
- versioned line items, subtotal, tax, discount, total, currency, terms, and expiration
- customer approval identity/method/timestamp when approved
- created/updated/sent timestamps and audit source

`JobInvoice` required fields:

- `tenantId`, `invoiceId`, tenant-unique `invoiceNumber`, `customerId`, `jobId`, optional `estimateId`
- `status` (`draft` | `sent` | `partially_paid` | `paid` | `overdue` | `voided`)
- immutable issued line-item snapshot, subtotal, tax, discount, total, balance, currency, due date
- processor references only; no raw card data
- created/updated/issued/sent/paid timestamps and audit source

`CustomerPaymentAllocation` required fields:

- `tenantId`, `allocationId`, `invoiceId`, provider payment reference, amount, currency, status
- idempotency key, allocation timestamp, refund/credit references, and audit source

`CustomerReceipt` required fields:

- `tenantId`, `receiptId`, `invoiceId`, payment allocation references, paid amount, currency, issued timestamp
- immutable customer-facing receipt snapshot and delivery status

Rules:

- Estimate and invoice numbering is unique and sequential within the configured tenant policy; it never shares a sequence with Signmons SaaS invoices.
- Estimate approval, invoice issue, payment allocation, refund, credit, and void transitions are auditable and tenant-scoped.
- General-ledger posting, payroll, tax filing, and bank reconciliation remain outside these contracts and flow through approved accounting adapters.

## Commercial Verification Rules

- Signmons invoices use the fixed active `SubscriptionEntitlement` price only, subject to versioned trial, credit, proration, and applicable-tax policy.
- `UsageMetricEvent` records never contain a billable amount and never create an invoice line item.
- Plan-capacity warnings use deduplicated usage under `USAGE_METRICS_SPEC.md`; exclusions carry a reason code.
- A fixed-price plan change requires explicit tenant acceptance and a new effective entitlement version.
- Contractor booking fees, deposits, estimates, job invoices, and Stripe processor costs remain in the contractor-to-customer billing domain.
- Pricing pages and ROI calculators must not add setup, usage, booked-job, emergency-capture, revenue-share, or basic per-invoice Signmons fees.
