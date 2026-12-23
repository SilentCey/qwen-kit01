import pytest

from brackets import check


@pytest.mark.parametrize(
    "s",
    ["", "abc", "()", "([]{})", "f(a[1], {b: (c)})", '"("', '("[")', '"\\""', '("\\\\")', "\\(\\)", '"a" "b" (x)'],
)
def test_ok(s):
    assert check(s) is None


@pytest.mark.parametrize(
    "s,pos",
    [
        (")", 0),
        ("(]", 1),
        ("ab)", 2),
        ("([)]", 2),
        ("(()", 0),
        ("()((", 2),
        ("{[(", 0),
        ("a(b[c]d", 1),
        ('"abc', 0),
        ('(a "b', 3),
        ('"\\"', 0),
        ('"abc\\', 0),
        ('("\\\\")]', 6),
        ('x = "(" + ")" )', 14),
        ('f("a)", [1, 2)', 13),
        ('"ok" (("', 7),
        ("\\(", 1),
    ],
)
def test_errors(s, pos):
    assert check(s) == pos


def test_long_input():
    s = "(" * 50_000 + ")" * 50_000
    assert check(s) is None
    assert check(s + ")") == 100_000
    assert check("[" + s) == 0
