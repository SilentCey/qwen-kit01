import time

import pytest

from lru import LRUCache


def test_invalid_capacity():
    for bad in (0, -1, 2.5, None):
        with pytest.raises(ValueError):
            LRUCache(bad)
    c = LRUCache(2)
    with pytest.raises(ValueError):
        c.resize(0)


def test_basic_eviction_order():
    evicted = []
    c = LRUCache(2, on_evict=lambda k, v: evicted.append((k, v)))
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1          # a devient récent
    c.put("c", 3)                   # évince b
    assert evicted == [("b", 2)]
    assert "b" not in c and c.get("b") is None
    assert c.keys() == ["a", "c"]
    assert len(c) == 2


def test_update_does_not_evict():
    evicted = []
    c = LRUCache(2, on_evict=lambda k, v: evicted.append(k))
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)                  # mise à jour : a devient récent
    assert evicted == []
    assert c.keys() == ["b", "a"]
    c.put("c", 3)
    assert evicted == ["b"]
    assert c.peek("a") == 10


def test_peek_contains_len_do_not_touch():
    c = LRUCache(2)
    c.put(1, "x")
    c.put(2, "y")
    assert c.peek(1) == "x"
    assert 1 in c
    assert c.peek(42, "d") == "d"
    assert c.stats() == {"hits": 0, "misses": 0, "evictions": 0}
    c.put(3, "z")                   # 1 reste le moins récent → évincé
    assert c.keys() == [2, 3]


def test_get_default_and_stats():
    c = LRUCache(1)
    assert c.get("nope", "dflt") == "dflt"
    c.put("k", None)
    assert c.get("k", "dflt") is None   # valeur None présente ≠ absente
    c.put("j", 1)
    assert c.stats() == {"hits": 1, "misses": 1, "evictions": 1}


def test_delete():
    evicted = []
    c = LRUCache(3, on_evict=lambda k, v: evicted.append(k))
    c.put("a", 1)
    c.put("b", 2)
    assert c.delete("a") is True
    assert c.delete("a") is False
    assert evicted == [] and c.keys() == ["b"]
    assert c.stats()["evictions"] == 0


def test_resize():
    evicted = []
    c = LRUCache(4, on_evict=lambda k, v: evicted.append(k))
    for k in "abcd":
        c.put(k, k.upper())
    c.get("a")
    c.resize(2)
    assert evicted == ["b", "c"]
    assert c.keys() == ["d", "a"]
    c.resize(5)
    for k in "xyz":
        c.put(k, 0)
    assert len(c) == 5 and evicted == ["b", "c"]
    assert c.stats()["evictions"] == 2


def test_performance():
    c = LRUCache(1000)
    t0 = time.perf_counter()
    for i in range(100_000):
        c.put(i % 3000, i)
        c.get((i * 7) % 3000)
        c.peek(i % 1500)
    assert time.perf_counter() - t0 < 3.0
    assert len(c) == 1000
    s = c.stats()
    assert s["hits"] + s["misses"] == 100_000
