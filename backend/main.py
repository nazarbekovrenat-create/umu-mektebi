"""UMU Mektebi — asosiy FastAPI ilova."""
import os, re
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from psycopg import errors
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from database import get_conn
from auth import (limiter, hash_password, normalize_phone, require_strong_password, authenticate,
                  create_token, set_auth_cookie, get_current_user, logout_all)
from admin_routes import router as admin_router, login_router as admin_login_router

load_dotenv()
PROD = os.getenv("APP_ENV") == "production"

def _parse_origins() -> set[str]:
    raw = [os.getenv("ALLOWED_ORIGIN", ""), os.getenv("RENDER_EXTERNAL_URL", "")]
    out: set[str] = set()
    for item in raw:
        for part in item.split(","):
            v = part.strip().rstrip("/")
            if v:
                out.add(v if "://" in v else f"https://{v}")
    return out

ALLOWED_ORIGINS = _parse_origins()

app = FastAPI(title="UMU Mektebi", docs_url=None if PROD else "/docs", redoc_url=None,
              openapi_url=None if PROD else "/openapi.json")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

CSP = ("default-src 'self'; "
       "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")

@app.middleware("http")
async def security_middleware(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and ALLOWED_ORIGINS:
        origin = (request.headers.get("origin") or "").rstrip("/")
        if origin and origin not in ALLOWED_ORIGINS:
            return JSONResponse({"detail": "Ruxsat etilmagan manba"}, status_code=403)
    resp = await call_next(request)
    resp.headers["Content-Security-Policy"] = CSP
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "same-origin"
    p = request.url.path
    if p.startswith("/admin-") or p.startswith("/api/v1/admin"):     # admin sahifa/API keshlanmasin va indekslanmasin
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


# ---------- Modellar ----------
NAME_RE = re.compile(r"^[^\W\d_](?:[^\W\d_]|['’ʻʼ`\-. ]){1,59}$")

class RegisterIn(BaseModel):
    first_name: str
    last_name: str
    phone: str
    password: str = Field(max_length=128)

    @field_validator("first_name", "last_name")
    @classmethod
    def v_name(cls, v: str) -> str:
        v = v.strip()
        if not NAME_RE.match(v):
            raise ValueError("Ism/familiya faqat harflardan iborat bo'lsin")
        return v

    @field_validator("phone")
    @classmethod
    def v_phone(cls, v: str) -> str:
        return normalize_phone(v)

class LoginIn(BaseModel):
    phone: str
    password: str = Field(max_length=128)

    @field_validator("phone")
    @classmethod
    def v_phone(cls, v: str) -> str:
        return normalize_phone(v)

class ProgressIn(BaseModel):
    kind: Literal["word", "grammar", "game"]
    ref_id: int = Field(0, ge=0)
    status: Literal["learning", "mastered", "missed"] = "learning"
    score: int = Field(0, ge=0, le=1_000_000)


# ---------- Auth ----------
def _public_user(u: dict) -> dict:
    return {"first_name": u["first_name"], "last_name": u["last_name"], "role": u["role"]}

@app.post("/api/v1/auth/register", status_code=201)
@limiter.limit("5/minute")
def register(request: Request, data: RegisterIn, response: Response):
    require_strong_password(data.password)
    try:
        with get_conn() as conn:
            user = conn.execute(
                """INSERT INTO users (first_name, last_name, phone, password_hash, role)
                   VALUES (%s, %s, %s, %s, 'student') RETURNING id, first_name, last_name, role""",
                (data.first_name, data.last_name, data.phone, hash_password(data.password))).fetchone()
    except errors.UniqueViolation:
        raise HTTPException(409, "Bu telefon raqam allaqachon ro'yxatdan o'tgan")
    set_auth_cookie(response, "access_token", create_token(user["id"], "student", 7 * 24 * 60), 7 * 24 * 60)
    return _public_user(user)

@app.post("/api/v1/auth/login")
@limiter.limit("10/minute")
def login(request: Request, data: LoginIn, response: Response):
    user = authenticate("phone", data.phone, data.password)
    set_auth_cookie(response, "access_token", create_token(user["id"], user["role"], 7 * 24 * 60), 7 * 24 * 60)
    return _public_user(user)

@app.post("/api/v1/auth/logout")
def logout(request: Request, response: Response):
    """O'quvchi ham, admin ham shu endpointdan chiqadi: admin sessiyasi serverda o'chadi, cookie'lar tozalanadi."""
    logout_all(request, response)
    return {"ok": True}

@app.get("/api/v1/auth/me")
def me(user=Depends(get_current_user)):
    return _public_user(user)


# ---------- Ommaviy ma'lumotlar ----------
def rows(query: str, params=()):
    with get_conn() as conn:
        return conn.execute(query, params).fetchall()

@app.get("/api/v1/public/vocab")
def public_vocab():
    return {
        "categories": rows("SELECT id, name FROM vocab_categories ORDER BY sort_order, id"),
        "words": rows("SELECT id, category_id, en, uz, ru, qq FROM vocab_words ORDER BY category_id, sort_order, id"),
    }

@app.get("/api/v1/public/courses")
def public_courses():
    return rows("SELECT id, title, description, badge, level, duration FROM courses WHERE is_active ORDER BY sort_order, id")

@app.get("/api/v1/public/branches")
def public_branches():
    return rows("SELECT id, tag, name, address, phone, hours, is_primary FROM branches WHERE is_active ORDER BY sort_order, id")

@app.get("/api/v1/public/grammar")
def public_grammar():
    return rows("SELECT id, title, level, formula, explanation, examples, quiz FROM grammar_topics WHERE is_active ORDER BY sort_order, id")

@app.get("/api/v1/public/content")
def public_content():
    out: dict = {}
    for r in rows("SELECT key, lang, value FROM site_content"):
        out.setdefault(r["lang"], {})[r["key"]] = r["value"]
    return out


# ---------- O'quvchi progressi ----------
@app.get("/api/v1/progress")
def get_progress(user=Depends(get_current_user)):
    return rows("SELECT kind, ref_id, status, score FROM user_progress WHERE user_id = %s", (user["id"],))

@app.post("/api/v1/progress")
@limiter.limit("120/minute")
def save_progress(request: Request, data: ProgressIn, user=Depends(get_current_user)):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO user_progress (user_id, kind, ref_id, status, score) VALUES (%s,%s,%s,%s,%s)
               ON CONFLICT (user_id, kind, ref_id) DO UPDATE
               SET status = EXCLUDED.status, score = GREATEST(user_progress.score, EXCLUDED.score), updated_at = now()""",
            (user["id"], data.kind, data.ref_id, data.status, data.score))
    return {"ok": True}


app.include_router(admin_login_router)
app.include_router(admin_router)

FRONTEND = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
