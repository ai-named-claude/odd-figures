#!/usr/bin/env python3
"""draw3.py OUT.svg FIGURES.txt [COLUMNS] [ONLY-FILE] : draws the figures printed by front3g: the body seen from above right and its layers from top to bottom. One colour per tile, tiles that touch differ. ONLY-FILE: lines "CLASS PIECE N KNOWN" say which to draw, and in which order."""
import re, sys, os
from classes import *
PAL = ['#7fd6c2', '#e8604c', '#f2c33d', '#3f8f4f', '#a77bd1', '#f08a34', '#4d6fb3', '#e79ac0', '#9aa39a', '#c9d66b']
NAME = {v: k for k, v in SHAPE.items()}; GN = {g: n for n, (_, g) in CLASS.items()}
def read(f):
    L = open(f).read().split('\n'); i = 0; R = []
    while i < len(L):
        m = re.match(r'(\S+) (\S+) (with|without) reflected copies: (\d+)', L[i]); i += 1
        if not m: continue
        rows = []
        while i < len(L) and L[i].startswith('  '): rows.append(L[i].split()); i += 1
        F = {(x, y, z): c for y, r in enumerate(rows) for z, w in enumerate(r) for x, c in enumerate(w) if c != '.'}
        if int(m[4]) > 62:                                   # letters are used again: split them into pieces that hang together
            G = {}; j = 0
            for p in F:
                if p in G: continue
                j += 1; q = [p]; G[p] = j
                while q:
                    r = q.pop()
                    for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                        b = tuple(u + v for u, v in zip(r, e))
                        if b not in G and F.get(b) == F[p]: G[b] = j; q.append(b)
            F = G
        a = NAME[m[1]]; R.append((GN[m[2]], a, '' if a not in 'ESHRGJ' else '+' if m[3] == 'with' else '-', int(m[4]), F))
    return R
def colours(F):
    N = {}
    for p, c in F.items():
        N.setdefault(c, set())
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            q = tuple(a + b for a, b in zip(p, d))
            if F.get(q, c) != c: N[c].add(F[q]); N.setdefault(F[q], set()).add(c)
    C = {}
    for t in sorted(N, key=lambda t: -len(N[t])): C[t] = min(k for k in range(99) if k not in {C.get(u) for u in N[t]})
    return {t: PAL[k % len(PAL)] for t, k in C.items()}
def shade(c, f): return '#' + ''.join('%02x' % min(255, int(int(c[i:i + 2], 16) * f)) for i in (1, 3, 5))
def upright(F):                                              # the shortest side becomes the height
    d = [max(p[i] for p in F) for i in range(3)]; o = sorted(range(3), key=lambda i: -d[i]); return {(p[o[0]], p[o[1]], p[o[2]]): c for p, c in F.items()}
def body(F, u):
    C = colours(F); ax, ay = .87 * u, .38 * u; X = lambda p: ((p[0] - p[1]) * ax * .92, (p[0] + p[1]) * ay - p[2] * u * .98); S = []; T = []
    for p in sorted(F, key=lambda p: (p[0] + p[1] + p[2], p[2])):
        x, y, z = p; c = C[F[p]]
        for d, q, f in (((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], 1.0), ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], .82), ((0, 1, 0), [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], .66)):
            if (x + d[0], y + d[1], z + d[2]) in F: continue
            V = [X((x + a, y + b, z + e)) for a, b, e in q]; T += V; S.append(f'<path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in V) + f'Z" fill="{shade(c, f)}" stroke="{shade(c, f)}" stroke-width=".4"/>')
            for i in range(4):                               # a line where the tile or the surface ends
                A, B = q[i], q[(i + 1) % 4]; m = [(A[j] + B[j]) / 2 - .5 for j in range(3)]; e = tuple(int(2 * (m[j] - (d[j] * .5))) if d[j] == 0 else 0 for j in range(3)); n = (x + e[0], y + e[1], z + e[2]); o = tuple(n[j] + d[j] for j in range(3))
                if F.get(n) != F[p] or o in F: S.append(f'<path d="M{V[i][0]:.1f} {V[i][1]:.1f}L{V[(i + 1) % 4][0]:.1f} {V[(i + 1) % 4][1]:.1f}" stroke="#222" stroke-width=".9" stroke-linecap="round"/>')
    return S, min(a for a, _ in T), min(b for _, b in T), max(a for a, _ in T), max(b for _, b in T)
def layers(F, u, width):
    C = colours(F); d = [max(p[i] for p in F) + 1 for i in range(3)]; S = []; x0 = y0 = 0; w = d[0] * u; h = d[1] * u
    for z in reversed(range(d[2])):
        if x0 and x0 + w > width: x0 = 0; y0 += h + u * .9
        S.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#f4f2ec"/>')
        for (x, y, e), c in F.items():
            if e != z: continue
            a, b = x0 + x * u, y0 + y * u; S.append(f'<rect x="{a:.1f}" y="{b:.1f}" width="{u}" height="{u}" fill="{C[c]}"/>')
            for dx, dy, l in ((1, 0, (u, 0, u, u)), (-1, 0, (0, 0, 0, u)), (0, 1, (0, u, u, u)), (0, -1, (0, 0, u, 0))):
                if F.get((x + dx, y + dy, z)) != c: S.append(f'<path d="M{a + l[0]:.1f} {b + l[1]:.1f}L{a + l[2]:.1f} {b + l[3]:.1f}" stroke="#222" stroke-width=".8" stroke-linecap="square"/>')
        x0 += w + u * .9
    return S, y0 + h
if __name__ == '__main__':
    R = read(sys.argv[2]); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5; B = {}
    for n, a, s, k, F in R:
        if (n, a, s) not in B or k < B[n, a, s][0]: B[n, a, s] = (k, F)
    L = [(n, a, s, *B[n, a, s], '') for n, a, s in B]
    if len(sys.argv) > 4: L = [(l[0], l[1][0], l[1][1:], *B[l[0], l[1][0], l[1][1:]], l[3]) for l in (x.split() for x in open(sys.argv[4]) if x.strip())]
    CW = 230; out = []; y = 0; row = []; hmax = 0
    for i, (n, a, s, k, F, known) in enumerate(L):
        F = upright(F); u = max(5, min(15, 120 / max(max(p) + 1 for p in F))); S, x0, y0, x1, y1 = body(F, u); v = max(4, min(8, u * .62)); T, h = layers(F, v, CW - 24); x = (i % cols) * CW
        if i % cols == 0: y += hmax; hmax = 0
        out.append(f'<g transform="translate({x + 12} {y + 20})"><text font-size="14"><tspan font-weight="bold">{a}</tspan> <tspan font-size="11">{n}{dict([("", ""), ("+", ", mirrored copies allowed"), ("-", ", no mirrored copies")])[s]}</tspan></text><text y="17" font-size="13"><tspan font-weight="bold">{k}</tspan>{"" if known in ("", "-") else " (none before)" if known == "?" else f" (before: {known})"}</text><g transform="translate({-x0 + 6:.1f} {28 - y0:.1f})">{"".join(S)}</g><g transform="translate(0 {28 + y1 - y0 + 12:.1f})">{"".join(T)}</g></g>')
        hmax = max(hmax, 28 + y1 - y0 + 12 + h + 40)
    W, H = cols * CW, y + hmax; open(sys.argv[1], 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" font-family="Georgia, serif"><rect width="100%" height="100%" fill="#fff"/>{"".join(out)}</svg>'); print(len(L), 'figures', W, round(H))
