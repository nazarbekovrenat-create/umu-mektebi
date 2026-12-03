"""PostgreSQL ulanishlar puli. Hamma so'rovlar parametrlashtirilgan (%s) —
foydalanuvchi matni hech qachon SQL satriga qo'shilmaydi (SQL Injection himoyasi)."""
import os
from contextlib import contextmanager
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row

load_dotenv()

pool = ConnectionPool(
    os.environ["DATABASE_URL"],
    min_size=1, max_size=10,
    kwargs={"row_factory": dict_row},   # natijalar lug'at (dict) ko'rinishida
    open=True,
)

@contextmanager
def get_conn():
    """Blok tugasa avtomatik COMMIT, xato bo'lsa ROLLBACK qiladi."""
    with pool.connection() as conn:
        yield conn
