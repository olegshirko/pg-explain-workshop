-- Задание 4. Статистика по статусу refunded. Запускать ПОСЛЕ scripts/make_refunded.py.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT status, count(*) AS orders, sum(total_cents) AS total
FROM orders
WHERE status = 'refunded'
GROUP BY status;
