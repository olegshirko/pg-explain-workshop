-- Задание 1b. Пользователь по email: индекса на email нет.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, email, country, plan, created_at
FROM users
WHERE email = 'u000042@example.com';
