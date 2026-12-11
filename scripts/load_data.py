#!/usr/bin/env python3
"""Загрузить схему и данные в PostgreSQL.

    python scripts/load_data.py                 # обычный объём, ~30-60 секунд
    python scripts/load_data.py --scale 0.3     # для слабого ноутбука

Подключение берётся из DATABASE_URL, по умолчанию — база из docker-compose.
"""
import argparse
import os
import pathlib
import sys
import time

import psycopg
from psycopg import sql

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/pg_explain",
)
FILES = ("db/01-schema.sql", "db/02-data.sql", "db/03-analyze.sql")


def split_statements(sql: str) -> list[str]:
    """Разбить файл на отдельные команды. Каждая выполняется своей транзакцией:
    иначе VACUUM из db/03-analyze.sql не запустится — он не умеет работать внутри транзакции.
    Учитываются строки в кавычках и комментарии, чтобы `;` внутри них не рвал команду.
    """
    statements, buf = [], []
    in_comment = False
    in_string = False
    i = 0
    while i < len(sql):
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < len(sql) else ""
        if in_comment:
            if ch == "\n":
                in_comment = False
            buf.append(ch)
        elif in_string:
            buf.append(ch)
            if ch == "'":
                if nxt == "'":
                    buf.append(nxt)
                    i += 1
                else:
                    in_string = False
        else:
            if ch == "-" and nxt == "-":
                in_comment = True
                buf.append(ch)
            elif ch == "'":
                in_string = True
                buf.append(ch)
            elif ch == ";":
                statement = "".join(buf).strip()
                if statement:
                    statements.append(statement)
                buf = []
            else:
                buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def disable_parallel(dsn: str) -> None:
    """Параллельные планы на занятии мешают: вместо дерева узлов получается Gather
    с воркерами, и `rows=` перестаёт читаться. Отключаем на уровне базы — новое
    соединение получает настройку автоматически, откат транзакции её не снимает.
    """
    with psycopg.connect(dsn, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database()")
            name = cur.fetchone()[0]
        conn.execute(
            sql.SQL("ALTER DATABASE {} SET max_parallel_workers_per_gather = 0").format(
                sql.Identifier(name)
            )
        )
        print(f"max_parallel_workers_per_gather = 0 для базы {name}")


def load(scale: float, dsn: str) -> None:
    for name in FILES:
        path = ROOT / name
        sql = path.read_text(encoding="utf-8").replace("{scale}", str(scale))
        started = time.perf_counter()
        rows = None
        with psycopg.connect(dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                for statement in split_statements(sql):
                    cur.execute(statement)
                    if cur.description:
                        rows = cur.fetchall()
        elapsed = time.perf_counter() - started
        print(f"{name}: {elapsed:.1f}s")
        if rows:
            for row in rows:
                print("   ", row)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=1.0,
                        help="множитель объёма данных, по умолчанию 1.0")
    parser.add_argument("--dsn", default=DEFAULT_DSN)
    args = parser.parse_args()

    try:
        load(args.scale, args.dsn)
        disable_parallel(args.dsn)
    except psycopg.OperationalError as exc:
        print(f"Не удалось подключиться к базе: {exc}", file=sys.stderr)
        print("Проверьте, что PostgreSQL запущен и база pg_explain существует.", file=sys.stderr)
        return 1

    print("\nГотово. Проверить: python scripts/check_data.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
