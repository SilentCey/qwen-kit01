"""ex15 — voir SPEC.md."""

import sys

sys.setrecursionlimit(20000)


class LispError(Exception):
    pass


class _Done:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


class Proc:
    __slots__ = ("name", "params", "body", "env", "func")

    def __init__(self, name=None, params=None, body=None, env=None, func=None):
        self.name = name
        self.params = params
        self.body = body
        self.env = env
        self.func = func

    def __repr__(self):
        return f"#<procedure:{self.name}>"


class Env:
    __slots__ = ("vars", "parent")

    def __init__(self, parent):
        self.vars = {}
        self.parent = parent

    def lookup(self, name):
        e = self
        while e is not None:
            if name in e.vars:
                return e.vars[name]
            e = e.parent
        raise LispError(f"symbole non lié : {name}")

    def find(self, name):
        e = self
        while e is not None:
            if name in e.vars:
                return e.vars
            e = e.parent
        return None


# ---------------------------------------------------------------- lecture

def _tokenize(text):
    tokens = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == ";":
            while i < n and text[i] != "\n":
                i += 1
        elif c in " \t\r\n":
            i += 1
        elif c in "()'":
            tokens.append(c)
            i += 1
        else:
            j = i
            while j < n and text[j] not in " \t\r\n()';":
                j += 1
            tokens.append(text[i:j])
            i = j
    return tokens


def _parse(tokens):
    pos = 0

    def parse_one():
        nonlocal pos
        if pos >= len(tokens):
            raise LispError("expression attendue")
        t = tokens[pos]
        pos += 1
        if t == "(":
            items = []
            while True:
                if pos >= len(tokens):
                    raise LispError("parenthèse non fermée")
                if tokens[pos] == ")":
                    pos += 1
                    return items
                items.append(parse_one())
        if t == ")":
            raise LispError("parenthèse fermante en trop")
        if t == "'":
            return ["quote", parse_one()]
        if t == "#t":
            return True
        if t == "#f":
            return False
        s = t[1:] if t.startswith("-") else t
        if s and all(c in "0123456789" for c in s):
            return int(t)
        return t

    exprs = []
    while pos < len(tokens):
        exprs.append(parse_one())
    if pos < len(tokens):
        raise LispError("contenu en trop")
    return exprs


# ---------------------------------------------------------------- vérité

def _truthy(v):
    return v is not False


# ---------------------------------------------------------------- primitives

def _ints(args, name):
    out = []
    for a in args:
        if not isinstance(a, int) or isinstance(a, bool):
            raise LispError(f"{name} : entier attendu, reçu {a!r}")
        out.append(a)
    return out


def _arity(args, n, name):
    if len(args) != n:
        raise LispError(f"{name} : {n} arguments attendus, {len(args)} reçus")


def _p_add(args):
    return sum(_ints(args, "+"))


def _p_mul(args):
    r = 1
    for a in _ints(args, "*"):
        r *= a
    return r


def _p_sub(args):
    if not args:
        raise LispError("- : au moins 1 argument attendu")
    a = _ints(args, "-")
    if len(a) == 1:
        return -a[0]
    r = a[0]
    for x in a[1:]:
        r -= x
    return r


def _p_cmp(op, name):
    def f(args):
        if len(args) < 2:
            raise LispError(f"{name} : au moins 2 arguments attendus")
        a = _ints(args, name)
        for x, y in zip(a, a[1:]):
            if not op(x, y):
                return False
        return True
    return f


def _p_quotient(args):
    _arity(args, 2, "quotient")
    a, b = _ints(args, "quotient")
    if b == 0:
        raise LispError("division par zéro")
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def _p_remainder(args):
    _arity(args, 2, "remainder")
    a, b = _ints(args, "remainder")
    if b == 0:
        raise LispError("division par zéro")
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return a - q * b


def _p_not(args):
    _arity(args, 1, "not")
    return args[0] is False


def _p_list(args):
    return list(args)


def _p_cons(args):
    _arity(args, 2, "cons")
    if not isinstance(args[1], list):
        raise LispError("cons : le 2e argument doit être une liste")
    return [args[0]] + args[1]


def _p_car(args):
    _arity(args, 1, "car")
    if not isinstance(args[0], list) or not args[0]:
        raise LispError("car : liste non vide attendue")
    return args[0][0]


def _p_cdr(args):
    _arity(args, 1, "cdr")
    if not isinstance(args[0], list) or not args[0]:
        raise LispError("cdr : liste non vide attendue")
    return args[0][1:]


def _p_null(args):
    _arity(args, 1, "null?")
    return isinstance(args[0], list) and args[0] == []


def _p_pair(args):
    _arity(args, 1, "pair?")
    return isinstance(args[0], list) and len(args[0]) > 0


def _p_length(args):
    _arity(args, 1, "length")
    if not isinstance(args[0], list):
        raise LispError("length : liste attendue")
    return len(args[0])


def _p_eq(args):
    _arity(args, 2, "eq?")
    return _eq(args[0], args[1])


def _eq(a, b):
    if a is True or a is False or b is True or b is False:
        return a is b
    if isinstance(a, int) and isinstance(b, int):
        return a == b
    if isinstance(a, str) and isinstance(b, str):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        if not a and not b:
            return True
        return a is b
    if isinstance(a, Proc) and isinstance(b, Proc):
        return a is b
    return False


_PRIMITIVES = {
    "+": Proc(name="+", func=_p_add),
    "*": Proc(name="*", func=_p_mul),
    "-": Proc(name="-", func=_p_sub),
    "quotient": Proc(name="quotient", func=_p_quotient),
    "remainder": Proc(name="remainder", func=_p_remainder),
    "=": Proc(name="=", func=_p_cmp(lambda x, y: x == y, "=")),
    "<": Proc(name="<", func=_p_cmp(lambda x, y: x < y, "<")),
    ">": Proc(name=">", func=_p_cmp(lambda x, y: x > y, ">")),
    "<=": Proc(name="<=", func=_p_cmp(lambda x, y: x <= y, "<=")),
    ">=": Proc(name=">=", func=_p_cmp(lambda x, y: x >= y, ">=")),
    "not": Proc(name="not", func=_p_not),
    "list": Proc(name="list", func=_p_list),
    "cons": Proc(name="cons", func=_p_cons),
    "car": Proc(name="car", func=_p_car),
    "cdr": Proc(name="cdr", func=_p_cdr),
    "null?": Proc(name="null?", func=_p_null),
    "pair?": Proc(name="pair?", func=_p_pair),
    "length": Proc(name="length", func=_p_length),
    "eq?": Proc(name="eq?", func=_p_eq),
}


def _make_global():
    e = Env(None)
    e.vars = dict(_PRIMITIVES)
    return e


_SPECIAL = ("quote", "if", "define", "set!", "lambda", "let", "begin", "cond", "and", "or")


# ---------------------------------------------------------------- évaluation

def _interp(expr, env):
    """Évaluation complète avec trampoline : les positions terminales sont
    des sauts dans la même frame Python (pas de pile consommée)."""
    while True:
        if isinstance(expr, list) and expr and isinstance(expr[0], str) and expr[0] in _SPECIAL:
            res = _tail_step(expr[0], expr[1:], env)
            if isinstance(res, _Done):
                return res.value
            expr, env = res
            continue
        if isinstance(expr, list) and expr:
            # application en position terminale : inline l'appel
            f = _eval_normal(expr[0], env)
            if not isinstance(f, Proc):
                raise LispError("appel de quelque chose qui n'est pas une procédure")
            args = [_eval_normal(a, env) for a in expr[1:]]
            if f.func is not None:
                return f.func(args)
            if len(args) != len(f.params):
                raise LispError(
                    f"attendu {len(f.params)} arguments, {len(args)} reçus")
            env = Env(f.env)
            for p, a in zip(f.params, args):
                env.vars[p] = a
            body = f.body
            for e in body[:-1]:
                _eval_normal(e, env)
            expr = body[-1]
            continue
        if isinstance(expr, str):
            return env.lookup(expr)
        if isinstance(expr, list):
            raise LispError("liste vide : rien à appeler")
        return expr


def _eval_normal(expr, env):
    if isinstance(expr, list):
        if not expr:
            raise LispError("liste vide : rien à appeler")
        head = expr[0]
        if isinstance(head, str) and head in _SPECIAL:
            res = _tail_step(head, expr[1:], env)
            if isinstance(res, _Done):
                return res.value
            return _interp(res[0], res[1])
        f = _eval_normal(head, env)
        if not isinstance(f, Proc):
            raise LispError("appel de quelque chose qui n'est pas une procédure")
        args = [_eval_normal(a, env) for a in expr[1:]]
        if f.func is not None:
            return f.func(args)
        if len(args) != len(f.params):
            raise LispError(
                f"attendu {len(f.params)} arguments, {len(args)} reçus")
        newenv = Env(f.env)
        for p, a in zip(f.params, args):
            newenv.vars[p] = a
        for e in f.body[:-1]:
            _eval_normal(e, newenv)
        return _interp(f.body[-1], newenv)
    if isinstance(expr, str):
        return env.lookup(expr)
    return expr


def _tail_step(name, args, env):
    if name == "quote":
        if len(args) != 1:
            raise LispError("quote : 1 argument attendu")
        return _Done(args[0])
    if name == "if":
        if not 2 <= len(args) <= 3:
            raise LispError("if : 2 ou 3 arguments attendus")
        t = _eval_normal(args[0], env)
        if _truthy(t):
            return (args[1], env)
        if len(args) == 3:
            return (args[2], env)
        return _Done([])
    if name == "define":
        if len(args) == 2 and isinstance(args[0], str):
            env.vars[args[0]] = _eval_normal(args[1], env)
            return _Done(None)
        if (len(args) >= 2 and isinstance(args[0], list) and args[0]
                and all(isinstance(p, str) for p in args[0])):
            fname, params = args[0][0], args[0][1:]
            body = list(args[1:])
            if not body:
                raise LispError("define : corps vide")
            env.vars[fname] = Proc(name=fname, params=params, body=body, env=env)
            return _Done(None)
        raise LispError("define mal formée")
    if name == "set!":
        if len(args) != 2 or not isinstance(args[0], str):
            raise LispError("set! : (set! nom expr) attendu")
        cell = env.find(args[0])
        if cell is None:
            raise LispError(f"symbole non lié : {args[0]}")
        cell[args[0]] = _eval_normal(args[1], env)
        return _Done(None)
    if name == "lambda":
        if (len(args) < 2 or not isinstance(args[0], list)
                or not all(isinstance(p, str) for p in args[0])):
            raise LispError("lambda mal formée")
        body = list(args[1:])
        if not body:
            raise LispError("lambda : corps vide")
        return _Done(Proc(name="<lambda>", params=args[0], body=body, env=env))
    if name == "let":
        if len(args) < 2:
            raise LispError("let mal formé")
        bindings = args[0]
        body = list(args[1:])
        if not (isinstance(bindings, list) and body):
            raise LispError("let mal formé")
        for b in bindings:
            if not (isinstance(b, list) and len(b) == 2 and isinstance(b[0], str)):
                raise LispError("let : liaison mal formée")
        newenv = Env(env)
        for sym, e in bindings:
            newenv.vars[sym] = _eval_normal(e, env)
        for e in body[:-1]:
            _eval_normal(e, newenv)
        return (body[-1], newenv)
    if name == "begin":
        if not args:
            raise LispError("begin : au moins 1 expression attendue")
        for e in args[:-1]:
            _eval_normal(e, env)
        return (args[-1], env)
    if name == "cond":
        if not args:
            raise LispError("cond : au moins 1 clause attendue")
        for clause in args:
            if not (isinstance(clause, list) and clause):
                raise LispError("cond : clause mal formée")
            test = clause[0]
            if not (isinstance(test, str) and test == "else") and not _truthy(
                    _eval_normal(test, env)):
                continue
            body = clause[1:]
            if not body:
                raise LispError("cond : clause sans corps")
            for e in body[:-1]:
                _eval_normal(e, env)
            return (body[-1], env)
        return _Done([])
    if name == "and":
        if not args:
            return _Done(True)
        for e in args[:-1]:
            v = _eval_normal(e, env)
            if not _truthy(v):
                return _Done(v)
        return (args[-1], env)
    if name == "or":
        if not args:
            return _Done(False)
        for e in args[:-1]:
            v = _eval_normal(e, env)
            if _truthy(v):
                return _Done(v)
        return (args[-1], env)
    raise LispError(f"forme inconnue : {name}")


# ---------------------------------------------------------------- interface

def run(source):
    if not isinstance(source, str):
        raise LispError(f"source attendue (str), reçu {type(source).__name__}")
    exprs = _parse(_tokenize(source))
    env = _make_global()
    result = None
    for e in exprs:
        result = _interp(e, env)
    return result


def to_str(value):
    if value is True:
        return "#t"
    if value is False:
        return "#f"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        if not value:
            return "()"
        return "(" + " ".join(to_str(v) for v in value) + ")"
    if isinstance(value, Proc):
        return "#<procedure>"
    return str(value)
