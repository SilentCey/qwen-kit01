"""ex17 — voir SPEC.md. Interdits : re, regex, fnmatch."""


# ------------------------------------------------------------------- parsing

def _parse(pattern):
    i, alts = _parse_alt(pattern, 0, ")")
    if i < len(pattern):
        raise ValueError(f"caractère inattendu : {pattern[i]!r}")
    ch = _choice(alts)
    return ch if isinstance(ch, list) else [ch]


def _choice(alts):
    """Nœud d'alternative, ou liste plate si une seule branche."""
    if len(alts) == 1:
        return alts[0]
    return ("choice", alts)


def _parse_alt(s, i, stop):
    alts = []
    while True:
        i, seq = _parse_seq(s, i, stop)
        alts.append(seq)
        if i < len(s) and s[i] == "|":
            i += 1
            continue
        break
    return i, alts


def _parse_seq(s, i, stop):
    items = []
    while i < len(s) and s[i] not in (stop, "|"):
        i, item = _parse_item(s, i, stop)
        if isinstance(item, list):
            items.extend(item)
        else:
            items.append(item)
    return i, items


def _parse_item(s, i, stop):
    c = s[i]
    if c == "^":
        return i + 1, ("^",)
    if c == "$":
        return i + 1, ("$",)
    i, atom = _parse_atom(s, i, stop)
    if i < len(s) and s[i] in "*+?":
        q = s[i]
        return i + 1, ("q" + q, atom)
    if len(atom) == 1:
        return i, atom[0]
    return i, atom


def _parse_atom(s, i, stop):
    c = s[i]
    if c == "\\":
        if i + 1 >= len(s):
            raise ValueError("barre oblique finale")
        return i + 2, [("lit", s[i + 1])]
    if c == ".":
        return i + 1, [("any",)]
    if c == "(":
        j, alts = _parse_alt(s, i + 1, ")")
        if j >= len(s):
            raise ValueError("parenthèse non fermée")
        ch = _choice(alts)
        return j + 1, ch if isinstance(ch, list) else [ch]
    if c == "[":
        j, node = _parse_class(s, i)
        return j, [node]
    if c in "*+?|()":
        raise ValueError("quantificateur sans rien à quantifier")
    return i + 1, [("lit", c)]


def _parse_class(s, i):
    j = i + 1
    neg = False
    if j < len(s) and s[j] == "^":
        neg = True
        j += 1
    ranges = []
    while True:
        if j >= len(s):
            raise ValueError("classe non fermée")
        if s[j] == "]":
            j += 1
            break
        lo = s[j]
        j += 1
        if j < len(s) and s[j] == "-" and j + 1 < len(s) and s[j + 1] != "]":
            hi = s[j + 1]
            j += 2
            ranges.append((lo, hi))
        else:
            ranges.append((lo, lo))
            if j < len(s) and s[j] == "-":
                ranges.append(("-", "-"))
                j += 1
    if not ranges:
        raise ValueError("classe vide")

    def match(ch):
        ok = any(a <= ch <= b for a, b in ranges)
        return (not ok) if neg else ok

    return j, ("class", match)


# ------------------------------------------------------------------- moteur

def _match(program, pos, text):
    """Première fin de correspondance de program depuis pos (ordre du moteur
    de rétroaction : glouton, alternatives dans l'ordre), ou None."""
    n = len(text)
    stack = []
    pc = 0
    while True:
        if pc >= len(program):
            return pos
        node = program[pc]
        t = node[0]
        if t == "lit":
            if pos < n and text[pos] == node[1]:
                pos += 1
                pc += 1
                continue
        elif t == "any":
            if pos < n and text[pos] != "\n":
                pos += 1
                pc += 1
                continue
        elif t == "class":
            if pos < n and node[1](text[pos]):
                pos += 1
                pc += 1
                continue
        elif t == "^":
            if pos == 0:
                pc += 1
                continue
        elif t == "$":
            if pos == n:
                pc += 1
                continue
        elif t == "choice":
            alts = node[1]
            rest = program[pc + 1:]
            for alt in reversed(alts[1:]):
                stack.append((list(alt) + list(rest), 0, pos))
            program = list(alts[0]) + list(rest)
            pc = 0
            continue
        elif t in ("q*", "q+", "q?"):
            atom, rest = node[1], program[pc + 1:]
            if t == "q+":
                program = list(atom) + [("star", atom, rest, 1, -1)]
            else:  # q* ou q? : le point de départ (0 répétition) est le nœud star
                mx = 1 if t == "q?" else -1
                program = [("star", atom, rest, 0, mx)]
            pc = 0
            continue
        elif t == "star":
            atom, rest, cnt, mx = node[1], node[2], node[3], node[4]
            stack.append((list(rest), 0, pos))
            if cnt < n and (mx < 0 or cnt < mx):
                program = list(atom) + [("star", atom, rest, cnt + 1, mx)]
                pc = 0
                continue
            # fin des répétitions possibles : on passe à l'alternative empilée
        # échec de la branche courante
        if not stack:
            return None
        program, pc, pos = stack.pop()


# ------------------------------------------------------------------- API

def search(pattern, text):
    program = _parse(pattern)
    for s in range(len(text) + 1):
        e = _match(program, s, text)
        if e is not None:
            return (s, e)
    return None


def fullmatch(pattern, text):
    # re.fullmatch : le moteur rétroagit jusqu'à trouver une correspondance qui
    # consomme tout le texte — c'est exactement « program puis $ » depuis 0.
    program = _parse(pattern)
    e = _match(program + [("$",)], 0, text)
    return e is not None
