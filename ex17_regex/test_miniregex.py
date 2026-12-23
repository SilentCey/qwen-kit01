import ast
import pathlib
import random
import re

import pytest

from miniregex import fullmatch, search


def expected_search(pattern, text):
    m = re.search(pattern, text)
    return m.span() if m else None


CASES = [
    ("abc", "xxabcxx"), ("a.c", "abc"), ("a.c", "a\nc"), ("ab*c", "ac"), ("ab*c", "abbbc"), ("ab+c", "ac"),
    ("ab?c", "abc"), ("colou?r", "my color"), ("[abc]+", "xxbcaz"), ("[a-c0-2]+", "zz1b2cd"),
    ("[^ab]+", "aabxyzb"), ("(ab)+", "ababab"), ("(a|b)*c", "ababc"), ("cat|dog", "hotdog"),
    ("(cat|category)", "category"), ("(a|ab)(c|bcd)", "abcd"), ("^abc", "abcabc"), ("^abc", "xabc"),
    ("abc$", "abcabc"), ("^$", ""), ("^a*$", "aaaa"), ("a*", "bbb"), ("a*", ""), ("x*y", "xxxz"),
    ("\\.", "a.b"), ("a\\*b", "a*b"), ("\\(x\\)", "f(x)"), ("\\\\", "a\\b"), ("(a|)b", "b"),
    ("(a|b|)c", "xc"), ("h(e|a)llo", "hallo world"), ("[0-9]+\\.[0-9]*", "pi=3.14"), (".*b", "aaabab"),
    ("(a+)+b", "aaaaaaaaaaaaaaaaaaaab"), ("a?a?a?aaa", "aaa"), ("([ab]c)+d", "acbcd"),
]


@pytest.mark.parametrize("pattern,text", CASES)
def test_cases(pattern, text):
    assert search(pattern, text) == expected_search(pattern, text), (pattern, text)
    assert fullmatch(pattern, text) == (re.fullmatch(pattern, text) is not None), (pattern, text)


@pytest.mark.parametrize("pattern", ["(ab", "ab)", "*a", "a|*", "(+a)", "[ab", "ab\\", "a(?"])
def test_invalid(pattern):
    with pytest.raises(ValueError):
        search(pattern, "abc")


class Gen:
    def __init__(self, seed):
        self.rng = random.Random(seed)

    def atom(self, depth):
        """Renvoie (motif, nullable)."""
        r = self.rng.random()
        if depth > 0 and r < 0.2:
            alts = [self.seq(depth - 1) for _ in range(self.rng.randint(1, 3))]
            return "(" + "|".join(p for p, _ in alts) + ")", any(n for _, n in alts)
        return self.rng.choice(["a", "b", "c", ".", "[ab]", "[^a]", "[a-b]", "\\."]), False

    def item(self, depth):
        pattern, nullable = self.atom(depth)
        if not nullable and self.rng.random() < 0.35:
            q = self.rng.choice("*+?")
            return pattern + q, nullable or q in "*?"
        return pattern, nullable

    def seq(self, depth):
        items = [self.item(depth) for _ in range(self.rng.randint(0, 4))]
        return "".join(p for p, _ in items), all(n for _, n in items)

    def pattern(self):
        p, _ = self.seq(3)
        if self.rng.random() < 0.15:
            p = "^" + p
        if self.rng.random() < 0.15:
            p = p + "$"
        return p

    def text(self):
        return "".join(self.rng.choice("abc.") for _ in range(self.rng.randint(0, 10)))


def test_random_against_re():
    gen = Gen(17)
    for _ in range(3000):
        pattern, text = gen.pattern(), gen.text()
        assert search(pattern, text) == expected_search(pattern, text), (pattern, text)
        assert fullmatch(pattern, text) == (re.fullmatch(pattern, text) is not None), (pattern, text)


def test_forbidden_modules():
    tree = ast.parse(pathlib.Path(__file__).with_name("miniregex.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(a.name.split(".")[0] not in {"re", "regex", "fnmatch"} for a in node.names)
        if isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] not in {"re", "regex", "fnmatch"}
