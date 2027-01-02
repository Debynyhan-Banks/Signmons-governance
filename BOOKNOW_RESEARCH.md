# BookNow research and first pilot

[APP-035, section 1A](TICKETS/APP-035.md) · January 1, 2027 · Local preview only

**Test one promise.** A homeowner can book after the office closes and the dispatcher sees the same appointment once. For fictional Cleveland contractor Cedar & Air, try “Choose a time for a 60-minute diagnostic. Pay $99 at the visit.” Use “See available times” before selection. Keep the preview label visible through confirmation. The example fee covers the diagnostic. It makes no promise about repair cost.

This is desk research and a proposed test. No Signmons interviews, conversion results, Google acceptance or real appointments are claimed.

## Recognizing the test calendar

January 2, 2027 · [G03 office preparation](TICKETS/APP-035.md#g03--prepare-the-eternity-test-office) · Prior published guidance and local checks

The owner identified separate test and dispatch calendars. Show the test name, crew and time zone before the operator continues and again with the result. A name helps the operator recognize the selection. The [CalendarList fields](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList) require separate consideration of the calendar ID, data owner and effective role. Keep account details and the provider ID off the screen.

[Google’s web authorization guide](https://developers.google.com/identity/protocols/oauth2/web-server) calls for an exact redirect. The previous test used temporary ports. Use one fixed local callback on 4219 for the operator and stop if it is occupied. Preserve the existing Firebase handler. Confirm a separate test project before any registration under [Google’s OAuth policy](https://developers.google.com/identity/protocols/oauth2/policies).

The [local browser cases](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/b7c01d2a8abe4ff02ec259b17a62f7364f04ebd9/evidence/APP-035/g03-office.md) used simulated replies. No participant or live consent observation. If operators confuse the local name with proof of ownership or think a match enables booking, revise the wording and retest with consent before pilot use.

## Explaining one-time calendar access

January 2, 2027 · [G03 office check](TICKETS/APP-035.md#g03--check-the-office-connection) · Published guidance and synthetic checks

- [Google’s web authorization guide](https://developers.google.com/identity/protocols/oauth2/web-server) describes the registered redirect, state and online access. Use a single operator session with a matching callback. Explain the purpose before offering **Continue to Google** and **Cancel**. The office may stop without granting access. BookNow keeps no credential after the check. Avoid promising that closing the tab revokes Google's grant.
- [Google OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect) distinguishes a verified email from a stable account identifier. For this one test require the reviewed email and a subject from UserInfo. Do not persist the email as an account key. A recurring connection would need a separate identity and consent decision.
- [CalendarList.get](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/get) supports a read of one specified entry under a calendar-list permission. [CalendarList fields](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList) distinguish the effective role from the data owner. The page names the list permission and limits the operation to the selected test calendar. Say **Test calendar matched** and keep booking disabled. Avoid implying exclusivity or an appointment.

The [local browser review](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/29cff6fcda67b0268e9cd3caaf243b84c5afa373/evidence/APP-035/g03-connect.md) tested controls, layout and outcomes with simulated replies. No participant or live consent screen was observed. If operators mistake a match for activation, expect event access or cannot identify the reviewed account, revise the explanation and retest before use. If a future approved Google response differs from the contract, retain the stop and review the discrepancy.

## Checking a test calendar

January 2, 2027 · [G03 preparation](TICKETS/APP-035.md#g03--verify-the-test-calendar-selection) · Published documentation and local tests only

**Evidence.** Google’s [CalendarList.get](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/get) supports fetching a single entry. The [entry fields](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList) distinguish the effective role from the data owner of a secondary calendar. A role alone cannot identify that owner. A writer without private access has limited event visibility. The [scope list](https://developers.google.com/workspace/calendar/api/auth) separates read-only access to the calendar list from event access. No scope was requested or granted here.

**Decision.** Require an explicit test calendar ID, known owner and matching service zone. Accept only the writer or owner role for this comparison. Continue to label the local example as a sample. A name, a matching list entry or a simulated booking does not justify a “Connected” label or a promise that an appointment reached Google. Keep [the pilot on hold](BOOKNOW_PILOT_SCORECARD.md#first-assisted-pilot-decision).

**What would change this.** Verify the authorized office and calendar independently, then reconcile the actual test event with the booking and crew job after a lost reply and cancellation. Test any proposed connected wording with dispatchers before relying on it. No new interface, user observation, Google partner status or launch claim.

## Reviewing an offered time

January 1, 2027 · [G02 confirmation](TICKETS/APP-035.md#g02--confirm-the-offered-time) · Synthetic checks

**Decision.** Follow the existing [opening feedback](#showing-a-sample-opening), [final review and receipt](#reviewing-a-test-visit) and [missing reply guidance](#explaining-an-uncertain-visit). Keep “No time is reserved” next to the opening. Use “Review this time” before agreement. Repeat the exact service, address, service-local time, amount, payment timing and exclusions. Require an unchecked fee agreement. Show a reference only after matching the saved visit. After a lost reply, give the homeowner a read-only status check. Name the sample reset’s effect next to the office control.

**What would change it.** The browser and simultaneous writers verified the sample behavior. If a homeowner expects a hold before confirmation, repeats a submission after a lost reply or mistakes the sample for a real visit, revise the sequence and wording. If dispatchers mistake a capacity test for a customer booking, distinguish the controls more clearly. No new interviews, conversion evidence or live service claims.

## Visit time and crew travel

January 1, 2027 · [G02](TICKETS/APP-035.md#g02--align-booknow-and-dispatch-openings) · Local comparison

**Decision.** Apply the existing [eligibility findings](#eligibility-before-time-selection), [opening feedback guidance](#showing-a-sample-opening) and [pause behavior](#shared-booking-pause). Keep the customer’s 60-minute visit visible as 9:30–10:30 a.m. Eastern. The crew also needs 30 minutes for travel. A conflicting 10:45 job must remove the opening even though it starts after the customer’s visit ends. Keep “Check openings” and “Check again” because a lookup does not hold time.

**Evidence and limit.** The [sample comparison](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/82109178c70f78a62da417591696596388da9f59/evidence/APP-035/g02.md) matched the time and suppressed it on a conflict or pause. No participant observation or connected booking. Revisit the wording if homeowners read a search as a reservation or expect the crew until 11. Revisit the scheduling assumptions if the office requires a different travel allowance or if confirmed work and offered times diverge.

## Recovering an office calendar

[APP-035 T29](TICKETS/APP-035.md#sprint-10--rehearse-operational-failures) · January 1, 2027 · Design decision and local verification

**Evidence used.** The [shared pause](#shared-booking-pause) and [two-office walkthrough](#following-two-offices-in-one-walkthrough) give the operator two separate facts to check. A new default can change while a confirmed job keeps its original destination. An approved request may still have no reserved time. Show these facts together. Name Cedar on the pause and resume buttons. Show each support handoff in order, without copying contact details into the alert. Keep the simulation label visible and make no promise about staffing or response time.

**Recovery.** Apply the published [keyboard and status guidance](#keyboard-access-and-recovery) and the earlier [uncertain visit finding](#explaining-an-uncertain-visit). Move focus to the new step. When a result is missing, hide the claims, offer a read and explain why it is safe. [Local tests](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/8bad40382c53a1b3e7967a3ab76849337f845dc7/evidence/APP-035/t29.md) exercised this with a lost reply.

**What would change the design.** In an authorized operator study, ask which office can accept new bookings, where the confirmed visit is, who owns the alert and what Refresh will do. If people think the existing visit moved, both offices paused or Maple booked, separate the default and saved outcomes more clearly. If they expect a real page to a responder or a repeated write, revise the simulation and recovery copy. No participant evidence or service guarantee.

## Following two offices in one walkthrough

[APP-035 T28](TICKETS/APP-035.md#sprint-10--repeat-the-full-journey) · January 1, 2027 · Design decision and local verification

**Decision.** Reuse the [two-business comparison](#comparing-two-businesses), [office approval and customer agreement](#office-approval-and-customer-agreement) and [keyboard guidance](#keyboard-access-and-recovery). The same diagnostic has different rules. Label each route with the company, fee, time zone and action. The first link opens Maple’s calendar to simulate a disconnect. The second company starts on Cedar’s homeowner page. Give each role its own named link. Put the final Maple check after the Cedar cancellation so a reviewer can spot an unintended change.

**What to observe next.** In an authorized study, ask which company has reserved a time after Maple approves and whether restoring the connection schedules a visit. Ask the dispatcher to follow the reference after Cedar changes the time. If people treat approval as a reservation, revise the approval headline and action before claiming instant booking. If people lose the company or role when switching tabs, revisit navigation. These are proposed observations. Local walkthroughs supply no participant or conversion results.

## Keyboard access and recovery

[APP-035 T27](TICKETS/APP-035.md#sprint-9--check-accessibility-and-recovery) · January 1, 2027 · Published guidance and local QA

- [W3C Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [Resize Text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) informed the short-window check. Test the complete guided path at 200% and 400% page zoom from 1280 × 1024. Check for sideways scrolling, lost details and blocked actions at 320 CSS pixels wide. This does not test every text-only enlargement setting.
- [W3C Focus Not Obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) informed a stricter local goal. Show the full keyboard target and its correction where they fit, including under the sticky Setup and Preview buttons. Move focus to a new step or the field that needs correction. Return to Cancel visit after Keep visit.
- [W3C Status Messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) informed the visible status region during slow requests. Suppress duplicate actions while waiting. A missing or inconsistent result is a reason to check the saved record. Reserve “confirmed” for a matching receipt. The original rolling choices start tomorrow, so resolve a receipt by its saved Eastern date and time even when the date is no longer offered.

**What would change this.** Rework placement if a keyboard or magnification user misses a step, correction or status. Test with assistive technology and consented participants before making usability claims. Stop the affected path for a wrong fee or date, a false confirmation, a duplicate or an inaccessible required action. No study results, conversion lift, compliance finding or live reliability claim.

## Rehearsing the usability review

January 1, 2027 · [T26](TICKETS/APP-035.md#sprint-9--prepare-the-usability-review) · D11 · [Review kit](http://127.0.0.1:4200/usability-review.html) · [Moderator guide](http://127.0.0.1:4200/usability-guide.html)

**Design decision.** Apply the [GOV.UK moderated testing guidance](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing) by giving one realistic task before any pitch, without showing the expected steps. Keep ZIP correction, cancellation instructions and the scoring key with the moderator until needed. Show the business’s desired terms on the contractor card. Use [informed consent guidance](https://www.gov.uk/service-manual/user-research/getting-users-consent-for-research) for the voluntary introduction, explanation of note use and withdrawal. This is a proposed research protocol. Before inviting anyone, separately approve recruitment, the session and the accessible information and retention process.

**Rehearsal.** Reuse the [field test](#proposed-field-test) and [setup proposal](#proposed-moderated-test-of-contractor-setup-and-settings) with the current [private diagnostic](#finishing-a-private-setup). Task C uses $129 for a diagnostic because the guided example supports that service and tune-ups require office review. A and B use the original $99 diagnostic. Their independent schedules prevent a competitor’s visit from inflating the office count. The moderator checks the duplicate request before starting B. An owner doing both tasks starts with C to avoid prior exposure to the office example.

**Decision rule.** Preserve the [three proposed thresholds](BOOKNOW_PILOT_SCORECARD.md#proposed-usability-round). Start timing at page reveal after the brief. C starts blank and ends at a matching office record, including review of branding and terms before booking. Report help, errors, first action, recovery, delays, comprehension and exclusions separately. A script that gives away an answer or an exercise that cannot reproduce the intended starting state requires revision and another dry run. A person who misses the goal remains a miss. With fewer than five eligible observations for a role, leave that result inconclusive. The synthetic exercise cannot establish ease of use, setup speed, conversion or readiness to sell.

## Finishing a private setup

January 1, 2027 · [T25](TICKETS/APP-035.md#sprint-9--guide-the-first-private-booking) · Business owner

**Decision.** Show the homeowner’s price and scope while the owner edits. Keep the sample name and terms opt-in. A partly entered price may be saved without displaying a charge. Use a separate acknowledgment to lock the test version and a second agreement in the homeowner role. Give the owner a reference to compare with the office. This applies the [contractor setup proposal](BOOKNOW_CONTRACTOR_SETUP.md#first-visit), [review and confirmation patterns](#reviewing-a-test-visit) and [form feedback guidance](#explaining-an-uncertain-visit). On a narrow screen, Setup and Preview use the same draft.

**Evidence and limits.** Desktop and phone automation resumed the unfinished price after a restart. The screen withheld the office match when a test response changed one price by one cent. These checks establish consistency for the example. They cannot tell us whether someone working alone can complete setup in ten minutes or understands what stays private.

**Question for review.** Can an owner resume an interrupted setup, explain what the fee covers and identify which action creates the private visit? If someone expects a listing to go live, a customer to receive a message or a payment to be taken, revise the labels and review prompt. No participant contact, conversion result or time measurement.

## Competing changes to a visit

January 1, 2027 · [T24](TICKETS/APP-035.md#sprint-8--test-concurrent-changes) · Homeowner and dispatcher

**Observation and decision.** In the original local example two tabs still displayed the old time and sample reminder after another moved and canceled the visit. Apply the [GOV.UK and W3C cancellation guidance](#canceling-a-visit) and [feedback on uncertainty](#explaining-an-uncertain-visit). Close an old cancellation prompt when the visit changes. Name the date and time on a fresh decision. Show an explicit warning and Refresh when a result is uncertain. Distinguish the stopped reminder from whether the time can be booked again. The promise we checked is one consistent result after reading the saved visit in the local example.

**Proposed test.** Open the cancellation decision and move the visit elsewhere. Ask the homeowner which visit is still scheduled and which one the button would cancel. After a lost reply, ask the dispatcher to identify the reference, crew time and reminder state. If either participant would repeat the action, send a crew or assume the wrong date, revisit the wording and placement. [Synthetic browser results](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/3a709b1d5c979338a15c6bbcaa52106ef1c3ce3c/evidence/APP-035/t24.md) do not measure user comprehension or live notification delivery.

## Changes outside BookNow

January 1, 2027 · [T23](TICKETS/APP-035.md#sprint-8--check-external-calendar-changes) · Office and homeowner

**Decision.** Apply the [GOV.UK status and W3C color guidance](#office-day) to show a text heading for each discrepancy. Put the saved job and the calendar side by side on desktop and stack them on phones. Ask the dispatcher to check with the crew and homeowner before dispatch. A deleted event alone cannot tell us whether the customer canceled. Follow the [uncertain result guidance](#explaining-an-uncertain-visit) and [reminder decision](#visit-reminder-choices). Stop the sample reminder and give the homeowner a reference and a clear request to contact the office. Limit the promise to identifying a conflict in this local example.

**Proposed test.** Show a dispatcher the edit and deletion without coaching. Ask which time is safe to dispatch, who should be contacted and whether a reminder will go out. Ask a homeowner what they expect to happen and what they would do next. If someone assumes the new time is confirmed, the job was canceled or they should rebook, revise the heading and next action and repeat. [Automated checks and visual review](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/9c6cd12bd09730f3b27aa75ca8298c4cbfe4d729/evidence/APP-035/t23.md) used fictional data. No interviews or live calendar observations.

## Rescheduling a confirmed visit

January 1, 2027 · [T22](TICKETS/APP-035.md#sprint-8--reschedule-safely) · Homeowner and office

**Decision.** Give the homeowner a way to change the time without first canceling a confirmed visit. Reuse the [GOV.UK review and confirmation patterns](#reviewing-a-test-visit). Show both dates in the business’s time zone, unchanged fee and a way to keep the original appointment. Use the [phone check](#phone-check-and-reminder-choice) and label the [email reminder](#visit-reminder-choices) as a simulation. A verification code does not establish permission to send reminders.

**Uncertain result.** Follow the [service problem and W3C feedback guidance](#explaining-an-uncertain-visit) and the [office setup decision](BOOKNOW_CONTRACTOR_SETUP.md#first-visit). Keep the original time through review. If the browser misses the result, hide the stale receipt and offer Refresh. Only confirm the new time after checking the saved booking. The office sees dated records, the original calendar and the same booking reference.

**Proposed test.** Ask a homeowner to compare dates, keep the current visit, then move it. Interrupt the response and ask which date they expect and how they will check it. Ask the office to identify the reference, scheduled reminder and final crew time. If anyone assumes both visits are booked, resubmits or thinks a real notice went out, revise the status and action labels and repeat. Only automated tests and internal visual review so far.

## Comparing two businesses

January 1, 2027 · [T21](TICKETS/APP-035.md#sprint-7--compare-two-businesses) · Office and homeowner

**Decision.** A service name like “Heating & cooling diagnostic” cannot tell a homeowner which company they chose or whether they have an appointment. Apply the [office day guidance](#office-day) on text labels and status and the [review and confirmation patterns](#reviewing-a-test-visit). Keep the business name visible alongside its fee, time zone and next action. Show a request number before a time is reserved. Use the booking number after confirmation. Label each sample notice as unsent. Use brand color as a second cue.

**Proposed test.** Give a homeowner both examples in separate tabs. Ask which company will visit, what they will owe and what Maple approval means before they confirm. Ask a dispatcher to match the notice to a job and original calendar, then pause only Maple. If people mistake a request for a reservation, revise the status and next action first. If they mix up companies, revisit where the name appears on small screens. [Browser checks](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/32bd7b90544020ef0cf85ac169b41aa788240015/evidence/APP-035/t21.md) verify the examples only. No user interviews or conversion measurements.

## Recovering a crew calendar

January 1, 2027 · [T20](TICKETS/APP-035.md#sprint-7--recover-a-disconnect) · Office and homeowner

**Decision.** Reuse the [office day guidance](#office-day) on status labels, color and form feedback, the [saved choice pattern](#choosing-the-crew-calendar) and the [shared pause decision](#shared-booking-pause). Show “Disconnected” and “Previous calendar” with no preselection. Keep “Check and reconnect” disabled until the office chooses a calendar. Distinguish the manual pause from the connection stop. A customer needs to know whether a time was reserved and which request can still be made. Preserve the request number, remove unavailable times and keep the diagnostic’s service rule. No promise of automatic recovery or live Google availability.

**Evidence and next observation.** A two-tab browser check showed that clearing a pause on an old disconnected screen could reopen bookings after another editor restored access. Rejecting the old action and requiring a refresh fixed that case. In a future authorized usability test, ask a dispatcher to reconnect while keeping bookings paused and ask a homeowner which service can still take a request. Revise the status or controls if either expects immediate reopening, a reserved time or a change to existing visits. No interview or conversion result is claimed.

## Choosing the crew calendar

January 1, 2027 · [T19](TICKETS/APP-035.md#sprint-7--bind-each-calendar) · Office setup

**Design decision.** Reuse the [office day sources](#office-day) on status, color and form notifications and the [review guidance](#reviewing-a-test-visit). A dispatcher needs to distinguish the saved calendar from a new radio choice. Show the business, crew, connection and owner above the choices. Label the saved value in text. Explain that existing visits keep their original calendar before the dispatcher saves. Keep a separate Save calendar action and report which calendar was saved. If the reply is missing, offer Refresh. In office review, label the original calendar beside the confirmed work. Keep these details out of the homeowner response.

**Promise and test.** The [sample](DATA_CONTRACTS.md#booknow-calendar-selection) demonstrates where a new test booking goes. It offers no claim about Google connection, synchronization or availability. In a future authorized study, have a dispatcher change the destination with a confirmed visit on screen. Ask where that visit and the next booking will appear, then hide a save reply. If they expect a move, mistake the unsaved choice for a saved one or repeat the save without checking, revise the consequence text and recovery step before wider use. Browser checks cover the interaction. No interviews or conversion results.

## Shared booking pause

**Decision.** Reuse the [office day guidance](#office-day) on visible status and recovery, the [final review pattern](#reviewing-a-test-visit) and the [separation of approval from agreement](#office-approval-and-customer-agreement). T18 found that the original office label could lead a dispatcher to expect a wider stop than the software enforced. Link both affected office views from the control and name the two booking paths. When paused, remove selectable times, keep the request number and explain that no time was held. Keep a confirmed visit and its cancellation action visible. Require an unchecked agreement after reopening.

**What would change this.** Ask a dispatcher which appointments can still arrive and a homeowner what was saved before and after reopening. If either person treats a request as a reservation, thinks the pause canceled an existing visit or expects an automatic retry, revise that status and next action. Browser tests cover the mechanics. No participants, conversion data or public marketing claim.

## Complete booking path

January 1, 2027 · [T17](TICKETS/APP-035.md#sprint-6--verify-the-complete-path) · Both sides of one visit

**Design decision.** Carry the approved brand, service, exclusions, fee and time through the same visit. Reuse the [review and confirmation guidance](#reviewing-a-test-visit), [accessible code entry](#phone-check-and-reminder-choice) and [cancellation guidance](#canceling-a-visit) already recorded here. Separate the request number from the booking reference. Keep the proposed time off the tune-up screen until office approval. Then require explicit homeowner agreement. Preserve the receipt and show all three canceled rows after cancellation. An unclear reply offers **Refresh** to check the saved status.

**Observed in software.** A custom $111.50 fee initially lost its trailing zero on screen. The corrected display passed the keyboard and touch suites. No participant preference, completion time or conversion rate can be inferred.

**Proposed test.** During the [consented usability round](BOOKNOW_PILOT_SCORECARD.md#proposed-usability-round), ask a homeowner to explain when the technician is due, what the price covers and whether a request holds time. Ask a dispatcher to match the service, source, original fee and status after a retry and cancellation. Record help, time and mistakes. If someone treats an approved request as a booking, revise the approval and agreement wording. If users try to resubmit after an unclear reply, retest the visibility and explanation of the saved-status check.

## Office day

January 1, 2027 · [T16](TICKETS/APP-035.md#sprint-6--rehearse-the-office-day) · Office and homeowner

**Design decision.** The [GOV.UK tag guidance](https://design-system.service.gov.uk/components/tag/) distinguishes status from action. [W3C's use of color guidance](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) supports a second cue for any meaning conveyed by color. Show booked visits and waiting requests under separate headings, with counts, source, price and text labels. Put the pause action beside its effect on existing work. A customer sees a reviewable price and a time only when appropriate. Following [W3C form notifications guidance](https://www.w3.org/WAI/tutorials/forms/notifications/), describe what happened and give a way to check a lost reply. Keep the promise narrow. The office can see the same confirmed visit once. No automatic Google referral, live availability or delivery claim.

**Proposed test.** Without coaching, ask a dispatcher which job comes first, which customer needs a reply, when to respond and how to stop new appointments. Have a second person try the old homeowner page. Ask both to compare the fee, time and reference after a fresh review. Record any request mistaken for booked work, mistaken cancellation, second submission or assumption that the website holds the time. If any occur, revise the affected heading, action explanation or recovery cue and repeat before relying on it. Browser checks used fictional records. No dispatcher or homeowner interviews took place.

## Visit reminder choices

January 1, 2027 · [T15](TICKETS/APP-035.md#sprint-5--test-reminder-changes) · Customer and office experience

**Promise to test.** “Choose how we remind you. Your visit stays booked if you don’t reply.” A verified phone number alone gives no reminder permission. Following [GOV.UK checkbox guidance](https://design-system.service.gov.uk/components/checkboxes/), show optional text reminders unchecked. Show a checked email box only as a previously saved sample choice. Basic has no text reminder option. A failed or unanswered reminder should make the office’s next action clear. Use explicit wording for both saved and uncertain changes following [W3C form feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/).

**Proposed test.** Ask a homeowner to stop reminder texts and keep email after a visit moves. Ask which reminders remain and whether their visit is secure. Ask a dispatcher to find the new time and explain the effect of a missed reply or failure. If anyone expects a text after verification alone, mistakes a stopped reminder for a canceled booking or expects the old time to be used, revise the labels and repeat. One reminder per allowed channel 24 hours before the visit is a reversible simulation choice. No data yet supports a specific cadence or reduced no-shows.

## Office approval and customer agreement

January 1, 2027 · [T14](TICKETS/APP-035.md#sprint-5--route-office-requests) · Office and homeowner experience

**Promise to test.** “Maya will reply by Wednesday at 5 p.m. Eastern. Your request hasn’t reserved a time.” The [office-review rule](TICKETS/APP-035.md#per-service-booking-rules) makes a request, office approval and a confirmed booking three separate outcomes. Display the assigned person and reply deadline on the office card. The date and contact are examples. A contractor must be able to keep a response promise before it appears to customers.

The [GOV.UK check answers pattern](https://design-system.service.gov.uk/patterns/check-answers/) informed the separate customer review of the service, time, price and exclusions. Show the agreement unchecked. Following the [confirmation page pattern](https://design-system.service.gov.uk/patterns/confirmation-pages/), give the saved visit its own reference and a next step. Keep the other request available for follow-up when that time is taken. The reviewer plays both roles locally.

**Proposed test.** Ask an office worker which request needs a reply, who owns it, when it is due and how many visits are booked after two approvals. Have a homeowner explain the fee and identify when the time becomes theirs. If either counts an approval as a visit, mistakes the deadline for an appointment or assumes the second request was canceled, revise the labels and repeat. No interviews, measured conversion gains, live response times or attendance outcomes are claimed.

## Phone check and reminder choice

January 1, 2027 · [T13](TICKETS/APP-035.md#sprint-5--verify-contact-choice) · Homeowner experience

Use one labeled field that accepts the whole sample code, including leading zeros. The [W3C guidance on accessible authentication](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html#copy-and-paste) informed the paste option. Follow [W3C form feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) by explaining the error, remaining tries and help path. The [GOV.UK checkbox guidance](https://design-system.service.gov.uk/components/checkboxes/) informed the unchecked, separately labeled reminder option. The [approved booking rules](TICKETS/APP-035.md#per-service-booking-rules) require distinct decisions for verification, booking and reminders. Keep the agreed fee visible. Show the reminder choice on the receipt.

**Proposed test.** Ask a homeowner to complete a booking without reminders. Ask what was saved immediately after verification and again after confirmation. Invite someone who cannot complete the code step to find help and describe whether the office has been notified. If anyone expects a reminder, assumes verification alone booked the visit or waits for a callback, revise the wording and repeat. The three-try limit is a demo choice. No interview, actual phone access, message delivery or reduction in missed visits has been established.

## Canceling a visit

January 1, 2027 · [T12](TICKETS/APP-035.md#sprint-4--cancel-and-restore-time) · Homeowner decision and office availability

Once a visit is canceled the crew may be reassigned. The [GOV.UK button guidance](https://design-system.service.gov.uk/components/button/#warning-buttons) informs the separate confirmation, a visible way to keep the booking and a warning style reserved for the final choice. The [W3C form feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) informs the status announcement and the next action after a missing reply. Distinguish the original cancellation from availability. Only offer the same time again after verifying the cancellation and checking for other work. A new booking gets a new reference and its own fee agreement.

**Proposed test.** Ask homeowners to change their minds at the last step and explain whether a technician is coming after a lost reply. Ask a dispatcher why a canceled time can still be unavailable and which reference to use after a replacement. If anyone assumes cancellation is irreversible before the final button, equates cancellation with availability or mistakes the old reference for the new visit, change the prompt and retest. No interviews or pilot observations.

## Explaining an uncertain visit

January 1, 2027 · [T11](TICKETS/APP-035.md#sprint-4--recover-missing-replies) · Dispatcher and homeowner status

[GOV.UK guidance on service problems](https://design-system.service.gov.uk/patterns/problem-with-the-service-pages/) informs the explanation of what was saved. [W3C form feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) informs the visible result and action. Use a distinct pending state while the time is held. Offer a calendar check to the office and explain to the homeowner why they should wait before making another request. Separate the calendar check from a read-only refresh. Only a verified match earns confirmation.

**Proposed test.** Give a dispatcher the lost reply and unavailable time examples without instructions. Ask which visit is held and what will happen if they check twice. Ask a homeowner if a technician is expected while verification is pending. If anyone expects a confirmed visit, another charge or a second booking, revise the pending message and repeat the test. The interface previews the message. No user interviews or notification delivery occurred.

## Reviewing a test visit

January 1, 2027 · [T10](TICKETS/APP-035.md#sprint-4--confirm-a-test-visit) · Homeowner receipt and office comparison

The [GOV.UK review pattern](https://design-system.service.gov.uk/patterns/check-answers/) informs a final check of company, service, date, local time, sample location and fee before a deliberate confirmation. The [confirmation pattern](https://design-system.service.gov.uk/patterns/confirmation-pages/) informs the prominent reference and explanation of what follows. The example explicitly says no technician will be sent. A matching reference links the office’s job and calendar entry to the homeowner’s visit. Keep internal IDs in an expandable office detail. A second tab that missed the time must never display someone else’s receipt.

**Promise to test.** Can a homeowner tell what the $99 includes and when it would be paid? Can a dispatcher locate the same reference and explain why there is only one visit? In a future observed session, ask both people to identify the visit independently after a reload. If either mistakes it for a real appointment or expects repair work to be included, revise the sample label and fee explanation. Browser tests check behavior only. No interview or conversion claim.

## Explaining office capacity

January 1, 2027 · [T09](TICKETS/APP-035.md#sprint-3--shared-capacity) · Office design and test criteria

[W3C button guidance](https://www.w3.org/WAI/ARIA/apg/patterns/button/) informs the two fixed day selectors, which expose their pressed state. Pause and resume describe the next action. Following the [status feedback guidance](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html), the office sees a result in text alongside the crew schedule. Distinguish a time conflict from an exhausted daily allowance, an office block and an uncertain response. A missing reply calls for a fresh read. No automatic retry.

**Promise to test.** Let dispatch see why a second visit cannot fit while keeping the original work visible. In a future usability session, ask a dispatcher to explain why Wednesday's empty time cannot be sold online, pause online activity without removing a phone visit and recover from a missing reply. Revise the labels if the participant confuses a limit with occupied time or believes a pause cancels work. This is a proposed test. No user study or live capacity guarantee.

## Showing a sample opening

January 1, 2027 · [T08](TICKETS/APP-035.md#sprint-3--calculate-openings) · Local design and test criteria

[W3C form feedback](https://www.w3.org/WAI/tutorials/forms/notifications/) calls for understandable outcomes and a clear recovery action. [W3C guidance on status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) distinguishes the status of a search from the detailed results it returns. Use **Check openings** only after qualification. Keep the date, service time zone, visit duration and sample status visible together. Separate an empty day from a failed check. On a new check retire the old result immediately.

**Customer promise.** The homeowner can see when a sample visit fits. The office can still use the time. Avoid booking confirmations, a countdown or a claim that an actual company has availability. The proposed pilot should ask homeowners which time zone applies, whether the displayed end includes travel and whether they think an appointment exists. If they expect a reservation or mistake an unavailable calendar for a full day, revise the result before making a public offer. No interviews, conversions or real appointments are claimed.

## Eligibility before time selection

January 1, 2027 · [T07](TICKETS/APP-035.md#sprint-3--service-eligibility) · Desk research and local checks

[GOV.UK’s suitability pattern](https://design-system.service.gov.uk/patterns/check-a-service-is-suitable/) recommends helping users establish eligibility early when several requirements apply. [W3C’s form notification guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) recommends clear feedback and a way to correct errors. We applied the existing [form research](#intake-and-estimate-requests) by showing terms before the ZIP, asking for property details only in a covered area, and showing the system question only for heating and cooling. The service, fee and visit details remain available for review. The address choices are fictional test data.

**Owner observation.** The owner asked why tree service appeared at an HVAC company. The original test page put four different examples under a single company name. We kept the same eligibility cases and gave each trade its own fictional company and link. Show a choice only when multiple sample services are available. Keep the business and service visible through corrections. This addresses the owner's question. It does not establish how often homeowners encounter the problem or how it affects bookings.

**Comprehension test to add.** Give a participant one link without naming the contractor. Ask which company would visit, what the fee covers and whether a time has been set. Then show a second company and repeat. Record any trade confusion or mistaken confirmation separately from ZIP-entry mistakes. No participant study has run.

**Promise to test.** “Check your area and service before you look for a time.” The original T07 page stopped at qualification. T08 adds a separate sample opening check. A request-only service needs office review. A matching ZIP, a price and a service name alone cannot promise a time. No referral, paid campaign or public booking link was created.

**What could change the design.** In the [proposed study](#proposed-field-test), alternate a supported home diagnostic and an office-reviewed estimate. Ask the participant to correct an out-of-area ZIP and say what happens next. Record whether they can recover unaided and whether they believe a time or visit is confirmed. Revise any wording that produces a false confirmation. Review failures by step and compare unsupported starts separately from abandoned eligible visits. No live analytics, participant research, conversion improvement or demand is claimed.

## Intake and estimate requests

January 1, 2027 · [T06.3](TICKETS/APP-035.md#sprint-21-trade-templates) · Desk research and a proposed test

**Homeowner decision.** Before asking for details, explain what the visit costs, what is included and who will confirm the time. On an estimate the homeowner requests a visit, then decides separately whether to authorize the work. The private preview cannot take a request. The marketing hypothesis is that clear scope and a visible fee will help a homeowner decide whether to proceed and give the office better information for the first call. No conversion, lead quality or no-show improvement has been measured.

| Evidence | Design choice | What would change it |
| --- | --- | --- |
| [Jobber’s online booking documentation](https://help.getjobber.com/en/articles/online-booking/) distinguishes assessments from job appointments. This shows a category convention. | Give the business a visit type per service. Use “Request an estimate visit” and explain the separate work quote. Require office review in this local version. | If a homeowner thinks a time or the job is confirmed, revise the promise and retest before enabling the action. |
| [GOV.UK guidance on structuring forms](https://www.gov.uk/service-manual/design/form-structure) recommends identifying a use for each answer and asking only relevant questions. [Baymard’s checkout research](https://baymard.com/research-articles/checkout-flow-average-form-fields) links effort to field count in ecommerce. That is indirect evidence for home services. | Start with no questions. Offer two per template, including “Not sure” among the answers. Two is a design choice for testing. Avoid open text, uploads or personal information. | If an answer would never change preparation, remove the question. If dispatchers need a follow-up despite the choices, test revised options before adding another field. |
| [W3C guidance on grouping controls](https://www.w3.org/WAI/tutorials/forms/grouping/) recommends naming related sets of form controls and exposing their relationships programmatically. | Group the visit choices, office questions and optional homeowner answers separately. Use visible labels. Show the office a sample summary. | A missing accessible name, ambiguous keyboard interaction or hidden answer after editing calls for a UI fix. Browser checks alone cannot establish usability. |

**Two examples.** For a tree assessment, quantity helps estimate the scope of a walkthrough and location helps prepare a route around the property. For a pest inspection, the pest type and affected area guide the first inspection conversation. Either can be unknown. These are suggested prompts for review by contractors. They do not determine price, eligibility or duration.

**How to evaluate.** In the [proposed field test](#proposed-field-test), show a paid tree estimate and a pay-at-visit pest inspection in alternating order. Before explaining the page, ask what the displayed fee covers, what is scheduled now and who takes the next step. Record each response separately. Ask the dispatcher what each selected answer would change. Compare accuracy, blank and uncertain responses, requests for help and abandonment for zero versus two questions. Treat a mistaken belief that work was booked as a reason to revise the copy. Recruit only with separate approval. No interview, analytics installation or outreach occurred here.

## What would make a contractor switch?

[Jobber](https://help.getjobber.com/en/articles/online-booking/) supports both assessments and jobs through booking forms. [Housecall Pro](https://www.housecallpro.com/industries/hvac-software/online-booking/) promotes HVAC booking from available times across channels. These vendor descriptions establish feature overlap. Test whether a small office wants a standalone page for one service before asking it to change dispatch software. Ask which existing steps the page would remove and which it would duplicate.

| Evidence | Design decision to test | Signal to revise |
| --- | --- | --- |
| In [Tinuiti’s survey](https://tinuiti.com/research-insights/research/home-services-marketing-study-2024/) of over 1,000 US homeowners, 58% preferred scheduling by phone. This measures preference across trades. | Position online booking as an after-hours option. Preserve a phone choice in a future live offering. | People call because they cannot tell what the fee covers or whether the time is confirmed. |
| [Appointment choice research](https://link.springer.com/article/10.1007/s11573-023-01161-9) found that availability affects perceived quality differently across services. HVAC was outside the study. | Show available local times and alternatives without invented scarcity. Distinguish arrival from visit duration. | People expect guaranteed completion at the end of an arrival window. |
| [Baymard’s checkout research](https://baymard.com/research-articles/checkout-flow-average-form-fields) links effort to the fields people must consider. | Show terms first. Check ZIP before asking for contact details. Let users edit the review without retyping. | Users lose their selections after correcting a ZIP or changing a time. |

Follow [W3C guidance on multi-page forms](https://www.w3.org/WAI/tutorials/forms/multi-page/) for step names, progress and revisiting selections. Follow [accessible feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) for plain-language errors and corrective actions. Verify comprehension with people before claiming accessibility or higher conversion.

### First contractor conversation

The [January 1 shortlist](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Pilot-Shortlist.xlsx) compares seven public brands across 16 company pages. Greater Cleveland matches the fictional test market. We looked for residential AC repair and evidence of a follow-up step. This selection favors callback workflows and cannot establish how common they are. Research priority is a suggestion for interviews. Ownership across businesses, other booking tools, interest, merchant status and eligibility remain unverified.

**First choice after outreach approval.** [PDR Comfort Systems](https://pdrcomfortsystems.com/ac-repair/) describes an owner-operated AC repair business in Twinsburg. Its [callback form](https://pdrcomfortsystems.com/contact/) gives us a concrete starting point. With consent, ask “Think of the last routine AC call that came in after closing. What happened before the customer had a firm time?” Ask which decisions needed a person and what would make them keep that process. Use a fictional example if the answer would identify a customer.

**Test a hard case.** [Air Rite Service](https://www.airrite-service.com/index.php/service-rates/) describes a conditional daytime rate with a fuel surcharge excluded. Its [nonemergency form](https://www.airrite-service.com/index.php/schedule-an-appointment/) promises a follow-up. In a future interview, ask what a customer should pay if the crew crosses a rate cutoff. Only consider an instant visit when the office can explicitly approve the total visit terms and protect the window. Otherwise keep the request unscheduled. Never infer a merchant’s terms from this research.

**Check the assumption.** [Buckeye](https://buckeyecomfortsolutions.com/air-conditioning-repair/) and [All Engineered](https://allengineeredhvac.com/air-conditioning-services-south-euclid-oh/) advertise online scheduling. The [Buckeye contact form](https://buckeyecomfortsolutions.com/contact/) describes a reply. The [All Engineered contact form](https://allengineeredhvac.com/contact-us/) describes a call. Verify whether an online path already reserves a real time. If it works well, ask what still fails before proposing a change. No live forms were tested.

### Marketing hypothesis for the pilot

Lead with a concrete benefit to the contractor. Try “Let homeowners book after you close. Start with one service and see which link brought in the visit.” The homeowner page names the local business, presents three services and prices and lets people decide before sharing details. The contractor message is a proposed interview prompt only. Show the task first so the pitch cannot influence task success. Ask how the last after-hours call was handled and what happened to the job. Compare that story with the demo. Do not publish performance or savings claims.

## Google readiness

| Channel | What must be true |
| --- | --- |
| Contractor site and optional Business Profile link | Start with a dedicated, crawlable booking page that lets people finish online. Where Booking is available, a [verified eligible profile](https://support.google.com/business/answer/13769188?hl=en) can [add its own link](https://support.google.com/business/answer/6218037?hl=en). Google provides [no booking performance data for custom links](https://support.google.com/business/answer/7475773?hl=en). |
| Appointments Redirect | [Google lists AC contractors](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/platform-policies). Match the merchant to Maps. Offer public services from licensed providers. [Landing page rules](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/integration-policies) allow a necessary ZIP check first. Avoid an initial login or payment barrier. Complete booking online and credit Google in the office view. |
| Service-area contractors | If customers never visit the office, [omit its public address](https://support.google.com/business/answer/9157481?hl=en). For Redirect, [Google requires](https://developers.google.com/actions-center/verticals/appointments/redirect/partner-portal/inventory/matching-guidelines) an active service-area profile, the office address in the Entity feed and manual matching in the partner portal. |
| Paid advertising | [US Local Services Ads bookings](https://support.google.com/localservices/answer/12059717?hl=en) require a verified advertiser, linked profile and supported booking partner. [Quote booking inside Google](https://developers.google.com/actions-center/verticals/local-services/e2e/overview) has limited access. |

For the proposed [Redirect partnership](https://developers.google.com/actions-center/verticals/appointments/redirect/overview), prepare [daily Entity, Action and Services feeds](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/feeds), [30-day referral attribution for completed bookings](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/conversion-tracking) and [sandbox and production reviews](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/integration-review). The [local source label](DATA_CONTRACTS.md) simulates attribution only. Keep referral tokens and personal data out of the preview.

### Partner qualification in parallel

Use the [field-by-field interest worksheet and pilot register](BOOKNOW_GOOGLE_QUALIFICATION.md) now. Google asks for five merchants’ Maps links on its [interest form](https://services.google.com/fb/forms/reservationsappointmentsonlinebooking-interestform/). Check one contractor’s [Business Profile link](BOOKNOW_CONTRACTOR_SETUP.md#google-business-profile-screening) independently while assembling merchant evidence. The [engineering checks](BOOKNOW_GOOGLE_FEED_CHECKS.md) cover later integration and reviews.

Keep the draft in the worksheet current. Obtain separate authorization before any recruiting, profile access, submission or live integration.

## Proposed field test

1. After separate approval, recruit five homeowners who recently arranged HVAC service and one dispatcher or owner from each of five consenting businesses. Include mobile and assistive technology users. Follow [small-round guidance](https://www.gov.uk/service-manual/user-research/plan-user-research-for-your-service) and [moderated testing practice](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing). Obtain consent, use fictional data and keep de-identified notes.
2. At `/book/cedar-air` ask “It’s after work. Your AC needs a routine check. You can be home next week. Show me what you’d do.” Supply a test ZIP. Ask what is booked, when someone will arrive, what is due and when. Repeat with an unsupported ZIP and a time taken in another tab.
3. At `/office/cedar-air` ask the dispatcher to find the appointment and explain its status and source. Compare references after repeated confirmation. Cancel and check availability with a fresh booking. Stop on a duplicate, false confirmation or cross-business disclosure.
4. Record first action, unaided completion, time, errors and comprehension. Proposed next-round criteria are at least four of five homeowners completing unaided and explaining the price and timing, all five offices interpreting the record correctly, and zero critical failures. Revise and retest missed tasks. Small samples cannot establish sales lift.
5. In a separately authorized live pilot, compare distinct confirmed appointments per eligible booking start by source and office hours. Exclude tests and retries. Count out-of-area visits, unavailable times, calls, cancellations and completed jobs separately. Require merchant approval of pay-at-visit terms and matching job and calendar evidence before calling a booking real.

**Future study of option D.** The 1A preview has fixed terms. In a mockup, ask a contractor to choose a rule for each fictional service and explain when a time is confirmed. All three rules require phone verification. A collects payment at the visit, B credits a deposit toward the bill and C requires office approval before scheduling. Ask a homeowner what is due now, what remains due and whether a time is booked. In a separately approved pilot, compare kept appointments, no-shows and abandoned bookings per 100 eligible starts by service and rule. No prices, defaults or live work are approved.

### Proposed moderated test of contractor setup and settings

After approval, give five contractors a blank demo with fictional data. Skip logos, financial details, SMS and live integrations. Ask without coaching, “You run Cedar & Air. Privately preview a $129 tune-up in your company colors. Customers pay at the visit. Try booking one and find it in the office.”

Pass if at least four of five reach a matching office record within ten minutes of starting setup and preview the name, colors and terms before booking.

Keep that tune-up exercise synthetic. The [Sprint 1 scheduler review](TICKETS/APP-035.md#sprint-1-review) leaves maintenance request-only. For a future pilot test, use a compatible diagnostic with explicit permission to pay at the visit. Start with two free windows and a daily online limit of one. Submit an estimate request. Require one unscheduled entry in Requests. Both windows must remain available. Book one diagnostic. The second window must close for online bookings. A service requiring a deposit must stay unavailable. Stop on any false confirmation, wrong amount or lost capacity from a request.

[After the pilot launches](TICKETS/APP-035.md#stripe-after-pilot-launch), revisit the deposit exercise separately. On another open day, ask what remains due on a $99 diagnostic after a $25 credit. Expect $74.
