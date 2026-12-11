"""Маленький сервис, на котором видно, почему запрос работает четыре секунды.

Каждый эндпоинт принимает `?explain=true` и вместо данных возвращает план запроса.
Обычный ответ — данные плюс количество строк.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import db, explain
from . import queries


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    db.close()


app = FastAPI(title="pg-explain-workshop", version="1.0.0", lifespan=lifespan)


def respond(sql: str, params, want_explain: bool):
    if want_explain:
        plan, ms = explain.explain(sql, params)
        return {"plan": plan, "ms": ms}
    rows = db.fetch(sql, params)
    return {"count": len(rows), "rows": rows}


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/orders/stats")
def order_stats(status: str = "refunded", explain: bool = False):
    return respond(queries.ORDER_STATS, (status,), explain)


@app.get("/orders/by-day")
def orders_by_day(date: str, explain: bool = False):
    return respond(queries.ORDERS_BY_DAY, (date,), explain)


@app.get("/orders/{order_id}")
def order_by_id(order_id: int, explain: bool = False):
    return respond(queries.ORDER_BY_ID, (order_id,), explain)


@app.get("/users/by-email")
def user_by_email(email: str, explain: bool = False):
    return respond(queries.USER_BY_EMAIL, (email,), explain)


@app.get("/orders/{order_id}/items")
def order_items(order_id: int, explain: bool = False):
    return respond(queries.ORDER_ITEMS, (order_id,), explain)


@app.get("/users/{user_id}/orders")
def user_orders(user_id: int, status: str = "paid", explain: bool = False):
    return respond(queries.USER_ORDERS, (user_id, status), explain)


@app.get("/events/latest/{user_id}")
def latest_events(user_id: int, explain: bool = False):
    return respond(queries.LATEST_EVENTS, (user_id,), explain)
