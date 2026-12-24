#!/usr/bin/env python3
"""beam.py STATE.json THREADS WIDTH SECONDS NOISES SEEDS [CLASSES] [PIECES] [GAP] : looks for smaller figures in the unsettled cases of rounds.py, without proving anything: front3g keeps only the WIDTH most promising partial figures at each step.
Finds go to STATE.json.beam; rounds.py and this program read that file when they start and here after every case. MOST (environment, 59) is the largest number of pieces tried. Cases with (up - low) below GAP are left to rounds.py."""
import json, os, re, sys, time
from classes import *
path, nt, W, sec, noises, seeds = sys.argv[1:7]; only = sys.argv[7].split(',') if len(sys.argv) > 7 and sys.argv[7] != 'all' else list(CLASS); pieces = sys.argv[8] if len(sys.argv) > 8 else ''.join(SHAPE); gap = int(sys.argv[9]) if len(sys.argv) > 9 else 2
IN = {(a, b): inside(a, b) for a in CLASS for b in CLASS}; NAME = {v: k for k, v in SHAPE.items()}; GN = {g: n for n, (_, g) in CLASS.items()}
def bounds():
    S = json.load(open(path)); U = {k: e['up'] for k, e in S.items()}; L = {k: e['low'] for k, e in S.items()}
    for f in ('.beam', '.figures'):
        for l in open(path + f) if os.path.exists(path + f) else []:
            m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', l)
            if m:
                a = NAME[m[1]]; s = '' if a not in 'ESHRGJ' else '+' if m[3] == 'with' else '-'
                for n in CLASS:
                    if IN[n, GN[m[2]]]:
                        for t in {s, '+' if s == '-' else s}: U[f'{n} {a} {t}'] = min(U[f'{n} {a} {t}'], int(m[4]))
    return U, L
def cells(t): return {(x, y, z) for z, l in enumerate(t.split('|')) for y, r in enumerate(l.split('/')) for x, c in enumerate(r) if c == '#'}
def norm(F): m = [min(p[i] for p in F) for i in range(3)]; return frozenset(tuple(p[i] - m[i] for i in range(3)) for p in F)
act = lambda g, p: tuple((1 if i > 0 else -1) * p[abs(i) - 1] for i in g)
SELF = {a: frozenset(g for g in ALL if norm({act(g, p) for p in cells(SHAPE[a])}) == norm(cells(SHAPE[a]))) for a in SHAPE}
def subgroups(n, a):
    "SUBS=1: the symmetries that the assembly may share with its middle piece: subgroups of the class that fit the piece, largest first, one of each kind"
    if not os.environ.get('SUBS'): return ['']
    G = GROUP[n]; S = {frozenset([(1, 2, 3)])}; new = set(S)
    while new: new = {close(H | {g}) for H in new for g in G} - S; S |= new
    N = [x for x in ALL if frozenset(mul(mul(x, g), inv(x)) for g in G) == G]; L = {}
    for H in S:
        if len(H) > 1 and any(frozenset(mul(mul(x, h), inv(x)) for h in H) <= SELF[a] for x in ALL): L[min(tuple(sorted(mul(mul(x, h), inv(x)) for h in H)) for x in N)] = H
    return ['+'.join(''.join(('-' if i < 0 else '') + 'xyz'[abs(i) - 1] for i in h) for h in sorted(H)) for H in sorted(L.values(), key=lambda H: (-len(H), sorted(H)))]
for sd in seeds.split(','):
    for nz in noises.split(','):
        for n in only:
            for a in SHAPE:
                for s in (('+', '-') if a in 'ESHRGJ' else ('',)):
                    if a not in pieces: continue
                    c = f'{n} {a} {s}'; t0 = time.time()
                    for sub in subgroups(n, a):
                        while True:
                            U, L = bounds(); u = min(U[c], int(os.environ.get('MOST', 59)) + 2)
                            if U[c] - L[c] < gap or sub and n in ('FF4', 'CD10'): break
                            out = front(n, a, s, u - 2, W, nt, sec, (nz, sd, sub) if sub else (nz, sd))
                            m = re.search(r'copies: (\d+)', out)
                            if not m: 
                                if os.environ.get('LOUD'): print(f'        {n:5} {a}{s:1} {U[c]} sub {sub.count("+") + 1 if sub else 1}: {out.split("(levels")[0].split("copies:")[-1].strip()} {time.time() - t0:.0f}s', flush=True)
                                break
                            open(path + '.beam', 'a').write(out); print(time.strftime('%H:%M'), f'{n:5} {a}{s:1} {U[c]} -> {m[1]}  (low {L[c]}, noise {nz} seed {sd}{" symmetry of the assembly " + str(sub.count("+") + 1) if sub else ""}) {time.time() - t0:.0f}s', flush=True)
print('end', flush=True)
