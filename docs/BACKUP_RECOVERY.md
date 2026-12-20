# Customer-controlled recovery
Create BusinessName_YYYY-MM-DD.posbackup using a consistent database snapshot, schema version, attachment inventory, manifest and authenticated encryption from a maintained library. Handle same-day collisions with versioned destinations. Snapshot all modules and audit records at one recovery point. Validate manifest coverage and attachment integrity before marking a backup successful.

Schedule daily full snapshots, configurable incrementals, manual, counter-close and pre-update snapshots. Support local/external drives first, NAS and customer-owned cloud only through explicit configuration. Keep recovery credentials with the customer.

Restore to staging, authenticate, check compatibility, verify references, stock and ledger totals, then switch stores atomically with a rollback copy. Corruption, interruption, missing increment or wrong password must preserve live data. Daily backups alone can lose changes since the last successful snapshot. Measure restore time on representative database and attachment sizes before publishing a target.
