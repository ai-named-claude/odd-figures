#!/usr/bin/env python3
"""proveall.py OUTDIR THREADS WIDTH SECONDS [hexominoes|pentominoes] [CASES] : every known number of a table, settled by one program (front) in one way.
For a cell with the number n: front is asked for at most n tiles. It must come upon a figure of exactly n (that is the control) without having cut anything (that is the proof that nothing smaller exists).
If the width does not suffice, it is asked for at most n-2, where it must find nothing. A half turn is tried about a cell, an edge and a corner, unless a weight forbids it (weights.py)."""
import sys, os, subprocess, re, time
out, nt, W, sec, which = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True)
SM = {'21 dlE': 19, '23 dlE': 11, '24 dlE': 11, '26 latE': 17, '33 latE': 9, '35 rot': 19}
T = {'hexominoes': 'table-2017.txt', 'pentominoes': 'table-pentominoes.txt'}[which]; sh = dict(l.split()[:2] for l in open(which + '.txt'))
rows = [l.split() for l in open(T) if l.strip() and l[0] != '#']; head = 'latC latE diag rot dlC dlE ddV'.split() if which == 'hexominoes' else None
if head is None: h = [l for l in open(T) if l.startswith('#') and 'latC' in l][0].replace('#', '').split(); head = h[h.index('latC'):]
forbid = set(tuple(l.split()) for l in open('forbidden.txt'))
def front(k, s, n):
    t = time.time()
    try: p = subprocess.run(['nice', './front', sh[k], s, W, str(n), '0', '1', nt], capture_output=True, text=True, timeout=sec)
    except subprocess.TimeoutExpired: return 'time', sec
    open(f'{out}/{k}-{s}.txt', 'a').write(p.stdout); t = time.time() - t
    if ' none up to ' in p.stdout: return ('none', n), t
    m = re.search(r' n=(\d+) SAT.*?(MINIMAL)?$', p.stdout, re.M)
    if m: return ('found', int(m.group(1)), bool(m.group(2))), t
    return 'width', t
only = sys.argv[6:]; done = {}
if os.path.exists(f'{out}/RESULT.txt'): done = {tuple(l.split()[:2]): l for l in open(f'{out}/RESULT.txt') if 'PROVED' in l}
cells = sorted(((SM.get(f'{r[0]} {h}', int(v)), r[0], h) for r in rows for h, v in zip(head, r[1:]) if v.isdigit()), key=lambda a: a[0])
for n, k, h in cells:
    if (k, h) in done or only and f'{k}:{h}' not in only: continue
    syms = [h] if h != 'rot' else ['rotC', 'rotE', 'rotV'] if which == 'hexominoes' else ['rotC']; ok = True; hit = False; note = []; tm = 0
    for s in syms:
        if (k, s) in forbid: note.append(s + ':weight'); continue
        r, t = front(k, s, n); tm += t
        if r in ('time', 'width') or r[0] == 'found' and not r[2]:
            if r[0] == 'found' and r[1] == n: hit = True
            r2, t = front(k, s, n - 2); tm += t; note.append(f'{s}:{r}/{r2}'.replace(' ', '')); ok &= r2 == ('none', n - 2)
        elif r[0] == 'found': note.append(f'{s}:{r[1]}'); ok &= r[1] == n; hit = True
        else: note.append(f'{s}:none')
    line = f'{k} {h} {n} {"PROVED" if ok else "open"} {"found" if hit else "not-found"} {" ".join(note)} {tm:.0f}s'; print(time.strftime('%H:%M'), line, flush=True); open(f'{out}/RESULT.txt', 'a').write(line + '\n')
