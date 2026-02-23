```md
# AutoRia Used Cars Scraper

Застосунок для періодичного скрапінгу AutoRia (б/у авто) з збереженням даних у PostgreSQL та щоденним дампом БД у папку `dumps/`.

## Функціонал
- Щоденний запуск скрапера у час `RUN_TIME` (з `.env`).
- Прохід по всіх сторінках б/у авто, збір даних з кожної картки.
- Збереження даних у PostgreSQL без дублів (унікальність за `url`).
- Щоденний дамп бази даних у час `DUMP_TIME` у папку `dumps/`.
- Розгортання застосунку та БД через `docker-compose`.

## Які дані збираємо
З кожної картки авто:
- `url`
- `title`
- `price_usd`
- `odometer`
- `username`
- `phone_number`
- `image_url`
- `images_count`
- `car_number`
- `car_vin`
- `datetime_found` (ставиться в БД автоматично через `DEFAULT now()`)

## Структура проєкту

```text
test_task/
├─ db/
│  └─ models.py                  # Підключення до БД, створення таблиці, insert (ON CONFLICT DO NOTHING)
├─ services/
│  ├─ build_scraper.py           # run_once() — один повний прогін скрапера
│  ├─ collect_cars.py            # Збір URL з пагінацією
│  ├─ fetch.py                   # HTTP-запити (Session), телефон через popUp endpoint
│  ├─ parse.py                   # Парсинг сторінки списку (pagination + links)
│  ├─ parse_car.py               # Парсинг картки авто (усі поля)
│  └─ extract_fields_for_phone.py# Витяг autoId/userId/phoneId з HTML
├─ prog/
│  └─ main.py                    # Entrypoint: set_up_database() + run_once()
├─ scheduler/
│  ├─ Dockerfile                 # Cron + pg_dump + Python deps
│  └─ entrypoint.sh              # Генерує cron з RUN_TIME / DUMP_TIME та запускає cron -f
├─ dumps/                        # Дампи БД та логи (backup_YYYY-MM-DD.sql, scrape.log, dump.err)
├─ Dockerfile                    # Образ застосунку
├─ docker-compose.yml            # db + web + scheduler
├─ requirements.txt
└─ .env.example

```

## Налаштування (.env)
Скопіюйте `.env.example` у `.env` (або використовуйте `.env.example` у docker-compose, як у цьому проєкті).

Приклад `.env.example`:
```

POSTGRESDB_NAME=parsdb
POSTGRES_USER=parsdb
POSTGRES_PASSWORD=parsdb
POSTGRES_HOST=db
POSTGRES_PORT=5432
STARTURL=[https://auto.ria.com/uk/car/used/](https://auto.ria.com/uk/car/used/)
RUN_TIME=12:00
DUMP_TIME=12:05

````

> Важливо: всередині Docker `POSTGRES_HOST` має бути `db` (ім’я сервісу Postgres у `docker-compose`), а не `localhost`.

## Запуск через Docker Compose
У корені проєкту виконайте:
```bash
docker compose up --build -d
````

Перевірити статус:

```bash
docker compose ps
```

### Де подивитися результати

* Дані в БД: PostgreSQL (сервіс `db`).
* Дампи:

  * `dumps/backup_YYYY-MM-DD.sql`
  * `dumps/dump.err` (помилки дампа, якщо будуть)
* Логи скрапера:

  * `dumps/scrape.log`

## Ручний запуск (для швидкої перевірки)

Запуск скрапера у контейнері `scheduler`:

```bash
docker exec -it test_task-scheduler-1 bash -lc "cd /app && python -m prog.main"
```

Зробити дамп вручну:

```bash
docker exec -it test_task-scheduler-1 bash -lc "PGPASSWORD=parsdb pg_dump -h db -p 5432 -U parsdb parsdb > /app/dumps/manual_dump.sql"
```

## Локальний запуск (без Docker)

1. Створіть та активуйте venv, встановіть залежності:

```bash
pip install -r requirements.txt
```

2. Запускайте як модуль з кореня проєкту:

```bash
python -m prog.main
```

## Примітки

* Запит телефону виконується через endpoint `bff/final-page/public/auto/popUp/` з використанням `requests.Session()` і необхідних заголовків.
* Для стабільності додано затримки та обробка 429 (Too Many Requests), щоб прогін не падав.

```
```
