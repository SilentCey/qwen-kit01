import pytest

from rle import decode, encode


@pytest.mark.parametrize(
    "raw,enc",
    [
        ("", ""),
        ("a", "1a"),
        ("aaabcc", "3a1b2c"),
        ("abc", "1a1b1c"),
        ("  \n\n", "2 2\n"),
        ("ééé", "3é"),
        ("x" * 12, "12x"),
        ("aAa", "1a1A1a"),
        ("\u0663", "1\u0663"),  # chiffre arabe-indien : pas un chiffre ASCII
    ],
)
def test_examples(raw, enc):
    assert encode(raw) == enc
    assert decode(enc) == raw


def test_decode_non_canonical():
    assert decode("2a3a") == "aaaaa"
    assert decode("1000000z") == "z" * 1_000_000


@pytest.mark.parametrize("bad", ["a1", "abc9", "0", "x 2 y"])
def test_encode_rejects_digits(bad):
    with pytest.raises(ValueError):
        encode(bad)


@pytest.mark.parametrize("bad", ["a", "3", "0a", "03a", "12", "3a4", "\u0663a", "-1a", "2ab"])
def test_decode_invalid(bad):
    with pytest.raises(ValueError):
        decode(bad)


def test_roundtrip_pseudo_random():
    alphabet = "ab c\néé_"
    state = 12345
    for _ in range(300):
        chars = []
        for _ in range(state % 40):
            state = (state * 1103515245 + 12345) % 2**31
            chars.append(alphabet[state % len(alphabet)] * (1 + state % 3))
        state = (state * 1103515245 + 12345) % 2**31
        s = "".join(chars)
        assert decode(encode(s)) == s
