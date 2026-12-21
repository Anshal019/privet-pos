"""Loopback development host. Business endpoints arrive in later phases."""
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from pathlib import Path
import secrets
from private_pos.database import connect
from private_pos.onboarding import setup_routes
from private_pos.identity import identity_routes
from private_pos.catalog import catalog_routes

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
    setup_token = secrets.token_urlsafe(32)
    service.include_router(setup_routes(path, key, setup_token))
    service.include_router(identity_routes(path, key, setup_token))
    service.include_router(catalog_routes(path, key))
    assets = Path(__file__).parent / "static"
    if assets.is_dir():
        service.mount("/ui", StaticFiles(directory=assets, html=True), name="ui")

        @service.get("/", include_in_schema=False)
        def index():
            return RedirectResponse("/ui/")

    @service.middleware("http")
    async def response_headers(request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "connect-src 'self'; img-src 'self' data:; object-src 'none'; "
            "base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/v1/"):
            response.headers["Cache-Control"] = "no-store"
        return response
    return service
