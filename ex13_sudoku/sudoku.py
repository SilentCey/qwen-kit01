"""ex13 — voir SPEC.md."""

FULL = 0b1111111110  # bits 1..9


def _build_peers():
    peers = []
    for i in range(81):
        r, c = divmod(i, 9)
        b = (r // 3) * 3 + c // 3
        ps = set()
        for p in range(81):
            if p == i:
                continue
            pr, pc = divmod(p, 9)
            pb = (pr // 3) * 3 + pc // 3
            if pr == r or pc == c or pb == b:
                ps.add(p)
        peers.append(sorted(ps))
    return peers


PEERS = _build_peers()


def _assign(cand, board, i, bit):
    """Place the digit ``bit`` on cell ``i``; modify cand/board in place.
    Return False on contradiction (state may be left dirty: the caller
    discards it)."""
    if not (cand[i] & bit):
        return False
    board[i] = bit.bit_length() - 1
    for p in PEERS[i]:
        if board[p] == 0 and (cand[p] & bit):
            cand[p] &= ~bit
            if cand[p] == 0:
                return False
    return True


def _search(cand, board):
    """Backtracking with MRV + propagation of unique candidates.
    cand/board are local to this branch (copies); returns the solved
    string or None."""
    while True:
        # propagate: place every cell left with a single candidate
        placed_any = False
        for i in range(81):
            if board[i] != 0:
                continue
            c = cand[i]
            if c == 0:
                return None
            if c & (c - 1) == 0:
                if not _assign(cand, board, i, c):
                    return None
                placed_any = True
        if not placed_any:
            break
    # MRV: branch on the empty cell with the fewest candidates
    best = -1
    best_count = 10
    best_cand = 0
    for i in range(81):
        if board[i] != 0:
            continue
        c = cand[i]
        if c.bit_count() < best_count:
            best, best_count, best_cand = i, c.bit_count(), c
            if best_count == 1:
                break
    if best < 0:
        return "".join(str(v) for v in board)
    bits = best_cand
    while bits:
        bit = bits & -bits
        bits ^= bit
        nc = cand[:]
        nb = board[:]
        if _assign(nc, nb, best, bit):
            result = _search(nc, nb)
            if result is not None:
                return result
    return None


def solve(puzzle):
    cells = [ch for ch in puzzle if not ch.isspace()]
    if len(cells) != 81:
        raise ValueError(f"attendu 81 cases, reçu {len(cells)}")
    board = [0] * 81
    for i, ch in enumerate(cells):
        if "1" <= ch <= "9":
            board[i] = ord(ch) - 48
        elif ch in ".0":
            pass
        else:
            raise ValueError(f"caractère invalide : {ch!r}")

    rowmask = [0] * 9
    colmask = [0] * 9
    boxmask = [0] * 9
    for i in range(81):
        if board[i]:
            r, c = divmod(i, 9)
            b = (r // 3) * 3 + c // 3
            bit = 1 << board[i]
            if rowmask[r] & bit or colmask[c] & bit or boxmask[b] & bit:
                return None
            rowmask[r] |= bit
            colmask[c] |= bit
            boxmask[b] |= bit
    cand = [0] * 81
    for i in range(81):
        r, c = divmod(i, 9)
        b = (r // 3) * 3 + c // 3
        if board[i]:
            cand[i] = 1 << board[i]
        else:
            cand[i] = FULL & ~(rowmask[r] | colmask[c] | boxmask[b])
            if cand[i] == 0:
                return None

    return _search(cand, board)
