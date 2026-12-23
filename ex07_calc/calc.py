"""ex07 — voir SPEC.md. Interdits : eval, exec, compile, ast."""


class CalcError(ValueError):
    def __init__(self, pos, message="erreur de syntaxe"):
        self.pos = pos
        super().__init__(f"{message} (position {pos})")


_WS = " \t"
_DIGITS = "0123456789"


class _Parser:
    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.i = 0

    def _skip_ws(self):
        while self.i < self.n and self.text[self.i] in _WS:
            self.i += 1

    def _peek(self):
        return self.text[self.i] if self.i < self.n else ""

    def _parse_number(self):
        start = self.i
        s = self.text
        n = self.n
        i = self.i
        if s[i] == ".":
            if i + 1 >= n or s[i + 1] not in _DIGITS:
                raise CalcError(i)
            i += 1
            while i < n and s[i] in _DIGITS:
                i += 1
            # forme "5." interdite ici ; "5." parsé via le branchement digits d'abord
            self.i = i
            return float(s[start:i])
        while i < n and s[i] in _DIGITS:
            i += 1
        if i < n and s[i] == ".":
            if i + 1 < n and s[i + 1] in _DIGITS:
                i += 1
                while i < n and s[i] in _DIGITS:
                    i += 1
                self.i = i
                return float(s[start:i])
            if i + 1 >= n:
                # "5." en fin de texte
                self.i = i + 1
                return float(s[start:i + 1])
            # "5.x" : nombre "5." puis x inattendu plus haut
            self.i = i + 1
            return float(s[start:i + 1])
        self.i = i
        return int(s[start:i])

    def _parse_atom(self):
        self._skip_ws()
        if self.i >= self.n:
            raise CalcError(self.n, "fin de texte inattendue")
        ch = self.text[self.i]
        if ch == "(":
            self.i += 1
            value = self._parse_expr()
            self._skip_ws()
            if self.i >= self.n or self.text[self.i] != ")":
                raise CalcError(self.n if self.i >= self.n else self.i)
            self.i += 1
            return value
        if ch in _DIGITS or ch == ".":
            return self._parse_number()
        raise CalcError(self.i, "caractère invalide")

    def _parse_power(self):
        base = self._parse_atom()
        self._skip_ws()
        if self.i + 1 < self.n and self.text[self.i] == "*" and self.text[self.i + 1] == "*":
            self.i += 2
            exponent = self._parse_unary()  # ** est associatif à droite, exponent = u_expr
            return base ** exponent
        return base

    def _parse_unary(self):
        self._skip_ws()
        if self.i < self.n and self.text[self.i] in "+-":
            sign = self.text[self.i]
            self.i += 1
            value = self._parse_unary()
            return value if sign == "+" else -value
        return self._parse_power()

    def _parse_term(self):
        value = self._parse_unary()
        while True:
            self._skip_ws()
            if self.i >= self.n:
                break
            ch = self.text[self.i]
            if ch == "/" and self.i + 1 < self.n and self.text[self.i + 1] == "/":
                self.i += 2
                value = value // self._parse_unary()
            elif ch == "/" :
                self.i += 1
                value = value / self._parse_unary()
            elif ch == "*" and not (self.i + 1 < self.n and self.text[self.i + 1] == "*"):
                self.i += 1
                value = value * self._parse_unary()
            elif ch == "%":
                self.i += 1
                value = value % self._parse_unary()
            else:
                break
        return value

    def _parse_expr(self):
        value = self._parse_term()
        while True:
            self._skip_ws()
            if self.i >= self.n:
                break
            ch = self.text[self.i]
            if ch in "+-":
                self.i += 1
                value = value + self._parse_term() if ch == "+" else value - self._parse_term()
            else:
                break
        return value

    def parse(self):
        value = self._parse_expr()
        self._skip_ws()
        if self.i < self.n:
            raise CalcError(self.i, "élément inattendu")
        return value


def evaluate(expr):
    if not isinstance(expr, str):
        raise CalcError(0, "attendu str")
    return _Parser(expr).parse()
