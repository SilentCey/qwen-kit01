import time

import pytest

from paths import shortest_path


def cell_cost(ch):
    return 1 if ch in ".E" else int(ch)


def check_path(grid, result, expected_cost):
    assert result is not None
    cost, path = result
    assert cost == expected_cost
    assert grid[path[0][0]][path[0][1]] == "S"
    assert grid[path[-1][0]][path[-1][1]] == "E"
    total = 0
    for (r0, c0), (r1, c1) in zip(path, path[1:]):
        assert abs(r0 - r1) + abs(c0 - c1) == 1, "pas adjacent"
        assert 0 <= r1 < len(grid) and 0 <= c1 < len(grid[0])
        assert grid[r1][c1] not in "#S", "mur ou retour au départ"
        total += cell_cost(grid[r1][c1])
    assert total == cost


def test_trivial():
    grid = ["SE"]
    assert shortest_path(grid) == (1, [(0, 0), (0, 1)])


def test_avoid_expensive_cells():
    grid = [
        "S9E",
        "...",
    ]
    check_path(grid, shortest_path(grid), 4)


def test_walls_and_weights():
    grid = [
        "S.#.....",
        ".##.###.",
        "..#.#E#.",
        "#.1.#.#.",
        "....9...",
    ]
    check_path(grid, shortest_path(grid), 19)


def test_unreachable():
    assert shortest_path(["S#E"]) is None
    assert shortest_path(["S.", "##", ".E"]) is None


@pytest.mark.parametrize(
    "grid",
    [[], ["S.", "E"], ["S.E", "..x"], ["..", ".E"], ["S.", ".."], ["SSE"], ["SEE"], [""]],
)
def test_invalid(grid):
    with pytest.raises(ValueError):
        shortest_path(grid)


def make_grid(n, seed):
    state = seed
    rows = []
    for r in range(n):
        row = []
        for c in range(n):
            state = (state * 1103515245 + 12345) % 2**31
            v = state % 100
            row.append("#" if v < 22 else "." if v < 60 else str(1 + v % 9))
        rows.append(row)
    rows[0][0] = "S"
    rows[n - 1][n - 1] = "E"
    rows[0][1] = rows[1][0] = rows[n - 1][n - 2] = rows[n - 2][n - 1] = "."
    return ["".join(row) for row in rows]


def test_medium_grid():
    grid = make_grid(60, 99)
    check_path(grid, shortest_path(grid), EXPECTED_60)


def test_large_grid_performance():
    grid = make_grid(400, 7)
    t0 = time.perf_counter()
    result = shortest_path(grid)
    assert time.perf_counter() - t0 < 3.0
    check_path(grid, result, EXPECTED_400)


EXPECTED_60 = 184
EXPECTED_400 = 1309
