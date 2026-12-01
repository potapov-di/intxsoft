import pytest

from main import get_item, set_item, size


@pytest.fixture
def cache():
    return {}


def test_set_item_stores_value_and_expire_time(cache):
    set_item(cache, "k", "v", now=100, ttl=60)
    assert cache == {"k": ("v", 160)}


def test_set_item_overwrite_refreshes_value_and_ttl(cache):
    set_item(cache, "k", "old", now=0, ttl=10)
    set_item(cache, "k", "new", now=8, ttl=10)
    assert cache["k"] == ("new", 18)
    assert get_item(cache, "k", now=15) == "new"


@pytest.mark.parametrize("ttl", [0, -1, -0.5])
def test_set_item_rejects_non_positive_ttl(cache, ttl):
    with pytest.raises(ValueError):
        set_item(cache, "k", "v", now=0, ttl=ttl)
    assert cache == {}


def test_set_item_supports_fractional_ttl(cache):
    set_item(cache, "k", "v", now=1.5, ttl=0.25)
    assert cache["k"] == ("v", 1.75)


def test_get_item_hit_before_expiry(cache):
    set_item(cache, "k", "v", now=100, ttl=60)
    assert get_item(cache, "k", now=130) == "v"


def test_get_item_hit_just_before_expiry(cache):
    set_item(cache, "k", "v", now=100, ttl=60)
    assert get_item(cache, "k", now=159.999) == "v"


def test_get_item_missing_key_returns_none(cache):
    assert get_item(cache, "ghost", now=0) is None


def test_get_item_expired_returns_none_and_removes_entry(cache):
    set_item(cache, "k", "v", now=100, ttl=60)
    assert get_item(cache, "k", now=200) is None
    assert "k" not in cache


def test_get_item_exactly_at_expire_time_is_expired(cache):
    set_item(cache, "k", "v", now=100, ttl=60)
    assert get_item(cache, "k", now=160) is None
    assert "k" not in cache


def test_get_item_does_not_touch_other_keys(cache):
    set_item(cache, "a", "1", now=0, ttl=10)
    set_item(cache, "b", "2", now=0, ttl=100)
    assert get_item(cache, "a", now=50) is None
    assert get_item(cache, "b", now=50) == "2"


def test_get_item_empty_string_value_is_a_hit(cache):
    set_item(cache, "k", "", now=0, ttl=10)
    assert get_item(cache, "k", now=5) == ""


def test_size_of_empty_cache_is_zero(cache):
    assert size(cache, now=0) == 0


def test_size_counts_only_live_entries(cache): 
    set_item(cache, "a", "1", now=0, ttl=10)
    set_item(cache, "b", "2", now=0, ttl=100)
    assert size(cache, now=50) == 1


def test_size_removes_expired_entries_from_cache(cache):
    set_item(cache, "a", "1", now=0, ttl=10)
    set_item(cache, "b", "2", now=0, ttl=100)
    size(cache, now=50)
    assert list(cache) == ["b"]


def test_size_all_expired_gives_zero_and_empty_cache(cache):
    set_item(cache, "a", "1", now=0, ttl=10)
    set_item(cache, "b", "2", now=0, ttl=20)
    assert size(cache, now=20) == 0
    assert cache == {}
