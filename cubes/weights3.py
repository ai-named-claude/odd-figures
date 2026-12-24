#!/usr/bin/env python3
"""weights3.py [PIECES|all] [CLASSES|all] [PERIODS] : a reason why a polycube has no figure of a class at all: numbers mod 2^k on the cubes of space, repeating every M cubes, so that every copy of the piece has the sum 2^(k-1) and every orbit of the group the sum 0.
Then a symmetric figure has the sum 0, but an odd number of pieces has not. A printed certificate is checked again from its numbers alone, on a larger part of space."""
import sys, itertools
from classes import *
from weights import solve
def piece(a): t = SHAPE[a]; return [(x, y, z) for z, l in enumerate(t.split('|')) for y, r in enumerate(l.split('/')) for x, c in enumerate(r) if c == '#']
act = lambda g, p: tuple((1 if i > 0 else -1) * p[abs(i) - 1] for i in g)
def det(g): return (-1) ** (sum(i < 0 for i in g) + sum(abs(g[i]) > abs(g[j]) for i in range(3) for j in range(i + 1, 3)))
def ways(a, refl):
    S = set()
    for g in ALL:
        if refl or det(g) > 0: v = [act(g, p) for p in piece(a)]; m = [min(p[i] for p in v) for i in range(3)]; S.add(tuple(sorted(tuple(p[i] - m[i] for i in range(3)) for p in v)))
    return sorted(S)
def orbits(G, r):
    seen = set()
    for p in itertools.product(range(-r, r + 1), repeat=3):
        if p in seen: continue
        o = {act(g, p) for g in G}; seen |= o; yield o
def certificate(a, G, refl, M, k):
    var = lambda p: (p[2] % M * M + p[1] % M) * M + p[0] % M; E = set()
    for w in ways(a, refl):
        for s in itertools.product(range(M), repeat=3): E.add((tuple(sorted(var(tuple(u + v for u, v in zip(p, s))) for p in w)), 1 << k - 1))
    for o in orbits(G, 2 * M if M < 6 else M + 2): E.add((tuple(sorted(map(var, o))), 0))
    eq = []
    for l, r in sorted(E):
        d = {}
        for v in l: d[v] = d.get(v, 0) + 1
        eq.append((d, r))
    f = solve(eq, M ** 3, k)
    if f is None: return None
    m = 1 << k; F = lambda p: f[var(p)]                      # the check
    assert all(sum(F(tuple(u + v for u, v in zip(p, s))) for p in w) % m == m // 2 for w in ways(a, refl) for s in itertools.product(range(-1, M + 1), repeat=3)); assert all(sum(map(F, o)) % m == 0 for o in orbits(G, 2 * M + 3)); return f
if __name__ == '__main__':
    P = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != 'all' else ''.join(SHAPE); C = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'all' else list(CLASS); MM = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '2,4').split(',')]
    for a in P:
        for refl in ((1, 0) if a in 'ESHRGJ' else (1,)):
            r = []
            for n in C:
                for M in MM:
                    for k in (1, 2, 3):
                        f = certificate(a, GROUP[n], refl, M, k)
                        if f: r.append(f'{n}: impossible, period {M} mod {1 << k}'); break
                    else: continue
                    break
            print(a + ('' if a not in 'ESHRGJ' else '+' if refl else '-'), '; '.join(r) or 'no reason of this kind', flush=True)
