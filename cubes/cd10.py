#!/usr/bin/env python3
"""cd10.py THREADS WIDTH SECONDS NOISE SEED MOST DMAX PIECES : class CD10, tilings that share the third of a turn: the pieces come in threes, the axis stays empty, the first cube is (d, -d, 0) with d = 1, -1, 2, ...
Finds go to all.json.beam like those of beam.py."""
import json, os, re, subprocess, sys, time
from classes import *
nt, W, sec, noise, seed, most, dmax, pieces = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
S = json.load(open('all.json'))
for a in pieces:
    for s in (('+', '-') if a in 'ESHRGJ' else ('',)):
        u = min(S[f'CD10 {a} {s}']['up'], most + 2); low = S[f'CD10 {a} {s}']['low']; print(time.strftime('%H:%M'), a + s, low, u, flush=True)
        for d in [e for x in range(1, dmax + 1) for e in (x, -x)]:
            while u > low:
                n = u - 2; n -= next(i for i in range(6) if (n - i) % 6 == 3)
                if n < 3: break
                try: out = subprocess.run(['nice', './front3g', SHAPE[a], CLASS['CD10'][1], str(n), '0' if s == '-' else '1', W, nt, noise, seed, 'yzx'], capture_output=True, text=True, timeout=sec, env={'PATH': os.environ['PATH'], 'START': str(d)}).stdout
                except subprocess.TimeoutExpired: print('   ', d, 'time', flush=True); break
                m = re.search(r'copies: (\d+)', out)
                if not m: print('   ', d, out.strip()[-160:].split('copies:')[-1], flush=True); break
                open('all.json.beam', 'a').write(out); print('   ', d, '->', m[1], flush=True); u = int(m[1])
