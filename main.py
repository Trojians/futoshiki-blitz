"""Futoshiki Blitz: fastest exact inequality-grid solver, Python 3.13,
standard library only.

Reads one batch from <input>/<id>.in (the only file in <input>) and
writes the solved grids to <output>/<id>.out, where <input> and
<output> are MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the harness
sets them and /input / /output otherwise.  Standard input is closed
and standard output is not read, so this program does file I/O only;
it fails loudly (exit 2) when no batch file is mounted instead of
blocking on stdin.

Method.  Each cell keeps its possible values as a bitmask (bit v-1
for value v).  Domains start from the givens' row/column masks, then
a work queue propagates to a fixed point:

- a cell with one value left removes that value from its row and
  column peers;
- each inequality a < b trims a below b's largest possible value
  and b above a's smallest possible value, so bounds travel through
  empty cells along inequality chains (this is arc consistency for
  the inequality, not just a check against filled cells);
- whenever a row or column changed, a bit-parallel scan of that
  unit finds hidden singles -- values that fit in only one cell of
  the unit (once & ~twice over the unit's domains) -- and assigns
  them, which feeds the queue again.  A value missing from a unit
  is a contradiction.

If propagation leaves open cells, search branches on the cell with
the fewest values left (ties broken by inequality degree), trying
first the value that the fewest row/column peers still contain --
the value the rest of the grid is least able to take, which in
practice is usually the solution's.  Domains are copied per branch
(at most 64 small ints).  Every puzzle has exactly one solution, so
the first complete grid found is the answer; the search is exact
and deterministic, with no randomness and no heuristics that could
skip a solution.

The output file is written mode 0644 (explicit chmod on the file
only; the output directory itself is never chmod'ed).
"""

import os
import sys

# POP/MINV/MAXV over every domain mask (values 1..8 -> bits 0..7).
POP = [i.bit_count() for i in range(256)]
MINV = [((i & -i).bit_length() if i else 0) for i in range(256)]
MAXV = [i.bit_length() for i in range(256)]
DIGITS = ["", "1", "2", "3", "4", "5", "6", "7", "8"]

_structures = {}


def structures(n):
    """Per-size tables, built once per run: peers, units, masks."""
    s = _structures.get(n)
    if s is not None:
        return s
    peers = []
    for r in range(n):
        for c in range(n):
            p = [r * n + cc for cc in range(n) if cc != c]
            p += [rr * n + c for rr in range(n) if rr != r]
            peers.append(tuple(p))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    full = (1 << n) - 1
    low = [0] * (n + 2)    # low[k]: bits for values < k
    high = [0] * (n + 2)   # high[k]: bits for values > k
    for k in range(n + 2):
        low[k] = (1 << max(k - 1, 0)) - 1
        high[k] = full & ~((1 << k) - 1) if k <= n else 0
    # umask[i]: bits of cell i's row unit and column unit (dirty set).
    umask = [(1 << (i // n)) | (1 << (i % n + n)) for i in range(n * n)]
    s = (tuple(peers), tuple(units), full, low, high, umask)
    _structures[n] = s
    return s


def solve_puzzle(n, givens, ineqs):
    """givens: n*n ints (0 = empty); ineqs: (a, b) cell pairs, a < b.
    Returns the solved grid as a list of n*n values."""
    peers, units, full, low, high, umask = structures(n)
    m = n * n
    greater = [[] for _ in range(m)]  # greater[i]: cells that exceed i
    less = [[] for _ in range(m)]     # less[i]: cells below i
    degree = [0] * m
    for a, b in ineqs:
        greater[a].append(b)
        less[b].append(a)
        degree[a] += 1
        degree[b] += 1

    # Initial domains from the givens' row/column masks.
    row_used = [0] * n
    col_used = [0] * n
    for i, g in enumerate(givens):
        if g:
            bit = 1 << (g - 1)
            row_used[i // n] |= bit
            col_used[i % n] |= bit
    dom = [0] * m
    queue = []
    inq = bytearray(m)
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)
        else:
            d = full & ~row_used[i // n] & ~col_used[i % n]
            dom[i] = d
            if d & (d - 1) == 0:  # forced single: propagate it
                queue.append(i)
                inq[i] = 1
    for a, b in ineqs:  # seed inequality bound propagation
        if not inq[a]:
            queue.append(a)
            inq[a] = 1
        if not inq[b]:
            queue.append(b)
            inq[b] = 1

    def propagate(dom, queue, inq, dirty=0):
        for i in queue:
            dirty |= umask[i]
        qpop = queue.pop
        qappend = queue.append
        while True:
            while queue:
                i = qpop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:
                    nd_bit = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd_bit
                            if not pd:
                                return False
                            dom[p] = pd
                            dirty |= umask[p]
                            if not inq[p]:
                                qappend(p)
                                inq[p] = 1
                gt = greater[i]
                if gt:
                    hm = high[MINV[d]]  # values above i's minimum
                    for j in gt:
                        jd = dom[j]
                        nj = jd & hm
                        if nj != jd:
                            if not nj:
                                return False
                            dom[j] = nj
                            dirty |= umask[j]
                            if not inq[j]:
                                qappend(j)
                                inq[j] = 1
                lt = less[i]
                if lt:
                    lm = low[MAXV[d]]  # values below i's maximum
                    for j in lt:
                        jd = dom[j]
                        nj = jd & lm
                        if nj != jd:
                            if not nj:
                                return False
                            dom[j] = nj
                            dirty |= umask[j]
                            if not inq[j]:
                                qappend(j)
                                inq[j] = 1
            # Hidden singles in every unit that changed.
            while dirty:
                bit = dirty & -dirty
                dirty ^= bit
                unit = units[bit.bit_length() - 1]
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                hs = once & ~twice
                if hs:
                    for i in unit:
                        d = dom[i]
                        if d & (d - 1):
                            nd = d & hs
                            if nd and nd != d:
                                if nd & (nd - 1):
                                    return False
                                dom[i] = nd
                                dirty |= umask[i]
                                if not inq[i]:
                                    qappend(i)
                                    inq[i] = 1
            if not queue:
                return True

    def search(dom):
        best = -1
        best_cnt = 99
        best_deg = -1
        for i, d in enumerate(dom):
            c = POP[d]
            if c > 1 and (c < best_cnt
                          or (c == best_cnt and degree[i] > best_deg)):
                best = i
                best_cnt = c
                best_deg = degree[i]
        if best < 0:
            return dom
        # Value order: fewest peers still containing the value first.
        bp = peers[best]
        bits = []
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            s = 0
            for p in bp:
                if dom[p] & bit:
                    s += 1
            bits.append((s, bit))
        bits.sort()
        for _, bit in bits:
            nd = dom[:]
            nd[best] = bit
            inq2 = bytearray(m)
            inq2[best] = 1
            if propagate(nd, [best], inq2):
                r = search(nd)
                if r is not None:
                    return r
        return None

    # At the root every unit is dirty: mask initialisation may have
    # created hidden singles in units holding no queued cell.
    if not propagate(dom, queue, inq, (1 << (2 * n)) - 1):
        return None
    sol = search(dom)
    if sol is None:
        return None
    return [MAXV[d] for d in sol]


def solve(data):
    """data: the whole input file as bytes.  Returns the answer text."""
    nums = list(map(int, data.split()))
    pos = 1
    out_lines = []
    append = out_lines.append
    get_digit = DIGITS.__getitem__
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, ineqs)
        for r in range(n):
            append(" ".join(map(get_digit, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stderr.write("no batch file mounted in %s\n" % in_dir)
        return 2
    name = names[0] if len(names) == 1 else sorted(names)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answer = solve(data)
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "w") as fh:
        fh.write(answer)
    os.chmod(out_path, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
