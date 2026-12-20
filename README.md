# Private POS
Your Business. Your Data. Your Control.

Private POS is a proposed customer-hosted billing and business management system. This repository currently contains Phase P00 planning. There is no installable application.

Start with the [product requirements](docs/PRD.md), [architecture](docs/ARCHITECTURE.md), [research register](docs/COMPLIANCE.md) and [development checklist](TASKS.md).

## Development host

Install Python 3.12 and uv, then run uv sync --locked. Start with uv run uvicorn private_pos.app:app --host 127.0.0.1 --port 8765. The /health endpoint reports foundation status. Run uv run pytest -q for the foundation checks. Database initialization is currently exercised through tests. Owner key provisioning and business workflows remain pending.
