# BookNow pilot scorecard

## First assisted pilot decision

**January 2, 2027 · Hold the free Basic pilot and self-service launch.** Debynyhan Banks accepted [T30 and Sprint 10](TICKETS/APP-035.md#sprint-10--make-the-readiness-decision). The [G02 read comparison](TICKETS/APP-035.md#g02--align-booknow-and-dispatch-openings) is accepted. The [local confirmation](TICKETS/APP-035.md#g02--confirm-the-offered-time) is accepted. The [G03 preparation](TICKETS/APP-035.md#g03--verify-the-test-calendar-selection) is accepted locally. Debynyhan Banks designated Eternity as the first pilot. Calendar names could not be inspected. Test calendar availability remains unknown. T28 kept a booking and an approved request separate. T29 restored one office’s calendar under pause. Both used fictional offices and simulated calendars.

| Decision | What would change it |
| --- | --- |
| One assisted HVAC office, one crew · Hold | The [local G02 comparison](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/82109178c70f78a62da417591696596388da9f59/evidence/APP-035/g02.md) matched the 9:30 a.m. diagnostic and protected crew travel until 11. [Confirmation](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/545df8bf3a2d684ea235fb3bad874451a4032f48/evidence/APP-035/g02-confirm.md) produced one local booking, job and sample event under contention and recovered the receipt after a lost reply. The sample event shares the booking transaction. The [G03 check](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/aa712686add78fafd22f79da3062ff63dceef544/evidence/APP-035/g03.md) rejected a foreign office and a changed selection using synthetic replies. Google access remains unverified. For [instant booking](TICKETS/APP-035.md#per-service-booking-rules), Integration and QA need an authorized test showing that only the intended office controls the calendar. Independently match one BookNow visit, dispatch job and Google event through a lost reply. Verify cancellation before reopening the time. The office must approve its terms. The pilot owner must check the evidence below and separately authorize real use. |
| Self-service and expansion · Hold | Integration must demonstrate that two separately authorized businesses can reconnect and recover without affecting each other. Operations must verify hosted access, support and rollback. Research needs consented [usability observations](#proposed-usability-round). Expansion to five businesses needs separate approval. |

**Measures remain blank.** Proposed targets are 4/5 homeowners booking unaided and explaining the terms, 5/5 offices reconciling the visit and 4/5 contractors completing setup and a matched test booking unaided within ten minutes. Stop on any duplicate, false confirmation, wrong amount, lost capacity or exposure across businesses. No participant or pilot results establish a pass. Agree on volume and follow-up before measuring [kept visits per 100 eligible starts](#proposed-live-pilot).

**Separate decisions.** [Google partner preparation](#google-qualification-progress) has 0/5 verified merchant examples and no submission. Paid limits remain open. At [100 bookings per month](#proposed-messaging-cost-checks), the model projects 54.6% gross margin on annual Basic, below the 60% minimum. Actual paid margins remain unknown. Keep deposits and billing deferred until after a verified live pilot launch.

### Evidence for the first office

**Baseline.** [T18](TICKETS/APP-035.md#sprint-6--review-pilot-readiness) assessed one free Basic pilot. The owner accepted Sprint 6 and the subsequent local shared pause repair. No real customer details, invitations, messages, appointments, public links or charges are authorized. [Planner](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Sprint-Planner.xlsx) Work rows 24 and 36 track assessments. The separate G06 pilot decision remains open.

**Why hold.** The [shared pause repair](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/659c20f9fafb795940b90572f2026f4b7447bf49/evidence/APP-035/shared-pause.md) closed the local T18 gap. One fictional office now blocks both paths after restart. A hosted pause, recovery, alert delivery and handoff to a responder are still unverified. [Before the repair](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/1e163313eafdc29859d48702fe4cf213c679006f/evidence/APP-035/t18-operations.md) · [Connection findings](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/1e163313eafdc29859d48702fe4cf213c679006f/evidence/APP-035/t18-connections.md).

| Check | Evidence at review | Who can clear the gap and how |
| --- | --- | --- |
| Monitoring | A mismatched job stopped both views of that visit. We confirmed the error response to the caller. [T29](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/8bad40382c53a1b3e7967a3ab76849337f845dc7/evidence/APP-035/t29.md) showed a local alert for a wrong default, a missed reply and a simulated backup acknowledgment. No background detection or hosted receipt. | Operations demonstrates a privacy-safe alert for a mismatch, missed callback or failed notice, acknowledgment by the assigned responder and escalation if unanswered. |
| Rollback and pause | The earlier stopped copy restored four views. The [shared control](DATA_CONTRACTS.md#booknow-shared-pause) blocked both old confirmations through restart. Each needed fresh agreement after resume. Existing visits stayed manageable. T29 restored Cedar’s selection under pause. One read recovered a lost reply. Maple stayed open. | Engineering and operations must demonstrate the same scope on the hosted business, recover a compatible stopped copy, and reconcile real job and calendar outcomes before reopening. |
| Support contact | The [assisted setup plan](BOOKNOW_CONTRACTOR_SETUP.md#owner-led-professional-setup) assigns onboarding. The sample callback contact is fictional. T29 rehearsed the handoff on one device. No real responder or escalation channel has been verified. | Signmons and the office identify a reachable support owner, coverage hours, escalation route and callback target. Verify a handoff and record the result without personal details. |
| Calendar | [T19](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/fd0f1b66233344430402411049d49bbb0095da2c/evidence/APP-035/t19.md) verified a company-specific test calendar, refusal of a foreign selection and the original event after a change. [T20](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/2480ebc840efb5528df660ac8ebb6c3c9a82b18a/evidence/APP-035/t20.md) verified a simulated disconnect, continued requests and explicit recovery under a separate office pause. [T21](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/32bd7b90544020ef0cf85ac169b41aa788240015/evidence/APP-035/t21.md) verified separate bookings, calendar destinations and unsent notices for two local businesses offering the same service. The connected scheduler still uses one configured calendar. No independent external event receipt. | Integration and QA verify approved business, crew and calendar access, refusal for another company, provider conflict handling in an authorized test, one matching event after a lost reply and verified cancellation. |
| Messaging | The code is shown on screen. Reminder rows simulate delivery. The backend email eligibility check has no positive path. | Messaging and the policy owner establish consent authority and expiry, then verify authorized code delivery, separate email permission, confirmations, changes, reminders, opt-out, failure recovery and actual costs. |
| Approved terms | The sample offers have explicit terms. The $99, $125 and $129 fees have no merchant sign-off. | The contractor approves the exact service versions, coverage, rules, fee, payment timing, exclusions, cancellation terms and callback promises. QA checks what customers see and what the office records. |
| Pilot permissions | Eternity is the designated pilot. The owner authorized a calendar name check only. Enrollment, hosted isolation and pilot activation remain unverified. | The pilot owner documents one willing business, roles, data handling, observation period and stop criteria. Verify hosted isolation and obtain the applicable permissions for contact, data, provider use and actual scheduling before any such step. |

**Local result.** The prior direct diagnostic and approved tune-up each returned 409 PAUSED with no new visit, job or calendar event. Unscheduled requests and existing visits survived. A changed service and unverified capacity remained unavailable. The owner accepted the [shared pause repair](TICKETS/APP-035.md#sprint-6--shared-booking-pause).

**Sprint 7.** [T19](TICKETS/APP-035.md#sprint-7--bind-each-calendar) is accepted. [T20](TICKETS/APP-035.md#sprint-7--recover-a-disconnect) is accepted. [T21](TICKETS/APP-035.md#sprint-7--compare-two-businesses) and Sprint 7 are accepted.

**Sprint 8.** [T22](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/c20b97bf96f13d250f8ff3e5b6615ca34b022bf1/evidence/APP-035/t22.md) recovered one rescheduled local visit and one active sample email reminder after a missing browser reply. T22 is accepted. [T23](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/9c6cd12bd09730f3b27aa75ca8298c4cbfe4d729/evidence/APP-035/t23.md) held the original job and stopped the sample reminder on a simulated time edit or deletion. T23 is accepted. [T24](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/3a709b1d5c979338a15c6bbcaa52106ef1c3ce3c/evidence/APP-035/t24.md) kept one local visit through competing changes and stopped reminders on cancellation. T24 and Sprint 8 are accepted.

**Sprint 9.** [T25](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/94f13290b446e137eef5c1d8ccf079a02f740984/evidence/APP-035/t25.md) resumed an unfinished service and matched a private booking to the office after restart. T25 is accepted. [T26](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/0a1bf639734323fabe15b2d230e77dc08cec8c84/evidence/APP-035/t26.md) rehearsed the three proposed tasks with fictional data. T26 is accepted. [T27](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/20a1ab1a5951ddfcf06ebdd6c56660f86824fa0f/evidence/APP-035/t27.md) kept keyboard focus and fee corrections visible at 400% zoom and verified a delayed receipt after midnight. T27 and Sprint 9 are accepted.

**Sprint 10.** [T28](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/d928d73bd58a4147596b1b8bea8b276f985ec866/evidence/APP-035/t28.md) kept an approved request unscheduled through a simulated calendar reconnection while the other office moved and canceled one booking. T28 is accepted. [T29](TICKETS/APP-035.md#sprint-10--rehearse-operational-failures) preserved both offices during a local calendar recovery. T29 is accepted. The ten-minute usability target remains unmeasured. Live calendar recovery, hosted company separation and delivery remain unverified. G06 stays open.

**Scope choices.** A pay-at-visit service needs explicit merchant approval. A service set to office review accepts an unscheduled request and reserves no time. Even request-only use needs authorized intake, phone verification, email permission, a responsible office and a realistic reply window. Never switch rules automatically. Keep deposit-required services unavailable. [Plus appointment texts](BOOKNOW_MESSAGING_LIMITS.md#basic-first-and-managed-messaging) stay off.

## Recorded decisions

The approved design requires [phone verification for each service rule](TICKETS/APP-035.md#per-service-booking-rules). [BookNow will store bookings](TICKETS/APP-035.md#calendar-decision-and-implementation-estimate) and use Google Calendar for instant scheduling.

**Sprints 1 and 2.** On January 1, 2027, the owner accepted the [local preview](GLOBAL_EXECUTION_POINTER.md#global-execution-pointer) and [Sprint 1](TICKETS/APP-035.md#sprint-1-review). The sample request reserved no time. [Sprint 2](TICKETS/APP-035.md#sprint-2--business-setup) adds a private service preview and versioned terms for a fictional office. [T06.1](TICKETS/APP-035.md#sprint-21-trade-templates) adds local template choices for one offer across 11 sample trades. [T06.2](DATA_CONTRACTS.md#booknow-multiple-services) adds multiple offers with separate pricing and approvals. The owner approved T06.2. [T06.3](DATA_CONTRACTS.md#booknow-intake-and-estimate-visits) adds optional questions and estimate requests to the preview. Three of three extension checks have local evidence.

**Sprints 3 and 4.** The owner reviewed the prior handoff and opened Sprint 3. [T07](DATA_CONTRACTS.md#booknow-service-eligibility) checks sample service eligibility. [T08](DATA_CONTRACTS.md#booknow-sample-openings) calculates one Tuesday opening against a synthetic crew schedule. [T09](DATA_CONTRACTS.md#booknow-shared-capacity) verifies two competing claims and office controls in a local sample. [T10](DATA_CONTRACTS.md#booknow-test-visit) matched a fictional booking, job and calendar entry across retry and restart. [T11](DATA_CONTRACTS.md#booknow-calendar-recovery) checks independent local calendar writes and retains unresolved holds. [T12](DATA_CONTRACTS.md#booknow-cancellation) verified local cancellation, availability and replacement protection. The owner accepted Sprint 4.

**Sprints 5 and 6.** [T13](DATA_CONTRACTS.md#booknow-contact-check) tested a fictional phone check and a separate reminder decision. The owner accepted T13. [T14](DATA_CONTRACTS.md#booknow-request-inbox) verified two assigned approvals, zero held slots and one agreed test booking after a crew recheck. The owner accepted T14. [T15](DATA_CONTRACTS.md#booknow-visit-reminders) verified preference changes, opt-outs, old reminder suppression and follow-up without canceling a fictional booking. The owner accepted Sprint 5. [T16](DATA_CONTRACTS.md#booknow-office-day) verified one local office day, booking controls and a matching homeowner reference. The owner accepted T16. [T17](DATA_CONTRACTS.md#booknow-complete-path) verified both local booking paths through retries and cancellation. The owner accepted T17. T18 recorded a [hold on real use](#first-assisted-pilot-decision). The owner accepted Sprint 6 and the local pause repair. Live phone access, reminder delivery and booking integrity remain unverified. External work is on hold and release is disabled. No live pilot or study results are recorded.

**January 1, 2027 · Pricing decision.** The owner approved the [BookNow subscription terms](PRICING_AND_FEES_POLICY.md#booknow-subscription-terms) for post-pilot planning. Monthly, six-month and annual options have separate prices. The [decision](TICKETS/APP-035.md#booknow-subscription-terms) keeps the pilot free. Booking and messaging limits await evidence. No paid offer is active.

**January 1, 2027 · [Basic first](BOOKNOW_MESSAGING_LIMITS.md#basic-first-and-managed-messaging).** Plan a Basic pilot with separate verification codes and email updates. Record actual permissions, delivery, failures and costs before relying on these channels. Prepare Plus texting in parallel. Keep appointment texts disabled without the required business registration, separate consent, spending limits and delivery evidence. Check one business at a time. The simulated reminder history provides no live delivery result.

## Acquisition strategy to test

Start with a small HVAC office that wants to capture one type of after-hours visit without replacing dispatch. Test whether a clearly priced, branded service earns a kept visit while protecting crew time. Keep a phone option visible. A link source identifies where a visitor arrived. It cannot show that the visit would otherwise have been lost.

| Proposed parallel work | Question | Evidence to bring to the sprint review |
| --- | --- | --- |
| S01–S02 · Product and design | Can the homeowner tell who is coming, what is included and when payment is due? | Mobile preview, fee and timing wording, unsupported ZIP and call fallback. Test comprehension separately after consent. |
| S03–S04 · Scheduling and QA | Does an online visit compete fairly with a dispatcher taking the same opening? | Race both paths for the last opening. Show one winner and one recoverable alternative. A request must still leave the opening free. |
| S05–S06 · Research and operations | Could the office follow up on a request and distinguish it from a confirmed booking? | Rehearse the callback owner, promised window and reminder choices. Compare simulated website, Google and direct referrals through cancellation. |
| S07–S08 · Integrations | Could a second contractor keep a distinct brand and calendar? | Show different service rules and destinations. Disconnect one test company and check the other still works. |
| S09–S10 · Product and partnerships | Can the setup work for a second business? | Recheck the evidence below and any changed [channel requirements](BOOKNOW_RESEARCH.md#google-readiness) before an application or release decision. |

These are proposed review questions for the same work. The first distribution test would use one consenting contractor’s own link after authorization. Evaluate an eligible profile link and a Google partnership independently. Confirm current requirements before any application. No publication, recruiting or provider contact is scheduled.

## Google qualification progress

**January 1, 2027 · G12 remains on hold.** Preparation began alongside Sprint 1 review. Check for new evidence at each weekly review. Keep the [planner](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Sprint-Planner.xlsx) baseline, 30 tasks and later release decisions unchanged.

| Measure | Evidence now | Advance when |
| --- | --- | --- |
| Contractor research | [Pilot shortlist](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Pilot-Shortlist.xlsx) covers seven public brands in Greater Cleveland. Four show contact or follow-up steps. Three need clarification about other booking paths or terms. No interviews or outreach. | After authorization, identify one willing office with a predictable diagnostic fee and a time it can honor. Record an interview separately from consent to participate. |
| Contractor link | [Screening checklist](BOOKNOW_CONTRACTOR_SETUP.md#google-business-profile-screening) ready. No eligible live destination verified. | A consenting business passes the profile and public booking checks. Track publication separately. |
| Partner interest | [Worksheet and register](BOOKNOW_GOOGLE_QUALIFICATION.md#merchant-evidence-register) ready. 0/5 merchant examples verified here. Actual count unknown. | Five distinct examples and the remaining form answers are substantiated for owner review. Track submission and Google’s response separately. |
| Partner integration | [Engineering checks](BOOKNOW_GOOGLE_FEED_CHECKS.md) drafted. No connected results. | Google enables onboarding and each authorized check produces evidence. Record sandbox, production and launch decisions individually. |

## Complete path evidence gaps

[T17](TICKETS/APP-035.md#sprint-6--verify-the-complete-path) · January 1, 2027 · Synthetic review only

| Question | Local evidence | Still unverified |
| --- | --- | --- |
| Does setup produce the right offer? | The editor saved and approved two Cedar services. A separate run applied new branding and cent prices. Other tenant reads were refused. | Contractor login, permissions, tenant isolation on the hosted app, merchant approval of fees, service coverage, exclusions, cancellation terms and real address validation. |
| Can the customer verify and receive updates? | The displayed code advances a fixed sample household. T13 and T15 separately exercised contact and reminder decisions. | Actual phone access, code delivery, expiry, abuse limits and assisted recovery. Basic email permission, delivery, bounce and follow-up. Optional Plus registration, consent, delivery, opt-out, quiet hours, retries, usage caps and costs. No messaging provider receipt. |
| Does a confirmation create one real visit? | Booking, job and event agreed in local SQLite, including after a lost response. Requests held no time. A local move retained the same reference and original calendar, with one active sample reminder. A simulated external change withheld the disputed time from the homeowner. Four competing writes retained a single local record for each of the booking, job and event. | Production job and dispatch integration, real crew capacity, time zones and travel. Independent calendar authorization, reconnect, free/busy, event readback, conflicts, rescheduling, provider timeout recovery, cancellation and release of time. Hosted concurrency, real outside edits, deletions and resolution by dispatch remain untested. No Google Calendar receipt. |
| How did the customer arrive? | A website source label on an isolated fictional office. | Live source attribution, real destination, merchant eligibility, Google qualification, feed or referral and partner acceptance. See [Google progress](#google-qualification-progress). |
| Can real people use it? | Keyboard and touch automation, mobile layouts and comparisons after restart. | Consented homeowner and dispatcher sessions, actual phones and assistive technology, unaided setup time, price comprehension, request versus booking, retry and cancellation recovery. No outreach, conversion, attendance, no-show or retention results. See the [proposed usability round](#proposed-usability-round). |
| Can it operate safely? | Local recovery tests and a shared office pause across the day and both complete paths. | Hosted monitoring, support coverage, recovery and rollback, data handling, pilot permission and operational review remain open. Stripe, deposits and billing are deferred until after pilot launch. |

No connected or participant result is counted. T17 left the pilot decision to the [T18 assessment](#first-assisted-pilot-decision).

## Proposed usability round

**Preparation only.** The [rehearsal](BOOKNOW_RESEARCH.md#rehearsing-the-usability-review) exercised the flows behind the three prompts. Use the [guide](http://127.0.0.1:4200/usability-guide.html) and keep the blank fields and pilot totals empty. Require separate approvals and informed consent before real observation. No participant evidence yet.

After recruitment approval and consent, test fictional scenarios with five recent HVAC customers and one dispatcher or owner from each of five businesses. Include mobile and assistive technology users. Give tasks before pitching. Record first action, time, help, errors and explanations without identifiers.

| [Field test](BOOKNOW_RESEARCH.md#proposed-field-test) | Proposed threshold |
| --- | --- |
| Book after hours, correct an unsupported ZIP and recover from a taken time | At least 4/5 homeowners book unaided and explain fee, payment timing and arrival window |
| Retry confirmation, find the visit and cancel | 5/5 offices match one reference, status and source and verify restored capacity |
| [Private setup](BOOKNOW_RESEARCH.md#proposed-moderated-test-of-contractor-setup-and-settings) from blank setup | At least 4/5 contractors preview branding and terms, book and find the matching record unaided within ten minutes from blank setup |

Test settings separately. One unscheduled request leaves both openings free. With a daily limit of one, booking either closes the other online. Revise and retest missed tasks. [Stripe work follows the first live BookNow pilot launch](TICKETS/APP-035.md#stripe-after-pilot-launch). Defer the simulated deposit test to that phase and exclude it from pilot readiness.

## Proposed live pilot

After [separate authorization](TICKETS/APP-035.md#later-commercial-gates), start with one assisted business and seek separate approval to expand to five consenting businesses once isolation and recovery pass. Include requests. Require explicit merchant approval for pay-at-visit terms. Exclude deposits. Obtain separate approvals for customer data, contact and live scheduling. Public release and [Google partner submission](BOOKNOW_RESEARCH.md#google-readiness) require independent decisions. A profile link alone cannot establish partnership.

**Eligible start** Count each distinct intent selecting a service with a supported ZIP once. Exclude tests and retries. Report unsupported ZIPs, unavailable times, calls, requests, cancellations and completed jobs separately.

**Serious appointment** Require phone verification, agreed terms, a confirmed time and independently matching BookNow, job and calendar records for the same business and time. [Recheck capacity](BOOKNOW_CONTRACTOR_SETUP.md#a-tuesday-the-contractor-can-check) against crew qualifications, hours, conflicts, travel, notice, protected time and limits. Pause instant booking on uncertainty. Requests reserve nothing. Convert requests only after office approval, customer agreement and a fresh capacity check.

**Outcomes** The office verifies a kept visit when customer and crew meet. A no-show requires documented crew attendance and customer absence through the agreed window without cancellation. Count rescheduled visits once at their final outcome. At follow-up close, count abandonment for exits before submission with an available path, no recorded call and no system failure. Keep pending and unknown outcomes separate.

Before enrollment, agree on observation and follow-up windows, minimum volume and success thresholds. Group by business, service, rule, source and office hours at start. Report counts and rates per 100 eligible starts for serious appointments, kept visits, no-shows and abandonment. Blank inputs or zero denominators leave rates undefined.

**Primary measure** Count kept visits per 100 eligible starts. Also report how many starts reach a valid booking, how many never submit, and how often the crew arrives to an absent customer. Review low confirmations alongside unavailable times and failed verification. Investigate frequent no-shows before changing payment terms. A request counts toward the booking measure only after it becomes a verified appointment. For open requests, track whether the promised callback happened on time.

Stop either study on duplicates, false confirmations, wrong amounts, lost capacity or cross-business exposure. Correct and retest. Advance only with zero critical failures. Recommend expansion beyond five only if all five meet agreed thresholds. Treat insufficient evidence as inconclusive. No sales lift inferred.

### Proposed messaging cost checks

Simulate the [messaging limits](BOOKNOW_MESSAGING_LIMITS.md) with fictional companies. Check that only the affected office sees alerts at 75% and 90% of its outgoing SMS segment allowance. At 100%, pause optional texts and test permitted email or office follow-up. Preserve bookings and required phone verification.

The owner set a **60% minimum gross margin** for BookNow. Test each plan at full proposed usage for each term. Direct costs must stay within 40% of subscription revenue after discounts, credits and refunds for the entire term. Compare each same-term upgrade’s added direct costs with 40% of its added revenue. If costs are unknown or revenue is zero or negative, mark the result inconclusive.

| What to measure for each company and month | How to evaluate a future offer |
| --- | --- |
| Bookings, attempts, successful phone checks, emails, outgoing and incoming segments | Compare observed demand and peak months with the [50 and 100 booking examples](BOOKNOW_MESSAGING_LIMITS.md#prepaid-terms-and-upgrades). Check costs even for attempts that never become bookings. |
| Support minutes, hosting, monthly number and campaign fees, registration and other direct costs | Model one payment for the whole term and all months of service. Count each expense once. Retest a higher campaign fee and extra support separately. |
| Cost and usage before and after a proposed upgrade | Check all nine plan prices and six adjacent upgrades on the Terms sheet of the [cost model](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Messaging-Margins.xlsx). A plan can meet 60% while its upgrade falls short. |

**Example to investigate.** At 100 bookings per month, annual Basic projects 54.6% gross margin. Annual Plus projects 60.7%, but the step from annual Basic at 50 bookings to annual Plus at 100 projects 57.7%. Keep limits open until measured use supports both checks. A shortfall requires review before sale and never triggers an automatic upgrade or overage charge.

If separately authorized, compare each company’s estimated spend with provider invoices for verification attempts, SMS in both directions, email and fixed fees. A free pilot can establish usage and cost only. Report paid margins as estimates. These checks change no pilot criteria and authorize no pricing, sends or charges.

### Owner-led setup costs

Use the [owner checklist](BOOKNOW_CONTRACTOR_SETUP.md#owner-led-professional-setup) for the first 25 businesses Debynyhan Banks personally onboards. Track minutes including rework against the 60-minute goal. This count leaves the pilot size unchanged. Pilot setup and self-service each have a $0 setup fee. Only a future business that opts into professional setup after the pilot would pay $149 once.

`Anonymous code | Setup type | Minutes including rework | Net setup revenue | Processing | Registration | Other direct costs | Outcome`

Subtract direct cash costs from net setup revenue to find cash remaining before owner labor. Deduct owner time at an assumed $30 per hour to estimate gross profit. Divide by net setup revenue and check each paid setup against the 60% minimum. Report costs only for free setup. Mark missing costs or nonpositive paid revenue inconclusive. Count each expense once across setup and the monthly subscription.
