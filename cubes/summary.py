#!/usr/bin/env python3
"""summary.py STATE.json [better|open|table] : the pentacubes against Sicherman's tables (tables/known.json). 'how' says whether a number is a figure of mine (search, beam), theirs, or comes from a more symmetric class."""
import json, os, re, sys
from classes import *
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(sys.argv[1])); K = {(n, a, s): v for n, a, s, v in json.load(open(os.path.join(here, 'tables/known.json')))}; what = sys.argv[2] if len(sys.argv) > 2 else 'better'
FIG = {}; NAME = {v: k for k, v in SHAPE.items()}; GN = {g: n for n, (_, g) in CLASS.items()}
for f in sys.argv[1:2]:
    for x in ('.beam', '.figures'):
        for l in open(f + x) if os.path.exists(f + x) else []:
            m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', l)
            if m: a = NAME[m[1]]; c = (GN[m[2]], a, '' if a not in 'ESHRGJ' else '+' if m[3] == 'with' else '-'); FIG[c] = min(FIG.get(c, 9999), int(m[4]))
R = {}
for n in CLASS:
    for a in SHAPE:
        for s in (('+', '-') if a in 'ESHRGJ' else ('',)):
            c = (n, a, s); sup = [(v, d) for d, v in FIG.items() if d[1] == a and inside(n, d[0]) and (d[2] == s or s == '+')]; own = min(sup)[0] if sup else 9999; k = K.get(c, 9999); e = S[' '.join(c)]; low = e['low']; R[c] = (k, min(own, k), low, min(sup)[1] if sup and own < k else None)
bad = [c for c, (k, u, l, _) in R.items() if l > u]
if bad: print('CONTRADICTION: nothing below', [(c, R[c]) for c in bad])
q = lambda v: '?' if v == 9999 else str(v)
if what in ('better', 'open'):
    for n in CLASS:
        B = []
        for (m, a, s), (k, u, l, d) in R.items():
            if m == n and what == 'better' and u < k: B.append(f'{a}{s} {q(k)}->{u}' + ('*' if l == u else f'(>={l})') + (f'[{d[0]}]' if d[0] != n else ''))
            if m == n and what == 'open' and l < u: B.append(f'{a}{s} {l}..{q(u)}')
        if B: print(f'{n:5} ({len(GROUP[n])})', ', '.join(B))
print('cases', len(R), ' minimal', sum(l == u for k, u, l, _ in R.values()), ' of these not trivial', sum(l == u > 1 for k, u, l, _ in R.values()), ' smaller than known', sum(u < k < 9999 for k, u, l, _ in R.values()), ' first solutions', sum(u < k == 9999 for k, u, l, _ in R.values()), ' without any', sum(u == 9999 for k, u, l, _ in R.values()))
