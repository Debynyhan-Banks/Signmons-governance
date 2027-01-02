# BookNow contractor setup and settings

[APP-035](TICKETS/APP-035.md) · January 1, 2027 · Design proposal for review

**[Sprint 10 · Practice recovery](TICKETS/APP-035.md#sprint-10--rehearse-operational-failures)** In the [local drill](http://127.0.0.1:4202/operations.html), switch Cedar to overflow. Pause new Cedar bookings, escalate the missed reply and acknowledge as backup. Restore Cedar service visits while paused. Verify that the original visit still matches and Maple’s approved request has no time reserved. Resume Cedar and check the seven entries. If uncertain, use Refresh. Stop if the result stays unverified. This exercise sends no messages and establishes no live support coverage.

**[Sprint 10 · Review both offices](TICKETS/APP-035.md#sprint-10--repeat-the-full-journey)** Open the [two-office guide](http://127.0.0.1:4201/full-journey.html) and use code 246810. Approve a Maple request with the sample calendar disconnected. In Cedar, book January 12, move the same visit to January 19 and cancel it. Reconnect Maple overflow and refresh both Maple views. Match the original request and stop before confirming. The homeowner must still agree to a time. Use fictional details only.

**[Sprint 9 · Check a slow confirmation](TICKETS/APP-035.md#sprint-9--check-accessibility-and-recovery)** Wait for the pending message to clear. In the same tab, choose **Refresh** in guided setup or **Check status** on the original booking page. Compare the fee, date and reference with the matching office example. If you still cannot verify them, stop before booking again. Keep the local preview running. Only use fictional data.

**[Sprint 9 · Rehearse private setup](TICKETS/APP-035.md#sprint-9--prepare-the-usability-review)** Open the [contractor card](http://127.0.0.1:4200/usability-review.html#owner) and compare it with the [moderator instructions](http://127.0.0.1:4200/usability-guide.html#c). The rehearsal uses an isolated blank example and a $129 diagnostic. It leaves the existing saved trial on 4199 alone. Use the [blank observation sheet](http://127.0.0.1:4200/usability-review.html#notes) for review only. No time or participant outcome has been observed.

**[Sprint 9 · Try guided setup](TICKETS/APP-035.md#sprint-9--guide-the-first-private-booking)** Open [one private sample](http://127.0.0.1:4199/guided-demo/cedar-air). Choose a fictional business name and optional color. Save an unfinished fee with **Save and exit**, return and finish the diagnostic. Choose pay at visit and Crew 1. Compare **Preview** with the test terms before locking them. After confirmation choose **Check office records**. This local example uses fixed hours and one ZIP. It stops at a private match. Other rules and trades remain in their earlier examples. [What was tested](BOOKNOW_RESEARCH.md#finishing-a-private-setup).

**First result to test** An owner can preview one branded service, make a private test booking and find it in the office within ten minutes. Time starts at a blank setup for an existing authorized business. Signup, identity checks and public launch are separate. The ten minutes are a usability target. No study has run.

The owner chose [a separate booking rule per service](TICKETS/APP-035.md#per-service-booking-rules). The screen designs, example fees, time limits and rollout below are proposals. The original booking demo has one fictional company, fixed hours and prices, no phone or payment data and no durable storage. The [separate Sprint 1 fixture](TICKETS/APP-035.md#sprint-1-review) persists synthetic requests without reserving a time. Neither is a public booking page.

**[Sprint 3 · Eligibility](DATA_CONTRACTS.md#booknow-service-eligibility)** After approval, open **Check eligibility for approved services** in the editor. Compare a supported and unsupported sample address. Review the difference between a service that qualifies for an availability check and one requiring office review. Newly saved drafts stay out of the homeowner check until approved. Review [Cedar & Air](http://127.0.0.1:4189/eligibility-demo/cedar-air), [Oak Valley Tree Care](http://127.0.0.1:4189/eligibility-demo/oak-valley) and [Clover Pest Care](http://127.0.0.1:4189/eligibility-demo/clover-pest) separately. These are fictional companies. Each example has its own service list and address choices. A private office can still set up multiple trades. Its approved list is independent of the demos.

**[Sprint 3 · Check openings](DATA_CONTRACTS.md#booknow-sample-openings)** In Cedar’s diagnostic example use ZIP 44113, 101 Sample Lane, Residential, Heating and Standard visit. After **Check eligibility**, choose **Check openings**. The customer sees the [Tuesday visit](#a-tuesday-the-contractor-can-check) from 9:30 to 10:30 a.m. Eastern. **Check again** refreshes the sample day without holding it.

**[Sprint 2.1 · Intake and estimates](DATA_CONTRACTS.md#booknow-intake-and-estimate-visits)** Choose **Service visit** for the listed service or **Estimate visit** for a quote first. Check the name, description, exclusions, fee and duration. Choose only the questions that will help the team prepare. An estimate requires office review. Pick **Office team**, save and approve the terms. Try sample answers in **Preview** and compare what the office would see. These answers clear when you switch services. [Research and test plan](BOOKNOW_RESEARCH.md#intake-and-estimate-requests).

**[Sprint 2.1 · Multiple services](DATA_CONTRACTS.md#booknow-multiple-services)** Choose **Add service** for another offer. It can reuse a template with its own name, description, fee, duration, exclusions and rule. The sample office can compare saved offers and approve each version independently. Each new service copies the selected business details once. Later branding edits apply only to the selected offer. Setup is local and private. There is no live customer menu or service-specific questionnaire.

**[Sprint 2.1 · Trade templates](TICKETS/APP-035.md#sprint-21-trade-templates)** The earlier template preview kept a single private offer at a time. Select a trade, then choose one of two examples. Check what is included, adjust minutes and exclusions, set a fee and choose who is responsible. Changing the service clears its price and rule. Compare a pest inspection with an office-reviewed tree assessment. The 11 trades are examples. The planned pilot is still HVAC. No measured setup time or trade-specific Google eligibility is established.

**[Sprint 2 setup](TICKETS/APP-035.md#sprint-2--business-setup)** The original local office screen covered one diagnostic, a wordmark without a logo, one ZIP, four US time zones and one example assignee per rule. An owner or admin fixture can save a draft, preview the homeowner terms on a phone and approve a version privately. Crew 1 and Office team are fictional assignments. Calendar connections, real identities, public booking, follow-up deadlines and the timed study remain outstanding.

**Calendar decision** Each company can connect its crew’s Google Calendar for instant booking or explicitly offer request-only services without a calendar. Signmons will store each company’s bookings and requests independently of Google Calendar. The office will manage services, pause bookings and change or cancel visits in BookNow. Google Calendar remains the crew’s calendar. In the first version, edits there won’t automatically change BookNow records. If the calendar disconnects, pause instant booking, preserve each service’s rule and keep existing request-only services available.

## First visit

**First pilot.** Each contractor explicitly chooses pay at visit (A) or office approval (C) per service. [Stripe work follows the first live BookNow pilot launch](TICKETS/APP-035.md#stripe-after-pilot-launch). Keep services requiring a deposit (B) unavailable and preserve their rules.

Start with **Set up one service**. Offer **Save and exit** and return to the first unfinished step. Use the same fields in Settings later. Show the homeowner preview alongside each choice on desktop and behind **Preview** on mobile. Preserve inputs on errors, name the field to fix and show progress in words. Never require a logo, personal contact details or a live connection to try a sample.

| Step | Contractor action | What they see before continuing |
| --- | --- | --- |
| 1 · Business · 2 min | Confirm public business name, time zone, service ZIPs and an optional color. Use the name as a wordmark until a logo is ready. | A branded mobile page and a check of one inside and one outside ZIP. Keep private addresses off the page. |
| 2 · Service · 3 min | Start from a template or a blank offer. Name the visit, describe what is included and excluded, set the fee and duration, choose A or C and review the terms. | A plain-language customer summary of what is due, when, and whether the customer can reserve a time. No rule is active until explicitly saved. |
| 3 · Schedule or follow-up · 3 min | For A, choose one qualified crew, its hours and occupied times, travel allowance, minimum notice, protected time and daily online limit. For each C service, choose a follow-up owner and a realistic response window. | The next opening and why other times are unavailable, or a sample callback promise. A request-only business can skip calendar setup. |
| 4 · Try it · 2 min | Review in a private draft. Use a sample household, simulated verification and synthetic results. Try a visit or send a request, then open the office view. | Match the reference, service, amount, source and result. For C, verify an unscheduled request and unchanged capacity. Save the draft or return to edit. |

**Ready for review** means the test worked. Saving, testing or leaving setup never publishes a page. Separate demo records from real jobs and exclude them from reports. A failed test should open the relevant setting with the error in context.

## Owner-led professional setup

Debynyhan Banks plans to personally onboard the first 25 businesses that choose assistance. Aim for **60 minutes of total work per business**, including preparation and corrections. Pilot setup is complimentary. Self-service stays free. The optional $149 one-time service is planned for after the pilot under the [setup terms](PRICING_AND_FEES_POLICY.md#booknow-professional-setup). No charge is active.

| Target time | Private setup checklist |
| --- | --- |
| 0–10 min | Confirm the business name, branding, time zone and service area. Preview the mobile page. |
| 10–25 min | Review services, fees and durations. Have the contractor choose the booking rule for each. Keep deposit services unavailable during the pilot. |
| 25–40 min | Check Google Calendar readiness, crew hours, travel and protected slots for instant visits. Agree on a callback owner and deadline for requests. |
| 40–50 min | Run the private test above with a sample household. Match the office result and verify that only a confirmed visit takes a slot. |
| 50–60 min | Have the contractor find the test record and demonstrate pausing new bookings. Record unresolved steps and who will handle them. Keep the draft private. |

Where applicable, flag Google Business Profile link eligibility and SMS registration needs before quoting. Include assistance time in the estimate. The business controls its own accounts. Never request passwords or promise approval. This private checklist makes no live changes.

Use the [cost record](BOOKNOW_PILOT_SCORECARD.md#owner-led-setup-costs) to track a case number, actual minutes by step, any rework and its cause, and whether the test and walkthrough passed. Count follow-up work once in total labor, even after the session. Review recurring issues and actual costs against the [60% margin floor](TICKETS/APP-035.md#messaging-cost-protection) before expanding the service.

## Google Business Profile screening

Screen one contractor’s own booking link before quoting setup. [Actions Center](https://developers.google.com/actions-center/verticals/appointments/redirect/overview) has a separate partner process. Use the [qualification plan](BOOKNOW_GOOGLE_QUALIFICATION.md) to track both paths. This checklist authorizes no account access or publication.

- [ ] **Business type.** Record whether customers can visit a staffed location with permanent signage. If the crew only visits customers, record [service area only](https://support.google.com/business/answer/9157481?hl=en). Keep private addresses hidden. Neither business type guarantees Booking.
- [ ] **Profile.** Record category, region and verification status. For a future authorized review, have the contractor confirm their verified profile offers [Booking → Add link or Add another link](https://support.google.com/business/answer/6218037?hl=en). Check for an existing link on the same domain and confirm there are fewer than 20 existing Booking links.
- [ ] **Destination.** Check the [business link rules](https://support.google.com/business/answer/13769188?hl=en). Record the direct public URL of a booking page dedicated to that business and location. Google must be able to crawl the page and load its assets before any phone verification. A homeowner must be able to finish booking there. Keep callback requests off this link.
- [ ] **Existing booking path.** Record the current provider and destination. A [profile link can take precedence](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/launch-and-monitoring) and prevent a partner button from appearing. Preserve the working link. Review any switch, rollback and subsequent visibility with the contractor before seeking approval for changes.

Record the case number, date, evidence for each answer and who owns any gap. Mark **Hold** for a domain conflict or any failed or unknown check. If all pass, mark **Ready for owner review**. Google still reviews the link.

**Offline example · Cedar & Air · Hold.** The fictional preview has no verified profile or public URL. A simulated confirmation cannot establish eligibility.

## What each homeowner sees

Every path requires phone verification before submission. For the proposed test, use a simulated result. Never collect a number, send a code or take a payment in the demo. Keep permission for reminders separate from verification and marketing. Provide an assisted alternative for someone who cannot receive a text.

| Example service | Customer promise | Office result |
| --- | --- | --- |
| A · Seasonal tune-up | “$129 at the visit. 60 minutes. Repairs quoted separately.” | After verification, terms and a successful availability recheck, one booking takes a slot. |
| B · Diagnostic (future only) | “$99 visit. Pay $25 today and $74 at the visit.” Show cancellation and refund terms before commitment. | The deposit counts once. Confirm only when the payment and the booking both succeed. A mismatch goes to office review. Do not charge again on an uncertain result. |
| C · Replacement estimate | “Request an estimate. We’ll call by the next business day. No time is reserved.” | One request in the office inbox. Approval alone reserves nothing. Agree on a time and recheck availability before confirming. |

Keep requests off instant booking links. A missing capability, unclear fee or invalid deposit must block that offer from going live. Never silently switch a service to an easier rule. Show a clear fix and keep unrelated, valid offers independent.

## A Tuesday the contractor can check

The [T08 preview](DATA_CONTRACTS.md#booknow-sample-openings) uses Cedar & Air’s approved $99 diagnostic. The earlier example used a tune-up. The current tune-up is office-only. On Tuesday, January 5, 2027 the sample crew works 8 a.m. to noon Eastern. Each diagnostic needs 60 minutes on site and 30 minutes for travel and wrap-up. The simulated clock reads 7 a.m. The sample schedule requires two hours’ notice, checks starts every 30 minutes and allows at most two online visits. Dispatch protects the last hour.

| Local time | Status | Effect |
| --- | --- | --- |
| 8–9:30 a.m. | Existing phone booking including travel. Calendar busy from 8–9 overlaps that job. | Unavailable online |
| 9:30–11 a.m. | Diagnostic on site through 10:30. Travel and wrap-up through 11. | One sample start at 9:30 a.m. |
| 11 a.m.–noon | Protected for dispatch | Unavailable online |

**One opening remains on a fresh sample day.** The online limit is a ceiling. A pending estimate request consumes no time or online allowance. The demo below tests shared time. The following checks still need a confirmed booking. A confirmed diagnostic at 9:30 should close it for both online and office bookings. If dispatch books it first, offer the customer a new time without losing their details. If a cancellation is verified, recalculate against all remaining limits before reopening. A reminder that goes unanswered can flag a visit for follow-up. It cannot cancel the visit.

## Check shared capacity

Open the [office demo](http://127.0.0.1:4189/capacity-demo/cedar-air). These fictional days use the Eastern time zone. Try **Run both** on each day. A new check of the homeowner demo reads Tuesday's latest state. The saved private office remains independent.

| Day | Two proposed visits | What the office should see |
| --- | --- | --- |
| Overlapping visits · Tuesday, January 5 | Online diagnostic 9:30–10:30 a.m. and phone visit 10–10:30 a.m. Each needs 30 minutes for travel. | A single visit takes the time. The other no longer fits. A conflicting block leaves the winner in place. |
| Daily limit · Wednesday, January 6 | Online diagnostics at 9:30 a.m. and noon. Both fit around the protected hour, with travel. | One takes the day's online allowance. The other stays unavailable even though its time is still unassigned. |

Try **Pause online** before either visit. A phone visit can still use free time. Pausing after a visit preserves it. On a fresh day **Block time** protects 10–10:30 a.m. and **Unblock time** releases that block. **Reset sample** clears only changes to that demo day. No actual appointment is created.

## Try both booking paths

Use the separate [Cedar & Air setup](http://127.0.0.1:4190/setup/cedar-air). Two fictional services are already approved for this example. Check their prices and rules. **Follow a test visit from start to finish** opens the homeowner view. This local review uses one sample household in ZIP 44113. No phone or account is needed.

**Review.** In [Diagnostic](http://127.0.0.1:4190/journey-demo/cedar-air/a/homeowner), enter the displayed sample code **246810** and choose **Verify code**. Review the $99 fee and time, check the agreement and select **Confirm test visit**. Compare the three references in **Office view**. In **Homeowner view**, choose **Cancel visit** and **Confirm cancellation**. Verify the same three rows now say Canceled. In [Tune-up](http://127.0.0.1:4190/journey-demo/cedar-air/c/homeowner), verify the sample code, choose **Request a visit**, then **Office view** and **Approve request**. No time is held. Return to **Homeowner view**, agree to the $129 visit and repeat the confirmation, comparison and cancellation.

The diagnostic is Tuesday, January 12, 2027, 9:30–10:30 a.m. Eastern. The tune-up is Thursday, January 21, 9:30–10:45 a.m. Eastern. Each includes a separate travel allowance. The request number starts with RQ. Only a confirmed visit has a BN reference. If a reply is unclear, choose **Refresh** to read the saved outcome before continuing. A canceled example stays canceled. Review its original reference in both views. Do not enter customer details.

## Try the office day

From Cedar & Air setup choose **Open the Cedar & Air office day**. This is one fictional Basic workday on Thursday, January 28, 2027. The clock is fixed at 7 a.m. Eastern. Jordan’s $99 visit ends at 9 a.m. Allow 30 minutes for travel. Maya Chen owes Sam a reply by 5 p.m. about a $129 tune-up. That request takes no crew time.

**Review.** Open the [Cedar & Air office day](http://127.0.0.1:4189/day-demo/cedar-air/office). Find Jordan’s 8 a.m. phone visit and Sam’s unscheduled website request. Select **Pause online booking** and **Homeowner view**. The opening should be hidden. Return via **Office view**, choose **Resume online booking**, then **Homeowner view**. Agree to the $99 diagnostic fee and select **Confirm test visit**. Compare the reference with Alex’s 9:30 a.m. visit in **Office view**. Expect two visits, one waiting request and zero openings. All times are Eastern.

**Two tabs.** Leave the homeowner review open, pause from the office and try confirming from the earlier page. No visit should be added. Resume, then select **Refresh** and check the fee again. If already booked, compare the existing reference. The sample persists across restarts. **Google (sample)** is a fictional source. There is no live connection, dispatch or payment.

## Try visit reminders

[Basic comes first](BOOKNOW_MESSAGING_LIMITS.md#basic-first-and-managed-messaging). Signmons plans to manage verification and email. Each contractor connects a Google Calendar for instant bookings. A business can select request-only service without one. For Plus, gather the business registration information and confirm provider approval before enabling optional US appointment texts. No contractor Twilio account is required by this design.

**Review.** Open [Cedar & Air visit reminders](http://127.0.0.1:4189/reminder-demo/cedar-air). On **Basic**, select **Delivery failed** for email. Check that the office sees a follow-up and the visit stays booked. Switch to **Plus**. Check **Text me a reminder**, then **Save preferences** and **Simulate reschedule**. The old reminders should stop. Uncheck texts, save and choose **No reply** on the new email. Select **Refresh**. Expect the same booking reference, a follow-up and no active reminders. **New example** resets only the selected sample.

The two fictional examples have separate booking references. Both use prior email permission and a sample 24-hour interval. The office controls simulate outcomes without delivery. A sample move changes only the reminder example. No one is contacted.

## Try the request inbox

**Review.** Open the [Cedar & Air request inbox](http://127.0.0.1:4189/inbox-demo/cedar-air). Check Maya Chen’s January 20 reply deadline on both requests. Select **Approve request** for Alex and Sam. Neither has a reservation. On Alex’s card select **Review offer**. Check the January 21 visit from 9:30 to 10:45 a.m. Eastern and the $129 fee. As the sample customer, check the agreement and select **Confirm test visit**. Return to the inbox and reload. Expect one saved booking reference for Alex. Sam remains approved and needs another time.

Both sample requests already passed a fictional phone check. The office may approve service without promising a time. Replacement parts and repairs cost extra. This exercise offers a single time. The office must follow up on an unscheduled request. Nobody is contacted. Earlier phone and setup examples stay independent.

## Try the phone check

**Review.** Open the [Cedar & Air phone check](http://127.0.0.1:4189/contact-demo/cedar-air). Choose **Get sample code**. Try the fictional value `000000` three times, each time selecting **Verify code**. Reload, then choose **Get office help**. The office guide reserves no time and contacts nobody. Choose **Start over**, then **Get sample code**. Enter the displayed sample `246810` and select **Verify code**. Check that no visit is booked yet. Agree to the sample $99 fee, leave **Text me a reminder** unchecked and select **Confirm test visit**. Reload the same tab. Expect the same reference and reminders off.

This example uses one fictional phone and appointment. The optional reminder choice applies to that visit only. Closing the booking tab can lose access to its receipt. Another independent tab sees a taken time after confirmation. No actual reminders or office requests are sent.

## Cancel a test visit

**Review.** Open the [Cedar & Air cancellation demo](http://127.0.0.1:4189/cancel-demo/cedar-air). On **Time restored**, note the original reference. Choose **Cancel visit** and **Keep visit**. The booking stays confirmed. Choose **Cancel visit** again and **Yes, cancel visit**. When the time reopens, accept the example $99 fee and choose **Book replacement**. Reload and compare the new reference with the original. Repeat the cancellation steps for **Lost reply**. **Refresh** keeps the time held until **Check calendar** verifies cancellation. In **New conflict**, cancellation succeeds but travel prevents rebooking. The examples retain their results.

The homeowner decision and office schedule appear together for local review. Only the original test visit can be canceled. A pending result keeps the time off the market. The office must verify that the correct calendar entry was canceled. No message or payment is sent.

## Check a pending visit

Open the [Cedar & Air recovery demo](http://127.0.0.1:4189/recovery-demo/cedar-air). Select a case, agree to the example fee and choose **Start test visit**. On **Lost reply** and **Save failed**, note the pending reference and choose **Check calendar**. The same reference should become confirmed with one calendar create attempt. **Time taken** has no booking and no create attempt. In **No match yet**, checking again leaves the visit pending and the time held. A pending reference alone does not mean a technician is scheduled.

**Refresh** reads the saved state. These examples persist. To avoid duplicates, do not start a second booking when the first result is uncertain. No customer message is sent and no external calendar is used.

## Compare the test visit

The [Cedar & Air test visit](http://127.0.0.1:4189/visit-demo/cedar-air) uses a separate day. After the diagnostic fee is accepted and the test visit confirmed, compare the receipt with the [office records](http://127.0.0.1:4189/visit-demo/cedar-air/office). The sample booking, job and calendar entry should all show the same reference, Tuesday, January 12, 2027, 9:30–10:30 a.m. Eastern and a $99 fee payable at the visit. The fee covers one diagnostic. Parts and repairs cost extra. Expand **View record IDs** to compare the two job IDs. A different event ID identifies the calendar entry. A new tab cannot claim the occupied time. The original tab can read its receipt on reload. The preview sends no text and schedules no actual service.

## Returning to the dashboard

Open to **Today** once the first test is complete. The dispatcher needs to see which visits are booked, what needs follow-up and what can still be sold.

| Area | Main action | Protection |
| --- | --- | --- |
| Today | See the next arrival, remaining openings and items needing attention. Pause new online bookings or block time. | Show the effect before saving. A pause or block never removes an existing appointment. Flag conflicts for review. |
| Requests | Assign, review, decline or arrange a time. Show the promised response deadline. | Keep requests outside the calendar and separate from confirmed visits. |
| Visit list | See upcoming visits and open the crew’s Google Calendar when connected. | A service cannot reopen occupied or blocked time. Recheck shared availability, including travel and protected time. Block confirmation if a conflict exists or availability is uncertain. |
| Services | Add, edit or pause an offer. Preview the exact fee, rule and homeowner wording. | Keep agreed terms on existing bookings. Require fresh review of changed terms before a new customer commits. |
| Settings | Edit branding, service areas, schedule limits, notification choices and booking links. | Restrict policy changes to authorized owners or admins. Keep office actions within assigned permissions. Explain any missing prerequisite. |

**Later, after live approval**, require working calendar and job reconciliation for instant booking, a reachable office contact and approved customer policies. Verify the applicable phone, payment and messaging capabilities before offering them. Review and publish an exact version separately. Keep the last approved version while editing. Let the business share its own page and compare kept visits by source. Google partner review is separate.

## Smallest proposed build

1. **Prove isolation and durability.** Reuse the [organization draft and approval pattern](ORGANIZATION_ONBOARDING_MVP.md) and existing scheduling and job services. Store one explicitly chosen service rule and one synthetic request without reserving a time. Retry and restart. Recover exactly one request for the correct company. A second company with the same service name must neither see nor change it. Preserve the existing demo as a reference. A profile description cannot override scheduling or payment policy.
2. **Test one complete path.** Start with A for one crew and the private preview. Verify that a durable booking survives restart, remains private to its company and matches one job and one test calendar event. Test editing, saving, resuming, a collision with a phone booking, cancellation and the timed tune-up portion of the [contractor usability exercise](BOOKNOW_RESEARCH.md#proposed-moderated-test-of-contractor-setup-and-settings). Choose A for this test because it exercises calendar protection without depending on a payment connection. The contractor still has to select it.
3. **Extend only after the first path works.** Add the C request inbox. Exercise A and C for the same service at two companies. Save the B settings exercise, simulated credited deposits and recovery from uncertain outcomes for after the first live pilot launch. Defer advanced routing, multi-location controls, custom domains and campaign features. Live activation needs a separate decision.

**Review question** Could the office safely offer the last free opening without losing time to unapproved requests? If the office cannot reliably account for its existing bookings, keep instant booking unavailable and let the owner explicitly choose a request-only service. Measure completed visits and abandonment by service. Do not treat a high number of submitted forms as success.
