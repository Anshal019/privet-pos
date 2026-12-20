"""Serve the production app with disposable data for browser tests."""
import secrets
import tempfile
from pathlib import Path
import uvicorn
from private_pos.app import create_app

with tempfile.TemporaryDirectory() as directory:
    uvicorn.run(create_app(Path(directory) / "test.db", secrets.token_bytes(32)),
                host="127.0.0.1", port=8877, access_log=False)
