"""ex06 — voir SPEC.md."""


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


def _valid_capacity(capacity):
    return (isinstance(capacity, int) and not isinstance(capacity, bool)
            and capacity >= 1)


class LRUCache:
    def __init__(self, capacity, on_evict=None):
        if not _valid_capacity(capacity):
            raise ValueError(f"capacité invalide : {capacity!r}")
        self.capacity = capacity
        self._on_evict = on_evict
        self._map = {}
        # sentinels: head <-> most recent ... least recent <-> tail
        self._head = _Node(None, None)
        self._tail = _Node(None, None)
        self._head.next = self._tail
        self._tail.prev = self._head
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    # --- internal list ops ---
    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None

    def _push_recent(self, node):
        # insert right after head
        node.prev = self._head
        node.next = self._head.next
        self._head.next.prev = node
        self._head.next = node

    def _move_to_recent(self, node):
        self._unlink(node)
        self._push_recent(node)

    def _evict_one(self):
        node = self._tail.prev
        if node is self._head:
            return
        self._unlink(node)
        del self._map[node.key]
        self._evictions += 1
        if self._on_evict is not None:
            self._on_evict(node.key, node.value)

    # --- public API ---
    def get(self, key, default=None):
        node = self._map.get(key)
        if node is None:
            self._misses += 1
            return default
        self._hits += 1
        self._move_to_recent(node)
        return node.value

    def put(self, key, value):
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._move_to_recent(node)
            return
        node = _Node(key, value)
        self._map[key] = node
        self._push_recent(node)
        if len(self._map) > self.capacity:
            self._evict_one()

    def delete(self, key):
        node = self._map.get(key)
        if node is None:
            return False
        self._unlink(node)
        del self._map[key]
        return True

    def peek(self, key, default=None):
        node = self._map.get(key)
        if node is None:
            return default
        return node.value

    def resize(self, capacity):
        if not _valid_capacity(capacity):
            raise ValueError(f"capacité invalide : {capacity!r}")
        self.capacity = capacity
        while len(self._map) > self.capacity:
            self._evict_one()

    def keys(self):
        out = []
        node = self._tail.prev
        while node is not self._head:
            out.append(node.key)
            node = node.prev
        return out

    def stats(self):
        return {
            "hits": self._hits,
            "misses": self._misses,
            "evictions": self._evictions,
        }

    def __len__(self):
        return len(self._map)

    def __contains__(self, key):
        return key in self._map
