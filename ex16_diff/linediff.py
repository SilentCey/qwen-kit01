"""ex16 — voir SPEC.md. Interdit : le module difflib."""

from array import array


def diff(a, b):
    n, m = len(a), len(b)
    if n == 0 and m == 0:
        return []

    o = n + m
    size = 2 * o + 1
    v = [0] * size
    trace = []  # trace[d] : valeurs de v après l'itération d, k = -d..d pas 2
    found = None

    for d in range(0, n + m + 1):
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v[k - 1 + o] < v[k + 1 + o]):
                x = v[k + 1 + o]
            else:
                x = v[k - 1 + o] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            v[k + o] = x
            if x >= n and y >= m:
                found = d
                break
        trace.append(array("i", (v[k + o] for k in range(-d, d + 1, 2))))
        if found is not None:
            break

    # reconstitution en remontant de (n, m) vers (0, 0)
    x, y = n, m
    groups = []  # [opération de l'étape, lignes de la serpent] par d décroissant
    for d in range(found, 0, -1):
        tp = trace[d - 1]  # valeurs à la fin de l'itération d-1
        k = x - y
        idx = (k + d) // 2  # tp[idx-1] = v[k-1], tp[idx] = v[k+1]
        xe = x
        if k == -d or (k != d and tp[idx - 1] < tp[idx]):
            # étape vers le bas depuis la diagonale k+1 : insertion b[my-1]
            mx = tp[idx]
            my = mx - k
            x, y = mx, my - 1
            op = ("+", b[my - 1])
        else:
            # étape vers la droite depuis la diagonale k-1 : suppression a[mx-1]
            mx = tp[idx - 1] + 1
            my = mx - k
            x, y = mx - 1, my
            op = ("-", a[mx - 1])
        groups.append((op, [(" ", a[i]) for i in range(mx, xe)]))
    ops = [(" ", a[i]) for i in range(x)]  # x == y : serpent de la d=0
    for op, snake in reversed(groups):
        ops.append(op)
        ops.extend(snake)
    return ops
