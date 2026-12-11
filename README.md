# pg-explain-workshop

Маленький сервис на FastAPI поверх PostgreSQL, на котором видно, почему запрос работает
четыре секунды и что с этим делать.

Каждый эндпоинт принимает `?explain=true` и возвращает план запроса вместо данных:

```bash
curl "http://127.0.0.1:8000/orders/1000/items?explain=true"
```

## Что нужно

- Docker (или уже установленный PostgreSQL 15)
- Python 3.11+

## Старт за пять минут

```bash
docker compose up -d
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/load_data.py
python scripts/check_data.py
uvicorn app.main:app --reload
```

Сервис — `http://127.0.0.1:8000`, интерактивная документация — `http://127.0.0.1:8000/docs`.

Проверка:

```bash
curl "http://127.0.0.1:8000/orders/1?explain=true"
```

В ответе — `plan` (текст плана) и `ms` (время запроса через драйвер, включая обмен
с базой; время самого запроса — строка `Execution Time` в конце плана).

## Если ноутбук слабый

```bash
python scripts/load_data.py --scale 0.3
python scripts/check_data.py --scale 0.3
```

Данных меньше, планы те же по смыслу. В заданиях важны узлы плана, а не точные числа.

## Если PostgreSQL уже стоит локально

Docker не обязателен. Создайте базу и укажите на неё `DATABASE_URL` — подойдёт
учётная запись вашей локальной установки (Homebrew, Postgres.app):

```bash
createdb pg_explain
export DATABASE_URL="postgresql://localhost:5432/pg_explain"
python scripts/load_data.py
```

Если для входа нужен пароль, добавьте его в адрес: `postgresql://user:pass@localhost:5432/pg_explain`.

## Задания

В каталоге `tasks/` — шесть заданий. Первые четыре делаются в аудитории, пятое и шестое — дома.
Запросы лежат в `app/queries.py` и продублированы в `queries/*.sql`.

## Что почитать

`cheatsheet.md` — одностраничник по узлам плана: что значит и на что смотреть.

## Лицензия

MIT.
