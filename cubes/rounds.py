#!/usr/bin/env python3
"""rounds.py STATE.json THREADS WIDTH SECONDS [CLASS,CLASS...] [PIECES] : pentacubes in all symmetry classes. STATE holds for every case the known number, what I have found (up), and below which number nothing exists (low).
Bounds travel: a class contained in a larger one can do no worse than it, mirrored copies allowed no worse than forbidden. Unsettled cases go through front3g with a limit that rises by two."""
import json, os, re, sys, time
from classes import *
path, nt, W, sec = sys.argv[1:5]; only = sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] != 'all' else list(CLASS); pieces = sys.argv[6] if len(sys.argv) > 6 else ''.join(SHAPE)
BIG = 9999; S = json.load(open(path)); C = [(n, a, s) for n in CLASS for a in SHAPE for s in (('+', '-') if a in 'ESHRGJ' else ('',))]
key = lambda c: ' '.join(c); IN = {(a, b): inside(a, b) for a in CLASS for b in CLASS}
def cells(t): return {(x, y, z) for z, l in enumerate(t.split('|')) for y, r in enumerate(l.split('/')) for x, c in enumerate(r) if c == '#'}
def norm(F): m = [min(a[i] for a in F) for i in range(3)]; return frozenset(tuple(a[i] - m[i] for i in range(3)) for a in F)
def self_sym(a): F = norm(cells(SHAPE[a])); return frozenset(g for g in ALL if norm({tuple((1 if i > 0 else -1) * f[abs(i) - 1] for i in g) for f in F}) == F)
SELF = {a: self_sym(a) for a in SHAPE}
for c in C:
    e = S.setdefault(key(c), {}); e.setdefault('known', BIG); e.setdefault('up', e['known']); e.setdefault('low', 1)
    if e['low'] < 3 and not any(H <= SELF[c[1]] for H in CONJ[c[0]]): e['low'] = 3
def travel():
    more = True
    while more:
        more = False
        for n, a, s in C:
            e = S[key((n, a, s))]
            for m in CLASS:
                for t in (('',) if s == '' else ('+', '-')):
                    if IN[n, m] and (s == t or s == '+'):           # (m, t) is the harder case
                        f = S[key((m, a, t))]
                        if f['up'] < e['up']: e['up'] = f['up']; e['how'] = f'{m} {t}'; more = True
                        if e['low'] > f['low']: f['low'] = e['low']; more = True
def beams():
    for f in ('.beam', '.figures'):
        for l in open(path + f) if os.path.exists(path + f) else []:
            m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', l)
            if m:
                a = NAME[m[1]]; e = S[key((GN[m[2]], a, '' if a not in 'ESHRGJ' else '+' if m[3] == 'with' else '-'))]
                if int(m[4]) < e['up']: e['up'] = int(m[4]); e['how'] = 'beam'
def save(): json.dump(S, open(path + '.new', 'w'), indent=0); os.replace(path + '.new', path)
NAME = {v: k for k, v in SHAPE.items()}; GN = {g: n for n, (_, g) in CLASS.items()}; beams(); travel(); save(); left = lambda: [c for c in C if S[key(c)]['low'] < S[key(c)]['up']]
print('cases', len(C), 'open', len(left()), flush=True)
MAXGAP = int(os.environ.get('MAXGAP', 9999)); had = set()
def nxt():                                                   # the case with the smallest gap that has not been tried in this round
    L = [(S[key(c)]['up'] - S[key(c)]['low'], S[key(c)]['low'], i, c) for i, c in enumerate(C) if c not in had and c[0] in only and c[1] in pieces and S[key(c)]['low'] < S[key(c)]['up']]; return min(L)[3] if L and min(L)[0] <= MAXGAP else None
while (c := nxt()):
    n, a, s = c; had.add(c); e = S[key(c)]; t0 = time.time(); why = ''
    while e['low'] < e['up'] and not why:
        M = e['low']
        if e.get('tried') and e['tried'][0] == M and int(e['tried'][1]) >= int(W) and float(e['tried'][2]) >= float(sec): why = 'before'; break
        out = front(n, a, s, M, W, nt, sec)
        if 'COMPLETE' in out: e['low'] = M + 2
        elif 'MINIMAL' in out: k = int(out.split('copies: ')[1].split()[0]); assert k == M, out; e['up'] = e['low'] = k; e['how'] = 'search'; open(path + '.figures', 'a').write(out)
        elif 'too many' in out or out == 'time': why = 'too many' if 'too' in out else 'time'; e['tried'] = [M, W, sec]
        elif 'nothing found' in out or 'copies: ' in out: why = 'cut'; e['tried'] = [M, W, sec]; open(path + '.odd', 'a').write(out)
        else: sys.exit('no answer: ' + repr(out) + str(c))
        beams(); travel(); save()
    if why != 'before': print(time.strftime('%H:%M'), f'{n:5} {a}{s:1} known {e["known"]:4} now {e["low"]}..{e["up"]}', 'BETTER' if e['up'] < e['known'] else 'settled' if e['low'] == e['up'] else '', why, f'{time.time() - t0:.0f}s', flush=True)
print('open', len(left()), 'settled', len(C) - len(left()), 'better', sum(S[key(c)]['up'] < S[key(c)]['known'] for c in C), flush=True)
