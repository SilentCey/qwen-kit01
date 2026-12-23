import time

import pytest

from rooms import assign_rooms, best_schedule


def make(n, seed, with_value):
    state, out = seed, []
    for _ in range(n):
        state = (state * 1103515245 + 12345) % 2**31
        start = state % 1_000_000
        state = (state * 1103515245 + 12345) % 2**31
        length = 1 + state % 5000
        state = (state * 1103515245 + 12345) % 2**31
        out.append((start, start + length, state % 100) if with_value else (start, start + length))
    return out


def check_rooms(meetings, rooms, expected_k):
    assert len(rooms) == len(meetings)
    k = max(rooms) + 1 if rooms else 0
    assert sorted(set(rooms)) == list(range(k))
    assert k == expected_k
    by_room = {}
    for (s, e), r in zip(meetings, rooms):
        by_room.setdefault(r, []).append((s, e))
    for intervals in by_room.values():
        intervals.sort()
        for (s0, e0), (s1, e1) in zip(intervals, intervals[1:]):
            assert e0 <= s1, "chevauchement dans une même salle"


def check_schedule(meetings, result, expected_value):
    value, chosen = result
    assert value == expected_value
    assert chosen == sorted(set(chosen))
    assert sum(meetings[i][2] for i in chosen) == value
    picked = sorted((meetings[i][0], meetings[i][1]) for i in chosen)
    for (s0, e0), (s1, e1) in zip(picked, picked[1:]):
        assert e0 <= s1


def test_rooms_examples():
    check_rooms([], assign_rooms([]), 0)
    check_rooms([(1, 3), (3, 5)], assign_rooms([(1, 3), (3, 5)]), 1)
    m = [(0, 30), (5, 10), (15, 20), (10, 15), (25, 40)]
    check_rooms(m, assign_rooms(m), 2)
    m = [(1, 10), (2, 9), (3, 8), (4, 7), (11, 12)]
    check_rooms(m, assign_rooms(m), 4)


def test_schedule_examples():
    assert best_schedule([]) == (0, [])
    m = [(1, 4, 5), (3, 5, 1), (0, 6, 8), (4, 7, 4), (3, 9, 6), (5, 9, 3), (6, 10, 2), (8, 11, 4)]
    check_schedule(m, best_schedule(m), 13)
    m = [(0, 10, 10), (0, 5, 6), (5, 10, 6)]
    check_schedule(m, best_schedule(m), 12)
    m = [(0, 1, 0), (0, 1, 0)]
    assert best_schedule(m)[0] == 0


@pytest.mark.parametrize("bad", [[(3, 3)], [(5, 2)], [(1.5, 3)]])
def test_invalid_rooms(bad):
    with pytest.raises(ValueError):
        assign_rooms(bad)


@pytest.mark.parametrize("bad", [[(3, 3, 1)], [(1, 2, -1)], [(1, 2, 1.5)]])
def test_invalid_schedule(bad):
    with pytest.raises(ValueError):
        best_schedule(bad)


def test_medium():
    m = make(300, 1, False)
    check_rooms(m, assign_rooms(m), 5)
    m = make(300, 1, True)
    check_schedule(m, best_schedule(m), 10396)


def test_large_performance():
    m = make(100_000, 42, False)
    t0 = time.perf_counter()
    rooms = assign_rooms(m)
    assert time.perf_counter() - t0 < 3.0
    check_rooms(m, rooms, 304)
    m = make(100_000, 42, True)
    t0 = time.perf_counter()
    result = best_schedule(m)
    assert time.perf_counter() - t0 < 3.0
    check_schedule(m, result, 221585)
