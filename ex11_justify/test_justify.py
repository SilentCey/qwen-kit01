import pytest

from justify import justify


def test_classic():
    text = "This is an example of text justification."
    assert justify(text, 16) == [
        "This    is    an",
        "example  of text",
        "justification.",
    ]


def test_left_gaps_get_more():
    assert justify("aa bb cc dd ee", 12) == [
        "aa  bb cc dd",
        "ee",
    ]
    assert justify("a b c d", 6) == [
        "a  b c",
        "d",
    ]


def test_single_word_line_is_padded():
    assert justify("What must be acknowledgment shall be", 16) == [
        "What   must   be",
        "acknowledgment  ",
        "shall be",
    ]


def test_long_word_split():
    assert justify("abcdefghij kl", 4) == [
        "abcd",
        "efgh",
        "ij  ",
        "kl",
    ]
    assert justify("xx abcdefg", 3) == [
        "xx ",
        "abc",
        "def",
        "g",
    ]


def test_paragraphs_and_whitespace():
    text = "  first para\nstill   first\n\n \t \n\nsecond\n"
    assert justify(text, 11) == [
        "first  para",
        "still first",
        "",
        "second",
    ]


def test_empty_and_exact_fit():
    assert justify("", 10) == []
    assert justify(" \n\n \t", 10) == []
    assert justify("abc def", 7) == ["abc def"]
    assert justify("abc def ghi", 7) == ["abc def", "ghi"]


@pytest.mark.parametrize("width", [0, -2, 1.5, None])
def test_invalid_width(width):
    with pytest.raises(ValueError):
        justify("a", width)


def test_properties_long_text():
    words = []
    state = 3
    for _ in range(2000):
        state = (state * 1103515245 + 12345) % 2**31
        words.append("w" * (1 + state % 13))
        if state % 97 == 0:
            words.append("\n\n")
    text = " ".join(words)
    for width in (1, 5, 12, 40, 80):
        lines = justify(text, width)
        paragraphs = [p for p in "\n".join(lines).split("\n\n")]
        for p in paragraphs:
            plines = p.split("\n")
            for line in plines[:-1]:
                assert len(line) == width, (width, line)
            assert len(plines[-1]) <= width
            assert not plines[-1].endswith(" ")
        rebuilt = "".join(lines).replace(" ", "")
        assert rebuilt == text.replace(" ", "").replace("\n", "")
