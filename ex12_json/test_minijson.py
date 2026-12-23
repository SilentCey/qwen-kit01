import ast
import json
import pathlib
import random

import pytest

from minijson import JSONError, loads


@pytest.mark.parametrize(
    "text",
    ['0', '-0', '12', '-3.5', '1e3', '1E-2', '2.5e+3', '123456789012345678901234567890', '"abc"', '""',
     'true', 'false', 'null', '[]', '{}', ' [1, 2 ,3] ', '{"a": [1, {"b": null}], "c": "d"}',
     '"\\u00e9\\n\\t\\"\\\\\\/\\b\\f\\r"', '"\\ud83d\\ude00"', '"\\ud83d x"', '"é😀"',
     '{"a": 1, "a": 2}', '\n\t\r [ ] \n', '[-0.0, 0.5, 10.25e-1]', '{"": ""}'],
)
def test_matches_json(text):
    got = loads(text)
    expected = json.loads(text)
    assert got == expected
    assert type(got) is type(expected)


def test_number_types():
    assert type(loads("10")) is int
    assert type(loads("10.0")) is float
    assert type(loads("1e2")) is float
    assert loads("[1, 2.0]") == [1, 2.0]


@pytest.mark.parametrize(
    "text,pos",
    [
        ("", 0), ("   ", 3), ("[1,]", 3), ('{"a" 1}', 5), ("[1 2]", 3), ('"abc', 4), ("nul", 0),
        ('{"a":1,}', 7), ("[1] x", 4), ('"\\x"', 1), ('"a\nb"', 2), ("tru", 0), ("01", 1),
        ("-", 1), ("1.", 2), ("1.e5", 2), (".5", 0), ("+1", 0), ("[", 1), ('{"a":', 5),
        ("{1: 2}", 1), ("[true false]", 6), ('"\\u12G4"', 1), ("1e", 2), ("NaN", 0),
        ('["a", "b"', 9), ("[]]", 2), ("\u00a0[]", 0),
    ],
)
def test_errors(text, pos):
    with pytest.raises(JSONError) as info:
        loads(text)
    assert info.value.pos == pos, text
    assert isinstance(info.value, ValueError)


def test_deep_nesting():
    depth = 1000
    assert loads("[" * depth + "]" * depth) is not None
    obj = loads('{"a":' * depth + "1" + "}" * depth)
    for _ in range(depth):
        obj = obj["a"]
    assert obj == 1


def random_value(rng, depth):
    r = rng.random()
    if depth <= 0 or r < 0.3:
        kind = rng.randrange(6)
        if kind == 0:
            return rng.randint(-10**6, 10**6)
        if kind == 1:
            return rng.uniform(-1e6, 1e6) * rng.choice([1, 1e-8, 1e12])
        if kind == 2:
            return rng.choice([True, False, None])
        chars = 'ab"\\/\n\t\x01é😀\u2028 '
        return "".join(rng.choice(chars) for _ in range(rng.randint(0, 8)))
    if r < 0.65:
        return [random_value(rng, depth - 1) for _ in range(rng.randint(0, 4))]
    return {"k" + str(rng.randint(0, 20)): random_value(rng, depth - 1) for _ in range(rng.randint(0, 4))}


def test_random_documents():
    rng = random.Random(5)
    for _ in range(800):
        value = random_value(rng, 4)
        text = json.dumps(value, ensure_ascii=rng.random() < 0.5, indent=rng.choice([None, 2, "\t"]))
        assert loads(text) == json.loads(text)


def test_forbidden():
    tree = ast.parse(pathlib.Path(__file__).with_name("minijson.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(a.name.split(".")[0] not in {"json", "ast"} for a in node.names)
        if isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] not in {"json", "ast"}
        if isinstance(node, ast.Name):
            assert node.id not in {"eval", "exec", "__import__"}
