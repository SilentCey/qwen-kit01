import pytest

from semver import compare, parse, satisfies


def test_parse():
    assert parse("1.2.3") == (1, 2, 3, (), ())
    assert parse("0.0.0") == (0, 0, 0, (), ())
    assert parse("1.2.3-rc.1+b.07") == (1, 2, 3, ("rc", 1), ("b", "07"))
    assert parse("10.20.30-alpha-1.0a.x-y-z") == (10, 20, 30, ("alpha-1", "0a", "x-y-z"), ())
    assert parse("1.0.0+20130313144700") == (1, 0, 0, (), ("20130313144700",))


@pytest.mark.parametrize(
    "bad",
    ["", "1", "1.2", "1.2.3.4", "01.2.3", "1.02.3", "1.2.03", "v1.2.3", " 1.2.3", "1.2.3 ",
     "1.2.3-", "1.2.3-01", "1.2.3-a..b", "1.2.3+", "1.2.3+a..b", "1.2.3-é", "a.b.c", "-1.2.3", "1.2.3-rc+"],
)
def test_parse_invalid(bad):
    with pytest.raises(ValueError):
        parse(bad)


def test_compare_spec_order():
    ordered = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
               "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.1.0", "1.10.0", "2.0.0"]
    for i, a in enumerate(ordered):
        for j, b in enumerate(ordered):
            assert compare(a, b) == (i > j) - (i < j), (a, b)


def test_compare_misc():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert compare("1.0.0-1", "1.0.0-a") == -1
    assert compare("1.0.0-Z", "1.0.0-a") == -1
    assert compare("1.0.0-2", "1.0.0-10") == -1
    assert compare("2.0.0", "10.0.0") == -1


@pytest.mark.parametrize(
    "version,rng,expected",
    [
        ("1.2.3", "1.2.3", True), ("1.2.3", "=1.2.3", True), ("1.2.3+build", "1.2.3", True),
        ("1.2.4", ">1.2.3", True), ("1.2.3", ">1.2.3", False), ("1.2.3", ">=1.2.3", True),
        ("1.2.2", "<1.2.3", True), ("1.2.3", "<=1.2.3", True), ("1.2.4", "<=1.2.3", False),
        ("5.0.0", "*", True), ("0.0.1", "x", True), ("3.1.4", "", True), ("3.1.4", "   ", True),
        ("1.9.9", "1", True), ("2.0.0", "1.x", False), ("1.0.0", "1.*", True),
        ("1.2.9", "1.2", True), ("1.3.0", "1.2.x", False), ("1.2.0", "1.2.*", True),
        ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.2.2", "~1.2.3", False),
        ("1.2.0", "~1.2", True), ("1.9.0", "~1", True), ("2.0.0", "~1", False),
        ("1.9.9", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("0.2.9", "^0.2.3", True),
        ("0.3.0", "^0.2.3", False), ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
        ("1.2.0", "^1.2", True), ("0.2.5", "^0.2", True), ("0.3.0", "^0.2", False),
        ("0.0.9", "^0.0", True), ("0.1.0", "^0.0", False),
        ("1.5.0", "^1", True), ("0.9.9", "^0", True), ("1.0.0", "^0", False),
        ("1.2.3-beta.2", "^1.2.3-beta", True), ("1.2.3-alpha", "^1.2.3-beta", False),
        ("2.0.0-alpha", "<2.0.0", True), ("1.3.0-rc.1", "^1.2.0", True),
        ("1.5.0", "1.2.3 - 2.0.0", True), ("2.0.0", "1.2.3 - 2.0.0", True),
        ("2.0.1", "1.2.3 - 2.0.0", False), ("1.2.2", "1.2.3 - 2.0.0", False),
        ("1.5.0", ">=1.2.0 <1.6.0", True), ("1.6.0", ">=1.2.0 <1.6.0", False),
        ("1.5.0", ">=1.2.0  <1.6.0", True),
        ("3.0.0", "^1.0.0 || ^3.0.0", True), ("2.0.0", "^1.0.0 || ^3.0.0", False),
        ("0.5.0", "<0.1.0 || >=0.5.0 <0.6.0 || 9", True), ("9.9.9", "<0.1.0 || 9", True),
    ],
)
def test_satisfies(version, rng, expected):
    assert satisfies(version, rng) is expected


@pytest.mark.parametrize(
    "rng",
    [">1.2", ">=1", "<1.x", "^1.x", "~1.2.x", ">= 1.2.3", "1.2.3 -", "1.2 - 2.0.0", "1.2.3 - 2",
     "^", "~", ">", "=1.2", "1.2.3.4", "abc", "^01.2.3"],
)
def test_invalid_ranges(rng):
    with pytest.raises(ValueError):
        satisfies("1.2.3", rng)


def test_invalid_version_in_satisfies():
    with pytest.raises(ValueError):
        satisfies("1.2", "*")
