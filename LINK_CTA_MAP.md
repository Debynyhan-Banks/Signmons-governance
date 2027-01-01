# Link and CTA Map

## BookNow pilot · local only

In the [separate sample setup](http://127.0.0.1:4190/setup/cedar-air), choose **Follow a test visit from start to finish**. Switch between **Diagnostic** and **Tune-up**. Select **Verify code** using the displayed sample. For a tune-up choose **Request a visit**, **Office view** and **Approve request** before returning to **Homeowner view**. Accept the visit and select **Confirm test visit**. Compare the reference in **Office view**. In **Homeowner view**, **Cancel visit** opens a separate choice between **Keep visit** and **Confirm cancellation**. **Refresh** checks the saved result.

Open [Cedar & Air office day](http://127.0.0.1:4189/day-demo/cedar-air/office) from setup. **Pause online booking** and **Resume online booking** control new visits. **Homeowner view** shows the current review or saved outcome. Agree to the fee before **Confirm test visit**. **Refresh** checks the saved state. **Office view** returns to visits, openings and waiting requests.

Open [Cedar & Air visit reminders](http://127.0.0.1:4189/reminder-demo/cedar-air) or choose **Test Cedar & Air visit reminders** in setup. **Basic** and **Plus** show separate samples. **Save preferences** applies reminder choices. **Simulate reschedule** stops old reminders. **Delivery failed** and **No reply** flag the office. **Refresh** reads the saved result. **New example** replaces only the selected sample.

Open the [Cedar & Air request inbox](http://127.0.0.1:4189/inbox-demo/cedar-air) or choose **Open the Cedar & Air request inbox** in setup. **Approve request** leaves the calendar open. **Review offer** shows the sample customer the time, fee and exclusions. **Confirm test visit** requires agreement and rechecks the crew. **Refresh inbox** reads the saved outcome.

Open the [Cedar & Air phone check](http://127.0.0.1:4189/contact-demo/cedar-air) or select **Try a Cedar & Air phone check** from setup. **Get sample code** displays an example. **Verify code** enables fee review on success. **Get office help** provides guidance without booking or submitting a request. **Start over** begins a new example. **Text me a reminder** is optional. **Confirm test visit** requires fee agreement. **Check status** reads the latest result.

Open the [Cedar & Air cancellation demo](http://127.0.0.1:4189/cancel-demo/cedar-air) or select **Cancel a Cedar & Air test visit** from setup. **Cancel visit** opens a decision. **Keep visit** returns without a change. **Yes, cancel visit** targets the original reference. **Check calendar** verifies a pending result. **Refresh** reads status. **Book replacement** needs an available time and a new fee agreement.

Open the [Cedar & Air recovery demo](http://127.0.0.1:4189/recovery-demo/cedar-air) or follow **Check a pending Cedar & Air visit** in setup. Select **Lost reply**, **Time taken**, **Save failed** or **No match yet**, agree to the fictional fee and select **Start test visit**. **Check calendar** reads the original event and can complete a matching visit. **Refresh** only reads status. **View record IDs** appears on confirmation. The homeowner message is a preview only.

Open the [Cedar & Air test visit](http://127.0.0.1:4189/visit-demo/cedar-air) directly or select **Confirm a Cedar & Air test visit** in setup. Review the terms, check the fee agreement and select **Confirm test visit**. **Check status** reads the receipt. **View office records** opens the three records in the same tab. **View record IDs** reveals the job and event links. **Homeowner view** returns to the tab’s receipt. On another tab, open the [office records](http://127.0.0.1:4189/visit-demo/cedar-air/office) to inspect the sample after the slot is taken.

Open [Cedar & Air crew schedule](http://127.0.0.1:4189/capacity-demo/cedar-air) directly or through **Try the Cedar & Air capacity demo** in setup. **Overlapping visits** and **Daily limit** switch sample days. Choose one visit or **Run both**. **Refresh** reads the day again. **Pause online** and **Resume online** affect future online availability. **Block time** and **Unblock time** change the 10–10:30 a.m. interval if it is free. **Reset sample** restores the chosen day only. **View homeowner demo** opens Tuesday's eligibility check in a separate tab. Use **Check again** to see the effect on the opening.

Use **Check eligibility for approved services** in setup to open the private check in another tab. The separate review links are [Cedar & Air](http://127.0.0.1:4189/eligibility-demo/cedar-air) for HVAC, [Oak Valley Tree Care](http://127.0.0.1:4189/eligibility-demo/oak-valley) for a tree estimate and [Clover Pest Care](http://127.0.0.1:4189/eligibility-demo/clover-pest) for a pest inspection. No customer-facing link switches companies. Review a service and its terms → **Check ZIP code** → choose the sample address, property, system where relevant and urgency → **Check eligibility**. **Edit visit details** returns to the same choices. **Change service or ZIP** or **Change ZIP** clears the result. A new approval requires reloading the terms. Only an eligible result offers **Check openings**. Show the service date, on-site time and zone or a clear message when there is no opening. Recheck against the latest schedule. Edits clear the result. Nothing is held or booked.

At `/setup/cedar-air` select an existing service or **Add service** → choose a **Trade** and **Service template** → choose **Service visit** or **Estimate visit** → review the name, description, fee and duration → select optional **Homeowner questions** → choose a rule and responsible party → **Save draft** → review the terms → acknowledge → **Approve version**. Use **Keep editing** or **Discard changes** if switching with unsaved changes. Use **Preview** on mobile. A stale tab must **Reload saved version** before saving again. For estimates, **Office review** is fixed and **Request an estimate visit** is disabled. Selecting sample answers changes the local summary only. All homeowner actions that would request a visit or select a time stay disabled.

At `/requests` choose **Save rule** → **Send request** → **Replay same request**. Match one reference in the office. **Refresh** checks the receipt without submitting again. No slot, charge or external action.

Choose service, ZIP and arrival time → review → confirm or change selection → cancel or start over at `/book/cedar-air`. Open the office view at `/office/cedar-air` to inspect the synthetic record and source. No externally published CTA.

Purpose: remove dead links and ambiguous CTA behavior.

## Public CTA Contract

| Location | CTA Label | Route/Action | Capture Requirement | Backend | Delivery Ticket |
| --- | --- | --- | --- | --- | --- |
| Header nav | Demo | `/demo` | optional (demo flow captures) | `POST /api/marketing/try-demo` | FE-008 |
| Home hero | Watch a Real Call / See How Much Revenue You're Losing | `/demo`, `/contact` | demo: optional / contact: yes (email minimum) | `POST /api/marketing/try-demo`, `POST /api/marketing/lead-capture` | FE-008 + FE-007 |
| Pricing plans | Book Revenue Demo / Build My AI Dispatcher / Talk to Sales | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-007 + BE-002 |
| Pricing plan card (Starter) | Start Early Access | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-016 |
| Pricing plan card (Growth) | Book Revenue Demo | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-016 |
| Pricing plan card (Pro) | Build My AI Dispatcher | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-016 |
| Pricing plan card (Enterprise) | Talk to Sales | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-016 |
| Pricing page (ROI helper) | Calculate Your Revenue | `/roi-calculator` | none | none required | FE-013 |
| Business Rules page | Book Revenue Demo / See Live Demo | `/contact`, `/demo` | contact: yes (email minimum) / demo: optional | `POST /api/marketing/lead-capture`, `POST /api/marketing/try-demo` | FE-010 |
| Brand Voice page | Book Revenue Demo / See Live Demo | `/contact`, `/demo` | contact: yes (email minimum) / demo: optional | `POST /api/marketing/lead-capture`, `POST /api/marketing/try-demo` | FE-011 |
| Dispatch and Scheduling page | Book Revenue Demo / See Live Demo | `/contact`, `/demo` | contact: yes (email minimum) / demo: optional | `POST /api/marketing/lead-capture`, `POST /api/marketing/try-demo` | FE-012 |
| Revenue Dashboard page | Get My Revenue Audit / Book Revenue Demo | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-013 |
| ROI Calculator page | Book a Revenue Recovery Demo | `/contact` | yes (email minimum) | `POST /api/marketing/lead-capture` | FE-013 |
| Contact form | Submit | `/contact` form submit | yes (email minimum, required) | `POST /api/marketing/lead-capture` | FE-007 + BE-002 |
| Contact success | Live Demo | `/demo` | none | none | FE-008 |
| Footer nav | Demo | `/demo` | optional | `POST /api/marketing/try-demo` | FE-008 |

## CallDesk operator navigation

- Dispatch board "View notification center" -> `/app/notifications` (`SCR-APP-021`, APP-013). Read-only `GET /communications/sms/history`; verified owner/admin/dispatcher tenant access required. No send, replay or template-edit action.
- Notification center "Dispatch board" -> `/app/dispatch` (`SCR-APP-014`, APP-008).

## Rules

- CTA routes must resolve in `SCREEN_ROUTE_API_MATRIX.md`.
- No `#` dead links for primary conversion CTAs.
- Demo route must use live demo API flow.
- Contact conversion must persist backend lead record with email minimum.
- Pricing CTAs must stay tier-intent aligned:
  - Starter -> early access
  - Growth -> revenue demo
  - Pro -> AI dispatcher buildout
  - Enterprise -> sales conversation
