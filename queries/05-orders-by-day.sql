-- Задание 5. Заказы за день: date_trunc в условии не даёт использовать индекс.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE date_trunc('day', created_at) = '2025-03-01'::timestamptz
ORDER BY created_at;
