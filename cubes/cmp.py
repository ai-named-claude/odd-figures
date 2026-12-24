#!/usr/bin/env python3
"""cmp.py NMAX SECONDS GROUPS SEED COUNT : front3g against second3g on random cases: same smallest number, same number of different figures."""
import subprocess, sys, random, re; from classes import *
N, sec, gs, seed, cnt = sys.argv[1:6]; random.seed(int(seed)); same = bad = slow = none = 0; gs = [g for g in (CLASS if gs == 'all' else gs.split(',')) if g not in ('FF4', 'CD10')]
def run(a):
    try: return subprocess.run(['nice'] + a, capture_output=True, text=True, timeout=float(sec), env={'ALL': '1', 'PATH': '/usr/bin'}).stdout
    except subprocess.TimeoutExpired: return ''
for _ in range(int(cnt)):
    g = random.choice(gs); a = random.choice(list(SHAPE) + list('ESHRGJ') * 2); r = random.choice('01') if a in 'ESHRGJ' else '1'; A = run(['./front3g', SHAPE[a], CLASS[g][1], N, r, '30000000', '4']); B = run(['./second3g', SHAPE[a], CLASS[g][1], N, r])
    if not A or not B or 'too many' in A: slow += 1; continue
    m = re.search(r'copies: (\d+)( MINIMAL)?, (\d+) diff', A); m2 = re.search(r'n=(\d+): (\d+) diff', B); x = (m[1], m[3]) if m else None; y = (m2[1], m2[2]) if m2 else None
    if x == y: same += 1; none += x is None; continue
    bad += 1; print('DIFFERENT', g, a, r, x, y, A.split('\n')[0], B, flush=True)
print(f'N={N} {gs}: same {same} (none in both: {none}), different {bad}, too slow {slow}')
