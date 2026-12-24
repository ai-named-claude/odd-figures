#!/usr/bin/env python3
"""check3.py FILE : reads the figures printed by front3 (layers side by side, letters are tiles) and checks them from the letters alone: every tile is the given polycube turned (or reflected, if allowed), their number is odd and as said, the whole has the symmetry that is named and is joined."""
import sys, re, itertools
R = [(p, s) for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)]
def det(p, s): return (-1) ** sum(p[i] > p[j] for i in range(3) for j in range(i + 1, 3)) * s[0] * s[1] * s[2]
def low(v): m = [min(a[i] for a in v) for i in range(3)]; return frozenset(tuple(a[i] - m[i] for i in range(3)) for a in v)
L = open(sys.argv[1]).read().split('\n'); i = bad = n = 0
while i < len(L):
    m = re.match(r'(\S+) (?:([-xyz+]+) )?(with|without) reflected copies: (\d+)( |$)', L[i]); i += 1
    if not m: continue
    rows = []
    while i < len(L) and L[i].startswith('  '): rows.append(L[i].split()); i += 1
    T = {}
    for y, r in enumerate(rows):
        for z, w in enumerate(r):
            for x, c in enumerate(w):
                if c != '.': T.setdefault(c, []).append((x, y, z))
    for c in [c for c in T if len(T[c]) > m[1].count('#')]:   # more than 62 pieces: a letter is used again, its pieces must not touch
        rest = set(T.pop(c)); j = 0
        while rest:
            q = [rest.pop()]; part = list(q)
            while q:
                p = q.pop()
                for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    b = tuple(u + v for u, v in zip(p, d))
                    if b in rest: rest.remove(b); q.append(b); part.append(b)
            j += 1; T[f'{c}{j}'] = part
    base = [(x, y, z) for z, l in enumerate(m[1].split('|')) for y, r in enumerate(l.split('/')) for x, c in enumerate(r) if c == '#']; W = {low([tuple(s[k] * a[p[k]] for k in range(3)) for a in base]) for p, s in R if det(p, s) == 1 or m[3] == 'with'}
    F = {a for t in T.values() for a in t}; gen = [re.findall('-?[xyz]', g) for g in (m[2] or '-x-y-z').split('+')]; q = [next(iter(F))]; seen = set(q)
    while q:
        a = q.pop()
        for k in range(3):
            for e in (1, -1):
                b = tuple(a[j] + (e if j == k else 0) for j in range(3))
                if b in F and b not in seen: seen.add(b); q.append(b)
    ok = all(low(t) in W for t in T.values()) and len(T) == int(m[4]) and len(T) % 2 == 1 and sum(map(len, T.values())) == len(F) and all(low([tuple((-1 if u[0] == '-' else 1) * a['xyz'.index(u[-1])] for u in g) for a in F]) == low(F) for g in gen) and seen == F
    n += 1; bad += not ok; print('ok ' if ok else 'BAD', m[1], m[2] or '-x-y-z', m[3], m[4], 'tiles,', len(F), 'cubes')
print(n, 'figures,', bad, 'bad'); sys.exit(bool(bad))
