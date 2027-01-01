# BookNow messaging limits

**January 1, 2027 · Owner decision.** BookNow must earn at least **60% gross profit margin** on each paid plan. For every $100 of subscription revenue after discounts, credits and refunds, direct costs can be at most $40. As a conservative pricing check, apply the same limit to each upgrade’s added cost and added revenue. Unknown costs or nonpositive revenue leave the decision open.

The owner approved the [three subscription terms](PRICING_AND_FEES_POLICY.md#booknow-subscription-terms) for post-pilot planning on January 1. The [decision](TICKETS/APP-035.md#booknow-subscription-terms) leaves booking limits, text allowances and controls open for pilot validation. The [pilot](TICKETS/APP-035.md#stripe-after-pilot-launch) is free. No live sends, payments or new release requirements follow from this decision.

## Basic first and managed messaging

January 1, 2027 · [Owner decision](TICKETS/APP-035.md#sprint-5--test-reminder-changes) · Product direction only

Debynyhan Banks approved launching Basic first and preparing Plus in parallel. The assisted pilot remains free. The approved subscription terms remain unchanged. Retest allowances, verification costs, registration costs and the 60% gross margin floor before selling. No provider was configured and no message was sent.

| Area | Basic | Plus |
| --- | --- | --- |
| Phone verification | Signmons plans to use Twilio Verify solely for verification codes | Same, separate from optional text reminders |
| Service updates | Email confirmations, reminders and changes with appropriate permission | Email plus optional appointment texts once approved for the business |
| US local-number texting | No appointment texts and no business campaign prerequisite for verification-only use of Verify | Signmons manages the business registration, sending number and approved appointment messaging use case before enabling texts |
| Scheduling | Business authorizes its Google Calendar for instant booking. Request-only services may operate without it. | Same |

**Onboarding design.** Signmons manages the provider accounts. A contractor supplies accurate business details and any required attestations. Plan a Twilio subaccount per texting business with its own business profile, registered brand, appointment campaign and sender. Keep the business’s settings, consent, usage and costs isolated. No individual Twilio or email provider login should be needed for the office or homeowner. Approval for one business cannot enable another business. Follow [Twilio’s software vendor onboarding guide](https://www.twilio.com/docs/messaging/compliance/a2p-10dlc/onboarding-isv) and [verification guidance](https://www.twilio.com/docs/messaging/compliance/a2p-10dlc). Recheck eligibility and provider terms before implementation. A code must never carry an appointment update.

**Pilot decision.** Before real Basic use, verify the approved phone check, email delivery, permissions, opt-out behavior, failures and actual costs separately. Test the calendar connection for instant services. Keep Plus texts disabled until the relevant registration, customer consent, delivery and spending checks pass. Test both paths locally while approvals are outstanding. A Google Calendar connection is independent of the Google partnership process. [Calendar permission guidance](https://developers.google.com/workspace/calendar/api/auth) · [Google qualification](BOOKNOW_GOOGLE_QUALIFICATION.md).

**Local example.** [T15](DATA_CONTRACTS.md#booknow-visit-reminders) compares scheduled reminders with fictional prior email permission. Texts start off. The 24-hour interval is a test choice. The [T13 phone example](DATA_CONTRACTS.md#booknow-contact-check) illustrates a Plus-style choice. Neither demonstration authorizes or implements live delivery, an actual provider account, subscription checks or a usage allowance.

## Proposed monthly limits per company

Offer a fixed subscription with a visible allowance. For sustained excess usage, show the total price and effective date of a higher plan and obtain agreement before a change. Declining keeps the current plan. No automatic tier switch, extra text charge or negative balance. A per-segment bill or separate paid pack would require changing the [subscription policy](PRICING_AND_FEES_POLICY.md#subscription-only-policy), pricing contracts and checks first.

| Monthly billing | Proposed outgoing SMS segments per month | Direct cost | Gross profit | Gross margin | Cost room above 60% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Basic at $50 | 0 | $12.91 | $37.09 | 74.2% | $7.09 |
| Plus at $109 | 500 | $32.13 | $76.87 | 70.5% | $11.47 |
| Higher volume at $169 | 1,000 | $46.24 | $122.76 | 72.6% | $21.36 |

The former monthly examples of $35, $89 and $139 now apply only as monthly equivalents with annual prepayment. Test the same proposed monthly usage across all terms. Calculate card and billing fees once per full invoice and include recurring costs for every month covered.

**Assumptions.** The [editable cost model](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Messaging-Margins.xlsx) estimates 50 monthly bookings per company at full outgoing use. Basic uses email for service updates. The other plans add consented texts. Each plan includes separate phone verification, 1.10 successful checks, 1.25 attempted codes and four emails per booking. Allow 150 and 300 incoming segments respectively for the two texting plans. Reserve 1.5¢ per outgoing segment and 1.3¢ per incoming segment including carrier costs. Include $2 hosting, 10, 20 or 25 minutes of support at $30 an hour and one future U.S. subscription payment. The model rounds the 2.9% plus 30¢ card fee and 0.7% billing fee separately.

These gross profit estimates cover recurring direct costs. Include any additional direct costs such as allocated registration and onboarding in Assumptions row 11 before quoting. Recheck the actual net price after any discount. Acquisition, shared overhead and income tax are outside gross profit. No customer results have been observed.

## Prepaid terms and upgrades

Amounts below cover the entire prepaid term at 50 bookings each month. Gross profit excludes the separate optional setup service.

| Prepaid term | Total due | Direct cost | Gross profit | Gross margin | Cost room above 60% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Basic · six months | $240 | $73.80 | $166.20 | 69.3% | $22.20 |
| Plus · six months | $594 | $189.15 | $404.85 | 68.2% | $48.45 |
| Higher volume · six months | $894 | $271.65 | $622.35 | 69.6% | $85.95 |
| Basic · annual | $420 | $145.14 | $274.86 | 65.4% | $22.86 |
| Plus · annual | $1,068 | $373.67 | $694.33 | 65.0% | $53.53 |
| Higher volume · annual | $1,668 | $538.67 | $1,129.33 | 67.7% | $128.53 |

**Upgrade test.** Compare the added gross profit with the added revenue for two plans of the same duration. For monthly billing, moving from Basic to Plus adds $59 in revenue and $19.22 in cost, leaving $39.78. The step from Plus to higher volume adds $60 in revenue and $14.11 in cost, leaving $45.89. Each comparison uses a complete term. Midterm changes and proration remain undecided.

| Incremental gross margin | Monthly | Six months | Annual |
| --- | ---: | ---: | ---: |
| Basic to Plus | 67.4% | 67.4% | 64.7% |
| Plus to higher volume | 76.5% | 72.5% | 72.5% |

**Volume risk.** Each additional booking adds an estimated $0.0762 in verification and email when support, regular texts and replies stay fixed. Annual Basic reaches exactly 60% at 75 bookings per month under those assumptions. That leaves no room for higher costs. At 100 bookings per month Basic falls to 59.7% on six months and 54.6% annually, while monthly billing yields 66.6%. Annual Plus at 100 earns 60.7% overall, yet the upgrade from annual Basic at 50 to annual Plus at 100 earns only 57.7%. These are sensitivity tests. Actual limits still require pilot evidence.

**Review in the workbook.** Check all nine prices, six upgrades and the 100-booking scenario on Terms. Check monthly plan and upgrade results in Margins rows 14 and 37. In a copy, change Assumptions B24 from $1.50 to $10 to test the higher campaign fee, then restore it. Check expected usage and costs for both the existing and proposed plan before any sale. A shortfall requires a revised allowance, cost or separately approved price.

## How to prevent a surprise bill

1. **Show usage before sending.** Count [SMS segments](https://www.twilio.com/docs/glossary/what-sms-character-limit) after filling in links and names. Preview the count before saving templates. Show used, pending, remaining and the reset date for each business. Separate codes and incoming replies from the customer allowance. Exclude duplicate, blocked, spam and approved test traffic from the customer count. Retain actual costs internally.
2. **Warn and pause.** In the office dashboard and eligible email, alert once at 75% and 90% used. For Plus these are 375 and 450 segments. If the next complete message would exceed 500, withhold it. Pause optional texts when capacity runs out. Use permitted email or flag the office if unavailable. Keep bookings, cancellations, opt-outs and required verification intact. Never resend stale reminders after a reset.
3. **Cap provider spending independently.** Set a separately authorized budget per business and a shared spending limit before live use. Count fixed costs, inbound traffic, all attempts and pending charges. Reserve enough for remaining verification and essential notices before accepting an optional send. Reserve atomically to prevent concurrent sends spending the last unit twice. Stop new cost-bearing work if either budget or a required rate is unavailable. Keep unknown costs reserved until reconciled. A monthly reset cannot erase unresolved exposure.
4. **Protect verification.** Limit resends per destination, session and company. Never bypass a required phone check. If its budget is exhausted, show an assisted contact route without promising a booking or consuming a slot. The [existing $50 verification safety ceiling](VERIFICATION_UNIT_ECONOMICS.md) is inactive and separate from any customer allowance. It exceeds the entire monthly Basic communications budget.

For paid plans, the communications budget is 40% of net subscription revenue less payment processing, support, hosting and other direct costs. For monthly billing this leaves $10.90 for Basic, $27.38 for Plus and $46.72 for higher volume. For prepaid plans calculate the budget over the full term and reserve for the remaining months. For example, annual Basic has $68.58 for all twelve months. Apply the lower of the available operating budget and the applicable safety limits. During an authorized free pilot, use a separately approved expense budget. A forecast cannot authorize spend.

**Costs that can still exceed the estimate.** [Inbound messages can remain billable](https://help.twilio.com/articles/223181648-Is-there-a-way-to-block-incoming-SMS-on-my-Twilio-phone-number-) even when outgoing messages stop. Monitor unusual traffic and route for operator review. A $10 monthly [campaign fee](https://help.twilio.com/hc/en-us/articles/1260803965530) instead of $1.50 puts Plus at 62.7% with monthly billing, 59.6% with six-month prepayment and 55.5% annually at 50 bookings per month. Check actual registration, carrier mix and optional fees before offering a tier.

## Offline checks for a future implementation

- With 499 of 500 segments consumed, a two-segment message cannot send. When two one-segment sends compete, at most one proceeds. A second company’s allowance stays unchanged.
- A retry of a pending send cannot consume another customer credit. Reconcile a billable provider retry separately. Stop stale jobs after opt-out or cancellation.
- With 100% used and email unavailable, flag the office. Never cancel the visit, release time or start billing. Check the [pilot scorecard](BOOKNOW_PILOT_SCORECARD.md#proposed-messaging-cost-checks) before interpreting results.
