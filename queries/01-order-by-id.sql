-- Задание 1. Заказ по первичному ключу.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE id = 1;
