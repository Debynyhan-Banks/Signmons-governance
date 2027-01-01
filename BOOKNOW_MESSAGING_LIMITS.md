# BookNow messaging limits

**January 1, 2027 · Commercial proposal for review.** The owner wants protection against messaging losses. No amount, cap, channel mix or billing change has been approved. The [pilot](TICKETS/APP-035.md#stripe-after-pilot-launch) has no customer charges. No live sends, payments or new release requirements follow from this proposal.

## Proposed monthly limits per company

Offer a fixed subscription with a visible allowance. For sustained excess usage, show the total price and effective date of a higher plan and obtain agreement before a change. Declining keeps the current plan. No automatic tier switch, extra text charge or negative balance. A per-segment bill or separate paid pack would require changing the [subscription policy](PRICING_AND_FEES_POLICY.md#subscription-only-policy), pricing contracts and checks first.

| Illustrative plan | Ordinary outbound SMS segments | Service updates | Monthly contribution at full use |
| --- | ---: | --- | ---: |
| Basic at $29 | 0 | Email plus separate phone verification | $16.85 (58.1%) |
| Plus at $79 | 500 | Consented SMS and eligible email | $47.95 (60.7%) |
| Higher volume at $109 | 1,000 | Same services with more capacity | $64.92 (59.6%) |

Use the [editable cost model](outputs/01a15885-a473-75f0-8d48-1f5b6bd94994/BookNow-Messaging-Margins.xlsx) to test each account. The example assumes 50 bookings per company, four emails per booking, 1.10 successful checks and 1.25 attempted codes per booking. Allow 150 and 300 incoming segments respectively on the two texting plans. Reserve 1.5¢ per outgoing segment and 1.3¢ per incoming segment including carrier costs. Allow $2 hosting, 10, 20 or 25 support minutes at $30 an hour and one future U.S. subscription charge. No paid messaging extras. Figures exclude initial registration, onboarding, acquisition, shared overhead and tax. These are estimates before pilot observation.

**Upgrade test.** At the same booking volume the extra $30 covers $7.50 for 500 additional outbound segments, $1.95 for 150 more incoming segments, $2.50 for five more support minutes and $1.08 for processing on the same invoice. That leaves $16.97, or 56.6% of the increase. Another $1.97 in costs uses up the buffer above the proposed 50% target. If only the larger plan rises to 100 bookings, that difference falls to $13.16. Recheck both the total margin and the upgrade before setting terms.

## How to prevent a surprise bill

1. **Show usage before sending.** Count [SMS segments](https://www.twilio.com/docs/glossary/what-sms-character-limit) after filling in links and names. Preview the count before saving templates. Show used, pending, remaining and the reset date for each business. Separate codes and incoming replies from the customer allowance. Exclude duplicate, blocked, spam and approved test traffic from the customer count. Retain actual costs internally.
2. **Warn and pause.** In the office dashboard and eligible email, alert once at 75% and 90% used. For Plus these are 375 and 450 segments. If the next complete message would exceed 500, withhold it. Pause optional texts when capacity runs out. Use permitted email or flag the office if unavailable. Keep bookings, cancellations, opt-outs and required verification intact. Never resend stale reminders after a reset.
3. **Cap provider spending independently.** Set a separately authorized budget per business and a shared spending limit before live use. Count fixed costs, inbound traffic, all attempts and pending charges. Reserve enough for remaining verification and essential notices before accepting an optional send. Reserve atomically to prevent concurrent sends spending the last unit twice. Stop new cost-bearing work if either budget or a required rate is unavailable. Keep unknown costs reserved until reconciled. A monthly reset cannot erase unresolved exposure.
4. **Protect verification.** Limit resends per destination, session and company. Never bypass a required phone check. If its budget is exhausted, show an assisted contact route without promising a booking or consuming a slot. The [existing $50 verification safety ceiling](VERIFICATION_UNIT_ECONOMICS.md) is inactive and separate from any customer allowance. It cannot protect a $29 plan by itself.

For paid plans, calculate the communications budget as price × (1 − target margin) less payment processing, support and hosting. At 50% this gives $6.16, $24.36 and $35.78 respectively. Apply the lower of the available operating budget and the applicable safety limits. During an authorized free pilot, use a separately approved expense budget. A forecast cannot authorize spend.

**Costs that can still exceed the estimate.** [Inbound messages can remain billable](https://help.twilio.com/articles/223181648-Is-there-a-way-to-block-incoming-SMS-on-my-Twilio-phone-number-) even when outgoing messages stop. Monitor unusual traffic and route for operator review. A $10 [campaign](https://help.twilio.com/hc/en-us/articles/1260803965530) instead of $1.50 puts Plus at 49.9% in this example. Check actual registration, carrier mix and optional fees before offering a tier. Raise the fixed price or reduce the proposed allowance before sale if the target fails.

## Offline checks for a future implementation

- With 499 of 500 segments consumed, a two-segment message cannot send. When two one-segment sends compete, at most one proceeds. A second company’s allowance stays unchanged.
- A retry of a pending send cannot consume another customer credit. Reconcile a billable provider retry separately. Stop stale jobs after opt-out or cancellation.
- With 100% used and email unavailable, flag the office. Never cancel the visit, release time or start billing. Check the [pilot scorecard](BOOKNOW_PILOT_SCORECARD.md#proposed-messaging-cost-checks) before interpreting results.
