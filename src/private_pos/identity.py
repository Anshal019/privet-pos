"""Local accounts, short-lived sessions and audited role grants."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

from private_pos.database import connect

COOKIE = "pos_session"
SCRYPT_N = 1 << 17
SCRYPT_R = 8
SCRYPT_P = 1
SESSION_HOURS = 12


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=SCRYPT_N,
                             r=SCRYPT_R, p=SCRYPT_P, dklen=32, maxmem=256 * 1024 * 1024)
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${derived.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, n, r, p, salt, expected = encoded.split("$")
        if (algorithm, int(n), int(r), int(p)) != ("scrypt", SCRYPT_N, SCRYPT_R, SCRYPT_P):
            return False
        actual = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt),
                                n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32,
                                maxmem=256 * 1024 * 1024)
        return secrets.compare_digest(actual, bytes.fromhex(expected))
    except (ValueError, MemoryError):
        return False


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z][a-zA-Z0-9._-]*$")
    password: str = Field(min_length=12, max_length=128)


class OwnerClaim(Credentials):
    display_name: str = Field(min_length=1, max_length=80)

    @field_validator("display_name")
    @classmethod
    def trim_display_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Display name is required")
        return value


class AccountGrant(OwnerClaim):
    role: Literal["manager", "cashier", "accountant"]
    approver_password: str = Field(min_length=12, max_length=128)


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def require_local(request: Request):
    if not request.client or request.client.host not in ("127.0.0.1", "::1", "testclient"):
        raise HTTPException(403, "Local device required")
    if request.headers.get("sec-fetch-site") not in (None, "same-origin", "none"):
        raise HTTPException(403, "Cross-site request blocked")
    origin = request.headers.get("origin")
    if origin and origin != str(request.base_url).rstrip("/"):
        raise HTTPException(403, "Origin does not match the local host")


def current_user(database, request: Request, *, csrf: bool = False):
    token = request.cookies.get(COOKIE, "")
    if not token:
        raise HTTPException(401, "Sign in required")
    row = database.execute(
        "SELECT u.id,u.username,u.display_name,u.role,u.password_hash,s.csrf_token "
        "FROM auth_session s JOIN user_account u ON u.id=s.user_id "
        "WHERE s.token_hash=? AND s.revoked_at IS NULL AND s.expires_at>? AND u.active=1",
        (digest(token), timestamp()),
    ).fetchone()
    if row is None:
        raise HTTPException(401, "Session expired or revoked")
    if csrf and not secrets.compare_digest(
        row[5], request.headers.get("x-pos-csrf", "")
    ):
        raise HTTPException(403, "Session confirmation required")
    return row


def identity_routes(path: Path, key: bytes, setup_token: str) -> APIRouter:
    router = APIRouter(prefix="/v1/identity")

    @router.get("/status")
    def status(request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            owner_exists = database.execute("SELECT 1 FROM user_account WHERE role='owner'").fetchone() is not None
            user = None
            csrf_token = None
            if request.cookies.get(COOKIE):
                try:
                    row = current_user(database, request)
                    user = {"id": row[0], "username": row[1], "display_name": row[2], "role": row[3]}
                    csrf_token = row[5]
                except HTTPException:
                    pass
            return {"owner_exists": owner_exists, "user": user, "csrf_token": csrf_token}
        finally:
            database.close()

    @router.post("/owner")
    def claim_owner(command: OwnerClaim, request: Request):
        require_local(request)
        if not secrets.compare_digest(request.headers.get("x-setup-token", ""), setup_token):
            raise HTTPException(403, "Current local setup token required")
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            if database.execute("SELECT 1 FROM business_setup WHERE id=1").fetchone() is None:
                raise HTTPException(409, "Business setup is required first")
            if database.execute("SELECT 1 FROM user_account WHERE role='owner'").fetchone():
                raise HTTPException(409, "Owner already exists")
            database.execute(
                "INSERT INTO user_account(username,display_name,role,password_hash,created_at) "
                "VALUES (?,?, 'owner', ?, ?)",
                (command.username, command.display_name, hash_password(command.password), timestamp()),
            )
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('owner.claimed', ?, ?)",
                (command.username, timestamp()),
            )
            database.commit()
            return {"username": command.username, "role": "owner"}
        finally:
            database.close()

    @router.post("/login")
    def login(command: Credentials, request: Request, response: Response):
        require_local(request)
        database = connect(path, key)
        try:
            row = database.execute(
                "SELECT id,display_name,role,password_hash FROM user_account "
                "WHERE username=? AND active=1", (command.username,)
            ).fetchone()
            if row is None or not verify_password(command.password, row[3]):
                raise HTTPException(401, "Invalid username or password")
            token, csrf_token = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
            expires = (datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)).isoformat(timespec="seconds")
            database.execute(
                "INSERT INTO auth_session(token_hash,user_id,csrf_token,expires_at,created_at) "
                "VALUES (?,?,?,?,?)",
                (digest(token), row[0], csrf_token, expires, timestamp()),
            )
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('session.created', ?, ?)",
                (command.username, timestamp()),
            )
            database.commit()
            response.set_cookie(COOKIE, token, httponly=True, secure=request.url.scheme == "https",
                                samesite="strict", max_age=SESSION_HOURS * 3600, path="/")
            return {"user": {"id": row[0], "username": command.username,
                             "display_name": row[1], "role": row[2]}, "csrf_token": csrf_token}
        finally:
            database.close()

    @router.post("/logout")
    def logout(request: Request, response: Response):
        require_local(request)
        database = connect(path, key)
        try:
            user = current_user(database, request, csrf=True)
            database.execute("UPDATE auth_session SET revoked_at=? WHERE token_hash=?",
                             (timestamp(), digest(request.cookies[COOKIE])))
            database.execute("INSERT INTO audit_event(action,actor,created_at) VALUES ('session.revoked', ?, ?)",
                             (user[1], timestamp()))
            database.commit()
            response.delete_cookie(COOKIE, path="/")
            return {"revoked": True}
        finally:
            database.close()

    @router.post("/users")
    def grant_account(command: AccountGrant, request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] != "owner" and not (actor[3] == "manager" and command.role == "cashier"):
                database.execute(
                    "INSERT INTO audit_event(action,actor,created_at) VALUES ('user.grant.denied', ?, ?)",
                    (actor[1], timestamp()),
                )
                database.commit()
                raise HTTPException(403, "Owner approval required for this role")
            if not verify_password(command.approver_password, actor[4]):
                raise HTTPException(403, "Approver password is incorrect")
            if database.execute("SELECT 1 FROM user_account WHERE username=?", (command.username,)).fetchone():
                raise HTTPException(409, "Username already exists")
            cursor = database.execute(
                "INSERT INTO user_account(username,display_name,role,password_hash,created_at) "
                "VALUES (?,?,?,?,?)",
                (command.username, command.display_name, command.role,
                 hash_password(command.password), timestamp()),
            )
            database.execute(
                "INSERT INTO approval_event(action,approved_by,subject_user,created_at) "
                "VALUES ('user.create',?,?,?)", (actor[0], cursor.lastrowid, timestamp()),
            )
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('user.created', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"id": cursor.lastrowid, "username": command.username, "role": command.role}
        finally:
            database.close()

    @router.get("/users")
    def list_users(request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            actor = current_user(database, request)
            if actor[3] not in ("owner", "manager"):
                raise HTTPException(403, "Account management permission required")
            return {"users": [{"id": row[0], "username": row[1], "display_name": row[2], "role": row[3]}
                              for row in database.execute(
                                  "SELECT id,username,display_name,role FROM user_account ORDER BY id"
                              )]}
        finally:
            database.close()

    @router.post("/users/{user_id}/revoke")
    def revoke_sessions(user_id: int, request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] != "owner":
                raise HTTPException(403, "Owner permission required")
            subject = database.execute("SELECT username FROM user_account WHERE id=?", (user_id,)).fetchone()
            if not subject:
                raise HTTPException(404, "User not found")
            database.execute("UPDATE auth_session SET revoked_at=? WHERE user_id=? AND revoked_at IS NULL",
                             (timestamp(), user_id))
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('user.sessions.revoked', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"revoked_for": subject[0]}
        finally:
            database.close()

    return router
