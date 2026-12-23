"""ex12 — voir SPEC.md. Interdits : json, ast, eval."""

import sys

sys.setrecursionlimit(30000)

_WS = " \t\n\r"
_DIGITS = "0123456789"
_HEX = "0123456789abcdefABCDEF"
_ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}


class JSONError(ValueError):
    def __init__(self, pos, message="erreur JSON"):
        self.pos = pos
        super().__init__(f"{message} (position {pos})")


class _Parser:
    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def _skip_ws(self):
        s, n = self.s, self.n
        i = self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def _err(self, pos, message):
        return JSONError(pos, message)

    # ---- valeurs ----
    def _parse_value(self):
        self._skip_ws()
        i = self.i
        if i >= self.n:
            raise self._err(i, "fin de texte inattendue")
        ch = self.s[i]
        if ch == "{":
            return self._parse_object()
        if ch == "[":
            return self._parse_array()
        if ch == '"':
            return self._parse_string(i)
        if ch == "t":
            if self.s.startswith("true", i):
                self.i = i + 4
                return True
            raise self._err(i, "littéral invalide")
        if ch == "f":
            if self.s.startswith("false", i):
                self.i = i + 5
                return False
            raise self._err(i, "littéral invalide")
        if ch == "n":
            if self.s.startswith("null", i):
                self.i = i + 4
                return None
            raise self._err(i, "littéral invalide")
        if ch == "-" or ch in _DIGITS:
            return self._parse_number(i)
        raise self._err(i, "caractère inattendu")

    # ---- nombres ----
    def _parse_number(self, start):
        s, n = self.s, self.n
        i = start
        if s[i] == "-":
            i += 1
            if i >= n or s[i] not in _DIGITS:
                raise self._err(i, "nombre invalide")
        if s[i] == "0":
            i += 1
        else:
            while i < n and s[i] in _DIGITS:
                i += 1
        is_float = False
        if i < n and s[i] == ".":
            is_float = True
            i += 1
            if i >= n or s[i] not in _DIGITS:
                raise self._err(i, "nombre invalide")
            while i < n and s[i] in _DIGITS:
                i += 1
        if i < n and s[i] in "eE":
            is_float = True
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            if i >= n or s[i] not in _DIGITS:
                raise self._err(i, "nombre invalide")
            while i < n and s[i] in _DIGITS:
                i += 1
        self.i = i
        text = s[start:i]
        return float(text) if is_float else int(text)

    # ---- chaînes ----
    def _parse_string(self, start):
        s, n = self.s, self.n
        i = start + 1
        out = []
        while True:
            if i >= n:
                raise self._err(i, "chaîne non fermée")
            ch = s[i]
            if ch == '"':
                self.i = i + 1
                return "".join(out)
            if ch == "\\":
                i += 1
                if i >= n:
                    raise self._err(i - 1, "échappement invalide")
                esc = s[i]
                if esc in _ESCAPES:
                    out.append(_ESCAPES[esc])
                    i += 1
                elif esc == "u":
                    hex_start = i + 1
                    if hex_start + 4 > n or any(c not in _HEX for c in s[hex_start:hex_start + 4]):
                        raise self._err(i - 1, "échappement \\u invalide")
                    cp = int(s[hex_start:hex_start + 4], 16)
                    i = hex_start + 4
                    if 0xD800 <= cp <= 0xDBFF:
                        if (i + 6 <= n and s[i] == "\\" and s[i + 1] == "u"
                                and all(c in _HEX for c in s[i + 2:i + 6])):
                            lo = int(s[i + 2:i + 6], 16)
                            if 0xDC00 <= lo <= 0xDFFF:
                                out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)))
                                i += 6
                                continue
                    out.append(chr(cp))
                else:
                    raise self._err(i - 1, "échappement invalide")
            elif ord(ch) < 0x20:
                raise self._err(i, "caractère de contrôle non échappé")
            else:
                out.append(ch)
                i += 1

    # ---- tableaux ----
    def _parse_array(self):
        self.i += 1
        self._skip_ws()
        i = self.i
        if i >= self.n:
            raise self._err(i, "fin de texte inattendue")
        if self.s[i] == "]":
            self.i = i + 1
            return []
        items = []
        while True:
            self.i = i
            items.append(self._parse_value())
            self._skip_ws()
            i = self.i
            if i >= self.n:
                raise self._err(i, "fin de texte inattendue")
            ch = self.s[i]
            if ch == ",":
                self.i = i + 1
                self._skip_ws()
                i = self.i
                if i >= self.n:
                    raise self._err(i, "fin de texte inattendue")
                if self.s[i] == "]":
                    raise self._err(i, "virgule finale interdite")
                continue
            if ch == "]":
                self.i = i + 1
                return items
            raise self._err(i, "élément inattendu")

    # ---- objets ----
    def _parse_object(self):
        self.i += 1
        self._skip_ws()
        i = self.i
        if i >= self.n:
            raise self._err(i, "fin de texte inattendue")
        if self.s[i] == "}":
            self.i = i + 1
            return {}
        obj = {}
        while True:
            self.i = i
            if i >= self.n or self.s[i] != '"':
                raise self._err(i, "clé attendue")
            key = self._parse_string(i)
            self._skip_ws()
            i = self.i
            if i >= self.n or self.s[i] != ":":
                raise self._err(i, "deux-points attendus")
            self.i = i + 1
            obj[key] = self._parse_value()
            self._skip_ws()
            i = self.i
            if i >= self.n:
                raise self._err(i, "fin de texte inattendue")
            ch = self.s[i]
            if ch == ",":
                self.i = i + 1
                self._skip_ws()
                i = self.i
                if i >= self.n:
                    raise self._err(i, "fin de texte inattendue")
                if self.s[i] == "}":
                    raise self._err(i, "virgule finale interdite")
                continue
            if ch == "}":
                self.i = i + 1
                return obj
            raise self._err(i, "élément inattendu")

    def parse(self):
        value = self._parse_value()
        self._skip_ws()
        if self.i < self.n:
            raise self._err(self.i, "contenu résiduel inattendu")
        return value


def loads(s):
    if not isinstance(s, str):
        raise JSONError(0, "attendu str")
    return _Parser(s).parse()
