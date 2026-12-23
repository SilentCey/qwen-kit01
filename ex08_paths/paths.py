"""ex08 — voir SPEC.md."""

from collections import deque

_MAX_COST = 9
_DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def shortest_path(grid):
    if not isinstance(grid, list) or not grid:
        raise ValueError("grille vide")
    rows = len(grid)
    cols = len(grid[0])
    if cols == 0:
        raise ValueError("grille vide")
    start = end = None
    cost = [[0] * cols for _ in range(rows)]
    for r, row in enumerate(grid):
        if len(row) != cols:
            raise ValueError("grille non rectangulaire")
        for c, ch in enumerate(row):
            if ch == "S":
                if start is not None:
                    raise ValueError("plusieurs départs")
                start = (r, c)
            elif ch == "E":
                if end is not None:
                    raise ValueError("plusieurs arrivées")
                end = (r, c)
                cost[r][c] = 1
            elif ch == ".":
                cost[r][c] = 1
            elif ch == "#":
                pass
            elif "1" <= ch <= "9":
                cost[r][c] = int(ch)
            else:
                raise ValueError(f"caractère inconnu : {ch!r}")
    if start is None or end is None:
        raise ValueError("départ ou arrivée manquant")

    inf = float("inf")
    dist = [[inf] * cols for _ in range(rows)]
    prev = [[None] * cols for _ in range(rows)]
    buckets = [deque() for _ in range(_MAX_COST + 1)]
    dist[start[0]][start[1]] = 0
    buckets[0].append(start)
    pending = 1
    d = 0
    er, ec = end
    while pending:
        while not buckets[d % (_MAX_COST + 1)]:
            d += 1
        cell = buckets[d % (_MAX_COST + 1)].popleft()
        pending -= 1
        r, c = cell
        if dist[r][c] != d:
            continue
        if (r, c) == end:
            break
        for dr, dc in _DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                nd = d + cost[nr][nc]
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    prev[nr][nc] = (r, c)
                    buckets[nd % (_MAX_COST + 1)].append((nr, nc))
                    pending += 1
    if dist[er][ec] == inf:
        return None
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = prev[cur[0]][cur[1]]
    path.reverse()
    return dist[er][ec], path
