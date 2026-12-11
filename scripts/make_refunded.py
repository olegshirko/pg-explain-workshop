#!/usr/bin/env python3
"""Добавить заказы со статусом refunded, не обновляя статистику.

Это подготовка задания 4: после этой вставки планировщик считает, что заказов
с таким статусом почти нет, и строит план по устаревшей статистике.

    python scripts/make_refunded.py            # 300k заказов
    python scripts/make_refunded.py --count 100000
"""
import argparse
import os
import time

import psycopg

DEFAULT_DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/pg_explain",
)

INSERT = """
INSERT INTO orders (user_id, status, total_cents, created_at)
SELECT 1 + floor(random() * (SELECT max(id) FROM users))::bigint,
       'refunded',
       500 + (random() * 50000)::int,
       now() - (random() * 365)::int * interval '1 day'
FROM generate_series(1, %s)
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=300_000)
    parser.add_argument("--dsn", default=DEFAULT_DSN)
    args = parser.parse_args()

    started = time.perf_counter()
    with psycopg.connect(args.dsn, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(INSERT, (args.count,))
            print(f"вставлено {args.count} заказов со статусом refunded "
                  f"за {time.perf_counter() - started:.1f}s")
            print("статистику НЕ обновляли — в этом и смысл задания")


if __name__ == "__main__":
    main()
