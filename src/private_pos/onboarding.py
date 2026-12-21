"""One-time, local business configuration."""
import json
import secrets
from datetime import date, timedelta
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, model_validator

from private_pos.database import connect


class BusinessProfile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    business_name: str = Field(min_length=1, max_length=120)
    business_type: Literal["retail", "grocery", "restaurant", "pharmacy", "service", "other"]
    branch_name: str = Field(min_length=1, max_length=80)
    counter_name: str = Field(min_length=1, max_length=80)
    address: str = Field(min_length=1, max_length=500)
    currency: Literal["INR", "USD", "EUR", "GBP"]
    fiscal_year_start: date
    tax_registration: Literal["unregistered", "regular", "composition"]
    gstin: str = Field(default="", max_length=15, pattern=r"^[A-Z0-9]*$")

    @model_validator(mode="after")
    def validate_profile(self):
        if self.fiscal_year_start.day != 1 or not 2000 <= self.fiscal_year_start.year <= 2100:
            raise ValueError("Fiscal year must start on the first day of a month in 2000–2100")
        if self.tax_registration != "unregistered" and len(self.gstin) != 15:
            raise ValueError("Enter the 15-character GSTIN for the selected registration")
        if self.tax_registration == "unregistered" and self.gstin:
            raise ValueError("GSTIN must be empty for an unregistered business")
        return self


class SetupCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    profile: BusinessProfile


def setup_routes(path: Path, key: bytes, setup_token: str) -> APIRouter:
    router = APIRouter(prefix="/v1")

    def require_local(request: Request):
        if not request.client or request.client.host not in ("127.0.0.1", "::1", "testclient"):
            raise HTTPException(403, "Setup requires the local device")
        if request.headers.get("sec-fetch-site") == "cross-site":
            raise HTTPException(403, "Cross-site setup is blocked")
        origin = request.headers.get("origin")
        if origin and origin != str(request.base_url).rstrip("/"):
            raise HTTPException(403, "Origin does not match the local host")

    def response_profile(row):
        if row is None:
            return None
        profile = json.loads(row[0])
        start = date.fromisoformat(profile["fiscal_year_start"])
        profile["fiscal_year_end"] = (
            date(start.year + 1, start.month, 1) - timedelta(days=1)
        ).isoformat()
        return profile

    @router.get("/setup")
    def setup_status(request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            row = database.execute("SELECT profile FROM business_setup WHERE id=1").fetchone()
            owner_exists = database.execute(
                "SELECT 1 FROM user_account WHERE role='owner'"
            ).fetchone() is not None
            return {"profile": response_profile(row),
                    "setup_token": None if owner_exists else setup_token}
        finally:
            database.close()

    @router.post("/setup")
    def initialize(command: SetupCommand, request: Request):
        require_local(request)
        if not secrets.compare_digest(
            request.headers.get("x-setup-token", "").encode("utf-8"), setup_token.encode("ascii")
        ):
            raise HTTPException(403, "Reload setup to obtain a current setup token")
        profile_json = json.dumps(command.profile.model_dump(mode="json"), sort_keys=True)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            row = database.execute(
                "SELECT request_id, profile FROM business_setup WHERE id=1"
            ).fetchone()
            if row:
                if row == (str(command.request_id), profile_json):
                    return {"profile": response_profile((row[1],))}
                raise HTTPException(409, "Business setup already exists")
            database.execute(
                "INSERT INTO business_setup VALUES (1, ?, ?, strftime('%Y-%m-%dT%H:%M:%fZ','now'))",
                (str(command.request_id), profile_json),
            )
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) "
                "VALUES ('business.initialized','local_setup',strftime('%Y-%m-%dT%H:%M:%fZ','now'))"
            )
            database.commit()
            return {"profile": response_profile((profile_json,))}
        finally:
            database.close()

    return router
