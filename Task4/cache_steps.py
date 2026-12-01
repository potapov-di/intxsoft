import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from behave import given, then, when  # noqa: E402

from main import get_item, set_item, size  # noqa: E402


@given("an empty cache")
def step_empty_cache(context):
    context.cache = {}
    context.result = None


@given('the cache contains "{key}" = "{value}" stored at time {now:g} with ttl {ttl:g}')
def step_cache_contains(context, key, value, now, ttl):
    set_item(context.cache, key, value, now, ttl)


@when('I store "{key}" with value "{value}" at time {now:g} with ttl {ttl:g}')
def step_store(context, key, value, now, ttl):
    set_item(context.cache, key, value, now, ttl)


@when('I read "{key}" at time {now:g}')
def step_read(context, key, now):
    context.result = get_item(context.cache, key, now)


@when("I ask for the cache size at time {now:g}")
def step_size(context, now):
    context.size = size(context.cache, now)


@then('the result is "{expected}"')
def step_result_is(context, expected):
    assert context.result == expected, f"expected {expected!r}, got {context.result!r}"


@then("the result is empty")
def step_result_empty(context):
    assert context.result is None, f"expected None, got {context.result!r}"


@then("the size is {expected:d}")
def step_size_is(context, expected):
    assert context.size == expected, f"expected {expected}, got {context.size}"


@then('the cache does not contain the key "{key}"')
def step_not_contains(context, key):
    assert key not in context.cache, f"{key!r} is still in {context.cache!r}"
