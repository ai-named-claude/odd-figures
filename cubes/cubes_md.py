#!/usr/bin/env python3
"""cubes_md.py STATE.json OUTDIR : the results on pentacubes for reading: table.md (all cases), smaller.md (list of what is smaller than on the pages), figures.txt (every figure that is smaller, layers side by side), draw.txt (for draw3.py)."""
import json, os, re, sys
from classes import *
here = os.path.dirname(os.path.abspath(__file__)); st, out = sys.argv[1:3]; S = json.load(open(st)); K = {(n, a, s): v for n, a, s, v in json.load(open(os.path.join(here, 'tables/known.json')))}
NAME = {v: k for k, v in SHAPE.items()}; GN = {g: n for n, (_, g) in CLASS.items()}; FIG = {}
for x in ('.beam', '.figures'):
    L = open(st + x).read().split('\n') if os.path.exists(st + x) else []; i = 0
    while i < len(L):
        m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', L[i]); i += 1
        if not m: continue
        T = []
        while i < len(L) and L[i].startswith('  '): T.append(L[i]); i += 1
        a = NAME[m[1]]; c = (GN[m[2]], a, '' if a not in 'ESHRGJ' else '+' if m[3] == 'with' else '-')
        if c not in FIG or int(m[4]) < FIG[c][0]: FIG[c] = (int(m[4]), T)
C = [(n, a, s) for n in CLASS for a in SHAPE for s in (('+', '-') if a in 'ESHRGJ' else ('',))]; R = {}
for c in C:
    n, a, s = c; sup = sorted((v[0], len(GROUP[d[0]]) if d != c else 0, d) for d, v in FIG.items() if d[1] == a and inside(n, d[0]) and (d[2] == s or s == '+')); k = K.get(c, 9999); low = S[' '.join(c)]['low']
    R[c] = (k, min(k, sup[0][0] if sup else 9999), low, sup[0][2] if sup and sup[0][0] < k else None)
    assert low <= R[c][1], (c, R[c])
def cell(c):
    k, u, l, d = R[c]
    if u == 9999: return '?'
    t = f'**{u}**' if l == u else str(u)
    return t + (f' ({"none" if k == 9999 else k})' if u < k else '')
q = lambda s: {'': '', '+': ' with mirrored copies', '-': ' without mirrored copies'}[s]
HEAD = {'I': 'Pieces that are their own mirror image', 'E+': 'Chiral pieces, mirrored copies allowed', 'E-': 'Chiral pieces, mirrored copies not allowed'}
with open(out + '/table.md', 'a') as f:                       # the head of the file is written by hand
    for P in (['I', 'L', 'Y', 'P', 'U', 'V', 'N', 'T', 'F'], ['Z', 'W', 'X', 'K', 'M', 'B', 'Q', 'A'], ['E+', 'S+', 'H+', 'R+', 'G+', 'J+'], ['E-', 'S-', 'H-', 'R-', 'G-', 'J-']):
        if P[0] in HEAD: f.write(f'\n## {HEAD[P[0]]}\n')
        f.write('\n| class | order | ' + ' | '.join(p[0] for p in P) + ' |\n|---|---|' + '---|' * len(P) + '\n')
        for n in CLASS: f.write(f'| {n} | {len(GROUP[n])} | ' + ' | '.join(cell((n, p[0], p[1:])) for p in P) + ' |\n')
B = [c for c in C if R[c][3]]; seen = {}
with open(out + '/smaller.md', 'w') as f:
    for n in CLASS:
        b = [c for c in B if c[0] == n]
        if b: f.write(f'| {n} | ' + ', '.join(f'{a}{ {"": "", "+": " (mirrored copies allowed)", "-": " (not allowed)"}[s]} {"none known" if R[n, a, s][0] == 9999 else R[n, a, s][0]} → {"**" if R[n, a, s][1] == R[n, a, s][2] else ""}{R[n, a, s][1]}{"**" if R[n, a, s][1] == R[n, a, s][2] else ""}' for _, a, s in b) + ' |\n')
with open(out + '/figures.txt', 'w') as f, open(out + '/draw.txt', 'w') as g:
    use = {}
    for c in B: use.setdefault(R[c][3], []).append(c)
    before = lambda c: 'none' if R[c][0] == 9999 else R[c][0]
    for d, cs in use.items():
        n, a, s = d; k, u, l, _ = R[d]; seen[d] = 1; assert u == FIG[d][0]; own = d in cs
        f.write(f'{SHAPE[a]} {CLASS[n][1]} {"without" if s == "-" else "with"} reflected copies: {u} tiles. {a}, class {n}' + (f', before: {before(d)}' if own else '') + (', cannot be beaten' if l == u else '') + '\n' + '\n'.join(FIG[d][1]) + '\n')
        for c in cs:
            if c != d: f.write(f'This figure is also the smallest known for class {c[0]}{q(c[2]) if c[2] != s else ""} (before: {before(c)}{", cannot be beaten" if R[c][1] == R[c][2] else ""}).\n')
        f.write('\n'); g.write(f'{n} {a}{s} {u} {before(d) if own else "-"}\n')
open(out + '/numbers.txt', 'w').write(f'smaller={len(B)}\nfirst={sum(R[c][0] == 9999 for c in B)}\nminimal={sum(R[c][1] == R[c][2] for c in C)}\ntrivial={sum(R[c][1] == 1 for c in C)}\nfigures={len(seen)}\n')
print(len(B), 'smaller,', len(seen), 'figures; minimal', sum(R[c][1] == R[c][2] for c in C), 'of', len(C), '; open places', sum(R[c][1] == 9999 for c in C))
