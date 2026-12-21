# Development roadmap

Checkboxes track independent acceptance tasks. P00 research is a planning deliverable. Device and professional validation remain open.

## P00 Research

- [x] Verify repository history and preserve full product brief.
- [ ] Review applicability register and candidate stack on target devices.

## P01 Foundation

- [x] Package loopback host and verify cold start.
- [x] Migrate an empty database and recover after interrupted initialization.

## P02 Design system

- [ ] Navigate cashier primitives by keyboard and screen reader.
  - [x] Verify keyboard focus, named controls, accessibility tree and live regions in Chrome.
  - [ ] Verify spoken feedback with Narrator or NVDA on Windows.
- [x] Verify narrow-screen error and offline states.

## P03 Onboarding

- [x] Persist branch, currency and fiscal year offline.
- [x] Reject duplicate initialization after restart.

## P04 Identity

- [x] Authenticate offline with revocable sessions.
- [x] Deny cashier-only access to owner actions and record approval.

## P05 Products

- [ ] Round-trip SKU and variant import/export.
- [ ] Reject invalid units and ambiguous barcode imports.

## P06 Billing

- [ ] Reconcile inclusive/exclusive taxes and split tenders.
- [ ] Replay checkout and partial refund without duplicate posting.

## P07 Inventory

- [ ] Reconcile warehouse transfers and batch balances.
- [ ] Race two sales for one remaining unit.

## P08 Recovery

- [ ] Create encrypted snapshots and verify clean-machine restore.
- [ ] Interrupt restore and verify original store.

## P09 LAN

- [ ] Pair and revoke a terminal.
- [ ] Reconnect drafts with stale stock and retry timed-out posts.

## P10 Purchases

- [ ] Match received quantities to orders.
- [ ] Reconcile supplier return and outstanding balance.

## P11 Customers

- [ ] Export a customer history.
- [ ] Reconcile credit limits, loyalty and Udhar balances.

## P12 Accounting

- [ ] Balance sales, purchases and expense journals.
- [ ] Reconcile day-close cash and reversals to source documents.

## P13 Restaurant

- [ ] Route table orders and retry failed kitchen printing.
- [ ] Split and transfer a table without changing totals.

## P14 Pharmacy

- [ ] Enforce prescription and batch expiry controls.
- [ ] Export a time-bounded H1 register with authorized access.

## P15 Profiles

- [ ] Configure grocery, apparel and services using one core.
- [ ] Switch profiles while preserving historical invoices.

## P16 Hardware

- [ ] Qualify each peripheral on named hardware.
- [ ] Unplug devices during operations and reconcile receipts.

## P17 Reporting

- [ ] Reconcile tax and stock reports against fixtures.
- [ ] Compare hourly, cashier and daily aggregates across boundaries.

## P18 Windows

- [ ] Install signed package on clean low-end machine.
- [ ] Roll back interrupted update and reopen records.

## P19 Android

- [ ] Validate standalone offline lifecycle on physical device.
- [ ] Recover after process eviction with scanner/printer connected.

## P20 iOS

- [ ] Validate on-device persistence and offline restart.
- [ ] Verify supported peripheral paths and background transitions.

## P21 Remote access

- [ ] Enable customer-authorized encrypted remote access.
- [ ] Revoke access and confirm no public endpoint by default.

## P22 Security audit

- [ ] Review dependencies, permissions and key lifecycle.
- [ ] Verify remediation and signed update rejection.

## P23 Reliability

- [ ] Measure sustained concurrent checkout on target devices.
- [ ] Recover from power, storage and network failures.

## P24 Release

- [ ] Complete pilot and professional compliance review.
- [ ] Verify distribution, support and restore documentation.
