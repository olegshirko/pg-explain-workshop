"""Запросы сервиса. Каждый — отдельная константа, чтобы было видно, что именно мы чиним."""

# 1. Один заказ по первичному ключу — сюда планировщик идёт по индексу.
ORDER_BY_ID = """
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE id = %s
"""

# 1b. Пользователь по email — индекса на email нет, будет Seq Scan.
USER_BY_EMAIL = """
SELECT id, email, country, plan, created_at
FROM users
WHERE email = %s
"""

# 2. Позиции заказа — индекса на order_items.order_id нет.
ORDER_ITEMS = """
SELECT id, order_id, product_id, qty, price_cents
FROM order_items
WHERE order_id = %s
"""

# 3. Заказы пользователя по статусу. Для пользователя 42 это ~600k строк.
USER_ORDERS = """
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE user_id = %s AND status = %s
ORDER BY created_at DESC
LIMIT 50
"""

# 4. Статистика по одному статусу — после массовой вставки без ANALYZE оценка врёт.
ORDER_STATS = """
SELECT status, count(*) AS orders, sum(total_cents) AS total
FROM orders
WHERE status = %s
GROUP BY status
"""

# 5. Заказы за конкретный день — date_trunc в условии мешает использовать индекс.
ORDERS_BY_DAY = """
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE date_trunc('day', created_at) = %s::timestamptz
ORDER BY created_at
"""

# 6. Последние события пользователя — без индекса (user_id, created_at) сортировка уходит на диск.
LATEST_EVENTS = """
SELECT id, user_id, type, created_at, payload
FROM events
WHERE user_id = %s
ORDER BY created_at DESC
LIMIT 20
"""
