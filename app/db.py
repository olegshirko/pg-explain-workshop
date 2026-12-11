"""Подключение к базе. Одно место, где читаются настройки, — остальной код их не знает.

Эндпоинты в приложении обычные `def`, а не `async def`: psycopg блокирующий, и FastAPI
сам выполнит такой обработчик в пуле потоков. Асинхронный драйвер здесь был бы ловушкой.
"""
import os
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/pg_explain",
)

_pool: ConnectionPool | None = None


def _configure(conn) -> None:
    # Параллельные планы на занятии только мешают: вместо дерева узлов получается
    # Gather + воркеры, и `rows=` перестаёт читаться. В жизни параллелизм есть,
    # на слайде о нём сказано отдельно.
    conn.execute("SET max_parallel_workers_per_gather = 0")
    # SET открыл транзакцию; пул не отдаст соединение в статусе INTRANS.
    conn.commit()


def pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(DSN, min_size=1, max_size=4,
                               configure=_configure, open=False)
        _pool.open(wait=True, timeout=5)
    return _pool


@contextmanager
def cursor(**kwargs):
    with pool().connection() as conn, conn.cursor(**kwargs) as cur:
        yield cur


def fetch(sql: str, params=()):
    with cursor(row_factory=dict_row) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def close() -> None:
    """Закрыть пул при остановке сервиса: иначе Python ругается на живой поток
    при завершении интерпретатора, и это выглядит как ошибка."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
