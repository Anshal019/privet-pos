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
