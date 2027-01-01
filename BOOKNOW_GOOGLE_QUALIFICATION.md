# BookNow Google qualification

[APP-035](TICKETS/APP-035.md#google-qualification-preparation) · January 1, 2027 · G12 on hold · Public requirements reviewed · No submission

**Start with one contractor and prepare for five.** An eligible contractor can add a booking link independently of Signmons becoming a Google partner. The [Google partner interest form](https://services.google.com/fb/forms/reservationsappointmentsonlinebooking-interestform/) asks for Google Maps links for five of the platform’s merchants. The [pilot](BOOKNOW_PILOT_SCORECARD.md) already targets five businesses. Use that same group where the businesses agree to participate. An interview alone gives no permission to represent a merchant.

## Two routes to review

| Route | Earliest useful result | Current evidence and next check |
| --- | --- | --- |
| A contractor’s [Business Profile booking link](https://support.google.com/business/answer/6218037?hl=en) | A homeowner opens that contractor’s page from Google and finishes a booking online. | **Hold.** No verified profile or public destination in this work. [Screen one business](BOOKNOW_CONTRACTOR_SETUP.md#google-business-profile-screening) for Booking availability, then verify a dedicated, crawlable page under the [link rules](https://support.google.com/business/answer/13769188?hl=en). Check the published result separately after approval. |
| Signmons as an [Appointments Redirect partner](https://developers.google.com/actions-center/verticals/appointments/redirect/overview) | Google accepts Signmons for onboarding. A later integration can send people from Search and Maps into a merchant’s BookNow flow. | **Hold.** No approved form or Google decision recorded. Complete the worksheet and merchant evidence below while product work continues. Google also allows starting through an existing business development contact if one is confirmed. |

Google controls availability and placement. Do not promise a particular button, a response or a review date. A custom link, a Calendar connection and a Google partnership are three different outcomes. No Stripe integration is needed to assemble this material. [Google gives existing profile details priority](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/launch-and-monitoring). A direct link can prevent the partner button appearing later. Preserve working links and review the transition with each merchant.

## Partner interest worksheet

Use the [public form](https://services.google.com/fb/forms/reservationsappointmentsonlinebooking-interestform/) as the source of truth. Recheck its current fields before seeking approval to submit. Keep contact details, agreements and merchant identifiers in approved private records. Record only dates, status and non-identifying evidence references here.

| Form topic | Draft or fact to verify | Responsible party |
| --- | --- | --- |
| Legal entity, trading name, website, headquarters | **Open.** Signmons BookNow is the product name. Confirm the legal name, business name, public website and headquarters country independently. | Owner |
| Existing integrations | **Unknown.** Verify any Actions Center partner ID and Merchant Center ID. A Cloud project number cannot answer these fields. | Owner |
| Platform, business type and services | **Draft.** Web scheduling software for service businesses. Aim for general appointment booking with Home Services covering HVAC. Match the available primary and additional choices to services actually offered. Skip dining, offers and exclusive healthcare branches. | Product |
| Region and estimated locations at Google launch | **Open.** Proposed pilot in the United States, North America. Confirm actual coverage and forecast locations from committed merchants. Five pilot candidates do not establish a launch forecast. | Partnerships |
| Merchant profiles and agreements | **Open.** Prepare five distinct merchant Maps links, comma-separated. Confirm the actual signed-agreement answer independently. See the register below. | Partnerships |
| Example scheduling page and URL ownership | **Open.** Provide a working merchant destination and verify who owns its URL. The form allows an explanation if no example is available. Confirm the ownership answer against the live choices before sending. | Product and owner |
| Contact and legal details | **Open.** Confirm submitter’s name, title and Google-compatible work email. Check NDA status, authorized legal contact, legal address and any existing Google contact as applicable. | Owner |
| Terms and submission | **Untouched.** The authorized representative reviews the exact answers, Google terms and privacy notice and decides whether to submit. | Owner |

**Draft explanation if a merchant page is still unavailable**

> Signmons BookNow is in local development for home service businesses. Our prototype shows how a homeowner selects a service, checks the service area, reviews the fee and chooses a time on a contractor-branded page. We have no public merchant booking page to share yet. We are preparing a pay-at-visit pilot for HVAC contractors and are interested in Appointments Redirect.

The form invites online booking providers. Confirm the product fits that description at submission time. The explanation option does not establish eligibility. The form asks for five examples and separately asks for a launch estimate. It gives no guaranteed acceptance threshold. Review the interest form as soon as its answers can be supported. [Partner Portal setup](https://developers.google.com/actions-center/verticals/appointments/redirect/integration-steps/setup) and integration reviews come after Google approves onboarding.

## Merchant evidence register

**0 of 5 examples verified in this review.** Actual merchant count is unknown. Each row is an empty slot. A private record should identify the reviewer, date, merchant, Maps listing, authority to name it, agreement status, provider credentials, fulfillable services, destination and any existing booking provider. Verify that a service-area profile belongs to the correct operator. Never use a prospect, a duplicate location or the fictional Cedar & Air example to fill a row.

| Pilot slot | Maps link and permission | Direct agreement | Profile and booking page | Next evidence |
| --- | --- | --- | --- | --- |
| 01 | Unknown | Unknown | Unverified | Screen the first consenting contractor |
| 02 | Unknown | Unknown | Unverified | Confirm independent merchant and listing |
| 03 | Unknown | Unknown | Unverified | Confirm independent merchant and listing |
| 04 | Unknown | Unknown | Unverified | Confirm independent merchant and listing |
| 05 | Unknown | Unknown | Unverified | Confirm independent merchant and listing |

For the form, count a profile example only after matching the business and confirming permission. For a feed, [Google requires a direct contract](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/compliance-requirements) and the ability to deliver each service. Link a merchant opt-out route in the Partner Portal. Remove merchants when contracts end. Process opt-outs and remove suspended or discontinued merchants within five business days. Assign a support owner and verify removal before launch.

## Product and engineering review

1. **Prove a real booking path.** [Google lists AC contractors](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/platform-policies). Propose a residential AC diagnostic under [rule A](TICKETS/APP-035.md#per-service-booking-rules) with verified phone and explicit merchant approval to pay at the visit. Show a licensed provider, service and terms up front. Ask for ZIP first only when needed. No opening login or payment barrier. Confirm one matching appointment, job and calendar event. Test a competing booking, cancellation and recovery. These checks remain open.
2. **Keep requests separate.** The [Sprint 1 result](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/905ceb10bf1eefb286cbbb88a312080f79c7d165/evidence/APP-035/sprint-01.md) is a saved request with no reserved time. Tune-ups remain request-only pending scheduling compatibility. Deposits are outside the pilot. A service-specific link must preselect the right service. Share all supported bookable inventory for that merchant under the [integration rules](https://developers.google.com/actions-center/verticals/appointments/redirect/policies/integration-policies).
3. **Prepare for Google review.** Use the [feed and conversion checks](BOOKNOW_GOOGLE_FEED_CHECKS.md) to assess matching, attribution, sandbox and production separately. [Service-area matching](https://developers.google.com/actions-center/verticals/appointments/redirect/partner-portal/inventory/matching-guidelines) requires the office address in the feed and manual matching. Preserve the hidden public address. Before going live, review [automatic Ads account matching](https://developers.google.com/actions-center/verticals/appointments/redirect/local-service-ads/overview-and-eligibility) with affected merchants. No campaign, spend or account change is authorized.

**Review now.** Run the fictional company through the profile screen. It stops before publication. Compare the five open rows with the form and the request proof with the booking test. Both routes remain on hold. Revisit the [scorecard](BOOKNOW_PILOT_SCORECARD.md#google-qualification-progress) when new evidence arrives. Any outreach, account access, application, profile change or live test needs separate approval.
