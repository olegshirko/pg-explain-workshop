# Задание 5. Индекс есть, а не работает (домашнее)

Эндпоинт отдаёт заказы за один день.

## Запусти

```bash
curl -s "http://127.0.0.1:8000/orders/by-day?date=2025-03-01&explain=true" | python -m json.tool
```

## Починить — но сначала попробуй очевидное

Создай индекс по `created_at`:

```sql
CREATE INDEX idx_orders_created_at ON orders (created_at);
```

Повтори запрос. План не изменился? Значит, дело не в отсутствии индекса.

## Ответь

1. Почему индекс по `created_at` не применился, хотя колонка в условии есть?
2. Сколько строк `Seq Scan` выбросил после чтения?
3. Как переписать условие, чтобы индекс стал применим?

## Починить по-настоящему

Замени условие на диапазон:

```sql
SELECT id, user_id, status, total_cents, created_at
FROM orders
WHERE created_at >= '2025-03-01'::timestamptz
  AND created_at <  '2025-03-01'::timestamptz + interval '1 day'
ORDER BY created_at;
```

## Как проверить, что получилось

Появился `Bitmap Heap Scan` (или `Index Scan`) по `idx_orders_created_at`, время упало
со ~150 мс до ~3 мс.

## Запомни

Функция на колонке в условии (`date_trunc`, `lower`, приведение типа) убивает индекс.
Либо переписывай условие, либо строй индекс по выражению — если оно `IMMUTABLE`.
`date_trunc` для `timestamptz` таким не является, поэтому здесь работает только переписывание.
