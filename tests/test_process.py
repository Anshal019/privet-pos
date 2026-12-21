"""Crash injection stays in child test processes, outside production code."""
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import urllib.request

import pytest
from private_pos.database import connect


def test_packaged_startup_restart(tmp_path):
    key = secrets.token_bytes(32)
    path = tmp_path / "business.db"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    for attempt in range(2):
        process = subprocess.Popen(
            [str(Path(sys.executable).with_name("private-pos.exe")),
             "--database", str(path), "--port", str(port), "--key-stdin"],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        try:
            process.stdin.write((key.hex() + "\n").encode())
            process.stdin.flush()
            deadline = time.monotonic() + 15
            while True:
                assert process.poll() is None, "Host exited before readiness"
                try:
                    with urllib.request.urlopen(
                        f"http://127.0.0.1:{port}/health", timeout=0.3
                    ) as response:
                        assert response.status == 200
                    break
                except OSError:
                    assert time.monotonic() < deadline, "Startup timed out"
                    time.sleep(0.05)
        finally:
            process.kill()
            process.wait(timeout=10)
            process.stdin.close()
    database = connect(path, key)
    assert database.execute("SELECT count(*) FROM installation").fetchone()[0] == 1
    database.close()


def test_future_schema_is_preserved(tmp_path):
    key = secrets.token_bytes(32)
    path = tmp_path / "future.db"
    database = connect(path, key)
    database.execute("PRAGMA user_version = 4")
    database.close()
    original = path.read_bytes()
    with pytest.raises(ValueError, match="Unsupported"):
        connect(path, key)
    assert path.read_bytes() == original


def test_invalid_key_creates_no_database(tmp_path):
    path = tmp_path / "invalid.db"
    with pytest.raises(ValueError):
        connect(path, b"short")
    assert not path.exists()


@pytest.mark.parametrize("stage", ["schema", "version", "committed"])
def test_interrupted_initialization(tmp_path, stage):
    path = tmp_path / "crash.db"
    key = secrets.token_bytes(32)
    # Wrap the actual driver's connection to exit at deterministic boundaries
    # while executing the production initializer.
    script = """
import os, sys
from pathlib import Path
from private_pos import database
original = database.sqlite.connect
stage = sys.argv[2]
class CrashConnection:
    def __init__(self, *args, **kwargs):
        self.inner = original(*args, **kwargs)
    def execute(self, statement, *args):
        result = self.inner.execute(statement, *args)
        if (stage == 'schema' and statement.startswith('CREATE TABLE')) or (
            stage == 'version' and statement == 'PRAGMA user_version = 1'):
            os._exit(77)
        return result
    def commit(self):
        self.inner.commit()
        if stage == 'committed':
            os._exit(77)
    def close(self):
        self.inner.close()
database.sqlite.connect = CrashConnection
database.connect(Path(sys.argv[1]), bytes.fromhex(sys.stdin.readline().strip()))
"""
    result = subprocess.run([sys.executable, "-c", script, str(path), stage],
                            input=key.hex(), text=True, timeout=15)
    assert result.returncode == 77
    database = connect(path, key)
    assert database.execute("PRAGMA user_version").fetchone()[0] == 3
    assert database.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert database.execute("SELECT count(*) FROM installation").fetchone()[0] == 1
    database.close()
