"""Encrypted database initialization with an atomic schema version."""
from pathlib import Path
from sqlcipher3 import dbapi2 as sqlite


def connect(path: Path, key: bytes):
    if len(key) != 32:
        raise ValueError("A 32-byte database key is required")
    database = sqlite.connect(str(path), timeout=10)
    try:
        database.execute(f"PRAGMA key = \"x'{key.hex()}'\"")
        database.execute("PRAGMA foreign_keys = ON")
        database.execute("PRAGMA synchronous = EXTRA")
        database.execute("BEGIN IMMEDIATE")
        version = database.execute("PRAGMA user_version").fetchone()[0]
        if version > 1:
            raise ValueError("Unsupported database schema")
        if version == 0:
            database.execute("CREATE TABLE installation (id INTEGER PRIMARY KEY CHECK(id=1), created_at TEXT NOT NULL)")
            database.execute("INSERT INTO installation VALUES (1, strftime('%Y-%m-%dT%H:%M:%fZ','now'))")
            database.execute("PRAGMA user_version = 1")
        database.commit()
        return database
    except BaseException:
        database.close()
        raise
