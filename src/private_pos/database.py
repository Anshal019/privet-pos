"""Encrypted database initialization with an atomic schema version."""
from pathlib import Path
from uuid import uuid4
from sqlcipher3 import dbapi2 as sqlite


def connect(path: Path, key: bytes):
    if len(key) != 32:
        raise ValueError("A 32-byte database key is required")
    database = sqlite.connect(str(path), timeout=10)
    try:
        database.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
        database.execute("PRAGMA foreign_keys = ON")
        database.execute("PRAGMA synchronous = EXTRA")
        version = database.execute("PRAGMA user_version").fetchone()[0]
        if version > 4:
            raise ValueError("Unsupported database schema")
        if version in (1, 2, 3):
            backup_path = path.with_name(path.stem + f".pre-v{version + 1}-" + uuid4().hex + ".db")
            backup = sqlite.connect(str(backup_path))
            try:
                backup.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
                database.backup(backup)
                if backup.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Pre-migration backup validation failed")
            finally:
                backup.close()
        database.execute("BEGIN IMMEDIATE")
        version = database.execute("PRAGMA user_version").fetchone()[0]
        if version > 4:
            raise ValueError("Unsupported database schema")
        if version == 0:
            database.execute("CREATE TABLE installation (id INTEGER PRIMARY KEY CHECK(id=1), created_at TEXT NOT NULL)")
            database.execute("INSERT INTO installation VALUES (1, strftime('%Y-%m-%dT%H:%M:%fZ','now'))")
            database.execute("PRAGMA user_version = 1")
        if version < 2:
            database.execute(
                "CREATE TABLE business_setup (id INTEGER PRIMARY KEY CHECK(id=1), "
                "request_id TEXT NOT NULL UNIQUE, profile TEXT NOT NULL, "
                "created_at TEXT NOT NULL)"
            )
            database.execute(
                "CREATE TABLE audit_event (id INTEGER PRIMARY KEY, "
                "action TEXT NOT NULL, actor TEXT NOT NULL, created_at TEXT NOT NULL)"
            )
            database.execute("PRAGMA user_version = 2")
        if version < 3:
            database.execute(
                "CREATE TABLE user_account (id INTEGER PRIMARY KEY, "
                "username TEXT NOT NULL UNIQUE COLLATE NOCASE, display_name TEXT NOT NULL, "
                "role TEXT NOT NULL CHECK(role IN ('owner','manager','cashier','accountant')), "
                "password_hash TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)), "
                "created_at TEXT NOT NULL)"
            )
            database.execute(
                "CREATE TABLE auth_session (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL "
                "REFERENCES user_account(id), csrf_token TEXT NOT NULL, "
                "expires_at TEXT NOT NULL, revoked_at TEXT, created_at TEXT NOT NULL)"
            )
            database.execute(
                "CREATE TABLE approval_event (id INTEGER PRIMARY KEY, action TEXT NOT NULL, "
                "approved_by INTEGER NOT NULL REFERENCES user_account(id), "
                "subject_user INTEGER NOT NULL REFERENCES user_account(id), "
                "created_at TEXT NOT NULL)"
            )
            database.execute("PRAGMA user_version = 3")
        if version < 4:
            database.execute(
                "CREATE TABLE catalog_product (id INTEGER PRIMARY KEY, "
                "sku TEXT NOT NULL UNIQUE COLLATE NOCASE, name TEXT NOT NULL, "
                "category TEXT NOT NULL, image_mime TEXT, image_data BLOB, "
                "created_at TEXT NOT NULL)"
            )
            database.execute(
                "CREATE TABLE catalog_variant (id INTEGER PRIMARY KEY, "
                "product_id INTEGER NOT NULL REFERENCES catalog_product(id), "
                "sku TEXT NOT NULL UNIQUE COLLATE NOCASE, name TEXT NOT NULL, "
                "unit TEXT NOT NULL CHECK(unit IN ('each','kg','g','l','ml','m','cm')), "
                "barcode TEXT NOT NULL COLLATE NOCASE, "
                "mrp_minor INTEGER NOT NULL CHECK(mrp_minor>=0), "
                "purchase_minor INTEGER NOT NULL CHECK(purchase_minor>=0), "
                "sell_minor INTEGER NOT NULL CHECK(sell_minor>=0), "
                "tax_class TEXT NOT NULL, created_at TEXT NOT NULL)"
            )
            database.execute(
                "CREATE UNIQUE INDEX catalog_barcode_unique ON catalog_variant(barcode) "
                "WHERE barcode<>''"
            )
            database.execute("PRAGMA user_version = 4")
        database.commit()
        return database
    except BaseException:
        database.close()
        raise
