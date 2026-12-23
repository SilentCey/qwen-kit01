import ast
import pathlib
import random

import pytest

from csvparse import CSVError, parse_csv, write_csv


@pytest.mark.parametrize(
    "text,rows",
    [
        ("", []),
        ("a", [["a"]]),
        ("a\n", [["a"]]),
        ("\n", [[""]]),
        ("a,b\nc,d\n", [["a", "b"], ["c", "d"]]),
        ("a,b\r\nc,d", [["a", "b"], ["c", "d"]]),
        ("a,,\n", [["a", "", ""]]),
        ("a\n\nb\n", [["a"], [""], ["b"]]),
        ('"x,y",z\n', [["x,y", "z"]]),
        ('"he said ""hi"""\n', [['he said "hi"']]),
        ('"multi\nline",2\n', [["multi\nline", "2"]]),
        ('"crlf\r\ninside"\r\n', [["crlf\r\ninside"]]),
        ('""', [[""]]),
        ('"",""\n', [["", ""]]),
        ("a\rb,c\n", [["a\rb", "c"]]),
        ("a\r\n\r\nb", [["a"], [""], ["b"]]),
        (" a , b ", [[" a ", " b "]]),
        ("é,ü\n", [["é", "ü"]]),
    ],
)
def test_parse(text, rows):
    assert parse_csv(text) == rows


def test_other_delimiter():
    assert parse_csv('a;"b;c";d\n', ";") == [["a", "b;c", "d"]]
    assert parse_csv("a\tb", "\t") == [["a", "b"]]
    assert write_csv([["a;b", "c"]], ";") == '"a;b";c\n'


@pytest.mark.parametrize(
    "text,line",
    [
        ('a"b\n', 1),
        ('x\ny,a"b', 2),
        ('"abc', 1),
        ('ok\n"never\nclosed\n', 2),
        ('"a"b\n', 1),
        ('"multi\nline"x,1\n', 2),
        ('a,b\n"c""d" ,e\n', 2),
    ],
)
def test_errors(text, line):
    with pytest.raises(CSVError) as info:
        parse_csv(text)
    assert info.value.line == line
    assert isinstance(info.value, ValueError)


@pytest.mark.parametrize("delimiter", ["", ";;", '"', "\n", "\r"])
def test_bad_delimiter(delimiter):
    with pytest.raises(ValueError):
        parse_csv("a", delimiter)
    with pytest.raises(ValueError):
        write_csv([["a"]], delimiter)


def test_write():
    assert write_csv([]) == ""
    assert write_csv([["a", "b"], ["c"]]) == "a,b\nc\n"
    assert write_csv([['q"uote', "com,ma", "new\nline", "cr\r", " sp "]]) == '"q""uote","com,ma","new\nline","cr\r", sp \n'
    assert write_csv([[""]]) == "\n"
    with pytest.raises(ValueError):
        write_csv([["a"], []])


def test_roundtrip_random():
    rng = random.Random(11)
    alphabet = ['a', 'b', ' ', ',', '"', '\n', '\r', ';', 'é', '']
    for _ in range(1500):
        delimiter = rng.choice([",", ";", "\t"])
        rows = [
            ["".join(rng.choice(alphabet) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(1, 4))]
            for _ in range(rng.randint(0, 5))
        ]
        assert parse_csv(write_csv(rows, delimiter), delimiter) == rows, rows


def test_no_csv_module():
    tree = ast.parse(pathlib.Path(__file__).with_name("csvparse.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(a.name.split(".")[0] != "csv" for a in node.names)
        if isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] != "csv"
