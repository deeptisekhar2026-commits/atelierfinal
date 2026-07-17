"""Atelier Curriculum backend."""
from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from fastapi.responses import Response
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime, timezone
import bcrypt
import jwt

from curriculum_seed import (
    CLASSES, CLASS_META, MONTHS, build_all, build_curriculum,
)
from excel_gen import build_excel

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

app = FastAPI()
api = APIRouter(prefix="/api")

logger = logging.getLogger("atelier")
logging.basicConfig(level=logging.INFO)

JWT_SECRET = os.environ.get("JWT_SECRET") or "atelier-warm-red-cream-secret-please-change"
JWT_ALGO = "HS256"

DEFAULT_PASSWORDS = {
    "admin":       "AtelierAdmin@2026",
    "pre_nursery": "PreNur@Warm41",
    "nursery":     "Nursery@Craft58",
    "k1":          "K1@Studio72",
    "k2":          "K2@Atelier89",
}
ROLES = ["admin", "pre_nursery", "nursery", "k1", "k2"]


def _hash(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


def _verify(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode(), hashed.encode())
    except Exception:
        return False


def _issue_token(role: str) -> str:
    return jwt.encode(
        {"role": role, "iat": int(datetime.now(timezone.utc).timestamp())},
        JWT_SECRET, algorithm=JWT_ALGO,
    )


def _decode(token: str) -> Dict[str, Any]:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])


async def _get_config():
    return await db.config.find_one({"_id": "singleton"}) or {}


async def require_auth(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing token")
    try:
        return _decode(authorization.split(" ", 1)[1])
    except Exception:
        raise HTTPException(401, "Invalid token")


async def require_admin(auth=Depends(require_auth)):
    if auth.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    return auth


@app.on_event("startup")
async def _seed():
    existing = await db.config.find_one({"_id": "singleton"})
    if not existing:
        await db.config.insert_one({
            "_id": "singleton",
            "passwords": {r: _hash(DEFAULT_PASSWORDS[r]) for r in ROLES},
            "active_months": {c: "January" for c in CLASSES},
            "theme": {"primary": "#A72424", "background": "#FAF7F2", "accent": "#DFA03E"},
            "timings": {c: CLASS_META[c]["hours"] for c in CLASSES},
            "circular": "Welcome to the Atelier Curriculum. New month activities are live. Please review the daily provocation before class begins.",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        })
        logger.info("Seeded config.")

    count = await db.curricula.count_documents({})
    if count < len(CLASSES) * len(MONTHS):
        for cur in build_all():
            await db.curricula.update_one(
                {"class_id": cur["class_id"], "month": cur["month"]},
                {"$setOnInsert": {**cur, "updated_at": datetime.now(timezone.utc).isoformat()}},
                upsert=True,
            )
        logger.info("Seeded curricula.")


class LoginIn(BaseModel):
    password: str


class ChangePasswordIn(BaseModel):
    role: str
    new_password: str


class ActiveMonthIn(BaseModel):
    class_id: str
    month: str


class ThemeIn(BaseModel):
    primary: Optional[str] = None
    background: Optional[str] = None
    accent: Optional[str] = None


class TimingsIn(BaseModel):
    class_id: str
    hours: str


class CircularIn(BaseModel):
    text: str


class CurriculumUpdateIn(BaseModel):
    curriculum: Dict[str, Any]


@api.get("/")
async def root():
    return {"service": "Atelier Curriculum API", "status": "ok"}


@api.post("/auth/login")
async def login(body: LoginIn):
    cfg = await _get_config()
    for role, hashed in cfg.get("passwords", {}).items():
        if _verify(body.password, hashed):
            return {"token": _issue_token(role), "role": role}
    raise HTTPException(401, "Invalid password")


@api.get("/auth/me")
async def me(auth=Depends(require_auth)):
    return {"role": auth["role"]}


@api.get("/config/public")
async def public_config():
    cfg = await _get_config()
    return {"theme": cfg.get("theme", {}), "circular": cfg.get("circular", "")}


@api.get("/config")
async def get_config(auth=Depends(require_admin)):
    cfg = await _get_config()
    return {
        "active_months": cfg.get("active_months", {}),
        "theme": cfg.get("theme", {}),
        "timings": cfg.get("timings", {}),
        "circular": cfg.get("circular", ""),
        "classes": [{"id": c, "label": CLASS_META[c]["label"]} for c in CLASSES],
        "months": MONTHS,
        "roles": ROLES,
    }


@api.put("/config/active-month")
async def set_active_month(body: ActiveMonthIn, auth=Depends(require_admin)):
    if body.class_id not in CLASSES or body.month not in MONTHS:
        raise HTTPException(400, "Invalid class or month")
    await db.config.update_one(
        {"_id": "singleton"},
        {"$set": {f"active_months.{body.class_id}": body.month}},
    )
    return {"ok": True}


@api.put("/config/theme")
async def set_theme(body: ThemeIn, auth=Depends(require_admin)):
    update = {k: v for k, v in body.model_dump().items() if v}
    if not update:
        raise HTTPException(400, "Nothing to update")
    await db.config.update_one(
        {"_id": "singleton"},
        {"$set": {f"theme.{k}": v for k, v in update.items()}},
    )
    return {"ok": True}


@api.put("/config/timings")
async def set_timings(body: TimingsIn, auth=Depends(require_admin)):
    if body.class_id not in CLASSES:
        raise HTTPException(400, "Invalid class")
    await db.config.update_one(
        {"_id": "singleton"},
        {"$set": {f"timings.{body.class_id}": body.hours}},
    )
    return {"ok": True}


@api.put("/config/circular")
async def set_circular(body: CircularIn, auth=Depends(require_admin)):
    await db.config.update_one({"_id": "singleton"}, {"$set": {"circular": body.text}})
    return {"ok": True}


@api.put("/config/password")
async def change_password(body: ChangePasswordIn, auth=Depends(require_admin)):
    if body.role not in ROLES:
        raise HTTPException(400, "Invalid role")
    if len(body.new_password) < 6:
        raise HTTPException(400, "Password too short")
    await db.config.update_one(
        {"_id": "singleton"},
        {"$set": {f"passwords.{body.role}": _hash(body.new_password)}},
    )
    return {"ok": True}


@api.get("/curriculum/active")
async def get_active_curriculum(auth=Depends(require_auth)):
    role = auth["role"]
    if role == "admin":
        raise HTTPException(400, "Admin should use /curriculum/{class_id}/{month}")
    if role not in CLASSES:
        raise HTTPException(403, "No class for this role")
    cfg = await _get_config()
    active_month = cfg.get("active_months", {}).get(role, "January")
    doc = await db.curricula.find_one({"class_id": role, "month": active_month}, {"_id": 0})
    if not doc:
        raise HTTPException(404, "Curriculum not found")
    doc["timings_override"] = cfg.get("timings", {}).get(role, doc.get("hours", ""))
    doc["circular"] = cfg.get("circular", "")
    return doc


@api.get("/curriculum/{class_id}/{month}")
async def get_curriculum(class_id: str, month: str, auth=Depends(require_admin)):
    if class_id not in CLASSES or month not in MONTHS:
        raise HTTPException(400, "Invalid")
    doc = await db.curricula.find_one({"class_id": class_id, "month": month}, {"_id": 0})
    if not doc:
        doc = build_curriculum(class_id, month)
        await db.curricula.insert_one({**doc, "updated_at": datetime.now(timezone.utc).isoformat()})
        doc.pop("_id", None)
    return doc


@api.put("/curriculum/{class_id}/{month}")
async def update_curriculum(class_id: str, month: str, body: CurriculumUpdateIn, auth=Depends(require_admin)):
    if class_id not in CLASSES or month not in MONTHS:
        raise HTTPException(400, "Invalid")
    cur = body.curriculum
    cur["class_id"] = class_id
    cur["month"] = month
    cur["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.curricula.update_one({"class_id": class_id, "month": month}, {"$set": cur}, upsert=True)
    return {"ok": True}


@api.get("/curriculum/{class_id}/{month}/excel")
async def download_excel(class_id: str, month: str, auth=Depends(require_admin)):
    if class_id not in CLASSES or month not in MONTHS:
        raise HTTPException(400, "Invalid")
    doc = await db.curricula.find_one({"class_id": class_id, "month": month}, {"_id": 0})
    if not doc:
        doc = build_curriculum(class_id, month)
    xlsx_bytes = build_excel(doc)
    filename = f"Atelier_{CLASS_META[class_id]['label'].replace('-', '')}_{month}.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@api.post("/curriculum/regenerate")
async def regenerate(class_id: str, month: str, auth=Depends(require_admin)):
    if class_id not in CLASSES or month not in MONTHS:
        raise HTTPException(400, "Invalid")
    fresh = build_curriculum(class_id, month)
    fresh["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.curricula.update_one({"class_id": class_id, "month": month}, {"$set": fresh}, upsert=True)
    return {"ok": True}


@api.post("/admin/reseed")
async def reseed_all(auth=Depends(require_admin)):
    """Wipe stored curricula and rebuild from latest seed. Preserves config."""
    await db.curricula.delete_many({})
    for cur in build_all():
        cur["updated_at"] = datetime.now(timezone.utc).isoformat()
        await db.curricula.insert_one(cur)
    return {"ok": True, "count": len(CLASSES) * len(MONTHS)}


app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def _shutdown():
    client.close()
