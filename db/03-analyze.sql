-- Обновление статистики. Без этого планировщик будет оценивать строки по устаревшим данным,
-- и половина занятия потеряет смысл: планы будут «неправильными» по неправильной причине.
VACUUM (ANALYZE) users;
VACUUM (ANALYZE) products;
VACUUM (ANALYZE) orders;
VACUUM (ANALYZE) order_items;
VACUUM (ANALYZE) events;

SELECT relname, n_live_tup
FROM pg_stat_user_tables
ORDER BY relname;
