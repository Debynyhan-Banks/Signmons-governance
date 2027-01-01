# BookNow messaging limits

**January 1, 2027 · Owner decision.** BookNow must earn at least **60% gross profit margin** on each paid plan. For every $100 of subscription revenue after discounts, credits and refunds, direct costs can be at most $40. As a conservative pricing check, apply the same limit to each upgrade’s added cost and added revenue. Unknown costs or nonpositive revenue leave the decision open.

Prices, allowances and controls below are proposals. The [pilot](TICKETS/APP-035.md#stripe-after-pilot-launch) has no customer charges. No live sends, payments or new release requirements follow from this decision.

## Proposed monthly limits per company

Offer a fixed subscription with a visible allowance. For sustained excess usage, show the total price and effective date of a higher plan and obtain agreement before a change. Declining keeps the current plan. No automatic tier switch, extra text charge or negative balance. A per-segment bill or separate paid pack would require changing the [subscription policy](PRICING_AND_FEES_POLICY.md#subscription-only-policy), pricing contracts and checks first.

| Proposed monthly plan | Outgoing SMS segments | Direct cost | Gross profit | Gross margin | Cost room above 60% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Basic at $35 | 0 | $12.38 | $22.62 | 64.6% | $1.62 |
| Plus at $89 | 500 | $31.41 | $57.59 | 64.7% | $4.19 |
| Higher volume at $139 | 1,000 | $45.16 | $93.84 | 67.5% | $10.44 |

**Why the proposed prices changed.** The previous $29 Basic and $109 higher plan returned 58.1% and 59.6%. The $79 Plus price cleared 60% by just $0.55 per month. The former $30 upgrade returned 56.6%. The revised prices leave room for variation while keeping the same text allowances.

**Assumptions.** The [editable cost model](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Messaging-Margins.xlsx) estimates 50 monthly bookings per company at full outgoing use. Basic uses email for service updates. The other plans add consented texts. Each plan includes separate phone verification, 1.10 successful checks, 1.25 attempted codes and four emails per booking. Allow 150 and 300 incoming segments respectively for the two texting plans. Reserve 1.5¢ per outgoing segment and 1.3¢ per incoming segment including carrier costs. Include $2 hosting, 10, 20 or 25 minutes of support at $30 an hour and one future U.S. subscription payment. The model rounds the 2.9% plus 30¢ card fee and 0.7% billing fee separately.

These gross profit estimates cover recurring direct costs. Include any additional direct costs such as allocated registration and onboarding in Assumptions row 11 before quoting. Recheck the actual net price after any discount. Acquisition, shared overhead and income tax are outside gross profit. No customer results have been observed.

**Upgrade test.** Basic to Plus adds $54 revenue and $19.03 cost, leaving $34.97 (64.8%). Plus to higher volume adds $50 revenue and $13.75 cost, leaving $36.25 (72.5%). The latter includes $7.50 for 500 more outgoing segments, $1.95 for replies, $2.50 for support and $1.80 for processing. If only the larger plan doubles to 100 bookings, that upgrade retains $32.44 (64.9%) with support time held fixed.

**Volume risk.** At 100 bookings Basic falls to 53.7%. Plus at that volume earns 60.4% on the whole plan but just 57.7% on the step up from a 50-booking Basic account. Check expected volume and support needs before recommending an upgrade.

**Review in the workbook.** Check plan and upgrade results in Margins rows 14 and 37. On Assumptions change B24 from $1.50 to $10 to test the higher campaign fee, then restore it. Change B12 from 50 to 100 to test a busier Basic account. Restore 50. Test each paid offer and its upgrade before choosing terms. A shortfall calls for a revised price, allowance or service cost before sale.

## How to prevent a surprise bill

1. **Show usage before sending.** Count [SMS segments](https://www.twilio.com/docs/glossary/what-sms-character-limit) after filling in links and names. Preview the count before saving templates. Show used, pending, remaining and the reset date for each business. Separate codes and incoming replies from the customer allowance. Exclude duplicate, blocked, spam and approved test traffic from the customer count. Retain actual costs internally.
2. **Warn and pause.** In the office dashboard and eligible email, alert once at 75% and 90% used. For Plus these are 375 and 450 segments. If the next complete message would exceed 500, withhold it. Pause optional texts when capacity runs out. Use permitted email or flag the office if unavailable. Keep bookings, cancellations, opt-outs and required verification intact. Never resend stale reminders after a reset.
3. **Cap provider spending independently.** Set a separately authorized budget per business and a shared spending limit before live use. Count fixed costs, inbound traffic, all attempts and pending charges. Reserve enough for remaining verification and essential notices before accepting an optional send. Reserve atomically to prevent concurrent sends spending the last unit twice. Stop new cost-bearing work if either budget or a required rate is unavailable. Keep unknown costs reserved until reconciled. A monthly reset cannot erase unresolved exposure.
4. **Protect verification.** Limit resends per destination, session and company. Never bypass a required phone check. If its budget is exhausted, show an assisted contact route without promising a booking or consuming a slot. The [existing $50 verification safety ceiling](VERIFICATION_UNIT_ECONOMICS.md) is inactive and separate from any customer allowance. It cannot protect a $29 plan by itself.

For paid plans, the communications budget is 40% of net subscription revenue less payment processing, support, hosting and other direct costs. The example allows $5.43, $20.10 and $35.80 respectively. Apply the lower of the available operating budget and the applicable safety limits. During an authorized free pilot, use a separately approved expense budget. A forecast cannot authorize spend.

**Costs that can still exceed the estimate.** [Inbound messages can remain billable](https://help.twilio.com/articles/223181648-Is-there-a-way-to-block-incoming-SMS-on-my-Twilio-phone-number-) even when outgoing messages stop. Monitor unusual traffic and route for operator review. A $10 [campaign](https://help.twilio.com/hc/en-us/articles/1260803965530) instead of $1.50 puts Plus at 55.2% in this example. Check actual registration, carrier mix and optional fees before offering a tier. Raise the fixed price or reduce the proposed allowance before sale if the target fails.

## Offline checks for a future implementation

- With 499 of 500 segments consumed, a two-segment message cannot send. When two one-segment sends compete, at most one proceeds. A second company’s allowance stays unchanged.
- A retry of a pending send cannot consume another customer credit. Reconcile a billable provider retry separately. Stop stale jobs after opt-out or cancellation.
- With 100% used and email unavailable, flag the office. Never cancel the visit, release time or start billing. Check the [pilot scorecard](BOOKNOW_PILOT_SCORECARD.md#proposed-messaging-cost-checks) before interpreting results.
