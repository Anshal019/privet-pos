"""Loopback development host. Business endpoints arrive in later phases."""
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="Private POS", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "phase": "foundation"}
