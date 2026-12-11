-- Задание 2. Позиции заказа: индекса на order_items.order_id нет.
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, order_id, product_id, qty, price_cents
FROM order_items
WHERE order_id = 500000;
