#!/usr/bin/env python3
"""weights.py [SHAPES] : why some cells of the table say None.
A certificate is a weight f on the cells, with values mod m (m = 2, 4, 8), such that every placement of the hexomino sums to m/2 and every orbit of the symmetry to 0.
Then a symmetric figure sums to 0, and n tiles sum to n*m/2: n cannot be odd.
For every hexomino and symmetry: looks for a weight with a small period (then None is proved), and if there is none, whether a 14 x 14 window already rules out every weight
(then no argument of this kind can exist)."""
import sys
def orients(sh):
    c = [(x, y) for y, r in enumerate(sh.split('/')) for x, ch in enumerate(r) if ch == '#']; out = set()
    for f in range(8):
        d = [((x, y), (-y, x), (-x, -y), (y, -x), (-x, y), (y, x), (x, -y), (-y, -x))[f] for x, y in c]
        a = min(x for x, _ in d); b = min(y for _, y in d); out.add(tuple(sorted((x - a, y - b) for x, y in d)))
    return sorted(out)
SYM = {'latC': [lambda x, y: (-x, y)], 'latE': [lambda x, y: (-1 - x, y)], 'diag': [lambda x, y: (y, x)], 'rotC': [lambda x, y: (-x, -y)], 'rotE': [lambda x, y: (-1 - x, -y)], 'rotV': [lambda x, y: (-1 - x, -1 - y)],
 'dlC': [lambda x, y: (-x, y), lambda x, y: (x, -y)], 'dlE': [lambda x, y: (-1 - x, y), lambda x, y: (x, -y)], 'dlV': [lambda x, y: (-1 - x, y), lambda x, y: (x, -1 - y)],
 'ddC': [lambda x, y: (y, x), lambda x, y: (-y, -x)], 'ddV': [lambda x, y: (y, x), lambda x, y: (-1 - y, -1 - x)],
 'r4C': [lambda x, y: (-y, x)], 'r4V': [lambda x, y: (-1 - y, x)], 'fullC': [lambda x, y: (-y, x), lambda x, y: (-x, y)], 'fullV': [lambda x, y: (-1 - y, x), lambda x, y: (-1 - x, y)]}
def orbits(gens, cells, wrap):
    seen = set(); out = []
    for c in cells:
        if c in seen: continue
        q = [c]; o = {c}; whole = True
        while q:
            p = q.pop()
            for g in gens:
                d = g(*p)
                if d not in o and len(o) < 9: o.add(d); q.append(d)
        idx = [wrap(d) for d in o]
        if None in idx: whole = False
        seen |= o
        if whole: out.append(idx)
    return out
def solve(eqs, nv, k):
    "eqs: (dict var->coeff, rhs) mod 2^k; returns a solution or None"
    m = 1 << k; piv = []; todo = [({v: a % m for v, a in e.items() if a % m}, r % m) for e, r in eqs]
    val = lambda a: (a & -a).bit_length() - 1
    # eliminate by smallest 2-adic value first
    for level in range(k):
        rest = []
        stack = todo; todo = []
        while stack:
            e, r = stack.pop(); 
            for pv, pe, pr in piv:
                a = e.get(pv, 0)
                if a:
                    q = (a >> val(pe[pv])) * pow(pe[pv] >> val(pe[pv]), -1, m) % m if val(a) >= val(pe[pv]) else None
                    if q is None: continue
                    for v, b in pe.items():
                        t = (e.get(v, 0) - q * b) % m
                        if t: e[v] = t
                        else: e.pop(v, None)
                    r = (r - q * pr) % m
            if not e:
                if r: return None
                continue
            v = min(e, key=lambda v: (val(e[v]), v))
            if val(e[v]) == level: piv.append((v, e, r))
            else: rest.append((e, r))
        todo = rest
    sol = [0] * nv
    for v, e, r in reversed(piv):
        s = (r - sum(a * sol[w] for w, a in e.items() if w != v)) % m; t = val(e[v])
        if s % (1 << t): return False                 # free choice was unlucky (does not happen here: checked by the caller)
        sol[v] = (s >> t) * pow(e[v] >> t, -1, m) % m
    return sol
def system(os, gens, cells, wrap, k, M=0):
    num = {c: i for i, c in enumerate(cells)}; eqs = []; seen = []
    for o in os:
        for x, y in cells:
            idx = [wrap((x + a, y + b)) for a, b in o]
            if None in idx: continue
            e = {}
            for c in idx: e[num[c]] = e.get(num[c], 0) + 1
            eqs.append((e, 1 << (k - 1)))
    if M:                                              # a repeating numbering: every kind of orbit in the plane has to cancel, also the short ones on ANY axis (not only those that pass through the small window; Sillke's I3 with 7 pieces showed the mistake)
        cells = [(x, y) for y in range(-2 * M - 1, 2 * M + 1) for x in range(-2 * M - 1, 2 * M + 1)]
    for o in orbits(gens, cells, wrap):
        e = {}
        for c in o: e[num[c]] = e.get(num[c], 0) + 1
        if (e, 0) not in seen: seen.append((e, 0)); eqs.append((e, 0))
    return eqs
def periodic(sh, sym, M, k):
    cells = [(x, y) for y in range(M) for x in range(M)]; wrap = lambda c: (c[0] % M, c[1] % M); eqs = system(orients(sh), SYM[sym], cells, wrap, k, M); s = solve(eqs, M * M, k)
    if s:
        assert all(sum(a * s[v] for v, a in e.items()) % (1 << k) == r for e, r in system(orients(sh), SYM[sym], cells, wrap, k, M)); return [s[y * M:y * M + M] for y in range(M)]
    return s
def window(sh, sym, R, k):
    cells = [(x, y) for y in range(-R, R) for x in range(-R, R)]; S = set(cells); wrap = lambda c: c if c in S else None; return solve(system(orients(sh), SYM[sym], cells, wrap, k), len(cells), k)
if __name__ == '__main__':
    T = {}
    for l in open('table-2017.txt'):
        if l[0] != '#': a = l.split(); T[int(a[0])] = dict(zip(['latC', 'latE', 'diag', 'rot', 'dlC', 'dlE', 'ddV'], a[1:]))
    want = [int(a) for a in sys.argv[1:]]
    for l in open('hexominoes.txt'):
        k, sh = l.split(); k = int(k)
        if want and k not in want: continue
        res = []
        for sym in ['latC', 'latE', 'diag', 'rotC', 'rotE', 'rotV', 'dlC', 'dlE', 'ddC', 'ddV']:
            cert = None
            for M, e in ((1, 1), (2, 1), (2, 2), (4, 1), (4, 2), (4, 3), (6, 1), (6, 2), (3, 1), (8, 1), (8, 2)):
                s = periodic(sh, sym, M, e)
                if s: cert = (M, 1 << e, s); break
                assert s is None, 'unlucky'
            t = T[k].get(sym, T[k]['rot'] if sym[:3] == 'rot' else '-')
            res.append(f"{sym}:{'none(p%d,m%d)' % cert[:2] if cert else 'open'}[{t}]")
        print(k, sh, ' '.join(res), flush=True)
