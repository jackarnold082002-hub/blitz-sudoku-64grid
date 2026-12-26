#!/usr/bin/env python3
"""Sudoku Blitz - batch of standard 9x9 sudokus, bitmask MRV backtracking."""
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
POP = [bin(i).count('1') for i in range(512)]
BIT2D = [0] * 512
for d in range(9):
    BIT2D[1 << d] = d + 1


def solve_one(s):
    grid = [0] * 81
    rows = [0] * 9; cols = [0] * 9; boxes = [0] * 9
    empties = []
    for i, ch in enumerate(s[:81]):
        if ch in '123456789':
            v = ord(ch) - 49
            grid[i] = v + 1
            bit = 1 << v
            r, c = divmod(i, 9); b = (r // 3) * 3 + c // 3
            rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
        else:
            empties.append(i)

    sys.setrecursionlimit(10000)
    def bt():
        if not empties:
            return True
        # MRV: pick empty with fewest candidates
        best_i = -1; best_mask = 0; best_cnt = 10
        for idx, i in enumerate(empties):
            r, c = divmod(i, 9); b = (r // 3) * 3 + c // 3
            mask = FULL & ~(rows[r] | cols[c] | boxes[b])
            cnt = POP[mask]
            if cnt == 0:
                return False
            if cnt < best_cnt:
                best_cnt = cnt; best_i = idx; best_mask = mask
                if cnt == 1:
                    break
        i = empties.pop(best_i)
        r, c = divmod(i, 9); b = (r // 3) * 3 + c // 3
        mask = best_mask
        while mask:
            bit = mask & -mask
            mask ^= bit
            rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
            grid[i] = BIT2D[bit]
            if bt():
                return True
            rows[r] ^= bit; cols[c] ^= bit; boxes[b] ^= bit
            grid[i] = 0
        empties.insert(best_i, i)
        return False
    bt()
    return ''.join(str(v) for v in grid)


def main():
    data, outpath = read_input()
    lines = [ln.strip() for ln in data.strip().splitlines() if ln.strip() != '']
    if not lines:
        return
    T = int(lines[0])
    puzzles = lines[1:1 + T]
    out = [solve_one(p) for p in puzzles]
    write_output('\n'.join(out) + '\n', outpath)


if __name__ == '__main__':
    main()
