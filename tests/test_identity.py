"""Identity acceptance checks against the packaged local API."""
import secrets
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlcipher3 import dbapi2 as sqlite

from private_pos.app import create_app
from private_pos.database import connect

OWNER = {"username": "owner", "display_name": "Shop Owner", "password": "correct horse battery staple"}


def client(path: Path, key: bytes, **kwargs):
    return TestClient(create_app(path, key), base_url="http://127.0.0.1", **kwargs)


def setup(session):
    token = session.get("/v1/setup").json()["setup_token"]
    payload = {"request_id": str(uuid4()), "profile": {
        "business_name": "Test Retail", "business_type": "retail", "branch_name": "Main",
        "counter_name": "Counter 1", "address": "Test address", "currency": "INR",
        "fiscal_year_start": "2026-04-01", "tax_registration": "unregistered", "gstin": "",
    }}
    assert session.post("/v1/setup", json=payload, headers={"X-Setup-Token": token}).status_code == 200
    return token


def login(session, username="owner", password=OWNER["password"]):
    response = session.post("/v1/identity/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return {"X-Pos-Csrf": response.json()["csrf_token"]}


def grant(session, csrf, username, role="cashier", approver_password=OWNER["password"]):
    return session.post("/v1/identity/users", headers=csrf, json={
        "username": username, "display_name": username.title(), "password": "new account password 123",
        "role": role, "approver_password": approver_password,
    })


def test_owner_claim_and_offline_session_survive_restart(tmp_path):
    path, key = tmp_path / "identity.db", secrets.token_bytes(32)
    with client(path, key) as session:
        assert session.get("/v1/identity/status").json() == {
            "owner_exists": False, "user": None, "csrf_token": None,
        }
        assert session.post("/v1/identity/owner", json=OWNER).status_code == 403
        token = session.get("/v1/setup").json()["setup_token"]
        assert session.post("/v1/identity/owner", json=OWNER,
                            headers={"X-Setup-Token": token}).status_code == 409
        setup(session)
        assert session.post("/v1/identity/owner", json=OWNER,
                            headers={"X-Setup-Token": token}).status_code == 200
        assert session.post("/v1/identity/owner", json=OWNER,
                            headers={"X-Setup-Token": token}).status_code == 409
        assert session.get("/v1/setup").json()["setup_token"] is None
        assert session.post("/v1/identity/login", json={"username": "owner", "password": "wrong password"}).status_code == 401
        csrf = login(session)
        assert session.get("/v1/identity/status").json()["user"]["role"] == "owner"
        assert session.get("/v1/identity/users").json()["users"][0]["username"] == "owner"
        cookie = session.cookies.get("pos_session")
        assert cookie
        assert "httponly" in session.post("/v1/identity/login", json={"username": "owner", "password": OWNER["password"]}).headers["set-cookie"].lower()
    with client(path, key) as reopened:
        reopened.cookies.set("pos_session", cookie)
        assert reopened.get("/v1/identity/status").json()["user"]["username"] == "owner"
        assert reopened.post("/v1/identity/logout", headers=csrf).status_code == 200
        assert reopened.get("/v1/identity/status").json()["user"] is None
        reopened.cookies.set("pos_session", cookie)
        assert reopened.get("/v1/identity/users").status_code == 401


def test_grants_need_approval_and_cashier_is_denied(tmp_path):
    path, key = tmp_path / "identity.db", secrets.token_bytes(32)
    with client(path, key) as owner:
        token = setup(owner)
        owner.post("/v1/identity/owner", json=OWNER, headers={"X-Setup-Token": token})
        csrf = login(owner)
        assert grant(owner, {}, "missingcsrf").status_code == 403
        assert grant(owner, csrf, "badapproval", approver_password="not the right password").status_code == 403
        manager = grant(owner, csrf, "manager", role="manager")
        assert manager.status_code == 200, manager.text
        cashier = grant(owner, csrf, "cashier")
        assert cashier.status_code == 200
        assert grant(owner, csrf, "cashier").status_code == 409
        with client(path, key) as clerk:
            clerk_csrf = login(clerk, "cashier", "new account password 123")
            clerk_cookie = clerk.cookies.get("pos_session")
            assert clerk.get("/v1/identity/users").status_code == 403
            assert grant(clerk, clerk_csrf, "intruder").status_code == 403
            assert clerk.post(f"/v1/identity/users/{manager.json()['id']}/revoke",
                              headers=clerk_csrf).status_code == 403
            assert clerk.post("/v1/identity/users", json={
                "username": "crosssite", "display_name": "Cross Site", "password": "new account password 123",
                "role": "cashier", "approver_password": OWNER["password"]},
                headers={**clerk_csrf, "Origin": "https://evil.example"}).status_code == 403
        with client(path, key) as manager_session:
            manager_csrf = login(manager_session, "manager", "new account password 123")
            assert grant(manager_session, manager_csrf, "accountant", role="accountant",
                         approver_password="new account password 123").status_code == 403
            assert grant(manager_session, manager_csrf, "anothercashier", role="cashier",
                         approver_password="new account password 123").status_code == 200
            assert manager_session.post(f"/v1/identity/users/{cashier.json()['id']}/revoke",
                                        headers=manager_csrf).status_code == 403
        assert owner.post(f"/v1/identity/users/{cashier.json()['id']}/revoke", headers=csrf).status_code == 200
        with client(path, key) as clerk:
            clerk.cookies.set("pos_session", clerk_cookie)
            assert clerk.get("/v1/identity/status").json()["user"] is None
            assert clerk.get("/v1/identity/users").status_code == 401
            assert login(clerk, "cashier", "new account password 123")
            assert clerk.get("/v1/identity/status").json()["user"]["role"] == "cashier"
    database = connect(path, key)
    assert database.execute("SELECT count(*) FROM approval_event").fetchone()[0] == 3
    assert database.execute("SELECT count(*) FROM audit_event WHERE action='user.grant.denied'").fetchone()[0] == 2
    database.close()


def test_grant_audit_failure_rolls_back_account(tmp_path):
    path, key = tmp_path / "identity.db", secrets.token_bytes(32)
    with client(path, key, raise_server_exceptions=False) as session:
        token = setup(session)
        session.post("/v1/identity/owner", json=OWNER, headers={"X-Setup-Token": token})
        csrf = login(session)
        database = connect(path, key)
        database.execute("CREATE TRIGGER fail_approval BEFORE INSERT ON approval_event "
                         "BEGIN SELECT RAISE(ABORT, 'simulated write failure'); END")
        database.commit()
        database.close()
        assert grant(session, csrf, "uncommitted").status_code == 500
        assert [row["username"] for row in session.get("/v1/identity/users").json()["users"]] == ["owner"]


def test_v2_identity_migration_preserves_encrypted_backup(tmp_path):
    path, key = tmp_path / "legacy.db", secrets.token_bytes(32)
    database = sqlite.connect(str(path))
    database.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    database.execute("CREATE TABLE installation(id INTEGER PRIMARY KEY, created_at TEXT)")
    database.execute("INSERT INTO installation VALUES(1,'original')")
    database.execute("CREATE TABLE business_setup(id INTEGER PRIMARY KEY, request_id TEXT, profile TEXT, created_at TEXT)")
    database.execute("CREATE TABLE audit_event(id INTEGER PRIMARY KEY, action TEXT, actor TEXT, created_at TEXT)")
    database.execute("PRAGMA user_version = 2")
    database.commit()
    database.close()
    migrated = connect(path, key)
    assert migrated.execute("PRAGMA user_version").fetchone()[0] == 4
    assert migrated.execute("SELECT created_at FROM installation").fetchone()[0] == "original"
    migrated.close()
    backups = list(tmp_path.glob("legacy.pre-v3-*.db"))
    assert len(backups) == 1
    backup = sqlite.connect(str(backups[0]))
    backup.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    assert backup.execute("PRAGMA user_version").fetchone()[0] == 2
    assert backup.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    backup.close()
