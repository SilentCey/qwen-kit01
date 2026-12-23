"""ex99 — voir SPEC.md. stdlib uniquement."""

import math
import time
from array import array


def solve(points, time_limit):
    n = len(points)
    if n <= 2:
        return list(range(n))
    t0 = time.perf_counter()
    deadline = t0 + max(time_limit, 0.05) - 0.25
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if n * n <= 5_500_000 or time_limit >= 8.0:
        return _solve_matrix(xs, ys, n, deadline)
    return _guillotine(xs, ys, n)


# ------------------------------------------------------------- matrice + LS

def _build_matrix(xs, ys, n):
    E = [None] * n
    for i in range(n):
        row = array("d", [0.0]) * n
        xi, yi = xs[i], ys[i]
        for j in range(i):
            row[j] = E[j][i]
        for j in range(i + 1, n):
            dx = xi - xs[j]
            dy = yi - ys[j]
            row[j] = math.sqrt(dx * dx + dy * dy)
        E[i] = row
    return E


def _nn_start(E, n, start):
    unvis = set(range(n))
    unvis.discard(start)
    tour = [start]
    row = E[start]
    while unvis:
        best = min(unvis, key=row.__getitem__)
        tour.append(best)
        unvis.remove(best)
        row = E[best]
    return tour


def _tour_len(t, E, n):
    return sum(E[t[i - 1]][t[i]] for i in range(n))


def _nearest_neighbor(E, n, deadline):
    best_tour = None
    best_L = float("inf")
    seen = set()
    big = n >= 1000
    for k in range(8):
        s = int(k * n / 8)
        if s in seen:
            continue
        seen.add(s)
        if big and k and time.perf_counter() > deadline - 11:
            break
        tour = _nn_start(E, n, s)
        L = _tour_len(tour, E, n)
        if L < best_L:
            best_L = L
            best_tour = tour
    if best_tour is None:
        best_tour = _nn_start(E, n, 0)
    return best_tour


def _pass_2opt(t, E, n, dl):
    improved = False
    for i in range(1, n - 1):
        if (i & 127) == 0 and time.perf_counter() > dl:
            break
        a = t[i - 1]
        Ea = E[a]
        cur = t[i]
        Ecur = E[cur]
        e_cur = Ea[cur]
        for j in range(i + 1, n):
            c = t[j]
            Ec = E[c]
            d = t[j + 1] if j + 1 < n else t[0]
            if Ea[c] + Ecur[d] < e_cur + Ec[d]:
                if j + 1 < n:
                    t[i:j + 1] = t[i:j + 1][::-1]
                else:
                    t[i:] = t[i:][::-1]
                cur = c
                Ecur = Ec
                e_cur = Ea[c]
                improved = True
    return improved


def _pass_oropt1(t, E, n, dl):
    found = False
    for i in range(1, n - 1):
        if (i & 127) == 0 and time.perf_counter() > dl:
            break
        a = t[i - 1]
        b = t[i]
        c = t[i + 1]
        Ea = E[a]
        Eb = E[b]
        base = Ea[c] - Ea[b] - Eb[c]
        moved = False
        for j in range(i + 1, n):
            p = t[j]
            q = t[j + 1] if j + 1 < n else t[0]
            Ep = E[p]
            if base + Eb[p] + Eb[q] - Ep[q] < 0:
                t.pop(i)
                j -= 1
                t.insert(j + 1, b)
                moved = True
                break
        if not moved:
            for j in range(0, i - 1):
                p = t[j]
                q = t[j + 1]
                Ep = E[p]
                if base + Eb[p] + Eb[q] - Ep[q] < 0:
                    t.pop(i)
                    t.insert(j + 1, b)
                    moved = True
                    break
        if moved:
            found = True
    return found


def _pass_oropt2(t, E, n, dl):
    found = False
    for i in range(1, n - 2):
        if (i & 127) == 0 and time.perf_counter() > dl:
            break
        a = t[i - 1]
        b1 = t[i]
        b2 = t[i + 1]
        c = t[i + 2]
        Ea = E[a]
        E1 = E[b1]
        E2 = E[b2]
        base = Ea[c] - Ea[b1] - E2[c]
        moved = False
        for j in range(i + 2, n):
            p = t[j]
            q = t[j + 1] if j + 1 < n else t[0]
            Ep = E[p]
            pq = Ep[q]
            if base + Ep[b2] + E1[q] - pq < 0:
                del t[i:i + 2]
                j -= 2
                t.insert(j + 1, b2)
                t.insert(j + 2, b1)
                moved = True
                break
            if base + Ep[b1] + E2[q] - pq < 0:
                del t[i:i + 2]
                j -= 2
                t.insert(j + 1, b1)
                t.insert(j + 2, b2)
                moved = True
                break
        if not moved:
            for j in range(0, i - 1):
                p = t[j]
                q = t[j + 1]
                Ep = E[p]
                pq = Ep[q]
                if base + Ep[b2] + E1[q] - pq < 0:
                    del t[i:i + 2]
                    t.insert(j + 1, b2)
                    t.insert(j + 2, b1)
                    moved = True
                    break
                if base + Ep[b1] + E2[q] - pq < 0:
                    del t[i:i + 2]
                    t.insert(j + 1, b1)
                    t.insert(j + 2, b2)
                    moved = True
                    break
        if moved:
            found = True
    return found


def _pass_oropt3(t, E, n, dl):
    found = False
    for i in range(1, n - 3):
        if (i & 127) == 0 and time.perf_counter() > dl:
            break
        a = t[i - 1]
        b1 = t[i]
        b2 = t[i + 1]
        b3 = t[i + 2]
        c = t[i + 3]
        Ea = E[a]
        E1 = E[b1]
        E2 = E[b2]
        E3 = E[b3]
        base = Ea[c] - Ea[b1] - E3[c]
        d13 = E1[b3]
        d12 = E1[b2]
        d23 = E2[b3]
        moved = False
        for j in range(i + 3, n):
            p = t[j]
            q = t[j + 1] if j + 1 < n else t[0]
            Ep = E[p]
            pq = Ep[q]
            if base + Ep[b1] + E3[q] - pq < 0:
                del t[i:i + 3]
                j -= 3
                t.insert(j + 1, b1)
                t.insert(j + 2, b2)
                t.insert(j + 3, b3)
                moved = True
                break
            if base + Ep[b3] + E1[q] - pq < 0:
                del t[i:i + 3]
                j -= 3
                t.insert(j + 1, b3)
                t.insert(j + 2, b2)
                t.insert(j + 3, b1)
                moved = True
                break
            if base + Ep[b1] + d13 + E2[q] - pq - d12 < 0:
                del t[i:i + 3]
                j -= 3
                t.insert(j + 1, b1)
                t.insert(j + 2, b3)
                t.insert(j + 3, b2)
                moved = True
                break
            if base + Ep[b2] + d13 + E3[q] - pq - d23 < 0:
                del t[i:i + 3]
                j -= 3
                t.insert(j + 1, b2)
                t.insert(j + 2, b1)
                t.insert(j + 3, b3)
                moved = True
                break
        if not moved:
            for j in range(0, i - 1):
                p = t[j]
                q = t[j + 1]
                Ep = E[p]
                pq = Ep[q]
                if base + Ep[b1] + E3[q] - pq < 0:
                    del t[i:i + 3]
                    t.insert(j + 1, b1)
                    t.insert(j + 2, b2)
                    t.insert(j + 3, b3)
                    moved = True
                    break
                if base + Ep[b3] + E1[q] - pq < 0:
                    del t[i:i + 3]
                    t.insert(j + 1, b3)
                    t.insert(j + 2, b2)
                    t.insert(j + 3, b1)
                    moved = True
                    break
                if base + Ep[b1] + d13 + E2[q] - pq - d12 < 0:
                    del t[i:i + 3]
                    t.insert(j + 1, b1)
                    t.insert(j + 2, b3)
                    t.insert(j + 3, b2)
                    moved = True
                    break
                if base + Ep[b2] + d13 + E3[q] - pq - d23 < 0:
                    del t[i:i + 3]
                    t.insert(j + 1, b2)
                    t.insert(j + 2, b1)
                    t.insert(j + 3, b3)
                    moved = True
                    break
        if moved:
            found = True
    return found


def _double_bridge(t, E, n, dl):
    state = 987654321
    mod = 1 << 31

    def rnd():
        nonlocal state
        state = (state * 1103515245 + 12345) % mod
        return state

    while time.perf_counter() < dl:
        a = rnd() % (n - 2) + 1
        b = rnd() % (n - 2) + 1
        c = rnd() % (n - 2) + 1
        if a > b:
            a, b = b, a
        if b > c:
            b, c = c, b
        if a > b:
            a, b = b, a
        if a >= b or b >= c:
            continue
        ta, ta1 = t[a], t[a + 1]
        tb, tb1 = t[b], t[b + 1]
        tc, tc1 = t[c], t[c + 1]
        if E[ta][tb1] + E[tc][ta1] + E[tb][tc1] < E[ta][ta1] + E[tb][tb1] + E[tc][tc1]:
            t[:] = t[:a + 1] + t[b + 1:c + 1] + t[a + 1:b + 1] + t[c + 1:]


def _solve_matrix(xs, ys, n, deadline):
    E = _build_matrix(xs, ys, n)
    if time.perf_counter() > deadline:
        return list(range(n))
    tour = _nearest_neighbor(E, n, deadline)
    # 2-opt jusqu'à convergence (passe presque stérile → on passe aux or-opt)
    while _pass_2opt(tour, E, n, deadline):
        if time.perf_counter() > deadline:
            return tour
    # or-opt 1/2 alternés jusqu'à convergence conjointe, or-opt 3 en fin de cycle
    while True:
        if _pass_oropt1(tour, E, n, deadline):
            continue
        if time.perf_counter() > deadline:
            return tour
        if _pass_oropt2(tour, E, n, deadline):
            _pass_2opt(tour, E, n, deadline)
            if time.perf_counter() > deadline:
                return tour
            continue
        if time.perf_counter() > deadline:
            return tour
        _pass_oropt3(tour, E, n, deadline)
        _pass_2opt(tour, E, n, deadline)
        if time.perf_counter() > deadline:
            return tour
        break
    _pass_oropt1(tour, E, n, deadline)
    if time.perf_counter() < deadline:
        _double_bridge(tour, E, n, deadline)
    return tour


# ------------------------------------------------------------- guillotine

def _guillotine(xs, ys, n):
    return _g(xs, ys, list(range(n)))


def _g(xs, ys, idx):
    m = len(idx)
    if m <= 2:
        return idx
    half = m // 2
    sx = sorted(idx, key=lambda i: xs[i])
    sy = sorted(idx, key=lambda i: ys[i])
    if xs[sx[-1]] - xs[sx[0]] >= ys[sy[-1]] - ys[sy[0]]:
        left, right = sx[:half], sx[half:]
    else:
        left, right = sy[:half], sy[half:]
    tl = _g(xs, ys, left)
    tr = _g(xs, ys, right)
    a, b = tl[0], tl[-1]
    c, d = tr[0], tr[-1]

    def d2(i, j):
        dx = xs[i] - xs[j]
        dy = ys[i] - ys[j]
        return dx * dx + dy * dy

    if d2(b, c) + d2(a, d) <= d2(b, d) + d2(a, c):
        return tl + tr
    return tl + tr[::-1]
