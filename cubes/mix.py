#!/usr/bin/env python3
"""mix.py STATE THREADS WIDTH SECONDS NOISE SEED GAP MOST [CLASSES] [PIECES] : like beam.py, with single pieces and rings mixed: every step lays one piece or its orbit under one of the normal subgroups of the class (and, for small classes, any subgroup)."""
import json, re, subprocess, sys, time, os
from classes import *
path, nt, W, sec, nz, sd, gap, most = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6], int(sys.argv[7]), int(sys.argv[8]); only = sys.argv[9].split(',') if len(sys.argv) > 9 else list(CLASS); pieces = sys.argv[10] if len(sys.argv) > 10 else ''.join(SHAPE)
S = json.load(open(path)); C = list(S)
def bounds():
    S = json.load(open(path)); F = {}
    for f in ('.beam', '.figures'):
        for l in open(path + f):
            m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', l)
            if m: F.setdefault((m[1], m[2], m[3]), []).append(int(m[4]))
    U = {}
    for c in C:
        n, a, *s = c.split(); s = s[0] if s else ''; u = S[c]['up']
        for (sh, g, w), v in F.items():
            if sh == SHAPE[a] and (w == 'without') <= True and not (s == '-' and w == 'with') and min(v) < u and inside(n, GN[g]): u = min(v)
        U[c] = u
    return U, {c: S[c]['low'] for c in C}
GN = {g: n for n, (_, g) in CLASS.items()}
def name(H): return '+'.join(''.join(('-' if i < 0 else '') + 'xyz'[abs(i) - 1] for i in h) for h in sorted(H))
def subs(n):
    G = GROUP[n]; A = {frozenset([(1, 2, 3)])}; new = set(A)
    while new: new = {close(H | {g}) for H in new for g in G} - A; A |= new
    N = [H for H in A if len(H) > 1 and all(frozenset(mul(mul(x, h), inv(x)) for h in H) == H for x in G)]
    return ';'.join(name(H) for H in sorted(N, key=len)) + ';'
if __name__ == '__main__':
    for n in only:
        sub = subs(n)
        for a in pieces:
            for s in (('+', '-') if a in 'ESHRGJ' else ('',)):
                c = f'{n} {a} {s}'; t0 = time.time()
                while True:
                    U, L = bounds(); u = min(U[c], most + 2)
                    if U[c] - L[c] < gap: break
                    try: out = subprocess.run(['nice', './front3g', SHAPE[a], CLASS[n][1], str(u - 2), '0' if s == '-' else '1', W, nt, nz, sd, sub], capture_output=True, text=True, timeout=sec).stdout
                    except subprocess.TimeoutExpired: print(f'        {n:5} {a}{s:1} {U[c]} time', flush=True); break
                    m = re.search(r'copies: (\d+)', out)
                    if not m: print(f'        {n:5} {a}{s:1} {U[c]} nothing {time.time() - t0:.0f}s', flush=True); break
                    open(path + '.beam', 'a').write(out); print(time.strftime('%H:%M'), f'{n:5} {a}{s:1} {U[c]} -> {m[1]}  (low {L[c]}) {time.time() - t0:.0f}s', flush=True)
    print('end', flush=True)
