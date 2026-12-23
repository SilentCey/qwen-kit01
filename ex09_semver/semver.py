"""ex09 — voir SPEC.md."""

import re

_NUM = r"(?:0|[1-9]\d*)"
_NUM_C = r"(0|[1-9]\d*)"
_PR_ID = r"[0-9A-Za-z-]+"
_BUILD_ID = r"[0-9A-Za-z-]+"

_VER_RE = re.compile(
    rf"^{_NUM_C}\.{_NUM_C}\.{_NUM_C}"
    rf"(?:-({_PR_ID}(?:\.{_PR_ID})*))?"
    rf"(?:\+({_BUILD_ID}(?:\.{_BUILD_ID})*))?$"
)

_COMP = r"(?:x|X|\*|0|[1-9]\d*)"
_WILDCARD = ("x", "X", "*")

_PARTIAL_RE = re.compile(
    rf"^({_COMP})(?:\.({_COMP}))?(?:\.({_COMP}))?"
    rf"(?:-({_PR_ID}(?:\.{_PR_ID})*))?"
    rf"(?:\+({_BUILD_ID}(?:\.{_BUILD_ID})*))?$"
)


def _check_no_leading_zero(idents, which):
    for ident in idents:
        if ident.isdigit() and len(ident) > 1 and ident[0] == "0":
            raise ValueError(f"zéro initial interdit ({which}) : {ident!r}")


def _split_prerelease(raw):
    idents = raw.split(".")
    _check_no_leading_zero(idents, "prerelease")
    return tuple(int(x) if x.isdigit() else x for x in idents)


def parse(s):
    if not isinstance(s, str):
        raise ValueError(f"attendu str, reçu {s!r}")
    m = _VER_RE.match(s)
    if not m:
        raise ValueError(f"version invalide : {s!r}")
    pre = ()
    if m.group(4) is not None:
        pre = _split_prerelease(m.group(4))
    build = ()
    if m.group(5) is not None:
        build = tuple(m.group(5).split("."))
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pre, build)


def _cmp_prerelease(p1, p2):
    if not p1 and not p2:
        return 0
    if not p1:
        return 1
    if not p2:
        return -1
    for x, y in zip(p1, p2):
        if x == y:
            continue
        x_num = isinstance(x, int)
        y_num = isinstance(y, int)
        if x_num and y_num:
            return -1 if x < y else 1
        if x_num:
            return -1
        if y_num:
            return 1
        return -1 if x < y else 1
    if len(p1) != len(p2):
        return -1 if len(p1) < len(p2) else 1
    return 0


def compare(a, b):
    va = parse(a) if isinstance(a, str) else a
    vb = parse(b) if isinstance(b, str) else b
    for x, y in zip(va[:3], vb[:3]):
        if x != y:
            return -1 if x < y else 1
    return _cmp_prerelease(va[3], vb[3])


def _satisfies_bounded(version, bounds):
    for op, bound in bounds:
        c = compare(version, bound)
        if op == ">=" and c < 0:
            return False
        if op == ">" and c <= 0:
            return False
        if op == "<=" and c > 0:
            return False
        if op == "<" and c >= 0:
            return False
        if op == "=" and c != 0:
            return False
    return True


def _is_full_version(s):
    return _VER_RE.match(s) is not None


def _parse_comparator(tok):
    """Renvoie une fonction version_parsée -> bool."""
    if tok in ("*", "x", "X"):
        return lambda v: True

    op = None
    rest = tok
    if tok[:2] in (">=", "<="):
        op, rest = tok[:2], tok[2:]
    elif tok[:1] in (">", "<", "="):
        op, rest = tok[0], tok[1:]
    if op is None and rest[:1] in ("~", "^"):
        op, rest = rest[0], rest[1:]

    m = _PARTIAL_RE.match(rest)
    if not m:
        raise ValueError(f"comparateur invalide : {tok!r}")
    n0, n1, n2 = m.group(1), m.group(2), m.group(3)
    pre, build = m.group(4), m.group(5)
    has_wildcard = any(g in _WILDCARD for g in (n0, n1, n2) if g is not None)

    if op in (">", "<", ">=", "<=", "="):
        if n0 is None or n1 is None or n2 is None or has_wildcard:
            raise ValueError(f"version complète requise : {tok!r}")
        bound = f"{n0}.{n1}.{n2}"
        if pre is not None:
            bound += "-" + pre
        if build is not None:
            bound += "+" + build
        if op == "=":
            return lambda v: compare(v, bound) == 0
        return lambda v: _satisfies_bounded(v, [(op, bound)])

    if op is None:
        if n2 is not None and not has_wildcard:
            bound = f"{n0}.{n1}.{n2}"
            if pre is not None:
                bound += "-" + pre
            if build is not None:
                bound += "+" + build
            return lambda v: compare(v, bound) == 0
        # joker : 1 / 1.x / 1.* / 1.2 / 1.2.x / 1.2.*
        if n0 in _WILDCARD:
            return lambda v: True
        if n1 in _WILDCARD or n1 is None:
            lower = f"{n0}.0.0"
            upper = f"{int(n0) + 1}.0.0"
        else:
            lower = f"{n0}.{n1}.0"
            upper = f"{n0}.{int(n1) + 1}.0"
        return lambda v: _satisfies_bounded(v, [(">=", lower), ("<", upper)])

    # ~ ou ^ : pas de joker, prerelease seulement sur version complète
    if has_wildcard:
        raise ValueError(f"joker interdit avec {op} : {tok!r}")
    if pre is not None and n2 is None:
        raise ValueError(f"prerelease sur version complète requise : {tok!r}")
    base = f"{n0}.{n1 if n1 is not None else '0'}.{n2 if n2 is not None else '0'}"
    if pre is not None:
        base += "-" + pre
    if build is not None:
        base += "+" + build
    if op == "~":
        if n1 is not None:
            upper = f"{n0}.{int(n1) + 1}.0"
        else:
            upper = f"{int(n0) + 1}.0.0"
    else:  # ^
        if n1 is None:
            upper = f"{int(n0) + 1}.0.0"
        elif int(n0) > 0:
            upper = f"{int(n0) + 1}.0.0"
        elif n2 is None:
            upper = f"0.{int(n1) + 1}.0"
        elif int(n1) > 0:
            upper = f"0.{int(n1) + 1}.0"
        else:
            upper = f"0.0.{int(n2) + 1}"
    return lambda v: _satisfies_bounded(v, [(">=", base), ("<", upper)])


def _parse_set(tokens):
    """Un ensemble (pas de ||). Renvoie une fonction version -> bool."""
    if not tokens:
        return lambda v: True
    if len(tokens) == 3 and tokens[1] == "-":
        a, b = tokens[0], tokens[2]
        if not _is_full_version(a) or not _is_full_version(b):
            raise ValueError(f"plage à tiret invalide : {a} - {b}")
        return lambda v: _satisfies_bounded(v, [(">=", a), ("<=", b)])
    fns = []
    for tok in tokens:
        fns.append(_parse_comparator(tok))
    return lambda v: all(f(v) for f in fns)


def satisfies(version, rng):
    v = parse(version)
    if not isinstance(rng, str):
        raise ValueError(f"plage invalide : {rng!r}")
    for chunk in rng.split("||"):
        tokens = chunk.split()
        fn = _parse_set(tokens)
        if fn(v):
            return True
    return False
