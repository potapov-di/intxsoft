# Задача 23: Конструктор коротких лендингов (метаданные страниц)

**Студент:** Потапов Д.И.

### 23. Конструктор коротких лендингов (метаданные страниц)

API страниц + PostgreSQL + nginx (статика превью). Compose: `api`, `db`, `web` (**три** сервиса). CRUD страницы (title, blocks JSON), отдача простой HTML-заглушки.

---

## Архитектура

```mermaid
flowchart LR
    user["Браузер / curl"] -->|"localhost:8080"| web["web: nginx"]
    web -->|"/api/*, /health"| api["api: Flask + gunicorn"]
    api -->|"SQL"| db[("db: PostgreSQL 16")]
    web -. "статика: index.html, preview.html" .-> web
```

| Сервис | Образ | Назначение | Порт наружу |
|--------|-------|------------|-------------|
| `web` | `nginx:1.27-alpine` | Отдаёт HTML-заглушку и страницу предпросмотра, проксирует `/api/` в `api` | `8080` (меняется через `WEB_PORT`) |
| `api` | собирается из `api/Dockerfile` | REST API страниц (CRUD) | нет (доступен только внутри Compose) |
| `db` | `postgres:16-alpine` | Хранит страницы (таблица `pages`, поле `blocks` типа JSONB) | нет |

Сети: `landing-frontend` (`web` ↔ `api`) и `landing-backend` (`api` ↔ `db`). `web` не видит базу данных напрямую. Данные БД лежат в томе `landing-pgdata`.

Порядок старта: `db` (healthcheck `pg_isready`) → `api` (healthcheck `GET /health`, который делает `SELECT 1`) → `web`. Это задано через `depends_on` с `condition: service_healthy`.

## Структура репозитория

```
Task7/
├── compose.yaml          # 3 сервиса, 2 сети, том
├── .env.example          # пример переменных окружения
├── api/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py            # Flask-приложение: маршруты и валидация
│   ├── repository.py     # слой PostgreSQL (psycopg 3)
│   └── tests/            # unit-тесты API (без БД)
├── db/init.sql           # схема и 3 тестовые страницы
└── web/
    ├── nginx.conf
    └── html/             # index.html (заглушка), preview.html (предпросмотр)
```

## Запуск с нуля

Нужен установленный Docker Desktop (Compose v2).

```bash
cd Task7
cp .env.example .env        # при желании поменяйте пароль и порт
docker compose up --build
```

Фоновый запуск: `docker compose up --build -d`. Состояние сервисов:

```bash
docker compose ps
```

Через несколько секунд у всех трёх сервисов должен быть статус `healthy`.

## Проверка работоспособности

Команды `curl` рассчитаны на порт по умолчанию `8080`.

**1. Здоровье API и БД:**

```bash
curl http://localhost:8080/health
# {"status":"ok"}
```

**2. Список страниц (3 страницы из `db/init.sql`):**

```bash
curl http://localhost:8080/api/pages
```

**3. Создать страницу:**

```bash
curl -X POST http://localhost:8080/api/pages \
  -H "Content-Type: application/json" \
  -d '{"slug":"spring-sale","title":"Весенняя распродажа","blocks":[{"type":"hero","title":"Весна пришла","subtitle":"Скидки 30%"},{"type":"cta","label":"В каталог","href":"#catalog"}]}'
```

Ответ `201 Created`. Повторная отправка той же команды даёт `409` (slug уникален).

**4. Получить, изменить, удалить:**

```bash
curl http://localhost:8080/api/pages/spring-sale

curl -X PUT http://localhost:8080/api/pages/spring-sale \
  -H "Content-Type: application/json" \
  -d '{"title":"Весенняя распродажа (обновлено)","blocks":[{"type":"text","text":"Новый текст"}]}'

curl -X DELETE http://localhost:8080/api/pages/spring-sale -i     # 204 No Content
curl http://localhost:8080/api/pages/spring-sale -i               # 404 Not Found
```

**5. Ошибка валидации:**

```bash
curl -X POST http://localhost:8080/api/pages \
  -H "Content-Type: application/json" \
  -d '{"slug":"Bad Slug","title":"x"}'
# 400 {"error":"slug must match [a-z0-9-] ..."}
```

**6. Статическая заглушка и предпросмотр (nginx):** откройте в браузере

- http://localhost:8080/: список страниц из API;
- http://localhost:8080/preview.html?slug=promo: страница, собранная из её блоков.

**7. Персистентность данных:**

```bash
docker compose down        # контейнеры удалены, том pgdata сохранён
docker compose up -d
curl http://localhost:8080/api/pages    # созданные страницы на месте
```

**8. Логи:** `docker compose logs api` (или `db`, `web`); следить за потоком: `docker compose logs -f`.

## Модель данных и API

Таблица `pages`: `id`, `slug` (уникальный, `a-z0-9-`), `title` (до 200 символов), `blocks` (JSONB, список блоков), `created_at`, `updated_at`.

Блок: объект с обязательным полем `type` из `hero`, `text`, `image`, `cta` (остальные поля зависят от типа: `title`, `subtitle`, `text`, `src`, `alt`, `label`, `href`).

| Метод и путь | Действие | Успех | Ошибки |
|--------------|----------|-------|--------|
| `POST /api/pages` | Создать страницу | 201 | 400 (валидация), 409 (slug занят) |
| `GET /api/pages` | Список (id, slug, title, updated_at) | 200 | |
| `GET /api/pages/<slug>` | Одна страница с блоками | 200 | 404 |
| `PUT /api/pages/<slug>` | Обновить title и blocks | 200 | 400, 404 |
| `DELETE /api/pages/<slug>` | Удалить | 204 | 404 |
| `GET /health` | Проверка API и БД | 200 | 503 |

## Переменные окружения (`.env`)

| Переменная | Назначение | Пример |
|------------|-----------|--------|
| `POSTGRES_DB` | Имя базы | `landings` |
| `POSTGRES_USER` | Пользователь БД | `landing_user` |
| `POSTGRES_PASSWORD` | Пароль БД (задайте свой) | `change_me_please` |
| `WEB_PORT` | Порт nginx на хосте | `8080` |

Файл `.env` в репозиторий не коммитится (есть в `.gitignore`), в репозитории лежит только `.env.example`.

## Тесты API без Docker

Unit-тесты проверяют HTTP-слой (валидацию, коды ответов, CRUD) на репозитории в памяти:

```bash
cd Task7/api
pip install flask
python -m unittest -v
```

## Сброс и остановка

```bash
docker compose down        # остановить, данные сохранить
docker compose down -v     # остановить и удалить том БД
```

Скрипт `db/init.sql` выполняется только при первом запуске на пустом томе. Если меняли схему или хотите вернуть тестовые данные, сделайте `docker compose down -v` и запустите снова.

## Типичные проблемы

- **Порт 8080 занят:** задайте другой `WEB_PORT` в `.env`.
- **`required variable POSTGRES_PASSWORD is missing`:** не создан `.env` (`cp .env.example .env`).
- **Пароль в `.env` поменяли, а БД не пускает:** пароль применяется только при создании тома, выполните `docker compose down -v`.
