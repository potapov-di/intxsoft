# Задача 23: Конструктор простых лендингов

**Студент:** Потапов Д.И.

### 23. Конструктор простых лендингов

Создание страницы из блоков. User: создать страницу, опубликовать, получить URL. Tech: схема блоков JSON. OpenAPI: CRUD страниц, публикация, получение публичной страницы.

---

## О проекте

Конструктор позволяет автору собрать короткий лендинг из блоков (`hero`, `text`, `image`, `cta`), сохранить его как черновик, опубликовать и получить публичный URL `/p/{slug}`. Документация описывает продукт с трёх сторон: для пользователя, для разработчика и в виде спецификации API.

## Документация

- [Руководство пользователя](docs/user.md): создание страницы, публикация, ссылка, частые ошибки.
- [Техническая документация](docs/tech.md): архитектура, модель данных, схема блоков JSON, жизненный цикл страницы, конфигурация.
- OpenAPI: [`openapi.yaml`](openapi.yaml) (OpenAPI 3.0.3).

## Операции API

| Метод и путь | operationId | Назначение | Авторизация |
|--------------|-------------|------------|-------------|
| `GET /api/v1/pages` | `listPages` | Список страниц автора (фильтр по статусу, пагинация) | Bearer |
| `POST /api/v1/pages` | `createPage` | Создать страницу-черновик | Bearer |
| `GET /api/v1/pages/{pageId}` | `getPage` | Получить страницу | Bearer |
| `PUT /api/v1/pages/{pageId}` | `updatePage` | Изменить название, адрес, блоки | Bearer |
| `DELETE /api/v1/pages/{pageId}` | `deletePage` | Удалить страницу | Bearer |
| `POST /api/v1/pages/{pageId}/publish` | `publishPage` | Опубликовать и получить публичный URL | Bearer |
| `POST /api/v1/pages/{pageId}/unpublish` | `unpublishPage` | Снять с публикации | Bearer |
| `GET /p/{slug}` | `getPublicPage` | Получить опубликованную страницу (HTML или JSON) | не нужна |

## Как посмотреть спецификацию

**Swagger UI** (нужен интернет для загрузки Swagger UI с CDN):

```bash
python -m http.server 8000
# открыть http://localhost:8000/swagger/
```

Другие способы: вставить `openapi.yaml` в https://editor.swagger.io, либо запустить mock-сервер `npx @stoplight/prism-cli mock openapi.yaml`.

## Структура репозитория

```
README.md
openapi.yaml
swagger/index.html
docs/user.md
docs/tech.md
```
