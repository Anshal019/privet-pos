"""Offline product catalogue and atomic CSV interchange."""
import csv
import io
import re
import secrets
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator
from PIL import Image, UnidentifiedImageError

from private_pos.database import connect
from private_pos.identity import current_user, require_local, timestamp

HEADERS = ["product_sku", "product_name", "category", "variant_sku", "variant_name",
           "unit", "barcode", "mrp_minor", "purchase_minor", "sell_minor", "tax_class"]
MAX_CSV_BYTES = 1024 * 1024
MAX_CSV_ROWS = 10000
MAX_IMAGE_BYTES = 2 * 1024 * 1024
UNITS = ("each", "kg", "g", "l", "ml", "m", "cm")


class CatalogRow(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    product_sku: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    product_name: str = Field(min_length=1, max_length=120)
    category: str = Field(default="", max_length=80)
    variant_sku: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    variant_name: str = Field(min_length=1, max_length=80)
    unit: Literal["each", "kg", "g", "l", "ml", "m", "cm"]
    barcode: str = Field(default="", max_length=64, pattern=r"^(?:[A-Za-z0-9][A-Za-z0-9._-]{3,63})?$")
    mrp_minor: int = Field(ge=0, le=999_999_999)
    purchase_minor: int = Field(ge=0, le=999_999_999)
    sell_minor: int = Field(ge=0, le=999_999_999)
    tax_class: str = Field(default="unclassified", min_length=1, max_length=40,
                           pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    generate_barcode: bool = False

    @model_validator(mode="after")
    def barcode_source(self):
        if self.generate_barcode and self.barcode:
            raise ValueError("Choose a supplied barcode or internal barcode generation")
        return self

    @field_validator("mrp_minor", "purchase_minor", "sell_minor", mode="before")
    @classmethod
    def exact_minor_units(cls, value):
        if isinstance(value, bool) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,8})", str(value)):
            raise ValueError("Price must be a nonnegative integer in minor units")
        return int(value)

    @field_validator("product_name", "category", "variant_name")
    @classmethod
    def safe_spreadsheet_text(cls, value: str) -> str:
        if value.startswith(("=", "+", "-", "@", "\t", "\r", "\n")):
            raise ValueError("Spreadsheet formula prefixes are not allowed")
        return value


def parse_csv(content: bytes) -> list[CatalogRow]:
    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(413, "Catalog CSV exceeds 1 MiB")
    try:
        reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
        if reader.fieldnames != HEADERS:
            raise HTTPException(422, "Catalog CSV headers do not match the export format")
        rows = []
        for number, raw in enumerate(reader, start=2):
            if number > MAX_CSV_ROWS + 1:
                raise HTTPException(413, "Catalog CSV exceeds 10,000 rows")
            if None in raw or any(value is None for value in raw.values()):
                raise HTTPException(422, f"CSV row {number} has the wrong number of fields")
            try:
                rows.append(CatalogRow.model_validate(raw))
            except ValidationError as error:
                fields = ", ".join(str(detail["loc"][0]) for detail in error.errors())
                raise HTTPException(422, f"CSV row {number} has invalid {fields}") from error
        if not rows:
            raise HTTPException(422, "Catalog CSV has no rows")
        return rows
    except (UnicodeDecodeError, csv.Error) as error:
        raise HTTPException(422, "Catalog CSV is not valid UTF-8 CSV") from error


def validate_batch(rows: list[CatalogRow]):
    products: dict[str, tuple[str, str]] = {}
    variants: set[str] = set()
    barcodes: set[str] = set()
    for row in rows:
        product_key = row.product_sku.casefold()
        definition = (row.product_name, row.category)
        if product_key in products and products[product_key] != definition:
            raise HTTPException(422, f"Conflicting product details for {row.product_sku}")
        products[product_key] = definition
        variant_key = row.variant_sku.casefold()
        if variant_key in variants:
            raise HTTPException(422, f"Duplicate variant SKU {row.variant_sku}")
        variants.add(variant_key)
        if row.barcode:
            barcode_key = row.barcode.casefold()
            if barcode_key in barcodes:
                raise HTTPException(422, f"Ambiguous barcode {row.barcode}")
            barcodes.add(barcode_key)


def upsert_rows(database, rows: list[CatalogRow]):
    validate_batch(rows)
    created = updated = 0
    for row in rows:
        product = database.execute("SELECT id FROM catalog_product WHERE sku=?", (row.product_sku,)).fetchone()
        if product is None:
            cursor = database.execute(
                "INSERT INTO catalog_product(sku,name,category,created_at) VALUES (?,?,?,?)",
                (row.product_sku, row.product_name, row.category, timestamp()),
            )
            product_id = cursor.lastrowid
        else:
            product_id = product[0]
            database.execute("UPDATE catalog_product SET name=?,category=? WHERE id=?",
                             (row.product_name, row.category, product_id))
        existing = database.execute(
            "SELECT id,product_id,unit FROM catalog_variant WHERE sku=?", (row.variant_sku,)
        ).fetchone()
        if existing and (existing[1] != product_id or existing[2] != row.unit):
            raise HTTPException(409, f"Variant {row.variant_sku} cannot change product or unit")
        barcode = row.barcode
        if row.generate_barcode:
            if existing and database.execute("SELECT barcode FROM catalog_variant WHERE id=?",
                                             (existing[0],)).fetchone()[0]:
                raise HTTPException(409, "Existing barcode cannot be regenerated")
            for _ in range(5):
                barcode = "POS" + secrets.token_hex(10).upper()
                if not database.execute("SELECT 1 FROM catalog_variant WHERE barcode=?", (barcode,)).fetchone():
                    break
            else:
                raise HTTPException(503, "Unable to allocate an internal barcode")
        if barcode:
            owner = database.execute("SELECT id FROM catalog_variant WHERE barcode=?",
                                     (barcode,)).fetchone()
            if owner and (not existing or owner[0] != existing[0]):
                raise HTTPException(409, f"Barcode {barcode} already belongs to another variant")
        values = (row.variant_name, barcode, row.mrp_minor, row.purchase_minor,
                  row.sell_minor, row.tax_class)
        if existing:
            database.execute(
                "UPDATE catalog_variant SET name=?,barcode=?,mrp_minor=?,purchase_minor=?,"
                "sell_minor=?,tax_class=? WHERE id=?", (*values, existing[0]),
            )
            updated += 1
        else:
            database.execute(
                "INSERT INTO catalog_variant(product_id,sku,name,unit,barcode,mrp_minor,"
                "purchase_minor,sell_minor,tax_class,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (product_id, row.variant_sku, row.variant_name, row.unit, barcode,
                 row.mrp_minor, row.purchase_minor, row.sell_minor, row.tax_class, timestamp()),
            )
            created += 1
    return created, updated


def catalog_rows(database) -> list[dict]:
    return [dict(zip(HEADERS, row)) for row in database.execute(
        "SELECT p.sku,p.name,p.category,v.sku,v.name,v.unit,v.barcode,v.mrp_minor,"
        "v.purchase_minor,v.sell_minor,v.tax_class FROM catalog_variant v "
        "JOIN catalog_product p ON p.id=v.product_id ORDER BY p.sku COLLATE NOCASE,v.sku COLLATE NOCASE"
    )]


async def read_limited(request: Request, limit: int) -> bytes:
    content = bytearray()
    async for chunk in request.stream():
        if len(content) + len(chunk) > limit:
            raise HTTPException(413, "Upload exceeds size limit")
        content.extend(chunk)
    return bytes(content)


def normalize_image(content: bytes, declared_type: str) -> tuple[str, bytes]:
    if declared_type not in ("image/png", "image/jpeg"):
        raise HTTPException(415, "Use PNG or JPEG")
    try:
        with Image.open(io.BytesIO(content)) as probe:
            if probe.format not in ("PNG", "JPEG") or (
                declared_type == "image/png" and probe.format != "PNG"
            ) or (declared_type == "image/jpeg" and probe.format != "JPEG"):
                raise HTTPException(422, "Image content does not match its type")
            width, height = probe.size
            if not 1 <= width <= 4096 or not 1 <= height <= 4096 or width * height > 12_000_000:
                raise HTTPException(422, "Image dimensions exceed the limit")
            probe.verify()
        with Image.open(io.BytesIO(content)) as source:
            source.load()
            source.thumbnail((1024, 1024))
            output = io.BytesIO()
            if source.mode in ("RGBA", "LA"):
                source.convert("RGBA").save(output, format="PNG", optimize=True)
                media_type = "image/png"
            else:
                source.convert("RGB").save(output, format="JPEG", quality=82, optimize=True)
                media_type = "image/jpeg"
            if output.tell() > 1024 * 1024:
                raise HTTPException(413, "Processed image exceeds 1 MiB")
            return media_type, output.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
        raise HTTPException(422, "Image could not be decoded") from error


def require_editor(path: Path, key: bytes, request: Request):
    database = connect(path, key)
    try:
        actor = current_user(database, request, csrf=True)
        if actor[3] not in ("owner", "manager"):
            raise HTTPException(403, "Catalog editing permission required")
    finally:
        database.close()


def catalog_routes(path: Path, key: bytes) -> APIRouter:
    router = APIRouter(prefix="/v1/catalog")

    @router.get("")
    def list_catalog(request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            current_user(database, request)
            with_images = {row[0] for row in database.execute(
                "SELECT sku FROM catalog_product WHERE image_data IS NOT NULL"
            )}
            return {"items": [{**item, "has_image": item["product_sku"] in with_images}
                              for item in catalog_rows(database)], "units": UNITS}
        finally:
            database.close()

    @router.get("/export")
    def export_catalog(request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            current_user(database, request)
            output = io.StringIO(newline="")
            writer = csv.DictWriter(output, fieldnames=HEADERS, lineterminator="\r\n")
            writer.writeheader()
            writer.writerows(catalog_rows(database))
            return Response(output.getvalue(), media_type="text/csv; charset=utf-8",
                            headers={"Content-Disposition": 'attachment; filename="catalog.csv"'})
        finally:
            database.close()

    @router.post("/import")
    async def import_catalog(request: Request):
        require_local(request)
        require_editor(path, key, request)
        if request.headers.get("content-type", "").split(";")[0].lower() != "text/csv":
            raise HTTPException(415, "Use text/csv")
        content = await read_limited(request, MAX_CSV_BYTES)
        rows = parse_csv(content)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] not in ("owner", "manager"):
                raise HTTPException(403, "Catalog editing permission required")
            created, updated = upsert_rows(database, rows)
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('catalog.imported', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"created": created, "updated": updated}
        finally:
            database.close()

    @router.post("/items")
    def save_item(row: CatalogRow, request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] not in ("owner", "manager"):
                raise HTTPException(403, "Catalog editing permission required")
            created, updated = upsert_rows(database, [row])
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('catalog.item.saved', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"created": created, "updated": updated}
        finally:
            database.close()

    @router.put("/products/{product_sku}/image")
    async def save_image(product_sku: str, request: Request):
        require_local(request)
        require_editor(path, key, request)
        content = await read_limited(request, MAX_IMAGE_BYTES)
        media_type, processed = normalize_image(
            content, request.headers.get("content-type", "").split(";")[0].lower()
        )
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] not in ("owner", "manager"):
                raise HTTPException(403, "Catalog editing permission required")
            cursor = database.execute(
                "UPDATE catalog_product SET image_mime=?,image_data=? WHERE sku=?",
                (media_type, processed, product_sku),
            )
            if cursor.rowcount != 1:
                raise HTTPException(404, "Product not found")
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('catalog.image.saved', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"saved": True, "bytes": len(processed)}
        finally:
            database.close()

    @router.get("/products/{product_sku}/image")
    def get_image(product_sku: str, request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            current_user(database, request)
            row = database.execute("SELECT image_mime,image_data FROM catalog_product WHERE sku=?",
                                   (product_sku,)).fetchone()
            if not row or row[1] is None:
                raise HTTPException(404, "Product image not found")
            return Response(row[1], media_type=row[0],
                            headers={"Content-Disposition": "inline"})
        finally:
            database.close()

    @router.delete("/products/{product_sku}/image")
    def delete_image(product_sku: str, request: Request):
        require_local(request)
        database = connect(path, key)
        try:
            database.execute("BEGIN IMMEDIATE")
            actor = current_user(database, request, csrf=True)
            if actor[3] not in ("owner", "manager"):
                raise HTTPException(403, "Catalog editing permission required")
            cursor = database.execute("UPDATE catalog_product SET image_mime=NULL,image_data=NULL WHERE sku=?",
                                      (product_sku,))
            if cursor.rowcount != 1:
                raise HTTPException(404, "Product not found")
            database.execute(
                "INSERT INTO audit_event(action,actor,created_at) VALUES ('catalog.image.deleted', ?, ?)",
                (actor[1], timestamp()),
            )
            database.commit()
            return {"deleted": True}
        finally:
            database.close()

    return router
