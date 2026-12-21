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
        if version > 2:
            raise ValueError("Unsupported database schema")
        if version == 1:
            backup_path = path.with_name(path.stem + ".pre-v2-" + uuid4().hex + ".db")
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
        if version > 2:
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
        database.commit()
        return database
    except BaseException:
        database.close()
        raise
