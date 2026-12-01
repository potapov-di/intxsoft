def _is_expired(expire_at: float, now: float) -> bool:
    return now >= expire_at


def _purge_expired(cache: dict, now: float) -> None:
    expired = [k for k, (_, exp) in cache.items() if _is_expired(exp, now)]
    for key in expired:
        del cache[key]


def set_item(cache: dict, key: str, value: str, now: float, ttl: float) -> None:
    if ttl <= 0:
        raise ValueError("ttl must be > 0")
    cache[key] = (value, now + ttl)


def get_item(cache: dict, key: str, now: float) -> str | None:
    entry = cache.get(key)
    if entry is None:
        return None
    value, expire_at = entry
    if _is_expired(expire_at, now):
        del cache[key]
        return None
    return value


def size(cache: dict, now: float) -> int:
    _purge_expired(cache, now)
    return len(cache)
