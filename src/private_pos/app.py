"""Loopback development host. Business endpoints arrive in later phases."""
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
from private_pos.database import connect

app = FastAPI(title="Private POS", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "phase": "foundation"}


def create_app(path: Path, key: bytes) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application):
        database = connect(path, key)
        try:
            if database.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Database integrity check failed")
            yield
        finally:
            database.close()

    service = FastAPI(title="Private POS", lifespan=lifespan,
                      docs_url=None, redoc_url=None, openapi_url=None)
    service.add_middleware(TrustedHostMiddleware,
                          allowed_hosts=["127.0.0.1", "localhost"])
    service.add_api_route("/health", health, methods=["GET"])
    return service
