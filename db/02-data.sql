-- Детерминированная генерация данных.
-- Объёмы при scale=1: users 200k, products 50k, orders 2M, order_items 6M, events 5M.
-- Плейсхолдер {scale} подставляет scripts/load_data.py: обычного psql-синтаксиса здесь нет,
-- файл запускается только через Python.
--
-- Перекосы заданы намеренно:
--   * 97% заказов в статусе paid;
--   * пользователь 42 владеет 30% заказов и получает 20% событий;
--   * страны: RU 60%, KZ 20%, BY 10%, DE 10%;
--   * половина товаров — первая категория.

SELECT setseed(0.42);
SET synchronous_commit = off;

TRUNCATE users, products, orders, order_items, events RESTART IDENTITY CASCADE;

-- Внешние ключи снимаем на время загрузки: незалогированные таблицы не могут ссылаться
-- друг на друга, а проверка ссылок на 13 млн строк стоит десятки секунд.
-- В конце файла ключи возвращаются.
ALTER TABLE orders      DROP CONSTRAINT IF EXISTS orders_user_id_fkey;
ALTER TABLE order_items DROP CONSTRAINT IF EXISTS order_items_order_id_fkey;
ALTER TABLE order_items DROP CONSTRAINT IF EXISTS order_items_product_id_fkey;
ALTER TABLE events      DROP CONSTRAINT IF EXISTS events_user_id_fkey;

ALTER TABLE users       SET UNLOGGED;
ALTER TABLE products    SET UNLOGGED;
ALTER TABLE orders      SET UNLOGGED;
ALTER TABLE order_items SET UNLOGGED;
ALTER TABLE events      SET UNLOGGED;

INSERT INTO users (email, country, plan, created_at)
SELECT 'u' || lpad(i::text, 6, '0') || '@example.com',
       CASE WHEN random() < 0.60 THEN 'RU'
            WHEN random() < 0.50 THEN 'KZ'
            WHEN random() < 0.50 THEN 'BY'
            ELSE 'DE' END,
       CASE WHEN random() < 0.70 THEN 'free'
            WHEN random() < 0.83 THEN 'pro'
            ELSE 'team' END,
       now() - (random() * 1095)::int * interval '1 day'
FROM generate_series(1, ({scale} * 200000)::int) AS i;

INSERT INTO products (category_id, name, price_cents)
SELECT CASE WHEN random() < 0.50 THEN 1
            WHEN random() < 0.40 THEN 2
            WHEN random() < 0.50 THEN 3
            ELSE 4 + (random() * 6)::int END,
       'product-' || i,
       100 + (random() * 20000)::int
FROM generate_series(1, ({scale} * 50000)::int) AS i;

INSERT INTO orders (user_id, status, total_cents, created_at)
SELECT CASE WHEN random() < 0.30 THEN 42
            ELSE 1 + (random() * (({scale} * 200000)::int - 1))::bigint END,
       CASE WHEN random() < 0.97 THEN 'paid'
            WHEN random() < 0.50 THEN 'pending'
            WHEN random() < 0.50 THEN 'cancelled'
            ELSE 'refunded' END,
       500 + (random() * 50000)::int,
       now() - (random() * 1095)::int * interval '1 day'
FROM generate_series(1, ({scale} * 2000000)::int);

INSERT INTO order_items (order_id, product_id, qty, price_cents)
SELECT 1 + (random() * (({scale} * 2000000)::int - 1))::bigint,
       1 + (random() * (({scale} * 50000)::int - 1))::int,
       1 + (random() * 2)::int,
       100 + (random() * 20000)::int
FROM generate_series(1, ({scale} * 6000000)::int);

INSERT INTO events (user_id, type, created_at, payload)
SELECT CASE WHEN random() < 0.20 THEN 42
            ELSE 1 + (random() * (({scale} * 200000)::int - 1))::bigint END,
       (ARRAY['view', 'cart', 'checkout', 'search'])[1 + (random() * 3)::int],
       now() - (random() * 1095)::int * interval '1 day',
       jsonb_build_object('path', '/catalog/' || (random() * 500)::int)
FROM generate_series(1, ({scale} * 5000000)::int);

ALTER TABLE users       SET LOGGED;
ALTER TABLE products    SET LOGGED;
ALTER TABLE orders      SET LOGGED;
ALTER TABLE order_items SET LOGGED;
ALTER TABLE events      SET LOGGED;

-- Возвращаем внешние ключи. NOT VALID добавляет ограничение для новых строк без сканирования,
-- VALIDATE проверяет уже загруженные.
ALTER TABLE orders      ADD CONSTRAINT orders_user_id_fkey      FOREIGN KEY (user_id)    REFERENCES users (id)    NOT VALID;
ALTER TABLE order_items ADD CONSTRAINT order_items_order_id_fkey FOREIGN KEY (order_id)  REFERENCES orders (id)   NOT VALID;
ALTER TABLE order_items ADD CONSTRAINT order_items_product_id_fkey FOREIGN KEY (product_id) REFERENCES products (id) NOT VALID;
ALTER TABLE events      ADD CONSTRAINT events_user_id_fkey      FOREIGN KEY (user_id)    REFERENCES users (id)    NOT VALID;

ALTER TABLE orders      VALIDATE CONSTRAINT orders_user_id_fkey;
ALTER TABLE order_items VALIDATE CONSTRAINT order_items_order_id_fkey;
ALTER TABLE order_items VALIDATE CONSTRAINT order_items_product_id_fkey;
ALTER TABLE events      VALIDATE CONSTRAINT events_user_id_fkey;

SELECT 'users' AS table_name, count(*) FROM users
UNION ALL SELECT 'products', count(*) FROM products
UNION ALL SELECT 'orders', count(*) FROM orders
UNION ALL SELECT 'order_items', count(*) FROM order_items
UNION ALL SELECT 'events', count(*) FROM events;
