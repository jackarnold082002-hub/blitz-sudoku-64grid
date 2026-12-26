#!/usr/bin/env python3
"""Sudoku Blitz - batch of standard 9x9 sudokus.

Per puzzle: candidate bitmasks are propagated by naked singles and
hidden singles to a fixpoint; if the grid is not finished, the search
branches on the empty cell with the fewest candidates (MRV), working
on copies so backtracking needs no undo bookkeeping.  Solutions are
cached per batch, so a puzzle repeated in the batch is solved once
(its answer line is still written for every occurrence, in order).
Parsing splits the raw bytes once; no per-character Python-level
string work happens outside the solver's fixed 81-cell loops.
"""
import sys, os, glob


def read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read(), None
    ins = glob.glob('/input/*.in')
    if len(ins) == 1:
        with open(ins[0]) as f:
            data = f.read()
        stem = os.path.splitext(os.path.basename(ins[0]))[0]
        return data, '/output/%s.out' % stem
    return sys.stdin.read(), None


def write_output(text, outpath):
    if outpath:
        os.makedirs('/output', exist_ok=True)
        with open(outpath, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


FULL = 0x1FF
BIT2D = [0] * 512
for _d in range(9):
    BIT2D[1 << _d] = _d + 1

ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]

PEERS = []
for _i in range(81):
    _r, _c = ROW[_i], COL[_i]
    _ps = set()
    for _k in range(9):
        _ps.add(_r * 9 + _k)
        _ps.add(_k * 9 + _c)
    _br, _bc = (_r // 3) * 3, (_c // 3) * 3
    for _dr in range(3):
        for _dc in range(3):
            _ps.add((_br + _dr) * 9 + _bc + _dc)
    _ps.discard(_i)
    PEERS.append(tuple(sorted(_ps)))

UNITS = []
for _r in range(9):
    UNITS.append(tuple(_r * 9 + _k for _k in range(9)))
for _c in range(9):
    UNITS.append(tuple(_k * 9 + _c for _k in range(9)))
for _br in range(0, 9, 3):
    for _bc in range(0, 9, 3):
        UNITS.append(tuple((_br + _dr) * 9 + _bc + _dc
                           for _dr in range(3) for _dc in range(3)))


def _assign(grid, cand, i, bit):
    """Place the digit of `bit` at cell i and strip it from peers.
    Return False on contradiction."""
    grid[i] = 48 + BIT2D[bit]
    cand[i] = 0
    for p in PEERS[i]:
        if grid[p] == 0 and (cand[p] & bit):
            cand[p] ^= bit
            if cand[p] == 0:
                return False
    return True


def _propagate(grid, cand):
    """Apply naked and hidden singles until none fire.
    Return False on contradiction."""
    while True:
        moved = False
        # Naked singles (and dead-cell detection).
        for i in range(81):
            if grid[i] == 0:
                c = cand[i]
                if c == 0:
                    return False
                if c & (c - 1) == 0:
                    if not _assign(grid, cand, i, c):
                        return False
                    moved = True
        if moved:
            continue
        # Hidden singles: a digit with exactly one place in a unit.
        for unit in UNITS:
            present = 0
            for i in unit:
                v = grid[i]
                if v:
                    present |= 1 << (v - 49)
            missing = FULL & ~present
            while missing:
                bit = missing & -missing
                missing ^= bit
                cnt = 0
                last = -1
                for i in unit:
                    if grid[i] == 0 and (cand[i] & bit):
                        cnt += 1
                        last = i
                        if cnt > 1:
                            break
                if cnt == 0:
                    return False
                if cnt == 1:
                    if not _assign(grid, cand, last, bit):
                        return False
                    moved = True
                    break
            if moved:
                break
        if not moved:
            return True


def _search(grid, cand):
    if not _propagate(grid, cand):
        return None
    best = -1
    best_cnt = 10
    best_mask = 0
    for i in range(81):
        if grid[i] == 0:
            cnt = cand[i].bit_count()
            if cnt < best_cnt:
                best_cnt = cnt
                best = i
                best_mask = cand[i]
                if cnt == 2:
                    # Propagation left no cell with 0 or 1 candidates,
                    # so 2 is the best MRV can do: stop scanning.
                    break
    if best < 0:
        return grid
    m = best_mask
    while m:
        bit = m & -m
        m ^= bit
        g2 = bytearray(grid)
        c2 = cand[:]
        if _assign(g2, c2, best, bit):
            r = _search(g2, c2)
            if r is not None:
                return r
    return None


def solve_one(s):
    """s: bytes of length 81, digits '1'-'9', '.'/'0' for empty."""
    grid = bytearray(81)
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    for i in range(81):
        v = s[i]
        if 49 <= v <= 57:
            grid[i] = v
            bit = 1 << (v - 49)
            rows[ROW[i]] |= bit
            cols[COL[i]] |= bit
            boxes[BOX[i]] |= bit
    cand = [0] * 81
    for i in range(81):
        if grid[i] == 0:
            cand[i] = FULL & ~(rows[ROW[i]] | cols[COL[i]] | boxes[BOX[i]])
    solved = _search(grid, cand)
    return bytes(solved).decode()


def main():
    data, outpath = read_input()
    if not data.strip():
        return
    parts = data.encode().split()
    T = int(parts[0])
    puzzles = parts[1:1 + T]
    cache = {}
    out = []
    for p in puzzles:
        sol = cache.get(p)
        if sol is None:
            sol = solve_one(p)
            cache[p] = sol
        out.append(sol)
    write_output('\n'.join(out) + '\n', outpath)


if __name__ == '__main__':
    main()
