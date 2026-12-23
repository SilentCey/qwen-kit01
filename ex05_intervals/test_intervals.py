import pytest

from intervals import covered, insert, merge, subtract


def as_set(intervals):
    out = set()
    for a, b in intervals:
        out.update(range(a, b + 1))
    return out


def is_normalized(intervals):
    return all(a <= b for a, b in intervals) and all(
        intervals[i][1] + 1 < intervals[i + 1][0] for i in range(len(intervals) - 1)
    )


def test_merge_examples():
    assert merge([]) == []
    assert merge([(5, 7), (1, 3)]) == [(1, 3), (5, 7)]
    assert merge([(1, 3), (4, 6)]) == [(1, 6)]
    assert merge([(1, 3), (3, 5)]) == [(1, 5)]
    assert merge([(1, 10), (2, 3), (4, 4)]) == [(1, 10)]
    assert merge([(-5, -1), (0, 0)]) == [(-5, 0)]


def test_merge_does_not_mutate():
    data = [(3, 4), (1, 2)]
    merge(data)
    assert data == [(3, 4), (1, 2)]


def test_invalid():
    with pytest.raises(ValueError):
        merge([(3, 1)])
    with pytest.raises(ValueError):
        insert([(1, 2)], (5, 4))
    with pytest.raises(ValueError):
        subtract([(1, 2)], (5, 4))


def test_insert_and_subtract_examples():
    assert insert([(1, 2), (6, 9)], (3, 5)) == [(1, 9)]
    assert insert([(1, 2), (8, 9)], (4, 5)) == [(1, 2), (4, 5), (8, 9)]
    assert insert([], (4, 5)) == [(4, 5)]
    assert subtract([(1, 10)], (3, 5)) == [(1, 2), (6, 10)]
    assert subtract([(1, 10)], (1, 10)) == []
    assert subtract([(1, 3), (6, 9)], (2, 7)) == [(1, 1), (8, 9)]
    assert subtract([(1, 3)], (5, 9)) == [(1, 3)]


def test_huge_bounds():
    big = 10**15
    assert covered([(0, big), (big - 5, big + 5)]) == big + 6
    assert subtract([(0, big)], (1, big - 1)) == [(0, 0), (big, big)]
    assert insert([(0, 10), (big, big + 1)], (11, big - 1)) == [(0, big + 1)]


def test_random_against_sets():
    state = 2024
    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % 2**31
        return state % m

    for _ in range(400):
        raw = []
        for _ in range(rnd(8)):
            a = rnd(60) - 20
            raw.append((a, a + rnd(10)))
        norm = merge(raw)
        assert is_normalized(norm)
        assert as_set(norm) == as_set(raw)
        assert covered(raw) == len(as_set(raw))
        a = rnd(60) - 20
        new = (a, a + rnd(15))
        ins = insert(norm, new)
        assert is_normalized(ins) and as_set(ins) == as_set(raw) | as_set([new])
        sub = subtract(norm, new)
        assert is_normalized(sub) and as_set(sub) == as_set(raw) - as_set([new])
