"""Product CSV round trips, validation and transaction boundaries."""
import csv
import io
import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlcipher3 import dbapi2 as sqlite
from PIL import Image

from private_pos.app import create_app
from private_pos.catalog import HEADERS
from private_pos.database import connect


def client(path, key, **kwargs):
    return TestClient(create_app(path, key), base_url="http://127.0.0.1", **kwargs)


def bootstrap(session):
    token = session.get("/v1/setup").json()["setup_token"]
    payload = {"request_id": str(uuid4()), "profile": {
        "business_name": "Test Retail", "business_type": "retail", "branch_name": "Main",
        "counter_name": "Counter 1", "address": "Test address", "currency": "INR",
        "fiscal_year_start": "2026-04-01", "tax_registration": "unregistered", "gstin": "",
    }}
    assert session.post("/v1/setup", json=payload, headers={"X-Setup-Token": token}).status_code == 200
    assert session.post("/v1/identity/owner", headers={"X-Setup-Token": token}, json={
        "username": "owner", "display_name": "Owner", "password": "correct horse battery staple",
    }).status_code == 200
    login = session.post("/v1/identity/login", json={
        "username": "owner", "password": "correct horse battery staple",
    })
    assert login.status_code == 200
    return {"X-Pos-Csrf": login.json()["csrf_token"]}


def row(sku="TEA-001", variant="TEA-001-100", barcode="1234567890123", unit="each"):
    return {"product_sku": sku, "product_name": "Leaf tea", "category": "Grocery",
            "variant_sku": variant, "variant_name": "100 g pouch", "unit": unit,
            "barcode": barcode, "mrp_minor": "22000", "purchase_minor": "13000",
            "sell_minor": "20000", "tax_class": "unclassified"}


def csv_body(*rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, HEADERS, lineterminator="\r\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def upload(session, csrf, content):
    return session.post("/v1/catalog/import", content=content,
                        headers={**csrf, "Content-Type": "text/csv"})


def test_sku_variant_round_trip_and_idempotent_reimport(tmp_path):
    path, key = tmp_path / "catalog.db", secrets.token_bytes(32)
    second = row(variant="TEA-001-500", barcode="1234567890124")
    second["variant_name"] = "500 g pouch"
    second["sell_minor"] = "60000"
    with client(path, key) as session:
        csrf = bootstrap(session)
        assert session.get("/v1/catalog").json()["items"] == []
        first = upload(session, csrf, csv_body(row(), second))
        assert first.status_code == 200, first.text
        assert first.json() == {"created": 2, "updated": 0}
        exported = session.get("/v1/catalog/export")
        assert exported.status_code == 200
        assert "attachment" in exported.headers["content-disposition"]
        assert exported.content == csv_body(row(), second)
        assert upload(session, csrf, exported.content).json() == {"created": 0, "updated": 2}
        assert len(session.get("/v1/catalog").json()["items"]) == 2
    restored_path, restored_key = tmp_path / "restored.db", secrets.token_bytes(32)
    with client(restored_path, restored_key) as restored:
        csrf = bootstrap(restored)
        assert upload(restored, csrf, exported.content).json() == {"created": 2, "updated": 0}
        assert restored.get("/v1/catalog/export").content == exported.content


def test_invalid_unit_ambiguous_barcode_and_bad_prices_are_atomic(tmp_path):
    path, key = tmp_path / "catalog.db", secrets.token_bytes(32)
    with client(path, key) as session:
        csrf = bootstrap(session)
        invalid = row(unit="box")
        assert upload(session, csrf, csv_body(row(), invalid)).status_code == 422
        ambiguous = row(sku="COFFEE", variant="COFFEE-1", barcode="1234567890123")
        assert upload(session, csrf, csv_body(row(), ambiguous)).status_code == 422
        mixed_case = row(sku="COFFEE", variant="COFFEE-1", barcode="abcd1234")
        assert upload(session, csrf, csv_body(
            {**row(), "barcode": "ABCD1234"}, mixed_case
        )).status_code == 422
        decimal = row()
        decimal["sell_minor"] = "2.5"
        assert upload(session, csrf, csv_body(decimal)).status_code == 422
        formula = row()
        formula["product_name"] = "=HYPERLINK(\"bad\")"
        assert upload(session, csrf, csv_body(formula)).status_code == 422
        assert session.get("/v1/catalog").json()["items"] == []
        assert upload(session, csrf, csv_body(row())).status_code == 200
        conflict = row(sku="COFFEE", variant="COFFEE-1", barcode="1234567890123")
        assert upload(session, csrf, csv_body(conflict)).status_code == 409
        new_valid = row(sku="RICE", variant="RICE-1", barcode="9876543210000")
        assert upload(session, csrf, csv_body(new_valid, conflict)).status_code == 409
        assert len(session.get("/v1/catalog").json()["items"]) == 1
        changed_unit = row(unit="kg")
        assert upload(session, csrf, csv_body(changed_unit)).status_code == 409
        assert session.get("/v1/catalog").json()["items"][0]["unit"] == "each"


def test_catalog_role_and_csrf_checks(tmp_path):
    path, key = tmp_path / "catalog.db", secrets.token_bytes(32)
    with client(path, key) as owner:
        csrf = bootstrap(owner)
        assert owner.post("/v1/catalog/items", json=row()).status_code == 403
        assert owner.post("/v1/catalog/items", json=row(), headers=csrf).status_code == 200
        grant = owner.post("/v1/identity/users", headers=csrf, json={
            "username": "cashier", "display_name": "Cashier", "password": "cashier account password",
            "role": "cashier", "approver_password": "correct horse battery staple",
        })
        assert grant.status_code == 200
        with client(path, key) as cashier:
            login = cashier.post("/v1/identity/login", json={
                "username": "cashier", "password": "cashier account password",
            })
            cashier_csrf = {"X-Pos-Csrf": login.json()["csrf_token"]}
            assert cashier.get("/v1/catalog").status_code == 200
            assert upload(cashier, cashier_csrf, csv_body(row(sku="COFFEE", variant="COFFEE-1"))).status_code == 403
            assert cashier.post("/v1/catalog/items", json=row(sku="COFFEE", variant="COFFEE-1"),
                                headers=cashier_csrf).status_code == 403
        assert len(owner.get("/v1/catalog").json()["items"]) == 1
    with client(path, key) as anonymous:
        assert anonymous.get("/v1/catalog/export").status_code == 401
        assert upload(anonymous, {}, csv_body(row())).status_code == 401
        assert anonymous.put("/v1/catalog/products/TEA-001/image", content=b"bad",
                             headers={"Content-Type": "image/png"}).status_code == 401


def test_internal_barcode_and_product_image_lifecycle(tmp_path):
    path, key = tmp_path / "catalog.db", secrets.token_bytes(32)
    with client(path, key) as session:
        csrf = bootstrap(session)
        first = {**row(barcode=""), "generate_barcode": True}
        response = session.post("/v1/catalog/items", json=first, headers=csrf)
        assert response.status_code == 200, response.text
        generated = session.get("/v1/catalog").json()["items"][0]["barcode"]
        assert generated.startswith("POS") and len(generated) == 23
        assert session.post("/v1/catalog/items", json=first, headers=csrf).status_code == 409
        second = {**row(sku="COFFEE", variant="COFFEE-1", barcode=""), "generate_barcode": True}
        assert session.post("/v1/catalog/items", json=second, headers=csrf).status_code == 200
        assert session.get("/v1/catalog").json()["items"][0]["barcode"] != generated
        picture = Image.new("RGBA", (12, 12), (10, 20, 30, 255))
        output = io.BytesIO()
        picture.save(output, format="PNG")
        upload_headers = {**csrf, "Content-Type": "image/png"}
        image_url = "/v1/catalog/products/TEA-001/image"
        assert session.put(image_url, content=b"not an image", headers=upload_headers).status_code == 422
        assert session.put(image_url, content=output.getvalue(),
                           headers={**csrf, "Content-Type": "image/jpeg"}).status_code == 422
        assert session.put(image_url, content=b"x" * (2 * 1024 * 1024 + 1),
                           headers=upload_headers).status_code == 413
        assert session.put(image_url, content=output.getvalue(), headers=upload_headers).status_code == 200
        assert session.get("/v1/catalog").json()["items"][1]["has_image"] is True
        image_response = session.get(image_url)
        assert image_response.status_code == 200
        assert image_response.headers["content-type"] == "image/png"
        with Image.open(io.BytesIO(image_response.content)) as decoded:
            assert decoded.size == (12, 12)
        assert session.delete(image_url, headers=csrf).status_code == 200
        assert session.get(image_url).status_code == 404


def test_import_audit_failure_rolls_back_catalog(tmp_path):
    path, key = tmp_path / "catalog.db", secrets.token_bytes(32)
    with client(path, key, raise_server_exceptions=False) as session:
        csrf = bootstrap(session)
        database = connect(path, key)
        database.execute("CREATE TRIGGER fail_catalog_audit BEFORE INSERT ON audit_event "
                         "WHEN NEW.action='catalog.imported' "
                         "BEGIN SELECT RAISE(ABORT, 'simulated write failure'); END")
        database.commit()
        database.close()
        assert upload(session, csrf, csv_body(row())).status_code == 500
        assert session.get("/v1/catalog").json()["items"] == []


def test_v3_migration_has_verified_encrypted_copy(tmp_path):
    path, key = tmp_path / "legacy.db", secrets.token_bytes(32)
    database = sqlite.connect(str(path))
    database.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    database.execute("CREATE TABLE installation(id INTEGER PRIMARY KEY, created_at TEXT)")
    database.execute("INSERT INTO installation VALUES(1,'original')")
    database.execute("CREATE TABLE business_setup(id INTEGER PRIMARY KEY, request_id TEXT, profile TEXT, created_at TEXT)")
    database.execute("CREATE TABLE audit_event(id INTEGER PRIMARY KEY, action TEXT, actor TEXT, created_at TEXT)")
    database.execute("CREATE TABLE user_account(id INTEGER PRIMARY KEY, username TEXT, display_name TEXT, role TEXT, password_hash TEXT, active INTEGER, created_at TEXT)")
    database.execute("CREATE TABLE auth_session(token_hash TEXT PRIMARY KEY, user_id INTEGER, csrf_token TEXT, expires_at TEXT, revoked_at TEXT, created_at TEXT)")
    database.execute("CREATE TABLE approval_event(id INTEGER PRIMARY KEY, action TEXT, approved_by INTEGER, subject_user INTEGER, created_at TEXT)")
    database.execute("PRAGMA user_version = 3")
    database.commit()
    database.close()
    migrated = connect(path, key)
    assert migrated.execute("PRAGMA user_version").fetchone()[0] == 4
    assert migrated.execute("SELECT created_at FROM installation").fetchone()[0] == "original"
    migrated.close()
    backups = list(tmp_path.glob("legacy.pre-v4-*.db"))
    assert len(backups) == 1
    backup = sqlite.connect(str(backups[0]))
    backup.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
    assert backup.execute("PRAGMA user_version").fetchone()[0] == 3
    assert backup.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert backup.execute("SELECT count(*) FROM sqlite_master WHERE name='catalog_product'").fetchone()[0] == 0
    backup.close()
