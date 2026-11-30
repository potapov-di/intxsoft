# Задача 23: Шифр Цезаря (латиница)

**Студент:** <Фамилия И.О.>

### 23. Шифр Цезаря (латиница)

Напишите тесты и измерьте покрытие для модуля ниже.

```python
# main.py


def _shift_char(ch: str, k: int) -> str:
    if "a" <= ch <= "z":
        base = ord("a")
        return chr(base + (ord(ch) - base + k) % 26)
    if "A" <= ch <= "Z":
        base = ord("A")
        return chr(base + (ord(ch) - base + k) % 26)
    return ch


def encrypt(text: str, k: int) -> str:
    return "".join(_shift_char(ch, k) for ch in text)


def decrypt(text: str, k: int) -> str:
    return encrypt(text, -k)


def is_reversible(text: str, k: int) -> bool:
    return decrypt(encrypt(text, k), k) == text


def only_letters_shifted(text: str, k: int) -> str:
    """Шифрует, оставляя не-буквы без изменений (то же, что encrypt)."""
    return encrypt(text, k)
```

## Структура репозитория

| Файл | Содержание |
|------|------------|
| `main.py` | Выданный модуль (без изменений) |
| `test_main.py` | Юнит-тесты на `pytest` |
| `requirements.txt` | `pytest`, `pytest-cov` |
| `README.md` | Постановка, инструкции, описание тестов |

## Установка зависимостей

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Как запустить тесты

```bash
python -m pytest -v
```

## Как получить отчёт о покрытии

В терминале (с указанием непокрытых строк):

```bash
python -m pytest --cov=main --cov-report=term-missing
```

HTML-отчёт (откройте `htmlcov/index.html`):

```bash
python -m pytest --cov=main --cov-report=html
```

То же через `coverage.py`:

```bash
coverage run -m pytest
coverage report -m
```

Ожидаемый результат: покрытие `main.py` — **100 %** строк (все 11 исполняемых операторов тел функций выполняются тестами).

## Что проверяют тесты

| Функция | Проверяемые случаи |
|---------|--------------------|
| `_shift_char` | строчные и заглавные буквы; перенос через границу алфавита (`x→a`, `Z→A`); отрицательный сдвиг (`a→z`); `k = 0`, `k = 26`, `k = 52`; `k > 26`, `k < -26`; не-буквы (цифры, пробел, знаки, `\n`, кириллица, `é`) и символы-соседи границ ASCII (`[`, `` ` ``, `@`, `{`) остаются без изменений |
| `encrypt` | базовый сдвиг, сохранение регистра, перенос, сохранение не-букв, пустая строка, `k = 0` и `k = 26` (тождество), `k = 27 ≡ 1`, отрицательный `k`, весь алфавит (ROT13), кириллица не меняется |
| `decrypt` | расшифровка `"Khoor, Zruog!"`, перенос назад, пустая строка, `k = 0`, отрицательный `k` как обратный к `encrypt` |
| `is_reversible` | набор сдвигов от −30 до 100, пустая строка, нелатинский текст |
| `only_letters_shifted` | сдвигаются только буквы, результат совпадает с `encrypt`, пустая строка |
| Round trip | `decrypt(encrypt(text, k), k) == text` для всех `k` от −52 до 52 |

Всего **54** тестовых случая (с учётом параметризации).
