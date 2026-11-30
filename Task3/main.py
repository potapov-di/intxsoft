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
