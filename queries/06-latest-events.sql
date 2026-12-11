-- Задание 6. Последние события пользователя: сортировка без индекса.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, user_id, type, created_at, payload
FROM events
WHERE user_id = 42
ORDER BY created_at DESC
LIMIT 20;
