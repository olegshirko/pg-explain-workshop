-- Схема песочницы для занятия по EXPLAIN ANALYZE.
-- Индексов, кроме первичных ключей, намеренно нет: часть заданий — про их отсутствие.
-- Файл идемпотентен: можно запускать повторно.

DROP TABLE IF EXISTS order_items, orders, events, products, users CASCADE;

CREATE TABLE users (
    id         bigserial PRIMARY KEY,
    email      text        NOT NULL,
    country    text        NOT NULL,
    plan       text        NOT NULL,
    created_at timestamptz NOT NULL
);

CREATE TABLE products (
    id          bigserial PRIMARY KEY,
    category_id int  NOT NULL,
    name        text NOT NULL,
    price_cents int  NOT NULL
);

CREATE TABLE orders (
    id          bigserial PRIMARY KEY,
    user_id     bigint      NOT NULL REFERENCES users (id),
    status      text        NOT NULL,
    total_cents int         NOT NULL,
    created_at  timestamptz NOT NULL
);

CREATE TABLE order_items (
    id          bigserial PRIMARY KEY,
    order_id    bigint NOT NULL REFERENCES orders (id),
    product_id  int    NOT NULL REFERENCES products (id),
    qty         int    NOT NULL,
    price_cents int    NOT NULL
);

CREATE TABLE events (
    id         bigserial PRIMARY KEY,
    user_id    bigint      NOT NULL REFERENCES users (id),
    type       text        NOT NULL,
    created_at timestamptz NOT NULL,
    payload    jsonb       NOT NULL
);
