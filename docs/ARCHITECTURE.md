# Architecture
A standalone counter runs a local UI and a single host service. The service owns one database on local storage. LAN terminals issue authenticated commands to that same authority. Modules for identity, catalogue, sales, inventory, accounting, reporting and recovery share one transactional boundary. Restaurant and pharmacy modules contribute validated domain commands.

Checkout authenticates the cashier, reloads prices and stock, computes exact totals, checks tenders, reserves a fiscal sequence and posts the sale, inventory movements, ledger entries, audit event and replay result in one transaction. Print jobs start after commit and may be retried with a duplicate-copy label. External payment authorization and IRP submissions require separate durable state machines and reconciliation.

Keep UI assets on the device. Start on loopback. Pairing and remote access are separate opt-in capabilities. See [synchronization](OFFLINE_SYNC.md), [database design](DATABASE_DESIGN.md) and [decision record](adr/0001-host-authority.md).
