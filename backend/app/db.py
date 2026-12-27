"""Database connection pool. Every request gets one connection (see `get_db`)."""
import anyio
import psycopg
from fastapi import Depends
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import DATABASE_URL

pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=10, open=False, kwargs={"row_factory": dict_row})


# Wait for a free connection without blocking a worker thread.
_slots = anyio.Semaphore(10)  # keep equal to the pool's max_size


async def _db_slot():
    async with _slots:
        yield


def get_db(_=Depends(_db_slot)):
    """FastAPI dependency: yields a connection; commits on success, rolls back on error."""
    with pool.connection() as conn:
        yield conn


def connect() -> psycopg.Connection:
    """Plain connection for scripts (migrate / seed)."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)
