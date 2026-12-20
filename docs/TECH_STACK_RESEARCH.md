# Technology evaluation
Proposed Windows host prototype: Python/FastAPI with SQLite, a locally served React/TypeScript UI and a SQLCipher packaging spike. Keep billing rules in one service. A browser client gives LAN terminals a shared UI. Standalone mobile needs an on-device authority and encrypted storage before platform parity can be claimed.

| Candidate | Fit | Cost or decision gate |
|---|---|---|
| Python / FastAPI | Decimal, typed API contracts and host testing | Measure packaged startup, RAM, native dependencies and patch process |
| SQLite / SQLCipher | Local transactions and encrypted database candidate | Verify Windows and mobile bindings, key rotation, encrypted online backup, licensing and restore across versions |
| React / TypeScript | Shared cashier and dashboard components | Prove keyboard focus, offline assets and low-end latency |
| Electron | Bundled renderer and desktop integration | Benchmark installer size, memory and update servicing |
| Tauri | Native shell with system webview | Validate printer integration and supported WebView runtimes |
| Flutter | Native mobile and desktop candidate | Cost of separate web UI or port, encrypted storage and printer plugins |
| React Native | Mobile UI and TypeScript reuse | Native service and device adapters still needed on each OS |

Admission test: package a cold-start host, perform concurrent cash postings, disconnect WAN, reboot, restore encrypted data on a second machine and compare invoice and ledger totals. Record device, installer size, memory, latency, licenses, supported versions and update ownership. No framework benchmark or encryption binding has passed this gate yet. [SQLite backup API](https://www.sqlite.org/backup.html)

## Windows prototype result

Python 3.12.13 and the official sqlcipher3 0.6.6 Windows wheel installed successfully. FastAPI health and encrypted reopen tests passed. Adopt this combination for the initial host prototype, subject to remaining packaging, key management and recovery gates. Current package documentation describes bundled wheels from 0.6.2 onward. https://pypi.org/project/sqlcipher3/
