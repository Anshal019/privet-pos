from concurrent.futures import ThreadPoolExecutor
import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlcipher3 import dbapi2 as sqlite
from private_pos.app import create_app
from private_pos.database import connect


def command():
    return {"request_id": str(uuid4()), "profile": {
        "business_name": "Test Retail", "business_type": "retail",
        "branch_name": "Main", "counter_name": "Counter 1",
        "address": "Test address", "currency": "INR",
        "fiscal_year_start": "2026-04-01", "tax_registration": "unregistered",
        "gstin": ""
    }}


def client(path, key, **kwargs):
    return TestClient(create_app(path, key), base_url="http://127.0.0.1", **kwargs)


def headers(session):
    return {"X-Setup-Token": session.get("/v1/setup").json()["setup_token"]}


def test_saved_profile_survives_restart_and_retries(tmp_path):
    path, key = tmp_path / "business.db", secrets.token_bytes(32)
    payload = command()
    with client(path, key) as session:
        assert session.get("/v1/setup").json()["profile"] is None
        auth = headers(session)
        first = session.post("/v1/setup", json=payload, headers=auth)
        assert first.status_code == 200
        assert first.json()["profile"]["fiscal_year_end"] == "2027-03-31"
        assert session.post("/v1/setup", json=payload, headers=auth).json() == first.json()
        assert session.get("/v1/setup").headers["cache-control"] == "no-store"
    with client(path, key) as session:
        assert session.get("/v1/setup").json()["profile"]["branch_name"] == "Main"
        assert session.post("/v1/setup", json=payload, headers=headers(session)).json() == first.json()
        assert session.post("/v1/setup", json=command(), headers=headers(session)).status_code == 409
        payload["profile"]["business_name"] = "Changed"
        assert session.post("/v1/setup", json=payload, headers=headers(session)).status_code == 409
    database = connect(path, key)
    assert database.execute("SELECT count(*) FROM audit_event").fetchone()[0] == 1
    database.close()


def test_validation_and_cross_origin_are_rejected(tmp_path):
    with client(tmp_path / "test.db", secrets.token_bytes(32)) as session:
        auth = headers(session)
        payload = command()
        assert session.post("/v1/setup", json=payload).status_code == 403
        assert session.post("/v1/setup", json=payload,
                            headers={**auth, "Origin": "https://example.com"}).status_code == 403
        assert session.get("/v1/setup", headers={"Sec-Fetch-Site":"cross-site"}).status_code == 403
        for field, value in [("business_name","  "), ("currency","XYZ"),
                             ("fiscal_year_start","2026-04-02"), ("gstin","123"),
                             ("tax_registration","regular")]:
            invalid = command()
            invalid["profile"][field] = value
            assert session.post("/v1/setup", json=invalid, headers=auth).status_code == 422
        assert session.get("/v1/setup").json()["profile"] is None


def test_concurrent_setup_has_one_winner(tmp_path):
    with client(tmp_path / "test.db", secrets.token_bytes(32)) as session:
        auth = headers(session)
        def submit(_):
            return session.post("/v1/setup", json=command(), headers=auth).status_code
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(submit, range(2))) == [200, 409]


def test_audit_failure_rolls_back_profile(tmp_path):
    path, key = tmp_path / "test.db", secrets.token_bytes(32)
    database = connect(path, key)
    database.execute("CREATE TRIGGER fail_audit BEFORE INSERT ON audit_event "
                     "BEGIN SELECT RAISE(ABORT, 'simulated storage failure'); END")
    database.commit()
    database.close()
    with client(path, key, raise_server_exceptions=False) as session:
        assert session.post("/v1/setup", json=command(), headers=headers(session)).status_code == 500
        assert session.get("/v1/setup").json()["profile"] is None


def test_v1_migration_keeps_encrypted_backup(tmp_path):
    path, key = tmp_path / "legacy.db", secrets.token_bytes(32)
    database = sqlite.connect(str(path))
    database.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    database.execute("CREATE TABLE installation(id INTEGER PRIMARY KEY, created_at TEXT)")
    database.execute("INSERT INTO installation VALUES(1,'original')")
    database.execute("PRAGMA user_version = 1")
    database.commit()
    database.close()
    migrated = connect(path, key)
    assert migrated.execute("PRAGMA user_version").fetchone()[0] == 4
    assert migrated.execute("SELECT created_at FROM installation").fetchone()[0] == "original"
    migrated.close()
    backups = list(tmp_path.glob("legacy.pre-v2-*.db"))
    assert len(backups) == 1
    backup = sqlite.connect(str(backups[0]))
    backup.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    assert backup.execute("PRAGMA user_version").fetchone()[0] == 1
    assert backup.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    backup.close()
