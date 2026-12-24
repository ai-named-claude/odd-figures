#!/usr/bin/env python3
"""check.py [-best FILE] FILES : reads the tilings in the outputs of oddsat and checks each from the letters alone: every letter is one hexomino of the right shape, their number is n and odd,
the whole is joined, and it has the symmetry (centre found anew from the outline). Shares no code with the search. -best: writes the smallest of each kind to FILE."""
import sys, os, re, collections
def norm(c): a = min(x for x, _ in c); b = min(y for _, y in c); return frozenset((x - a, y - b) for x, y in c)
def images(c): return {norm([(s * x, t * y) if not w else (t * y, s * x) for x, y in c]) for s in (1, -1) for t in (1, -1) for w in (0, 1)}
def kind(F):
    "all symmetries of the region, with the kind of centre or axis, from its bounding box (twice the centre)"
    a, b, c, d = min(x for x, _ in F), max(x for x, _ in F), min(y for _, y in F), max(y for _, y in F); X, Y = a + b, c + d; r = set()
    if all((X - x, y) in F for x, y in F): r.add('lat' + 'EC'[X % 2 == 0])
    if all((x, Y - y) in F for x, y in F): r.add('lat' + 'EC'[Y % 2 == 0] + "'")
    if all((X - x, Y - y) in F for x, y in F): r.add('rot' + ('C' if X % 2 == 0 and Y % 2 == 0 else 'V' if X % 2 and Y % 2 else 'E'))
    if b - a == d - c:
        if all((a + y - c, c + x - a) in F for x, y in F): r.add('diag')
        if all((b - (y - c), d - (x - a)) in F for x, y in F): r.add("diag'")
    L = {k[:4] for k in r if k[:3] == 'lat' and "'" not in k} ; M = {k[:4] for k in r if "'" in k and k[:3] == 'lat'}
    if L and M: z = {next(iter(L)), next(iter(M))}; r.add('dl' + ('C' if z == {'latC'} else 'V' if z == {'latE'} else 'E'))
    if b - a == d - c and all((a + d - y, c + x - a) in F for x, y in F): r.add('r4' + ('C' if X % 2 == Y % 2 == 0 else 'V'))
    if 'diag' in r and L and M: r.add('full' + ('C' if X % 2 == Y % 2 == 0 else 'V'))
    if 'diag' in r and "diag'" in r: r.add('dd' + ('C' if X % 2 == Y % 2 == 0 else 'V'))
    return r
def joined(F):
    F = set(F); q = [F.pop()]
    while q:
        x, y = q.pop()
        for d in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if d in F: F.remove(d); q.append(d)
    return not F
def read(files):
    for f in files:
        L = open(f).read().split('\n'); i = 0
        while i < len(L):
            m = re.match(r'(\S+) (\w+) window \S+ n=(\d+) SAT', L[i]); i += 1
            if not m: continue
            g = []
            while i < len(L) and L[i].startswith('  '): g.append(L[i][2:]); i += 1
            yield f, m.group(1), m.group(2), int(m.group(3)), g
def check(sh, sym, n, g):
    S = images([(x, y) for y, r in enumerate(sh.split('/')) for x, ch in enumerate(r) if ch == '#']); t = collections.defaultdict(list)
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != '.': t[ch].append((x, y))
    F = {c for v in t.values() for c in v}; k = kind(F)
    if not all(norm(v) in S for v in t.values()): return 'WRONG TILE'
    if len(t) != n or n % 2 == 0 or len(F) != n * len(next(iter(t.values()))): return 'WRONG NUMBER'
    if sym not in k and sym + "'" not in k: return 'NOT SYMMETRIC ' + str(sorted(k))
    return 'ok' if joined(F) else 'in pieces'
if __name__ == '__main__':
    a = sys.argv[1:]; best = {}; out = None
    if a[0] == '-best': out = a[1]; a = a[2:]
    name = {l.split()[1]: l.split()[0] for f in ('hexominoes.txt', 'pentominoes.txt', 'heptominoes.txt') if os.path.exists(f) for l in open(f)}
    for f, sh, sym, n, g in read(a):
        v = check(sh, sym, n, g); key = (name.get(sh, '?').rjust(2), sym)
        if v != 'ok' or not out: print(key, n, v, f)
        if v == 'ok' and (key not in best or n < best[key][0]): best[key] = (n, sh, g)
    if out: open(out, 'w').write('\n'.join(f'{sh} {k[1]} window - n={n} SAT\n' + '\n'.join('  ' + r for r in g) for k, (n, sh, g) in sorted(best.items())) + '\n'); print(len(best), 'kinds, all checked')
