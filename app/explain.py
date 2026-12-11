"""Разбор плана как часть сервиса: одна функция, которую можно вызвать откуда угодно.

`explain()` возвращает текст плана и время выполнения в миллисекундах. Время меряется
вокруг самого `EXPLAIN ANALYZE`, поэтому включает выполнение запроса — это то, что видит
пользователь эндпоинта.
"""
import time

from . import db


def explain(sql: str, params=(), analyze: bool = True) -> tuple[str, float]:
    options = "ANALYZE, BUFFERS, FORMAT TEXT" if analyze else "FORMAT TEXT"
    with db.cursor() as cur:
        # Меряем только сам запрос: получение соединения из пула к плану отношения
        # не имеет и на первом обращении добавило бы десяток миллисекунд.
        started = time.perf_counter()
        cur.execute(f"EXPLAIN ({options}) {sql}", params)
        lines = [row[0] for row in cur.fetchall()]
        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
    return "\n".join(lines), elapsed_ms
