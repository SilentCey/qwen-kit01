import time

import pytest

from sudoku import solve

PUZZLES = {
    "facile": "003020600900305001001806400008102900700000008006708200002609500800203009005010300",
    "inkala": "8..........36......7..9.2...5...7.......457.....1...3...1....68..85...1..9....4..",
    "anti_force_brute": "..............3.85..1.2.......5.7.....4...1...9.......5......73..2.1........4...9",
    "difficile_2006": "1....7.9..3..2...8..96..5....53..9...1..8...26....4...3......1..4......7..7...3..",
    "vide": "." * 81,
}


def assert_valid_solution(puzzle, solution):
    assert isinstance(solution, str) and len(solution) == 81 and solution.isdigit() and "0" not in solution
    cells = [ch for ch in puzzle if not ch.isspace()]
    for given, got in zip(cells, solution):
        if given not in ".0":
            assert given == got, "indice modifié"
    rows = [solution[r * 9:(r + 1) * 9] for r in range(9)]
    cols = ["".join(rows[r][c] for r in range(9)) for c in range(9)]
    boxes = ["".join(rows[br + a][bc + b] for a in range(3) for b in range(3))
             for br in (0, 3, 6) for bc in (0, 3, 6)]
    for group in rows + cols + boxes:
        assert sorted(group) == list("123456789")


@pytest.mark.parametrize("name", list(PUZZLES))
def test_solves(name):
    puzzle = PUZZLES[name]
    t0 = time.perf_counter()
    solution = solve(puzzle)
    assert time.perf_counter() - t0 < 10.0
    assert_valid_solution(puzzle, solution)


def test_formatting_and_zero():
    raw = PUZZLES["facile"].replace(".", "0")
    pretty = "\n".join(" ".join(raw[r * 9:(r + 1) * 9]) for r in range(9))
    assert_valid_solution(raw, solve(pretty))


def test_already_solved():
    sol = solve(PUZZLES["facile"])
    assert solve(sol) == sol


def test_contradictory_givens():
    row_dup = "55" + "." * 79
    col_dup = "5" + "." * 8 + "5" + "." * 71
    box_dup = "5" + "." * 9 + "5" + "." * 70
    for p in (row_dup, col_dup, box_dup):
        assert solve(p) is None


def test_unsolvable():
    # (0,8) ne peut recevoir que 9, mais la colonne 8 contient déjà un 9.
    grid = list("12345678." + "." * 72)
    grid[5 * 9 + 8] = "9"
    assert solve("".join(grid)) is None


@pytest.mark.parametrize("bad", ["", "." * 80, "." * 82, "x" + "." * 80, "1" * 80 + "a"])
def test_invalid_input(bad):
    with pytest.raises(ValueError):
        solve(bad)
