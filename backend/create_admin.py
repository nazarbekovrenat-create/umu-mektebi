"""Ishlatish:
   python create_admin.py                      # yangi admin yaratish
   python create_admin.py --promote +998901234567   # mavjud akkauntni admin qilish
"""
import sys, getpass
from psycopg import errors
from auth import hash_password, hash_login, normalize_phone, password_problem
from database import get_conn

def secret(label: str) -> str:
    while True:
        a = getpass.getpass(label)
        b = getpass.getpass("Qayta kiriting: ")
        if a and a == b:
            return a
        print("Mos kelmadi, qaytadan.")

def main():
    promote = None
    if "--promote" in sys.argv:
        promote = normalize_phone(sys.argv[sys.argv.index("--promote") + 1])

    login = secret("Maxfiy login (ekranda ko'rinmaydi): ").strip()
    if len(login) < 6:
        sys.exit("Login kamida 6 belgi bo'lsin")
    pw = secret("Parol (kamida 12 belgi, harf+raqam): ")
    problem = password_problem(pw, 12)
    if problem:
        sys.exit(problem)

    try:
        with get_conn() as conn:
            if promote:
                cur = conn.execute(
                    "UPDATE users SET role='admin', login_hash=%s, password_hash=%s WHERE phone=%s",
                    (hash_login(login), hash_password(pw), promote))
                if cur.rowcount == 0:
                    sys.exit("Bunday telefon raqamli akkaunt topilmadi")
            else:
                first = input("Ism: ").strip()
                last = input("Familiya: ").strip()
                conn.execute(
                    """INSERT INTO users (first_name, last_name, login_hash, password_hash, role)
                       VALUES (%s, %s, %s, %s, 'admin')""",
                    (first, last, hash_login(login), hash_password(pw)))
    except errors.UniqueViolation:
        sys.exit("Bu login band, boshqasini tanlang")
    print("Tayyor. Login va parolni xavfsiz joyda (parol menejerida) saqlang.")

if __name__ == "__main__":
    main()
