import math
import random
import time

import pytest

from tsp import solve


def tour_length(points, tour):
    return sum(math.dist(points[tour[i - 1]], points[tour[i]]) for i in range(len(tour)))


def assert_permutation(tour, n):
    assert isinstance(tour, list)
    assert sorted(tour) == list(range(n))


@pytest.mark.parametrize("n", [0, 1, 2, 3, 5])
def test_tiny(n):
    pts = [(i * 10, (i * 37) % 11) for i in range(n)]
    assert_permutation(solve(pts, 1.0), n)


def test_duplicates_and_collinear():
    pts = [(0, 0)] * 5 + [(i, 0) for i in range(20)]
    tour = solve(pts, 1.0)
    assert_permutation(tour, len(pts))
    assert tour_length(pts, tour) <= 2 * 19 + 1e-6


def test_circle_quality():
    n = 100
    rng = random.Random(1)
    pts = [(round(10_000 * math.cos(2 * math.pi * i / n)), round(10_000 * math.sin(2 * math.pi * i / n))) for i in range(n)]
    rng.shuffle(pts)
    ring = sorted(pts, key=lambda p: math.atan2(p[1], p[0]))
    optimal = tour_length(ring, list(range(n)))
    tour = solve(pts, 2.0)
    assert_permutation(tour, n)
    assert tour_length(pts, tour) <= 1.1 * optimal


def test_respects_time_limit():
    rng = random.Random(2)
    pts = [(rng.randrange(10**6), rng.randrange(10**6)) for _ in range(3000)]
    t0 = time.perf_counter()
    tour = solve(pts, 1.0)
    assert time.perf_counter() - t0 < 2.5
    assert_permutation(tour, len(pts))
