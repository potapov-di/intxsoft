Feature: Local cache with TTL
  A cache stores values for a limited time (TTL).
  Time is passed explicitly, so scenarios are deterministic.

  Scenario: Cache hit before the TTL expires
    Given an empty cache
    When I store "token" with value "abc" at time 100 with ttl 60
    And I read "token" at time 130
    Then the result is "abc"

  Scenario: Entry expires when the TTL runs out
    Given an empty cache
    When I store "token" with value "abc" at time 100 with ttl 60
    And I read "token" at time 160
    Then the result is empty
    And the cache does not contain the key "token"

  Scenario: Reading a key that was never stored
    Given an empty cache
    When I read "ghost" at time 10
    Then the result is empty

  Scenario: Size counts only entries that are still alive
    Given an empty cache
    And the cache contains "short" = "1" stored at time 0 with ttl 10
    And the cache contains "long" = "2" stored at time 0 with ttl 100
    When I ask for the cache size at time 50
    Then the size is 1
    And the cache does not contain the key "short"

  Scenario: Storing a key again refreshes its TTL
    Given an empty cache
    And the cache contains "token" = "old" stored at time 0 with ttl 10
    When I store "token" with value "new" at time 8 with ttl 10
    And I read "token" at time 15
    Then the result is "new"
