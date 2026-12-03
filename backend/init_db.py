"""Production startup: apply schema.sql, seed A1/i18n if empty, and bootstrap admin from env."""
import os
import subprocess
import sys
from pathlib import Path

from auth import hash_login, hash_password
from database import get_conn

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "data" / "NA Wordlist A1 RUSS KK (UPDATED 17.10.2023) (2).pdf"


def main():
    with get_conn() as conn:
        has_users = conn.execute("SELECT to_regclass('public.users') IS NOT NULL AS ok").fetchone()["ok"]
        if not has_users:
            print("[init_db] Applying schema.sql...")
            sql_text = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
            conn.execute(sql_text)

    with get_conn() as conn:
        word_count = conn.execute("SELECT count(*) AS c FROM vocab_words WHERE source = 'a1_wordlist'").fetchone()["c"]
        course_count = conn.execute("SELECT count(*) AS c FROM courses").fetchone()["c"]
        admin_count = conn.execute("SELECT count(*) AS c FROM users WHERE role = 'admin'").fetchone()["c"]

    if word_count == 0 and PDF_PATH.exists():
        print("[init_db] Seeding A1 wordlist from PDF...")
        subprocess.run([sys.executable, str(BASE_DIR / "seed_a1_full.py"), str(PDF_PATH)], check=True)

    if course_count == 0:
        print("[init_db] Seeding 4-language courses, branches, and grammar...")
        subprocess.run([sys.executable, str(BASE_DIR / "seed_i18n.py")], check=True)

    admin_login = os.getenv("ADMIN_LOGIN", "").strip()
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    if admin_count == 0 and admin_login and admin_password:
        print("[init_db] Creating initial admin user from environment variables...")
        with get_conn() as conn:
            conn.execute(
                """INSERT INTO users (first_name, last_name, login_hash, password_hash, role)
                   VALUES (%s, %s, %s, %s, 'admin')
                   ON CONFLICT (login_hash) DO NOTHING""",
                ("Super", "Admin", hash_login(admin_login), hash_password(admin_password)),
            )


if __name__ == "__main__":
    main()
