import pytest

from roman import from_roman, to_roman

KNOWN = [
    (1, "I"), (3, "III"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (90, "XC"),
    (400, "CD"), (444, "CDXLIV"), (1994, "MCMXCIV"), (2026, "MMXXVI"), (3999, "MMMCMXCIX"),
]


@pytest.mark.parametrize("n,s", KNOWN)
def test_known_values(n, s):
    assert to_roman(n) == s
    assert from_roman(s) == n


def test_roundtrip_all():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n


@pytest.mark.parametrize("bad", [0, -1, 4000, 3.0, "12", True, None])
def test_to_roman_invalid(bad):
    with pytest.raises(ValueError):
        to_roman(bad)


@pytest.mark.parametrize(
    "bad",
    ["", "IIII", "VX", "IC", "MMMM", "iv", "XM", "VV", "LL", "IIV", "MCMC", "ABC", " X", "X ", "DD", "CMM", 12, None],
)
def test_from_roman_invalid(bad):
    with pytest.raises(ValueError):
        from_roman(bad)
