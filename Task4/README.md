# Задача 23: Локальный кэш с TTL (упрощённо)

**Студент:** <Потапов Д.И>

### 23. Локальный кэш с TTL (упрощённо)

Реализуйте словарь вида `key -> (value, expire_at_ts)`:

```python
# main.py
def set_item(cache: dict, key: str, value: str, now: float, ttl: float) -> None:
    ...

def get_item(cache: dict, key: str, now: float) -> str | None:
    """None если нет или истекло; просроченное удалить."""
    ...

def size(cache: dict, now: float) -> int:
    """Число ещё живых записей (с очисткой просроченных)."""
    ...
```

Время передаётся параметром `now` (удобно тестировать без `time.time`).
BDD: попадание в кэш, истечение TTL, отсутствие ключа.

---

## Принятые правила

- Запись хранится как `cache[key] = (value, now + ttl)`.
- Запись **просрочена, когда `now >= expire_at`**: ровно в момент истечения значение уже недоступно.
- `ttl <= 0` — `ValueError` (запись, которая истекла бы сразу, не имеет смысла); кэш при этом не меняется.
- Повторный `set_item` для того же ключа заменяет значение и пересчитывает срок жизни.
- `get_item` и `size` удаляют просроченные записи из словаря.

## Структура репозитория

| Файл / каталог | Содержание |
|----------------|------------|
| `main.py` | Реализация `set_item`, `get_item`, `size` (+ два внутренних хелпера) |
| `test_main.py` | Юнит-тесты на `pytest` (15 тестовых функций, 17 прогонов с параметризацией) |
| `features/cache_ttl.feature` | BDD-сценарии Gherkin (5 сценариев, на английском) |
| `features/steps/cache_steps.py` | Step definitions для `behave` |
| `requirements.txt` | `pytest`, `pytest-cov`, `behave` |

## Установка

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Запуск юнит-тестов

```bash
python -m pytest -v
```

Покрытие (по желанию):

```bash
python -m pytest --cov=main --cov-report=term-missing
```

## Запуск BDD

```bash
behave
```

## Что проверяют тесты

**Юнит-тесты:** сохранение пары `(value, expire_at)`; перезапись обновляет значение и TTL; `ttl` = 0, −1, −0.5 → `ValueError` и пустой кэш; дробный `ttl`; попадание в кэш, в том числе за 0,001 до истечения; отсутствующий ключ; просроченная запись возвращает `None` и удаляется; **граница `now == expire_at`**; другие ключи не затрагиваются; пустая строка как значение — это попадание, а не «нет значения»; `size` для пустого кэша, с частично просроченными записями, с очисткой словаря, когда просрочено всё.

**BDD-сценарии (`features/cache_ttl.feature`):**

1. Попадание в кэш до истечения TTL.
2. Запись истекает ровно по истечении TTL и удаляется из кэша.
3. Чтение ключа, которого не было.
4. `size` считает только живые записи.
5. Повторная запись ключа обновляет TTL.

Юнит-тесты и сценарии работают с одной и той же реализацией в `main.py`.

## Red → Green → Refactor (кратко)

Разрабатывалось test-first на функциях `get_item` и `size`.

**1. Red.** Сначала в `main.py` были заглушки (`raise NotImplementedError`), а тесты и сценарии уже написаны. Результат: все 17 юнит-прогонов и все 5 BDD-сценариев падают.

**2. Green.** Минимальная реализация, которая делает всё зелёным:

```python
def get_item(cache, key, now):
    if key not in cache:
        return None
    value, expire_at = cache[key]
    if now >= expire_at:
        del cache[key]
        return None
    return value

def size(cache, now):
    for key in list(cache):
        value, expire_at = cache[key]
        if now >= expire_at:
            del cache[key]
    return len(cache)
```

Результат: 17/17 юнит-прогонов и 5/5 сценариев проходят. Тест на границу `now == expire_at` заставил выбрать `>=`, а не `>`.

**3. Refactor.** В версии Green условие просрочки `now >= expire_at` и удаление записи дублируются в `get_item` и `size`. Они вынесены в `_is_expired` и `_purge_expired`; `get_item` стал короче (`cache.get` вместо двойного обращения к словарю). Поведение не менялось, после рефакторинга тесты и сценарии остались зелёными (17/17 и 5/5) без правок.
