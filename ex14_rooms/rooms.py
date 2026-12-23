"""ex14 — voir SPEC.md."""

import heapq


def _check_meeting(s, e):
    if not isinstance(s, int) or isinstance(s, bool):
        raise ValueError(f"début invalide : {s!r}")
    if not isinstance(e, int) or isinstance(e, bool):
        raise ValueError(f"fin invalide : {e!r}")
    if s >= e:
        raise ValueError(f"réunion invalide : start doit être < end ({s}, {e})")


def assign_rooms(meetings):
    if not isinstance(meetings, (list, tuple)):
        raise ValueError(f"attendu une liste de réunions, reçu {meetings!r}")
    for item in meetings:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError(f"réunion invalide : {item!r}")
        _check_meeting(item[0], item[1])

    n = len(meetings)
    rooms = [0] * n
    if n == 0:
        return rooms

    order = sorted(range(n), key=lambda i: (meetings[i][0], meetings[i][1]))
    heap = []  # (end, room) : salles occupées
    free = []  # salles libérées
    k = 0
    for i in order:
        s, e = meetings[i]
        while heap and heap[0][0] <= s:
            _, r = heapq.heappop(heap)
            free.append(r)
        if free:
            r = free.pop()
        else:
            r = k
            k += 1
        rooms[i] = r
        heapq.heappush(heap, (e, r))
    return rooms


def best_schedule(meetings):
    if not isinstance(meetings, (list, tuple)):
        raise ValueError(f"attendu une liste de réunions, reçu {meetings!r}")
    for item in meetings:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            raise ValueError(f"réunion invalide : {item!r}")
        s, e, v = item
        _check_meeting(s, e)
        if not isinstance(v, int) or isinstance(v, bool):
            raise ValueError(f"valeur invalide : {v!r}")
        if v < 0:
            raise ValueError(f"valeur négative : {v}")

    n = len(meetings)
    if n == 0:
        return (0, [])

    order = sorted(range(n), key=lambda i: (meetings[i][1], meetings[i][0]))
    ends = [meetings[i][1] for i in order]

    import bisect
    # dp[i] = meilleure valeur avec les i premières réunions triées (0..i-1)
    dp = [0] * (n + 1)
    choice = [False] * (n + 1)  # True : la réunion i-1 est prise
    for idx in range(1, n + 1):
        i = order[idx - 1]
        s = meetings[i][0]
        v = meetings[i][2]
        p = bisect.bisect_right(ends, s, 0, idx - 1)  # réunions 0..p-1 compatibles
        skip = dp[idx - 1]
        take = dp[p] + v
        if take >= skip:
            dp[idx] = take
            choice[idx] = True
        else:
            dp[idx] = skip
    total = dp[n]
    chosen = []
    idx = n
    while idx > 0:
        if choice[idx]:
            chosen.append(order[idx - 1])
            i = order[idx - 1]
            p = bisect.bisect_right(ends, meetings[i][0], 0, idx - 1)
            idx = p
        else:
            idx -= 1
    chosen.sort()
    return (total, chosen)
