#!/usr/bin/env python3
"""Контрольная проверка: база загружена, объёмы на месте, перекосы те, что нужны.

    python scripts/check_data.py                 # обычная загрузка
    python scripts/check_data.py --scale 0.3     # если грузили с другим масштабом

Скрипт ничего не меняет. Если что-то не так — печатает, что именно, и выходит с кодом 1.
"""
import argparse
import os
import sys

import psycopg

DEFAULT_DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/pg_explain",
)

BASE = {
    "users": 200_000,
    "products": 50_000,
    "orders": 2_000_000,
    "order_items": 6_000_000,
    "events": 5_000_000,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=1.0)
    args = parser.parse_args()

    problems = []
    expected = {table: round(count * args.scale) for table, count in BASE.items()}
    with psycopg.connect(DEFAULT_DSN) as conn, conn.cursor() as cur:
        for table, want in expected.items():
            cur.execute(f"SELECT count(*) FROM {table}")
            actual = cur.fetchone()[0]
            status = "ok" if actual == want else "ОТЛИЧАЕТСЯ"
            print(f"{table:12} {actual:>9}  ожидалось {want:>9}  {status}")
            if actual != want:
                problems.append(f"{table}: {actual} вместо {want}")

        cur.execute("SELECT count(*) FROM orders WHERE status = 'paid'")
        paid = cur.fetchone()[0]
        print(f"\npaid заказов: {paid} ({paid / max(expected['orders'], 1):.1%})")

        cur.execute("SELECT count(*) FROM orders WHERE user_id = 42")
        whale = cur.fetchone()[0]
        print(f"заказов у пользователя 42: {whale} ({whale / max(expected['orders'], 1):.1%})")

        cur.execute("SELECT country, count(*) FROM users GROUP BY 1 ORDER BY 2 DESC")
        print("страны:", ", ".join(f"{c}={n}" for c, n in cur.fetchall()))

        # Статистика должна быть свежей: иначе задания 4 и 6 поведут себя иначе.
        cur.execute("""
            SELECT relname, last_analyze IS NOT NULL OR last_autoanalyze IS NOT NULL
            FROM pg_stat_user_tables
            WHERE schemaname = 'public'
            ORDER BY relname
        """)
        for relname, analyzed in cur.fetchall():
            if not analyzed:
                print(f"\nВНИМАНИЕ: статистика для {relname} не собиралась")
                problems.append(f"нет ANALYZE для {relname}")

    if problems:
        print("\nПроблемы:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nВсё в порядке.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
