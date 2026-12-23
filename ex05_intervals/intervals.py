"""ex05 — voir SPEC.md."""


def _check(interval):
    a, b = interval
    if (not isinstance(a, int) or isinstance(a, bool)
            or not isinstance(b, int) or isinstance(b, bool)):
        raise ValueError(f"bornes entières attendues : {interval!r}")
    if a > b:
        raise ValueError(f"intervalle inversé : {interval!r}")
    return (a, b)


def merge(intervals):
    ivs = sorted(_check(iv) for iv in intervals)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1] + 1:
            if b > out[-1][1]:
                out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def insert(intervals, new):
    a, b = _check(new)
    res = []
    placed = False
    for x, y in intervals:
        if placed:
            res.append((x, y))
        elif y + 1 < a:
            res.append((x, y))
        elif b + 1 < x:
            res.append((a, b))
            res.append((x, y))
            placed = True
        else:  # chevauche ou touche
            if x < a:
                a = x
            if y > b:
                b = y
    if not placed:
        res.append((a, b))
    return res


def subtract(intervals, cut):
    ca, cb = _check(cut)
    res = []
    for a, b in intervals:
        if cb < a or b < ca:
            res.append((a, b))
        else:
            if ca > a:
                res.append((a, ca - 1))
            if cb < b:
                res.append((cb + 1, b))
    return res


def covered(intervals):
    total = 0
    for a, b in merge(intervals):
        total += b - a + 1
    return total
