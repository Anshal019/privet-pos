# Proposed local API
All routes require an authenticated session except initial owner setup on an unclaimed local installation. Restrict setup to the local device and allow one atomic claim.

| Command | Inputs | Acceptance |
|---|---|---|
| POST /v1/sales | Request key, counter, product IDs, scaled quantities, tender amounts | 201 with committed receipt ID. Identical replay returns original result. Changed body with same key returns 409 |
| POST /v1/sales/{id}/returns | Original lines, quantities, reason, approval | Reject cumulative return beyond sold amount |
| GET /v1/products | Query, barcode, page cursor | Scope records to business and permitted branch |
| POST /v1/backups | Customer-selected destination handle | Owner-only job with verification status |
| GET /v1/exports/{id} | Authorized export handle | Audit access and enforce tenant scope |

Use decimal strings or integers on the wire. Return stable error codes for stale stock, invalid tender, insufficient permission and unavailable host. Keep pending external payments distinguishable from settled sales.

## P03 local onboarding

GET /v1/setup returns the saved profile or null and a process-scoped setup token. POST /v1/setup accepts a UUID request_id and a profile containing business name, type, first branch and counter, address, ISO currency, fiscal-year start date, GST registration category and optional GSTIN. Send the token in X-Setup-Token. The host accepts requests from its loopback address with a matching browser origin and rejects cross-site requests. Responses use Cache-Control: no-store.

On a new installation, POST stores the profile and audit event in one encrypted transaction. Replaying the same UUID and data returns the existing profile. A different request or changed data receives 409. Invalid data receives 422. The first fiscal year ends the day before the same date in the following year. Profile editing and account authorization belong to later phases. GSTIN is recorded as supplied after basic format checks and requires professional verification before tax billing.
