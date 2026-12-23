import ast
import math
import pathlib
import random

import pytest

from calc import CalcError, evaluate


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
    return a == b


@pytest.mark.parametrize(
    "expr",
    ["1", "1+2*3", "(1+2)*3", "7/2", "7//2", "-7//2", "7%-3", "2**10", "2**3**2", "-2**2",
     "(-2)**2", "2**-1", "- - 3", "+-+3", "1.5*2", ".5+5.", "10/5", "8 // 2.5", "\t3 *\t(4 - 1)",
     "2**-2**-1", "-(-(3))", "0.1+0.2", "100000000000000000000*3"],
)
def test_matches_python(expr):
    assert same(evaluate(expr), eval(expr)), expr


def test_types():
    assert type(evaluate("4/2")) is float
    assert type(evaluate("4//2")) is int
    assert type(evaluate("4.//2")) is float


@pytest.mark.parametrize("expr", ["1/0", "1//0", "5%0", "0**-1", "1/(2-2)"])
def test_zero_division(expr):
    with pytest.raises(ZeroDivisionError):
        evaluate(expr)


@pytest.mark.parametrize(
    "expr,pos",
    [("2 3", 2), ("(1+2", 4), ("1 + 2)", 5), ("1+*2", 2), ("", 0), ("   ", 3), ("3 $ 4", 2),
     ("()", 1), ("2*", 2), ("(", 1), ("1 + (2 * 3))", 11), ("4 ** ", 5), ("1e5", 1), ("a+1", 0),
     ("2 ** * 3", 5), ("3 4 5", 2)],
)
def test_syntax_errors(expr, pos):
    with pytest.raises(CalcError) as info:
        evaluate(expr)
    assert info.value.pos == pos
    assert isinstance(info.value, ValueError)


def gen(rng, depth):
    r = rng.random()
    if depth <= 0 or r < 0.25:
        return rng.choice(["0", "1", "2", "3", "7", "10", "13", "1.5", ".25", "4.", "0.5"])
    if r < 0.35:
        return rng.choice(["-", "+"]) + gen(rng, depth - 1)
    if r < 0.5:
        return "(" + gen(rng, depth - 1) + ")"
    if r < 0.58:
        base = gen(rng, depth - 1)
        exp = rng.choice(["0", "1", "2", "3", "-1", "-2", "(1)"])
        return f"{base}**{exp}"
    op = rng.choice(["+", "-", "*", "/", "//", "%", "+", "-", "*"])
    sp = rng.choice(["", " ", "  "])
    return gen(rng, depth - 1) + sp + op + sp + gen(rng, depth - 1)


def test_random_expressions():
    rng = random.Random(7)
    checked = 0
    for _ in range(3000):
        expr = gen(rng, 5)
        try:
            expected = eval(expr)
        except ZeroDivisionError:
            with pytest.raises(ZeroDivisionError):
                evaluate(expr)
            continue
        except (OverflowError, TypeError):
            continue
        if isinstance(expected, complex):
            continue
        assert same(evaluate(expr), expected), expr
        checked += 1
    assert checked > 2000


def test_no_eval_or_ast():
    tree = ast.parse(pathlib.Path(__file__).with_name("calc.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            assert node.id not in {"eval", "exec", "compile", "__import__"}, node.id
        if isinstance(node, ast.Import):
            assert all(a.name != "ast" for a in node.names)
        if isinstance(node, ast.ImportFrom):
            assert node.module != "ast"
