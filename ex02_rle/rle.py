"""ex02 — voir SPEC.md."""


def _is_digit(ch):
    return "0" <= ch <= "9"


def encode(s):
    if not isinstance(s, str):
        raise ValueError(f"attendu str, reçu {s!r}")
    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if _is_digit(ch):
            raise ValueError(f"chiffre interdit dans l'entrée : {ch!r}")
        j = i + 1
        while j < n and s[j] == ch:
            j += 1
        out.append(str(j - i))
        out.append(ch)
        i = j
    return "".join(out)


def decode(s):
    if not isinstance(s, str):
        raise ValueError(f"attendu str, reçu {s!r}")
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not _is_digit(s[i]):
            raise ValueError(f"nombre attendu à l'index {i}")
        if s[i] == "0":
            raise ValueError(f"zéro initial interdit à l'index {i}")
        j = i
        while j < n and _is_digit(s[j]):
            j += 1
        count = int(s[i:j])
        if j >= n:
            raise ValueError("nombre sans caractère associé")
        out.append(s[j] * count)
        i = j + 1
    return "".join(out)
