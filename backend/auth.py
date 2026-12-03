"""Autentifikatsiya: Argon2id, JWT (HttpOnly cookie), lockout, rate limit va ADMIN SESSIYASI (60 soniya harakatsizlik)."""
import os, re, hmac, hashlib, uuid
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from dotenv import load_dotenv
from fastapi import HTTPException, Request, Response
from slowapi import Limiter
from slowapi.util import get_remote_address

from database import get_conn

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
LOGIN_PEPPER = os.environ["LOGIN_PEPPER"].encode()
if len(JWT_SECRET) < 32 or len(LOGIN_PEPPER) < 32:
    raise RuntimeError("JWT_SECRET va LOGIN_PEPPER kamida 32 belgi bo'lsin")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true").lower() == "true"

ADMIN_COOKIE = "admin_token"
ADMIN_COOKIE_PATH = "/api/v1"       # /api/v1/auth/logout ham, /api/v1/admin/* ham cookie'ni ko'radi
ADMIN_IDLE_SECONDS = 60             # shuncha vaqt harakatsiz bo'lsa -> 401
ADMIN_SESSION_MIN = 120             # mutlaq umr (harakat bo'lsa ham)

limiter = Limiter(key_func=get_remote_address)

ph = PasswordHasher()               # Argon2id + avtomatik salt
DUMMY_HASH = ph.hash("timing-attack-himoyasi")
GENERIC_ERR = "Telefon/login yoki parol noto'g'ri"
MAX_FAILS, LOCK_MINUTES = 5, 15


# ---------- Parol ----------
def hash_password(p: str) -> str:
    return ph.hash(p)

def verify_password(hashed: str, p: str) -> bool:
    try:
        return ph.verify(hashed, p)
    except (VerificationError, InvalidHashError):
        return False

def password_problem(p: str, min_len: int = 8):
    if len(p) < min_len:
        return f"Parol kamida {min_len} belgidan iborat bo'lsin"
    if len(p) > 128:
        return "Parol juda uzun"
    if not (re.search(r"[A-Za-z]", p) and re.search(r"\d", p)):
        return "Parolda harf ham, raqam ham bo'lsin"
    return None

def require_strong_password(p: str, min_len: int = 8):
    msg = password_problem(p, min_len)
    if msg:
        raise HTTPException(422, msg)


# ---------- Telefon va maxfiy login ----------
def normalize_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 9:
        digits = "998" + digits
    if not re.fullmatch(r"998\d{9}", digits):
        raise ValueError("Telefon raqam noto'g'ri. Masalan: +998 90 123 45 67")
    return "+" + digits

def hash_login(login: str) -> str:
    return hmac.new(LOGIN_PEPPER, login.strip().lower().encode(), hashlib.sha256).hexdigest()


# ---------- O'quvchi tokeni ----------
def create_token(user_id: int, role: str, minutes: int) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "role": role, "iat": now, "exp": now + timedelta(minutes=minutes)},
                      JWT_SECRET, algorithm="HS256")

def set_auth_cookie(response: Response, name: str, token: str, minutes: int, path: str = "/"):
    response.set_cookie(key=name, value=token, max_age=minutes * 60, path=path,
                        httponly=True, secure=COOKIE_SECURE, samesite="strict")

def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(401, "Tizimga kiring")
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Sessiya tugagan, qaytadan kiring")
    with get_conn() as conn:
        user = conn.execute("SELECT id, first_name, last_name, role, is_active FROM users WHERE id = %s",
                            (int(data["sub"]),)).fetchone()
    if not user or not user["is_active"]:
        raise HTTPException(401, "Akkaunt faol emas")
    return user


# ---------- ADMIN sessiyasi (serverda oxirgi faollik vaqti bilan) ----------
def create_admin_session(user_id: int) -> str:
    """Yangi sessiya yaratadi (eskilari o'chadi: bitta admin = bitta sessiya) va JWT qaytaradi."""
    jti = str(uuid.uuid4())
    with get_conn() as conn:
        conn.execute("DELETE FROM admin_sessions WHERE user_id = %s", (user_id,))
        conn.execute("INSERT INTO admin_sessions (jti, user_id) VALUES (%s, %s)", (jti, user_id))
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "role": "admin", "jti": jti, "iat": now,
                       "exp": now + timedelta(minutes=ADMIN_SESSION_MIN)}, JWT_SECRET, algorithm="HS256")

def require_admin(request: Request) -> dict:
    """RBAC + harakatsizlik nazorati. Har bir admin so'rovi last_seen_at ni yangilaydi;
    60 soniyadan ko'p o'tgan bo'lsa sessiya o'chiriladi va 401 qaytadi."""
    token = request.cookies.get(ADMIN_COOKIE)
    if not token:
        raise HTTPException(401, "Tizimga kiring")
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Sessiya tugagan, qaytadan kiring")
    jti, uid = data.get("jti"), int(data["sub"])
    if not jti:
        raise HTTPException(401, "Sessiya yaroqsiz")
    with get_conn() as conn:
        # ADMIN_IDLE_SECONDS — kodimizdagi doimiy son (foydalanuvchi kiritmaydi), shuning uchun f-string xavfsiz
        alive = conn.execute(
            f"""UPDATE admin_sessions SET last_seen_at = now()
                WHERE jti = %s AND user_id = %s
                  AND last_seen_at > now() - interval '{int(ADMIN_IDLE_SECONDS)} seconds'
                RETURNING user_id""", (jti, uid)).fetchone()
        if not alive:
            conn.execute("DELETE FROM admin_sessions WHERE jti = %s", (jti,))
            conn.commit()                                   # raise dan oldin saqlaymiz
            raise HTTPException(401, "Sessiya tugadi: 60 soniya harakatsizlik. Qayta kiring")
        user = conn.execute("SELECT id, first_name, last_name, role, is_active FROM users WHERE id = %s",
                            (uid,)).fetchone()
    if not user or not user["is_active"] or user["role"] != "admin":
        raise HTTPException(403, "Ruxsat yo'q")
    return user

def logout_all(request: Request, response: Response):
    """Admin sessiyasini serverda o'chiradi va ikkala cookie'ni tozalaydi."""
    tok = request.cookies.get(ADMIN_COOKIE)
    if tok:
        try:
            data = jwt.decode(tok, JWT_SECRET, algorithms=["HS256"], options={"verify_exp": False})
            with get_conn() as conn:
                conn.execute("DELETE FROM admin_sessions WHERE jti = %s", (data.get("jti"),))
        except Exception:
            pass
    response.delete_cookie(ADMIN_COOKIE, path=ADMIN_COOKIE_PATH)
    response.delete_cookie("access_token", path="/")


# ---------- Login (lockout bilan) ----------
def authenticate(field: str, value: str, password: str, required_role: str | None = None) -> dict:
    assert field in ("phone", "login_hash")      # faqat bizning kodimizdan keladi
    now = datetime.now(timezone.utc)
    with get_conn() as conn:
        user = conn.execute(f"SELECT * FROM users WHERE {field} = %s", (value,)).fetchone()
        if not user:
            verify_password(DUMMY_HASH, password)
            raise HTTPException(401, GENERIC_ERR)
        if user["locked_until"] and user["locked_until"] > now:
            raise HTTPException(429, f"Ko'p xato urinish. {LOCK_MINUTES} daqiqadan keyin urinib ko'ring")
        ok = user["is_active"] and verify_password(user["password_hash"], password)
        if required_role and user["role"] != required_role:
            ok = False
        if not ok:
            fails = user["failed_attempts"] + 1
            locked = now + timedelta(minutes=LOCK_MINUTES) if fails >= MAX_FAILS else None
            conn.execute("UPDATE users SET failed_attempts=%s, locked_until=%s WHERE id=%s",
                         (0 if locked else fails, locked, user["id"]))
            conn.commit()
            raise HTTPException(401, GENERIC_ERR)
        conn.execute("UPDATE users SET failed_attempts=0, locked_until=NULL, last_login_at=now() WHERE id=%s",
                     (user["id"],))
        if ph.check_needs_rehash(user["password_hash"]):
            conn.execute("UPDATE users SET password_hash=%s WHERE id=%s", (hash_password(password), user["id"]))
    return user
