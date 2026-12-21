# Private POS
Your Business. Your Data. Your Control.

Private POS is a proposed customer-hosted billing and business management system. The repository contains planning, a packaged local host, onboarding and offline identity management.

Start with the [product requirements](docs/PRD.md), [architecture](docs/ARCHITECTURE.md), [research register](docs/COMPLIANCE.md) and [development checklist](TASKS.md).

The P02 interface is available at http://127.0.0.1:8765/ after starting the host. It includes connection status and a labeled design-system preview. Business workflows remain in development.

Business setup is on the overview page. Enter the business identity, first branch and counter, address, currency, fiscal year and GST registration. Review before confirming. The encrypted local database retains the configuration across restarts.

After setup, create the first owner account on the same device. Sign in to grant manager, cashier and accountant accounts. Each grant requires the approver's password and records the approver and new account in the encrypted database. A manager may approve cashier accounts; only the owner may grant manager or accountant accounts and revoke sessions. Cashiers cannot manage accounts. Sessions expire after 12 hours and can be revoked by sign out or by the owner. A signed-in browser recovers its session after a page reload. Account passwords are never stored in clear text. There is no password recovery flow yet; the owner must retain the password. The database key is separate and must also be retained.

## UI development

Inside frontend, run npm ci, npm run build and npm test. Browser tests use locally installed Chrome and a disposable encrypted host. Build the UI before uv build so the wheel contains current assets. Generated static assets are committed for Python-only installs. The browser loads all UI resources from the local host.

## Development host

Install Python 3.12 and uv, then run uv sync --locked. Start with uv run private-pos --database business.db. Enter a customer-held 32-byte key encoded as 64 hexadecimal characters at the hidden prompt. Retain that key for subsequent starts. The /health endpoint reports foundation status. Run uv run pytest -q for the Python checks. Startup initializes or validates the encrypted database before accepting requests. The parent directory must already exist. Use --key-stdin only with a private input pipe. OS key provisioning and later business workflows remain pending.
