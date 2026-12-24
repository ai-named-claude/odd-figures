#!/usr/bin/env python3
"""sat3.py SHAPE-LETTER[+-] CLASS A [B C] [sub=GROUP] [seconds=N] [seed=N] [solver=kissat] [mod3] : a solid with the symmetry CLASS inside the box |x| <= A, |y| <= B, |z| <= C, by a SAT solver.
One variable for every orbit of cubes (covered or not) and one for every place of a piece. Every covered cube lies in exactly one piece. No counting: only the middle cube lies in an orbit of odd size, so "the middle is covered" already says that the number of pieces is odd.
In classes where more orbits have odd size (at most 13 in the box), an odd number of them must be covered. sub=GROUP: the assembly has this symmetry, too. mod3: adds what axis3.py found for X: the covered cubes (t,t,t) satisfy sum (-1)^t = 0 modulo 3.
The solid printed is the part that hangs together with the middle. UNSAT is a proof for the box."""
import sys, os, subprocess, itertools, random, re, tempfile, time
from classes import *
D = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
act = lambda g, p: tuple((1 if i > 0 else -1) * p[abs(i) - 1] for i in g); det = lambda g: (-1) ** (sum(i < 0 for i in g) + sum(abs(g[i]) > abs(g[j]) for i in range(3) for j in range(i + 1, 3)))
def solve(a, s, n, box, sub='', sec=600, seed=1, solver='kissat', mod3=False, extra=()):
    c = [(x, y, z) for z, l in enumerate(SHAPE[a].split('|')) for y, r in enumerate(l.split('/')) for x, h in enumerate(r) if h == '#']; G = GROUP[n]; H = close(gen(sub)) if sub else None; assert not H or H <= G
    ways = set()
    for g in ALL:
        if det(g) < 0 and s == '-': continue
        v = [act(g, p) for p in c]; m = min(v); ways.add(tuple(sorted(tuple(x - y for x, y in zip(p, m)) for p in v)))
    inb = lambda p: all(abs(x) <= b for x, b in zip(p, box)); cells = [p for p in itertools.product(*(range(-b, b + 1) for b in box)) if inb(p)]
    orb = {}; nv = 0; odd = []
    for p in cells:
        if p in orb: continue
        o = {act(g, p) for g in G}; ok = all(inb(q) for q in o); nv += 1
        for q in o:
            if inb(q): orb[q] = nv if ok else 0                          # 0: can never be covered
        if ok and len(o) % 2: odd.append(p)
    assert len(odd) <= 13, ('too many odd orbits', len(odd))
    P = []; ix = {}
    for w in ways:
        for p in cells:
            t = tuple(tuple(x + y for x, y in zip(p, q)) for q in w)
            if all(orb.get(q, 0) for q in t): ix[frozenset(t)] = None; P.append(t)
    var = {}; cl = []
    for t in P:
        f = frozenset(t)
        if f in var: continue
        O = [f] if not H else list({frozenset(act(g, p) for p in t) for g in H}); bad = any(x & y for x, y in itertools.combinations(O, 2)); nv += 1
        for x in O: var[x] = 0 if bad else nv
    at = {}
    for f, v in var.items():
        if v:
            for p in f: at.setdefault(p, []).append(v)
    done = set()
    for p in cells:
        o = orb[p]
        if not o: continue
        L = at.get(p, []); cl.append([-o] + L)
        for v in L: cl.append([-v, o])
        if H and frozenset(act(g, p) for g in H) in done: continue
        if H: done.add(frozenset(act(g, p) for g in H))
        if len(L) <= 8: cl += [[-x, -y] for x, y in itertools.combinations(L, 2)]
        else:                                                             # at most one: rows and columns
            k = int(len(L) ** .5 + .999); R = list(range(nv + 1, nv + 1 + (len(L) + k - 1) // k)); C = list(range(R[-1] + 1, R[-1] + 1 + k)); nv = C[-1]
            for i, v in enumerate(L): cl += [[-v, R[i // k]], [-v, C[i % k]]]
            cl += [[-x, -y] for S in (R, C) for x, y in itertools.combinations(S, 2)]
    V = [orb[p] for p in odd]; cl += [[-v if x else v for v, x in zip(V, b)] for b in itertools.product((0, 1), repeat=len(V)) if sum(b) % 2 == 0]
    if mod3:
        T = [t for t in range(1, min(box) + 1) if orb[t, t, t]]; T0 = [t for t in range(-min(box), min(box) + 1) if orb.get((t, t, t), 0)]
        V = sorted({orb[t, t, t] for t in T0})
        for b in itertools.product((0, 1), repeat=len(V)):
            on = dict(zip(V, b))
            if sum((-1) ** t for t in T0 if on[orb[t, t, t]]) % 3 or sum((-1) ** t * t for t in T0 if on[orb[t, t, t]]) % 3: cl.append([-v if x else v for v, x in zip(V, b)])
    cl += list(extra); random.Random(seed).shuffle(cl)
    with tempfile.NamedTemporaryFile('w', suffix='.cnf', delete=False) as f: f.write(f'p cnf {nv} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
    t0 = time.time(); cmd = ['nice', solver, f.name, f'--seed={seed}', f'--time={sec}', '--sat'] if solver == 'kissat' else ['nice', 'cadical', f.name, f'--seed={seed}', '-t', str(sec), '--sat']
    out = subprocess.run(cmd, capture_output=True, text=True).stdout; os.unlink(f.name); head = f'{a}{s} {n} box {box} sub {sub or "-"}: {nv} variables, {len(cl)} clauses, {time.time() - t0:.0f}s'
    if 's UNSATISFIABLE' in out: return head + ' UNSAT', None
    if 's SATISFIABLE' not in out: return head + ' no answer', None
    val = {int(x) for l in out.split('\n') if l.startswith('v ') for x in l[2:].split() if int(x) > 0}; T = [f for f, v in var.items() if v in val]; F = {p: i for i, f in enumerate(T) for p in f}
    left = set(F)
    while True:                                                           # one part of the solid has the whole symmetry and an odd number of pieces
        q = [min(left, key=lambda p: (sum(x * x for x in p), p))]; see = set(q)
        while q:
            p = q.pop()
            for d in D:
                b = tuple(x + y for x, y in zip(p, d))
                if b in F and b not in see: see.add(b); q.append(b)
        left -= see
        if len({F[p] for p in see}) % 2 and all(act(g, p) in see for g in G for p in see): break
    keep = sorted({F[p] for p in see}); name = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'; F = {p: name[keep.index(i) % 62] for p, i in F.items() if i in set(keep)}; lo = [min(p[i] for p in F) for i in range(3)]; hi = [max(p[i] for p in F) for i in range(3)]
    fig = f'{SHAPE[a]} {CLASS[n][1]} {"without" if s == "-" else "with"} reflected copies: {len(keep)} (sat, box {box})\n' + '\n'.join('  ' + ' '.join(''.join(F.get((x, y, z), '.') for x in range(lo[0], hi[0] + 1)) for z in range(lo[2], hi[2] + 1)) for y in range(lo[1], hi[1] + 1)) + '\n'
    return head + f' SAT {len(keep)} pieces (of {len(T)})', fig
if __name__ == '__main__':
    A = [x for x in sys.argv[3:] if x.isdigit()]; O = dict(x.split('=') for x in sys.argv[3:] if '=' in x); box = tuple(map(int, A)); box = box * 3 if len(box) == 1 else box
    h, fig = solve(sys.argv[1][0], sys.argv[1][1:] or ('+' if sys.argv[1][0] in 'ESHRGJ' else ''), sys.argv[2], box, O.get('sub', ''), int(O.get('seconds', 600)), int(O.get('seed', 1)), O.get('solver', 'kissat'), 'mod3' in sys.argv); print(h, flush=True)
    if fig: print(fig, end='', flush=True)
