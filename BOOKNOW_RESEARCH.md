# BookNow research and first pilot

[APP-035, section 1A](TICKETS/APP-035.md) · January 1, 2027 · Local preview only

**Test one promise.** A homeowner can book after the office closes and the dispatcher sees the same appointment once. For fictional Cleveland contractor Cedar & Air, try “Choose a time for a 60-minute diagnostic. Pay $99 at the visit.” Use “See available times” before selection. Keep the preview label visible through confirmation. The example fee covers the diagnostic. It makes no promise about repair cost.

This is desk research and a proposed test. No Signmons interviews, conversion results, Google acceptance or real appointments are claimed.

## What would make a contractor switch?

[Jobber](https://help.getjobber.com/en/articles/online-booking/) supports both assessments and jobs through booking forms. [Housecall Pro](https://www.housecallpro.com/industries/hvac-software/online-booking/) promotes HVAC booking from available times across channels. These vendor descriptions establish feature overlap. Test whether a small office wants a standalone page for one service before asking it to change dispatch software. Ask which existing steps the page would remove and which it would duplicate.

| Evidence | Design decision to test | Signal to revise |
| --- | --- | --- |
| In [Tinuiti’s survey](https://tinuiti.com/research-insights/research/home-services-marketing-study-2024/) of over 1,000 US homeowners, 58% preferred scheduling by phone. This measures preference across trades. | Position online booking as an after-hours option. Preserve a phone choice in a future live offering. | People call because they cannot tell what the fee covers or whether the time is confirmed. |
| [Appointment choice research](https://link.springer.com/article/10.1007/s11573-023-01161-9) found that availability affects perceived quality differently across services. HVAC was outside the study. | Show available local times and alternatives without invented scarcity. Distinguish arrival from visit duration. | People expect guaranteed completion at the end of an arrival window. |
| [Baymard’s checkout research](https://baymard.com/research-articles/checkout-flow-average-form-fields) links effort to the fields people must consider. | Show terms first. Check ZIP before asking for contact details. Let users edit the review without retyping. | Users lose their selections after correcting a ZIP or changing a time. |

Follow [W3C guidance on multi-page forms](https://www.w3.org/WAI/tutorials/forms/multi-page/) for step names, progress and revisiting selections. Follow [accessible feedback guidance](https://www.w3.org/WAI/tutorials/forms/notifications/) for plain-language errors and corrective actions. Verify comprehension with people before claiming accessibility or higher conversion.

### Marketing hypothesis for the pilot

Lead with a concrete benefit to the contractor. Try “Let homeowners book after you close. Start with one service and see which link brought in the visit.” The homeowner page names the local business, presents three services and prices and lets people decide before sharing details. The contractor message is a proposed interview prompt only. Show the task first so the pitch cannot influence task success. Ask how the last after-hours call was handled and what happened to the job. Compare that story with the demo. Do not publish performance or savings claims.

## Google readiness

| Channel | What must be true |
| --- | --- |
| Contractor site and optional Business Profile link | Start with a dedicated, crawlable booking page that lets people finish online. Where Booking is available, a [verified eligible profile](https://support.google.com/business/answer/13769188?hl=en) can [add its own link](https://support.google.com/business/answer/6218037?hl=en). Google provides [no booking performance data for custom links](https://support.google.com/business/answer/7475773?hl=en). |
| Appointments Redirect | [Google lists AC contractors](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/platform-policies). Match the merchant to Maps. Offer public services from licensed providers. [Landing page rules](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/integration-policies) allow a necessary ZIP check first. Avoid an initial login or payment barrier. Complete booking online and credit Google in the office view. |
| Service-area contractors | If customers never visit the office, [omit its public address](https://support.google.com/business/answer/9157481?hl=en). For Redirect, [Google requires](https://developers.google.com/actions-center/verticals/appointments/redirect/partner-portal/inventory/matching-guidelines) an active service-area profile, the office address in the Entity feed and manual matching in the partner portal. |
| Paid advertising | [US Local Services Ads bookings](https://support.google.com/localservices/answer/12059717?hl=en) require a verified advertiser, linked profile and supported booking partner. [Quote booking inside Google](https://developers.google.com/actions-center/verticals/local-services/e2e/overview) has limited access. |

For a later [Redirect partnership](https://developers.google.com/actions-center/verticals/appointments/redirect/overview), prepare [daily Entity, Action and Services feeds](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/feeds), [30-day referral attribution for completed bookings](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/conversion-tracking) and [sandbox and production reviews](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/integration-review). The [local source label](DATA_CONTRACTS.md) simulates attribution only. Keep referral tokens and personal data out of the preview.

### Draft for a later partner inquiry

Signmons BookNow is a scheduling product for local service businesses. A homeowner chooses a service, checks the service area, reviews the visit fee and picks an arrival time on a merchant-specific page. The office sees a single booking with its referral source. Our first example is a fictional HVAC company in Cleveland, Ohio. Only the local simulation is available for review.

Before sending anything, verify the business contact and public domain, actual merchant count and geographic coverage, merchant consent, supported appointment types and service-area eligibility. Prepare one working public merchant link, user support and cancellation details, approved privacy terms and a sample booking that matches the merchant's calendar. These are proposed readiness checks. Google's [getting started instructions](https://developers.google.com/actions-center/verticals/appointments/redirect/overview) identify the partner interest form or a Google business development contact as the starting point. No application, commitment, account or partner access is implied.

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

For the first pilot, keep tune-ups payable at the visit and require office approval for estimates. Use a fresh day with two free windows and a daily online limit of one. Submit an estimate request. Require one unscheduled entry in Requests. Both windows must remain available. Book one tune-up. The second window must close for online bookings. A diagnostic requiring a deposit must stay unavailable. Stop on any false confirmation, wrong amount or lost capacity from a request.

[After the pilot launches](TICKETS/APP-035.md#stripe-after-pilot-launch), revisit the deposit exercise separately. On another open day, ask what remains due on a $99 diagnostic after a $25 credit. Expect $74.
