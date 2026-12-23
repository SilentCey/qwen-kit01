"""ex03 — voir SPEC.md."""

_APOSTROPHES = ("'", "\u2019")


def top_words(text, k):
    if not isinstance(text, str):
        raise ValueError(f"attendu str, reçu {text!r}")
    if k <= 0:
        return []
    counts = {}
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if not ch.isalpha():
            i += 1
            continue
        word = ch
        i += 1
        while i < n:
            cj = text[i]
            if cj.isalpha():
                word += cj
                i += 1
            elif cj in _APOSTROPHES and i + 1 < n and text[i + 1].isalpha():
                word += "'" + text[i + 1]
                i += 2
            else:
                break
        w = word.lower()
        counts[w] = counts.get(w, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:k]
