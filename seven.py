#!/usr/bin/env python3
"""seven.py OUTDIR LANES WIDTH NMAX SECONDS NOISE SEED CASEFILE [SYMS] : heptominoes. Every case h12:ddC:19 (best known, 0 = none) once through front with one thread, for fewer tiles than the best known; again and again with fewer while something is found.
Results go to OUTDIR/<case>.txt, one line per case to stdout. The best from earlier runs is read from best7.txt (shape sym n) if it is there."""
import sys, os, subprocess, re, time
from concurrent.futures import ThreadPoolExecutor
out, J, W, NM, sec, noise, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), sys.argv[6], sys.argv[7]; os.makedirs(out, exist_ok=True)
sh = dict(l.split()[:2] for f in ('heptominoes.txt', 'hexominoes.txt', 'pentominoes.txt') for l in open(f)); syms = sys.argv[9].split(',') if len(sys.argv) > 9 else ['fullC', 'r4C', 'ddC', 'dlC', 'rotC', 'diag', 'latC']
C = [c.split(':') for c in open(sys.argv[8]).read().split()]; C = [(a, b, int(n)) for a, b, n in C if b in syms]; best = {}
if os.path.exists('best7.txt'):
    for l in open('best7.txt'): a = l.split(); best[a[0], a[1]] = int(a[2])
C.sort(key=lambda c: (syms.index(c[1]), c[2] == 0, c[2]))
def one(c):
    k, s, n0 = c; n = min(x for x in (n0 or 999, best.get((k, s), 999))); b = n; low = 0; t0 = time.time(); how = ''
    while n > 1:
        N = min(n - 2, NM); N -= 1 - N % 2
        try: p = subprocess.run(['nice', './front', sh[k], s, W, str(N), noise, seed, '1'], capture_output=True, text=True, timeout=sec)
        except subprocess.TimeoutExpired: how = 'time'; break
        m = re.search(r' n=(\d+) SAT.*?(MINIMAL)?$', p.stdout, re.M)
        if m: open(f'{out}/{k}-{s}.txt', 'a').write(p.stdout); n = int(m[1]); how = 'MINIMAL' if m[2] else ''; 
        else:
            if ' none up to ' in p.stdout: open(f'{out}/{k}-{s}.txt', 'a').write(p.stdout); low = N; how = 'MINIMAL' if n - 2 == N else 'none<=%d' % N
            break
        if m[2]: break
    print(time.strftime('%H:%M'), k, sh[k], s, 'known', n0 or '?', 'now', n if n < 999 else '?', 'BETTER' if n < b else '', how, f'{time.time() - t0:.0f}s', flush=True)
with ThreadPoolExecutor(J) as ex: list(ex.map(one, C))
