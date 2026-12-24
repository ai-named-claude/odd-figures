#!/usr/bin/env python3
"""takeapart.py FILE [-v] : can the solids in FILE (as printed by front3g) be put together from real pieces?
1. One piece after the other: a piece may move along x, y and z in any number of steps, the others stay. Taking a piece away never hinders the others, so taking whatever comes is enough: if this stops, no order of single pieces works.
   (Steps of one unit are enough: the places where a piece touches but does not overlap are a union of unit cubes, faces, edges and corners, and any way through them can be pushed onto the edges.) Pieces are not turned while they move.
2. If it stops: do the pieces that are left come apart in two groups that slide straight away from each other? Then each group is looked at again.
"locked" means that neither helps. A cleverer way (several groups moving in turn, or turning a piece) could still exist."""
import sys, re
D = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; add = lambda a, d: (a[0] + d[0], a[1] + d[1], a[2] + d[2])
def read(path):
    L = open(path).read().split('\n'); i = 0
    while i < len(L):
        h = L[i]; m = re.match(r'(\S+) (?:([-xyz+]+) )?(with|without) reflected copies: (\d+)( |$)', h); i += 1
        if not m: continue
        rows = []
        while i < len(L) and L[i].startswith('  '): rows.append(L[i].split()); i += 1
        T = {}
        for y, r in enumerate(rows):
            for z, w in enumerate(r):
                for x, c in enumerate(w):
                    if c != '.': T.setdefault(c, set()).add((x, y, z))
        for c in [c for c in T if len(T[c]) > 5]:                         # a letter used again
            rest = T.pop(c); j = 0
            while rest:
                q = [rest.pop()]; part = set(q)
                while q:
                    p = q.pop()
                    for d in D:
                        b = add(p, d)
                        if b in rest: rest.remove(b); q.append(b); part.add(b)
                j += 1; T[f'{c}{j}'] = part
        yield h, int(m[4]), T
def way(P, rest, lo, hi):
    """a way out for the piece P among the cubes `rest`, as a list of steps, or None; straight ways first"""
    for d in D:
        q = P; s = []
        while True:
            q = {add(a, d) for a in q}; s.append(d)
            if q & rest: break
            if all(any(a[i] < lo[i] or a[i] > hi[i] for i in range(3)) for a in q) and any(all(a[i] < lo[i] for a in q) or all(a[i] > hi[i] for a in q) for i in range(3)): return s
    seen = {(0, 0, 0): None}; Q = [(0, 0, 0)]
    for t in Q:
        for d in D:
            u = add(t, d)
            if u in seen: continue
            q = {add(a, u) for a in P}
            if q & rest: continue
            seen[u] = (t, d)
            if any(all(a[i] < lo[i] for a in q) or all(a[i] > hi[i] for a in q) for i in range(3)):
                s = []
                while seen[u]: u, e = seen[u]; s.append(e)
                return s[::-1]
            Q.append(u)
    return None
def box(T): F = [a for t in T.values() for a in t]; return tuple(min(a[i] for a in F) for i in range(3)), tuple(max(a[i] for a in F) for i in range(3))
def singles(T):
    """take single pieces away as long as it goes: [(name, steps)], what is left"""
    T = dict(T); out = []; lo, hi = box(T)
    while len(T) > 1:
        for c in list(T):
            s = way(T[c], set().union(*(T[b] for b in T if b != c)), lo, hi)
            if s: out.append((c, s)); del T[c]; break
        else: break
    return out, T
def groups(T):
    """a set of pieces that slides away as one, or None"""
    N = list(T); lo, hi = box(T); own = {a: c for c in T for a in T[c]}
    for d in D[::2]:
        go = {c: set() for c in N}                                         # c moves along d: who must move, too
        for c in N:
            for a in T[c]:
                b = add(a, d)
                while all(lo[i] <= b[i] <= hi[i] for i in range(3)):
                    if b in own and own[b] != c: go[c].add(own[b])
                    b = add(b, d)
        for c in N:
            S = {c}; q = [c]
            while q:
                for b in go[q.pop()]:
                    if b not in S: S.add(b); q.append(b)
            if len(S) < len(N): return S, d
    return None
def apart(T, deep=0):
    """(1 = one by one, 2 = in groups, 0 = locked), plan"""
    o, r = singles(T)
    if len(r) == 1: return 1, o
    g = groups(r)
    if not g: return 0, o
    A = {c: r[c] for c in g[0]}; B = {c: r[c] for c in r if c not in g[0]}; a, b = apart(A), apart(B)
    return (2 if a[0] and b[0] else 0), o + [(tuple(A), [g[1]])] + a[1] + b[1]
if __name__ == '__main__':
    N = [0, 0, 0]
    for h, n, T in read(sys.argv[1]):
        assert len(T) == n and all(len(t) == 5 for t in T.values()), h
        k, plan = apart(T); N[k] += 1; bent = sum(len(set(s)) > 1 for c, s in plan)
        print(['LOCKED     ', 'one by one ', 'in groups  '][k], n, h.split(' tiles.')[-1].strip(), f'({bent} pieces go around a corner)' if bent else '', '' if k == 1 else f'after {len(singles(T)[0])} single pieces {len(singles(T)[1])} are left')
    print(f'{N[1]} one by one, {N[2]} in groups, {N[0]} locked')
