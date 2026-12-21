# Private POS
Your Business. Your Data. Your Control.

Private POS is a proposed customer-hosted billing and business management system. The repository contains Phase P00 planning and a packaged P01 local host foundation.

Start with the [product requirements](docs/PRD.md), [architecture](docs/ARCHITECTURE.md), [research register](docs/COMPLIANCE.md) and [development checklist](TASKS.md).

The P02 interface is available at http://127.0.0.1:8765/ after starting the host. It includes connection status and a labeled design-system preview. Business workflows remain in development.

The P03 branch adds initial business setup on the overview page. Enter the business identity, first branch and counter, address, currency, fiscal year and GST registration. Review before confirming. The encrypted local database retains the configuration across restarts. Owner accounts and permissions are planned for P04.

## UI development

Inside frontend, run npm ci, npm run build and npm test. Browser tests use locally installed Chrome and a disposable encrypted host. Build the UI before uv build so the wheel contains current assets. Generated static assets are committed for Python-only installs. The browser loads all UI resources from the local host.

## Development host

Install Python 3.12 and uv, then run uv sync --locked. Start with uv run private-pos --database business.db. Enter a customer-held 32-byte key encoded as 64 hexadecimal characters at the hidden prompt. Retain that key for subsequent starts. The /health endpoint reports foundation status. Run uv run pytest -q for the foundation checks. Startup initializes or validates the encrypted database before accepting requests. The parent directory must already exist. Use --key-stdin only with a private input pipe. Owner key provisioning and business workflows remain pending.
