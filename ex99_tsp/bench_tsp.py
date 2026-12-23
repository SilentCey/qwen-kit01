"""Score de ex99 : longueur du tour sur une instance fixe. Lancé par tools/try.py ex99."""

import math
import sys
import time
from pathlib import Path

N_POINTS = 2000
TIME_LIMIT = 20.0
GRACE = 2.0


def instance():
    state, points = 20261223, []
    for _ in range(N_POINTS):
        state = (state * 1103515245 + 12345) % 2**31
        x = state % 1_000_000
        state = (state * 1103515245 + 12345) % 2**31
        points.append((x, state % 1_000_000))
    return points


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tsp import solve

    points = instance()
    t0 = time.perf_counter()
    tour = solve(list(points), TIME_LIMIT)
    elapsed = time.perf_counter() - t0
    print(f"TIME {elapsed:.2f}")
    if elapsed > TIME_LIMIT + GRACE:
        print(f"TIMEOUT : {elapsed:.1f} s pour une limite de {TIME_LIMIT:.0f} s")
        return 1
    if not isinstance(tour, list) or sorted(tour) != list(range(N_POINTS)):
        print("INVALID : le résultat n'est pas une permutation de range(n)")
        return 1
    length = sum(math.dist(points[tour[i - 1]], points[tour[i]]) for i in range(N_POINTS))
    print(f"SCORE {length:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
