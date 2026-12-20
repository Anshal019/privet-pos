# Verification strategy
Use deterministic synthetic fixtures and independent accountant-reviewed expected outputs. Unit tests cover integer/decimal conversion, inclusive and exclusive tax, discount remainders, multiple rates, partial refunds and fiscal year boundaries. Pin effective dates for each fixture. Assert sum of tenders plus receivable equals payable and debits equal credits.

Integration tests post through the normal API into real local databases. Race two cashiers for one unit, repeat a request after disconnect, kill the process before and after commit, and fill the disk during posting. Reopen the database each time and assert a complete posting or no effects. Migration tests start with every supported historical schema and compare totals after migration and rollback.

Browser and device tests cover barcode input, keyboard and touch navigation, screen-reader status, invalid quantity, offline login and reprint after spooler failure. Security checks cover unauthorized roles, cross-business access, revoked devices, input handling and dependency inventory. Recovery exercises include wrong password, corrupt archives, interrupted restore and missing incremental segments. Use disposable copies.

Measure cold start, search and checkout p50/p95, peak memory and restore duration on named low-end hardware. Proposed pilot workload: 50,000 SKUs, four counters, 100,000 receipts. Establish budgets from pilot timings. Publish observed pass/fail/skip counts, environment and remaining risks per release. P00 verifies documents and isolated database assumptions only.

## P01 evidence

Eight automated tests pass against the installed wheel on Windows x64. Child processes terminate during production initialization after schema creation, after schema version assignment and after commit. A real executable is killed after readiness and restarted against the same database. These checks establish process crash behavior. Physical power loss and storage-controller durability require later device tests. Recovery relies on SQLite journal handling. https://sqlite.org/atomiccommit.html
