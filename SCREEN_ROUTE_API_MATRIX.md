# Screen Route API Matrix

## BookNow pilot · local only

- `SCR-BN-001` at `/book/cedar-air` uses `GET /api/cedar-air/availability`, `POST /api/cedar-air/bookings`, read-only `POST /api/cedar-air/status` by intent and `POST /api/cedar-air/cancel`.
- `SCR-BN-002` at `/office/cedar-air` uses `GET /api/cedar-air/office`. This is a synthetic demonstration with no authenticated office access. Never expose it to a public network.
- `SCR-BN-003` at `/requests` on a separate loopback server uses `GET /api/requests`, `POST /api/requests/rule`, `POST /api/requests` and read-only `POST /api/requests/status`. Company selection is server-side. No scheduling route is exposed.
- `SCR-BN-004` at `/setup/cedar-air` on port 4189 uses GET and PUT at `/api/setup/cedar-air`, POST at its `/approve` suffix and GET at `/approvals/{revision}` under the same resource. GET `/catalog` under that resource supplies [trade templates](DATA_CONTRACTS.md#booknow-trade-templates) and [versioned intake questions](DATA_CONTRACTS.md#booknow-intake-and-estimate-visits). PUT saves the visit type and enabled question IDs. The preview sends no answers. GET `/services` lists all office offers. Under `/services/{id}`, GET, PUT, approval and history use the same [service contract](DATA_CONTRACTS.md#booknow-multiple-services). All require the server’s sample office context. See the [setup contract](DATA_CONTRACTS.md#booknow-sprint-2).
- `SCR-BN-005` at `/eligibility/cedar-air` on port 4189 reads approved versions from the private setup. Open [Cedar & Air](http://127.0.0.1:4189/eligibility-demo/cedar-air), [Oak Valley Tree Care](http://127.0.0.1:4189/eligibility-demo/oak-valley) or [Clover Pest Care](http://127.0.0.1:4189/eligibility-demo/clover-pest) for separate in-memory examples. Prefix any of these paths with `/api` for GET offers. Append `/zip` and `/check` for read-only POSTs under the [T07 contract](DATA_CONTRACTS.md#booknow-service-eligibility). Append `/openings` for the [read-only schedule check](DATA_CONTRACTS.md#booknow-sample-openings) using the same inputs as `/check`. No reservation endpoint.
- `SCR-BN-006` at `/capacity-demo/cedar-air` on port 4189 shows two fictional office days. GET and POST `/api/capacity-demo/cedar-air/{scenario}` follow the [shared capacity contract](DATA_CONTRACTS.md#booknow-shared-capacity). The `overlap` day feeds Cedar's demo `/openings` check. The `limit` day is independent. No private approval or appointment changes.
- `SCR-BN-007` uses `/visit-demo/cedar-air` and its `/office` view on port 4189. GET `/api/visit-demo/cedar-air` and `/office` read the sample terms and verified records respectively. POST `/confirm` submits the agreed test visit. POST `/status` reads the original intent. See the [test visit contract](DATA_CONTRACTS.md#booknow-test-visit).
- `SCR-BN-008` uses `/recovery-demo/cedar-air` on port 4189. GET `/api/recovery-demo/cedar-air/{scenario}` reads the current office state. POST on that route starts the selected sample or checks an existing reference. See the [calendar recovery contract](DATA_CONTRACTS.md#booknow-calendar-recovery).
- `SCR-BN-009` uses `/cancel-demo/cedar-air` on port 4189. GET `/api/cancel-demo/cedar-air/{scenario}` reads status. POST cancels the original visit, verifies a pending result or requests a replacement under the [cancellation contract](DATA_CONTRACTS.md#booknow-cancellation).
- `SCR-BN-010` uses `/contact-demo/cedar-air` on port 4189. POST `/api/contact-demo/cedar-air` checks status, starts the simulation, verifies the sample code, shows help or confirms a visit under the [contact contract](DATA_CONTRACTS.md#booknow-contact-check).
- `SCR-BN-011` uses `/inbox-demo/cedar-air` on port 4189. GET `/api/inbox-demo/cedar-air` reads two assigned requests. POST to the same path approves a request or confirms one agreed offer under the [request inbox contract](DATA_CONTRACTS.md#booknow-request-inbox).
- `SCR-BN-012` uses `/reminder-demo/cedar-air` on port 4189. GET `/api/reminder-demo/cedar-air/{basic|plus}` reads the sample. POST to the same path saves choices, simulates a change or outcome, or starts a fresh example under the [reminder contract](DATA_CONTRACTS.md#booknow-visit-reminders).
- `SCR-BN-013` uses `/day-demo/cedar-air/{office|homeowner}` on port 4189. GET `/api/day-demo/cedar-air/{office|homeowner}` reads the selected view. POST to office pauses or resumes. POST to homeowner confirms the reviewed visit under the [office day contract](DATA_CONTRACTS.md#booknow-office-day). On the journey server this same route manages the [shared booking pause](DATA_CONTRACTS.md#booknow-shared-pause) across both paths.
- `SCR-BN-014` uses `/journey-demo/cedar-air/{a|c}/{homeowner|office}` on port 4190. GET the same path with `/api` prepended to read the selected view. POST to verify, request, approve, confirm or cancel under the [complete path contract](DATA_CONTRACTS.md#booknow-complete-path). The isolated review copy uses 4191. Both paths check the [shared booking pause](DATA_CONTRACTS.md#booknow-shared-pause) at confirmation.
- `SCR-BN-015` uses `/calendar-demo/{company}` on 4192. GET and PUT `/api/calendar-demo/{company}` read and save the choice under the [calendar selection contract](DATA_CONTRACTS.md#booknow-calendar-selection). Only the matching fixture can see Cedar or Maple settings. The Cedar reviewer includes SCR-BN-004 setup, SCR-BN-013 office controls and both SCR-BN-014 paths. The standalone day checkout is unavailable here. On 4193 POST to the same settings API simulates disconnect or explicit reconnection. SCR-BN-013 resume checks the calendar version. SCR-BN-014 blocks confirmations while retaining request intake. See [recovery](DATA_CONTRACTS.md#booknow-calendar-recovery).

Purpose: canonical alignment between screen IDs, frontend routes, and backend APIs.

## Public Marketing (Current Phase)

| Screen ID | Route | UI Owner Repo | Backend Endpoint(s) | Contract Dependency | Delivery Ticket | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `SCR-PUB-001` | `/` | `signmons-marketing-web-feat-marketing-site` | none required | n/a | FE baseline shipped | implemented |
| `SCR-PUB-006` | `/pricing` | `signmons-marketing-web-feat-marketing-site` | none required (static MVP), optional pricing-catalog API (post-MVP) | `PricingPlan`, `SubscriptionEntitlement`, `SubscriptionInvoiceRule`, `PaymentPolicy` | FE baseline shipped + FE-016 (subscription-only reconciliation) | correction required |
| `SCR-PUB-007` | `/demo` | `signmons-marketing-web-feat-marketing-site` | `POST /api/marketing/try-demo`, `GET /api/marketing/try-demo/:leadId`, `POST /api/marketing/try-demo/status` | marketingLead/try-demo contract | FE-008 | implemented |
| `SCR-PUB-009` | `/contact` | `signmons-marketing-web-feat-marketing-site` | `POST /api/marketing/lead-capture` | FE-007 lead-capture contract | FE-007 + BE-002 | implemented |
| `SCR-PUB-010` | `/privacy`, `/terms`, `/sms-terms` | `signmons-marketing-web-feat-marketing-site` | none required | n/a | FE-006 | implemented |
| `SCR-PUB-011` | `/done-for-you-setup` | `signmons-marketing-web-feat-marketing-site` | none required | `BusinessRuleSet`, `TenantBrandProfile` (messaging dependency) | FE-009 | implemented |
| `SCR-PUB-012` | `/business-rules` | `signmons-marketing-web-feat-marketing-site` | none required | `BusinessRuleSet`, `DispatchPolicy`, `PaymentPolicy` | FE-010 | implemented |
| `SCR-PUB-013` | `/brand-voice` | `signmons-marketing-web-feat-marketing-site` | none required | `TenantBrandProfile` | FE-011 | implemented |
| `SCR-PUB-014` | `/dispatch-scheduling` | `signmons-marketing-web-feat-marketing-site` | none required | `SchedulingWindow`, `Appointment`, `DispatchPolicy` | FE-012 | implemented |
| `SCR-PUB-015` | `/revenue-dashboard` | `signmons-marketing-web-feat-marketing-site` | none required (static MVP), optional revenue-summary API (post-MVP) | `RevenueEvent`, `UsageMetricEvent` | FE-013 | pricing correction required |
| `SCR-PUB-016` | `/roi-calculator` | `signmons-marketing-web-feat-marketing-site` | none required (calculator model in FE), optional ROI estimate API (post-MVP) | `PricingPlan`, `SubscriptionEntitlement`, `UsageMetricEvent`, `RevenueEvent` | FE-013 + FE-016 | pricing correction required |
| `SCR-PUB-017` | `/compare/answering-services` | `signmons-marketing-web-feat-marketing-site` | none required | n/a | FE-014 | placeholder |
| `SCR-PUB-018` | `/compare/field-service-software` | `signmons-marketing-web-feat-marketing-site` | none required | n/a | FE-014 | placeholder |
| `SCR-PUB-019` | `/customer-technician-experience` | `signmons-marketing-web-feat-marketing-site` | none required | `NotificationPolicy`, `CustomerProfile`, `Appointment` | FE-015 | placeholder |

## APP Sequence (Owner-Approved CallDesk-First)

| Screen ID | Route | UI Owner Repo | Backend Endpoint(s) | Contract Dependency | Delivery Ticket | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `SCR-APP-012` | `/app/intake-review` | backend app surface | `GET /jobs/intake-review`, `GET /jobs/intake-review/:jobId`, `POST /jobs/:jobId/readiness/review` | intake/job readiness contract | APP-006 | implementation verified; release pending |
| `SCR-APP-013` | `/app/urgency-review` | backend app surface | `GET /jobs/urgency-review`, `GET /jobs/urgency-review/:jobId`, `POST /jobs/:jobId/urgency/override`, `POST /jobs/:jobId/escalations` | urgency classification and escalation review contract | APP-007 | released |
| `SCR-APP-014`, `SCR-APP-017` | `/app/dispatch` | backend app surface | `GET /jobs/dispatch-board`, `GET /jobs/dispatch-board/:jobId`, `POST /jobs/:jobId/assignments`, `POST /jobs/:jobId/assignments/cancel`, `POST /jobs/:jobId/escalations` | dispatch board and technician assignment contract | APP-008 | released |
| `SCR-TECH-001`, `SCR-TECH-002`, `SCR-TECH-003` | `/app/technician` | backend app surface | `POST /jobs/technician-links/:technicianId`, `GET /technician/jobs`, `GET /technician/jobs/:jobId`, `POST /technician/jobs/:jobId/status` | technician mobile job workflow contract; APP-013 Lifecycle and Technician Calendar Guards | APP-009; APP-013 hardening | APP-009 released and real-phone accepted 2026-09-02; APP-013 provisional hold/no-action UI in review, synthetic desktop/390px only |
| `SCR-APP-015`, `SCR-APP-016`, `SCR-APP-024`, `SCR-TECH-004` | `/app/routing`, `/app/dispatch` | backend app surface | `GET /jobs/routing`, routing rule/service-area/technician write APIs, `POST /jobs/:jobId/routing/evaluate`, APP-008 dispatch APIs | routing rules, service areas and availability contract | APP-010 | implementation in review |
| `SCR-APP-005` | `/app/jobs` (planned) | backend app surface | `POST /jobs/:jobId/complete` pilot deployed; broader queue/lifecycle APIs remain ticket-defined | audited job completion contract | APP-003 | pilot backend deployed; UI planned |
| `SCR-APP-018`, `SCR-APP-019` | `/app/revenue`, `/app/conversion` (planned) | backend app surface | `GET /reports/lead-sources` pilot; broader revenue/funnel APIs remain APP-014 | tenant lead-source report contract | BE-007 pilot + APP-014 | pilot backend implemented; UI planned |
| `SCR-APP-021` | `/app/notifications` | backend app surface | `GET /communications/sms/history`; `GET /communications/sms/enqueue-intents`; `GET /communications/sms/capabilities`; owner/admin `POST /communications/sms/enqueue-intents/:intentId/retry` | APP-013 Transactional SMS Lifecycle Contract and Unfinished Calendar Consumer Guards | APP-013 | guarded retry and Calendar hold labels in review; owner/live acceptance pending |
| `SCR-APP-022` | `/app/messaging-settings` | backend app surface | owner/admin `GET /communications/customer-messaging-settings`, `PUT /communications/customer-messaging-settings`; existing operator `POST /communications/sms/transactional` separate | APP-013 Customer Messaging Settings Contract | APP-013 | implemented in source, review-ready; four fixed customer SMS previews and event preferences, no delivery activation/deployment |
| `SCR-TECH-005` | `/app/technician` Notifications panel | backend app surface | `GET /technician/notifications` with existing signed technician link; no inbox mutations | APP-013 Technician Notification Inbox Contract | APP-013 | implemented in source, review-ready; current-assignment recorded activity only, not delivery/read history; no deployment |
| `SCR-APP-025` | `/app/schedule` (planned) | backend app surface | scheduling/availability API set (ticket-defined) | `SchedulingWindow`, `Appointment` | APP-016 | planned |
| `SCR-APP-026` | `/app/business-rules` (planned) | backend app surface | tenant rules policy API set (ticket-defined) | `BusinessRuleSet`, `DispatchPolicy`, `PaymentPolicy` | APP-017 | planned |
| `SCR-APP-027` | `/app/brand-voice` (planned) | backend app surface | tenant brand voice profile API set (ticket-defined) | `TenantBrandProfile` | APP-018 | planned |
| `SCR-APP-028` | `/app/customers` (planned) | backend app surface | customer profile/history API set (ticket-defined) | `CustomerProfile`, `NotificationPolicy` | APP-019 | planned |
| `SCR-APP-029` | `/app/invoices` (planned) | backend app surface | estimate/invoice/receipt API set (ticket-defined) | `ServiceEstimate`, `JobInvoice`, `CustomerPaymentAllocation`, `CustomerReceipt` | APP-020 | planned |
| `SCR-APP-030` | `/app/pricebook` (planned) | backend app surface | pricebook API set (ticket-defined) | service/pricebook contract (ticket-defined) | APP-021 | planned |
| `SCR-APP-031` | `/app/growth` (planned) | backend app surface | review/maintenance automation API set (ticket-defined) | review/maintenance policy contract (ticket-defined) | APP-022 | planned |
| `SCR-APP-032` | `/app/integrations/accounting` (planned) | backend app surface | accounting adapter/reconciliation API set (ticket-defined) | accounting adapter contract (ticket-defined) | APP-023 | planned |
| `SCR-APP-033`, `SCR-TECH-006` | `/app/diagnostics`, `/app/technician` (planned) | backend app surface | diagnostic template, measurement, calculation, approval, version and delivery API set (ticket-defined) | diagnostic report contracts (ticket-defined) | APP-024 | planned |
| `SCR-APP-034` | `/app/acquisition-profit` (future, planned) | backend app surface | future tenant-scoped acquisition-to-profit API set (ticket-defined; no endpoint currently approved) | APP-034 contract; BE-007, APP-019, APP-020, APP-026 and channel foundations | APP-034 | Later only; not approved for implementation |

## Customer Integration Pilot

| Screen ID | Route / surface | UI owner | Backend endpoint | Contract dependency | Delivery ticket | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `SCR-CUST-006` | Embedded tenant website assistant; Eternity pilot uses a server-side website proxy | tenant website | `POST /api/integrations/webchat/triage` | BE-003 webchat request, response, credential and safety contract | BE-003 | in progress |
| `SCR-CUST-007` | Customer estimate/invoice link (planned) | customer web surface | estimate approval, payment, and receipt API set (ticket-defined) | `ServiceEstimate`, `JobInvoice`, `CustomerPaymentAllocation`, `CustomerReceipt` | APP-020 | planned |
| `SCR-CUST-008` | Customer diagnostic report link (planned) | customer web surface | approved diagnostic report view/PDF API set (ticket-defined) | diagnostic report and secure-delivery contracts (ticket-defined) | APP-024 | planned |

## Contract Rules

- Every route in `LINK_CTA_MAP.md` must appear in this matrix.
- Every backend endpoint here must be defined in `DATA_CONTRACTS.md`.
- Delivery ticket ownership must be explicit for each API-dependent screen.
- Any page that presents total monthly cost must use the fixed `PricingPlan` subscription and must not add setup, usage, booking, emergency, revenue-share, or basic per-invoice Signmons fees.
