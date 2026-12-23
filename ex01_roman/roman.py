"""ex01 — voir SPEC.md."""

import re

_VALUES = (
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
)

_PAIRS = {"CM": 900, "CD": 400, "XC": 90, "XL": 40, "IX": 9, "IV": 4}
_TABLE = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

_CANONICAL = re.compile(
    r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$"
)


def to_roman(n):
    if type(n) is not int or not 1 <= n <= 3999:
        raise ValueError(f"n hors bornes : {n!r}")
    out = []
    for value, letters in _VALUES:
        while n >= value:
            out.append(letters)
            n -= value
    return "".join(out)


def from_roman(s):
    if not isinstance(s, str):
        raise ValueError(f"attendu str, reçu {s!r}")
    if not s or not _CANONICAL.match(s):
        raise ValueError(f"forme romaine non canonique : {s!r}")
    total = 0
    i = 0
    while i < len(s):
        pair = s[i:i + 2]
        if pair in _PAIRS:
            total += _PAIRS[pair]
            i += 2
        else:
            total += _TABLE[s[i]]
            i += 1
    return total
