"""Admin API. Hamma endpoint require_admin bilan himoyalangan (faqat login/logout ochiq)."""
import json, re, secrets
from typing import Literal

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from psycopg import errors, sql
from psycopg.types.json import Jsonb

from database import get_conn
from auth import (limiter, authenticate, hash_login, hash_password, verify_password, require_strong_password,
                  create_admin_session, set_auth_cookie, logout_all, require_admin,
                  ADMIN_COOKIE, ADMIN_COOKIE_PATH, ADMIN_SESSION_MIN)

login_router = APIRouter(prefix="/api/v1/admin")
router = APIRouter(prefix="/api/v1/admin", dependencies=[Depends(require_admin)])


# ---------- Login / logout / ping ----------
class AdminLoginIn(BaseModel):
    login: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=1, max_length=128)

@login_router.post("/login")
@limiter.limit("5/minute")
def admin_login(request: Request, data: AdminLoginIn, response: Response):
    user = authenticate("login_hash", hash_login(data.login), data.password, required_role="admin")
    token = create_admin_session(user["id"])
    set_auth_cookie(response, ADMIN_COOKIE, token, ADMIN_SESSION_MIN, ADMIN_COOKIE_PATH)
    return {"ok": True}

@login_router.post("/logout")
def admin_logout(request: Request, response: Response):
    logout_all(request, response)
    return {"ok": True}

@router.get("/ping")
def ping():
    """Frontend faol bo'lsa shu endpointni chaqiradi: require_admin sessiyani 60 soniyaga yangilaydi."""
    return {"ok": True}

@router.get("/me")
def admin_me(admin=Depends(require_admin)):
    return {"first_name": admin["first_name"], "last_name": admin["last_name"]}

class PasswordChange(BaseModel):
    old_password: str = Field(max_length=128)
    new_password: str = Field(max_length=128)

@router.post("/me/password")
def change_my_password(data: PasswordChange, admin=Depends(require_admin)):
    require_strong_password(data.new_password, min_len=12)
    with get_conn() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id=%s", (admin["id"],)).fetchone()
        if not verify_password(row["password_hash"], data.old_password):
            raise HTTPException(403, "Eski parol noto'g'ri")
        conn.execute("UPDATE users SET password_hash=%s WHERE id=%s", (hash_password(data.new_password), admin["id"]))
    return {"ok": True}


# ---------- Sayt matnlari ----------
class ContentIn(BaseModel):
    key: str = Field(pattern=r"^[a-z0-9_]{1,60}$")
    lang: Literal["uz", "qq", "ru", "en"]
    value: str = Field(min_length=1, max_length=5000)

@router.get("/content")
def list_content():
    with get_conn() as conn:
        return conn.execute("SELECT key, lang, value FROM site_content ORDER BY key, lang").fetchall()

@router.put("/content")
def put_content(data: ContentIn):
    with get_conn() as conn:
        conn.execute("""INSERT INTO site_content (key, lang, value) VALUES (%s,%s,%s)
                        ON CONFLICT (key, lang) DO UPDATE SET value = EXCLUDED.value, updated_at = now()""",
                     (data.key, data.lang, data.value))
    return {"ok": True}

@router.delete("/content/{key}/{lang}")
def delete_content(key: str, lang: Literal["uz", "qq", "ru", "en"]):
    with get_conn() as conn:
        conn.execute("DELETE FROM site_content WHERE key=%s AND lang=%s", (key, lang))
    return {"ok": True}


# ---------- O'quvchilar: ro'yxat, qidiruv, batafsil ----------
USERS_SQL = """
SELECT u.id, u.first_name, u.last_name, u.phone, u.is_active, u.created_at, u.last_login_at,
       COALESCE(p.mastered, 0) AS words_mastered, COALESCE(p.review, 0) AS words_review,
       COALESCE(p.grammar, 0) AS grammar_done, COALESCE(p.game, 0) AS game_best,
       count(*) OVER() AS total_count
FROM users u
LEFT JOIN (
    SELECT user_id,
           count(*) FILTER (WHERE kind='word' AND status='mastered')    AS mastered,
           count(*) FILTER (WHERE kind='word' AND status='missed')      AS review,
           count(*) FILTER (WHERE kind='grammar' AND status='mastered') AS grammar,
           COALESCE(max(score) FILTER (WHERE kind='game'), 0)           AS game
    FROM user_progress GROUP BY user_id) p ON p.user_id = u.id
WHERE u.role <> 'admin'
  AND (%(q)s = ''
       OR (u.first_name || ' ' || u.last_name) ILIKE %(like)s
       OR (u.last_name || ' ' || u.first_name) ILIKE %(like)s
       OR (%(digits)s <> '' AND u.phone LIKE %(dlike)s))
ORDER BY u.id DESC LIMIT %(limit)s OFFSET %(offset)s"""

@router.get("/users")
def list_users(q: str = Query("", max_length=60), limit: int = Query(200, ge=1, le=500), offset: int = Query(0, ge=0)):
    q = q.strip()
    esc = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")   # LIKE maxsus belgilari
    digits = re.sub(r"\D", "", q)
    params = {"q": q, "like": f"%{esc}%", "digits": digits, "dlike": f"%{digits}%", "limit": limit, "offset": offset}
    with get_conn() as conn:
        rows = conn.execute(USERS_SQL, params).fetchall()
    total = rows[0]["total_count"] if rows else 0
    for r in rows:
        r.pop("total_count")
    return {"total": total, "items": rows}

@router.get("/users/{uid}")
def user_detail(uid: int):
    with get_conn() as conn:
        u = conn.execute("""SELECT id, first_name, last_name, phone, is_active, created_at, last_login_at,
                                   failed_attempts, locked_until FROM users WHERE id=%s AND role <> 'admin'""",
                         (uid,)).fetchone()
        if not u:
            raise HTTPException(404, "O'quvchi topilmadi")
        words = conn.execute("""SELECT w.id, w.en, w.uz, w.ru, w.qq, c.name AS category, p.status, p.updated_at
                                FROM user_progress p JOIN vocab_words w ON w.id = p.ref_id
                                LEFT JOIN vocab_categories c ON c.id = w.category_id
                                WHERE p.user_id=%s AND p.kind='word' ORDER BY p.updated_at DESC""", (uid,)).fetchall()
        grammar = conn.execute("""SELECT g.id, g.title, p.status, p.score, p.updated_at
                                  FROM user_progress p JOIN grammar_topics g ON g.id = p.ref_id
                                  WHERE p.user_id=%s AND p.kind='grammar' ORDER BY p.updated_at DESC""", (uid,)).fetchall()
        game = conn.execute("SELECT score, updated_at FROM user_progress WHERE user_id=%s AND kind='game' AND ref_id=0",
                            (uid,)).fetchone()
    return {"user": u, "words": words, "grammar": grammar, "game": game}

class ActiveIn(BaseModel):
    is_active: bool

@router.patch("/users/{uid}/active")
def set_active(uid: int, data: ActiveIn, admin=Depends(require_admin)):
    if uid == admin["id"]:
        raise HTTPException(400, "O'zingizni bloklab bo'lmaydi")
    with get_conn() as conn:
        conn.execute("UPDATE users SET is_active=%s WHERE id=%s AND role <> 'admin'", (data.is_active, uid))
    return {"ok": True}

@router.post("/users/{uid}/reset-password")
def reset_user_password(uid: int):
    temp = secrets.token_urlsafe(9)
    with get_conn() as conn:
        cur = conn.execute("""UPDATE users SET password_hash=%s, failed_attempts=0, locked_until=NULL
                              WHERE id=%s AND role <> 'admin'""", (hash_password(temp), uid))
        if cur.rowcount == 0:
            raise HTTPException(404, "O'quvchi topilmadi")
    return {"temp_password": temp}

@router.delete("/users/{uid}")
def delete_user(uid: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM users WHERE id=%s AND role <> 'admin'", (uid,))
    return {"ok": True}


# ---------- Umumiy CRUD (jadval va ustunlar ro'yxati qat'iy — whitelist) ----------
RESOURCES = {
    "words":      ("vocab_words", ["category_id", "en", "uz", "ru", "qq", "sort_order"], set()),
    "categories": ("vocab_categories", ["name", "sort_order"], {"name"}),
    "courses":    ("courses", ["title", "description", "badge", "level", "duration", "sort_order", "is_active"],
                   {"title", "description", "badge", "level", "duration"}),
    "branches":   ("branches", ["tag", "name", "address", "phone", "hours", "is_primary", "sort_order", "is_active"], {"tag"}),
    "grammar":    ("grammar_topics", ["title", "level", "formula", "explanation", "examples", "quiz", "sort_order", "is_active"],
                   {"title", "explanation", "examples", "quiz"}),
}

def _spec(res: str):
    if res not in RESOURCES:
        raise HTTPException(404, "Bunday bo'lim yo'q")
    return RESOURCES[res]

def _write(res: str, body: dict, item_id: int | None = None) -> dict:
    table, cols, jcols = _spec(res)
    data = {}
    for c in cols:
        if c not in body:
            continue
        v = body[c]
        if v is not None and c in jcols:
            if len(json.dumps(v)) > 200_000:
                raise HTTPException(422, f"'{c}' juda katta")
            v = Jsonb(v)
        elif isinstance(v, str) and len(v) > 5000:
            raise HTTPException(422, f"'{c}' juda uzun")
        data[c] = v
    if not data:
        raise HTTPException(422, "Ma'lumot yo'q")
    ident = sql.Identifier(table)
    try:
        with get_conn() as conn:
            if item_id is None:
                q = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING id").format(
                    ident, sql.SQL(", ").join(map(sql.Identifier, data)),
                    sql.SQL(", ").join([sql.Placeholder()] * len(data)))
                return {"id": conn.execute(q, list(data.values())).fetchone()["id"]}
            sets = sql.SQL(", ").join(sql.SQL("{} = {}").format(sql.Identifier(k), sql.Placeholder()) for k in data)
            cur = conn.execute(sql.SQL("UPDATE {} SET {} WHERE id = %s").format(ident, sets), [*data.values(), item_id])
            if cur.rowcount == 0:
                raise HTTPException(404, "Topilmadi")
            return {"id": item_id}
    except (errors.IntegrityError, errors.DataError):
        raise HTTPException(422, "Majburiy maydon bo'sh yoki qiymat noto'g'ri")

@router.get("/{res}")
def list_items(res: str):
    table, _, _ = _spec(res)
    with get_conn() as conn:
        return conn.execute(sql.SQL("SELECT * FROM {} ORDER BY id").format(sql.Identifier(table))).fetchall()

@router.post("/{res}", status_code=201)
def create_item(res: str, body: dict = Body(...)):
    return _write(res, body)

@router.put("/{res}/{item_id}")
def update_item(res: str, item_id: int, body: dict = Body(...)):
    return _write(res, body, item_id)

@router.delete("/{res}/{item_id}")
def delete_item(res: str, item_id: int):
    table, _, _ = _spec(res)
    with get_conn() as conn:
        conn.execute(sql.SQL("DELETE FROM {} WHERE id = %s").format(sql.Identifier(table)), (item_id,))
    return {"ok": True}
