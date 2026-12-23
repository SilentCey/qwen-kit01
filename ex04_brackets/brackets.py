"""ex04 — voir SPEC.md."""

_OPENERS = ("(", "[", "{")
_MATCH = {")": "(", "]": "[", "}": "{"}


def check(s):
    if not isinstance(s, str):
        raise ValueError(f"attendu str, reçu {s!r}")
    stack = []  # indices des ouvrantes
    in_str = False
    str_start = -1
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            str_start = i
        elif ch in _OPENERS:
            stack.append(i)
        elif ch in _MATCH:
            if not stack or s[stack[-1]] != _MATCH[ch]:
                return i
            stack.pop()
        i += 1
    if in_str:
        return str_start
    if stack:
        return stack[0]
    return None
