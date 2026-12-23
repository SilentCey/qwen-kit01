import ast
import pathlib
import random
import time

import pytest

from linediff import diff


def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def check(a, b, ops, expected_edits=None):
    assert all(tag in (" ", "-", "+") for tag, _ in ops)
    assert [line for tag, line in ops if tag != "+"] == a
    assert [line for tag, line in ops if tag != "-"] == b
    edits = sum(tag != " " for tag, _ in ops)
    if expected_edits is None:
        expected_edits = len(a) + len(b) - 2 * lcs_len(a, b)
    assert edits == expected_edits


@pytest.mark.parametrize(
    "a,b",
    [
        ([], []),
        (["x"], []),
        ([], ["y"]),
        (["a", "b", "c"], ["a", "b", "c"]),
        (["a", "b", "c"], ["a", "c"]),
        (["a", "b", "c", "a", "b", "b", "a"], ["c", "b", "a", "b", "a", "c"]),
        (["1", "2", "3"], ["4", "5", "6"]),
        (["a", "a", "a"], ["a"]),
        (["", "", "x"], ["x", "", ""]),
    ],
)
def test_small(a, b):
    check(a, b, diff(a, b))


def test_random_small_against_lcs():
    rng = random.Random(3)
    for _ in range(600):
        a = [rng.choice("abcd") for _ in range(rng.randint(0, 25))]
        b = [rng.choice("abcd") for _ in range(rng.randint(0, 25))]
        check(a, b, diff(a, b))


def big_case(n, changes, seed):
    rng = random.Random(seed)
    a = [f"line {i} {rng.randint(0, 9)}" for i in range(n)]
    b = list(a)
    for _ in range(changes):
        pos = rng.randrange(len(b))
        kind = rng.randrange(3)
        if kind == 0:
            del b[pos]
        elif kind == 1:
            b.insert(pos, f"inserted {rng.random()}")
        else:
            b[pos] = f"changed {rng.random()}"
    return a, b


def test_large_performance():
    a, b = big_case(20_000, 100, 9)
    t0 = time.perf_counter()
    ops = diff(a, b)
    assert time.perf_counter() - t0 < 5.0
    check(a, b, ops, EXPECTED_LARGE_EDITS)


def test_no_difflib():
    tree = ast.parse(pathlib.Path(__file__).with_name("linediff.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(a.name != "difflib" for a in node.names)
        if isinstance(node, ast.ImportFrom):
            assert node.module != "difflib"


EXPECTED_LARGE_EDITS = 139
