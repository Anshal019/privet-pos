import secrets
import pytest
from fastapi.testclient import TestClient
from private_pos.app import app
from private_pos.database import connect


def test_host_health():
    client = TestClient(app)
    assert client.get('/health').json()['status'] == 'ok'
    assert client.get('/health', headers={'host': 'example.com'}).status_code == 400


def test_encrypted_reopen_and_wrong_key(tmp_path):
    path = tmp_path / 'business.db'
    key = secrets.token_bytes(32)
    db = connect(path, key)
    assert db.execute('PRAGMA cipher_version').fetchone()
    db.close()
    assert not path.read_bytes().startswith(b'SQLite format 3')
    db = connect(path, key)
    assert db.execute('SELECT count(*) FROM installation').fetchone()[0] == 1
    db.close()
    with pytest.raises(Exception):
        connect(path, secrets.token_bytes(32))
    db = connect(path, key)
    assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    db.close()
