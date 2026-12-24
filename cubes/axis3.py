#!/usr/bin/env python3
"""axis3.py [PERIOD [MOD]] : which cubes of a threefold axis can a solid cover?  Numbers f on the cubes modulo 3, repeating every PERIOD cubes, with sum 0 on every copy of the piece and sum 0 on every ring of three cubes (p, g p, g g p), g = a third of a turn about (1,1,1).
A solid with the threefold turn then has sum 0 (pieces) = sum of f over the cubes that it covers on the axis (t,t,t). So every such f gives a condition on the t that are covered. Printed: a basis of these conditions, as numbers for t = 0, 1, ..., PERIOD-1,
and the smallest sets of t that satisfy all of them: with 0 alone in the middle and symmetric (for classes with point symmetry), and in general."""
import sys, itertools
from classes import *
P = int(sys.argv[1]) if len(sys.argv) > 1 else 6; Q = 3
def rows(a, refl=True):
    c = [(x, y, z) for z, l in enumerate(SHAPE[a].split('|')) for y, r in enumerate(l.split('/')) for x, h in enumerate(r) if h == '#']; O = set()
    for g in ALL:
        neg = sum(i < 0 for i in g) + sum(abs(g[i]) > abs(g[j]) for i in range(3) for j in range(i + 1, 3))
        if neg % 2 and not refl: continue
        v = [tuple((1 if i > 0 else -1) * p[abs(i) - 1] for i in g) for p in c]; m = min(v); O.add(frozenset(tuple(x - y for x, y in zip(p, m)) for p in v))
    return O
idx = lambda p: (p[0] % P * P + p[1] % P) * P + p[2] % P
def space(a, refl):
    """basis of all f: rows are kept reduced as {column: value}"""
    piv = {}
    def add(r):
        r = {k: v % Q for k, v in r.items() if v % Q}
        while r:
            k = max(r)
            if k not in piv: s = pow(r[k], -1, Q); piv[k] = {i: v * s % Q for i, v in r.items()}; return
            c = r[k]
            for i, v in piv[k].items():
                n = (r.get(i, 0) - c * v) % Q
                if n: r[i] = n
                else: r.pop(i, None)
    pts = list(itertools.product(range(P), repeat=3))
    for o in rows(a, refl):
        for t in pts:
            r = {}
            for c in o: i = idx(tuple(x + y for x, y in zip(c, t))); r[i] = r.get(i, 0) + 1
            add(r)
    for p in pts:
        r = {}
        for q in (p, p[1:] + p[:1], p[2:] + p[:2]): r[idx(q)] = r.get(idx(q), 0) + 1
        add(r)
    n = P ** 3; free = [i for i in range(n) if i not in piv]; B = []
    for f in free:                                                          # a pivot is the largest index of its row: solve upwards
        v = [0] * n; v[f] = 1
        for k in sorted(piv):
            v[k] = -sum(c * v[i] for i, c in piv[k].items() if i != k) % Q
        B.append(v)
    return B
def axis(B):
    R = []
    for v in B:
        r = [v[idx((t, t, t))] for t in range(P)]
        for q in R: k = next(i for i, x in enumerate(q) if x); r = [(x - r[k] * y) % Q for x, y in zip(r, q)]
        if any(r): k = next(i for i, x in enumerate(r) if x); s = pow(r[k], -1, Q); r = [x * s % Q for x in r]; R = [[(x - q[k] * y) % Q for x, y in zip(q, r)] for q in R] + [r]
    return R
fits = lambda A, R: all(sum(r[t % P] for t in A) % Q == 0 for r in R)
if __name__ == '__main__':
    for a in SHAPE:
        for s in (('+', '-') if a in 'ESHRGJ' else ('',)):
            B = space(a, s != '-'); R = axis(B); sym = []; T = range(1, 7)
            for n in range(0, 4):
                sym = [(0,) + c for c in itertools.combinations(T, n) if fits([0] + [e * t for t in c for e in (1, -1)], R)]
                if sym: break
            gen = []
            for n in range(1, 5):
                gen = [c for c in itertools.combinations(range(0, 8), n) if c[0] == 0 and any(fits([e + t for t in c], R) for e in range(P))]
                if gen: break
            print(f'{a}{s:1} {len(B):3} numberings; on the axis', [''.join(map(str, r)) for r in R], '| symmetric about 0:', sym[:8], '| any:', gen[:6], flush=True)
