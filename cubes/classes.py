#!/usr/bin/env python3
"""classes.py : the 31 symmetry classes of even order (names of W. F. Lunnon, as on Sicherman's pages) as groups of signed permutations; which class contains which. Run alone it checks that these are all."""
import itertools, re
CLASS = {'E4': ('t', '-xyz'), 'F5': ('q', 'yxz'), 'B6': ('z', '-x-yz'), 'C4': ('g', 'yx-z'), 'K6': ('i', '-x-y-z'),
 'CE3': ('v', 'xy-z+yxz'), 'BE4': ('s', 'xy-z+-x-yz'), 'A12': ('j', '-yxz'), 'EE4': ('h', '-xyz+x-yz'), 'BF6': ('w', 'yxz+-y-xz'), 'CK6': ('n', 'yx-z+-x-y-z'), 'BB10': ('b', '-x-yz+x-y-z'), 'J10': ('y', '-yx-z'), 'BC10': ('u', '-x-yz+yx-z'),
 'FF4': ('d', 'yzx+yxz'), 'H12': ('h12', 'yzx+-x-y-z'), 'CD10': ('cd10', 'yzx+-y-x-z'),
 'EF6': ('f', '-yxz+-xyz'), 'EFF7': ('e', 'yxz+-y-xz+xy-z'), 'EEE6': ('eee6', '-xyz+x-yz+xy-z'), 'CJ6': ('cj6', '-yx-z+-xyz'), 'AB16': ('ab16', '-yxz+x-y-z'), 'AE8': ('ae8', '-yxz+xy-z'), 'BFF8': ('bff8', '-yx-z+x-y-z'),
 'CF6': ('cf6', 'yzx+yxz+-x-y-z'), 'BD34': ('bd34', 'yzx+-x-yz'), 'BBC2': ('k', '-yxz+-xyz+xy-z'), 'DEE25': ('dee25', 'yzx+-x-yz+-x-y-z'), 'R56': ('r56', 'yzx+-yxz'), 'CCC20': ('ccc20', 'yzx+yxz+-x-yz'), 'G1': ('full', 'yzx+-yxz+-x-y-z')}
SHAPE = {'I': '#####', 'L': '####/#...', 'Y': '####/.#..', 'P': '###/##.', 'U': '###/#.#', 'V': '###/#../#..', 'N': '##../.###', 'T': '#../###/#..', 'F': '#../###/.#.', 'Z': '#../###/..#', 'W': '#../##./.##', 'X': '.#./###/.#.',
 'K': '###/#..|#../...', 'M': '###/.#.|.#./...', 'B': '###/...|.#./.#.', 'Q': '##/#.|#./#.', 'A': '#./##|##/..', 'E': '###/.#.|#../...', 'S': '###/..#|#../...', 'H': '##./.##|#../...', 'R': '##./.#.|.##/...', 'G': '##./...|.#./.##', 'J': '#../###|#../...'}
def gen(s): return [tuple((-1 if u[0] == '-' else 1) * ('xyz'.index(u[-1]) + 1) for u in re.findall('-?[xyz]', g)) for g in s.split('+')]
def mul(a, b): return tuple((1 if i > 0 else -1) * b[abs(i) - 1] for i in a)
def close(g):
    G = {(1, 2, 3)} | set(g)
    while True:
        H = {mul(a, b) for a in G for b in G}
        if H == G: return frozenset(G)
        G = H | G
ALL = [tuple(s * p for s, p in zip(t, q)) for q in itertools.permutations((1, 2, 3)) for t in itertools.product((1, -1), repeat=3)]
def inv(a): return next(b for b in ALL if mul(a, b) == (1, 2, 3))
def conj(G): return {frozenset(mul(mul(a, g), inv(a)) for g in G) for a in ALL}
GROUP = {n: close(gen(g)) for n, (_, g) in CLASS.items()}
CONJ = {n: conj(G) for n, G in GROUP.items()}
def inside(a, b): return any(H <= GROUP[b] for H in CONJ[a])       # class a in class b
def front(n, a, s, M, W, nt, sec, more=()):
    """front3g for one case. FF4 and CD10 need a run for every place of the first cube. -> its answer, or 'time'"""
    import subprocess, os
    starts = ['0']
    if n in ('FF4', 'CD10'): D = (5 * int(M) - 1) // (3 if n == 'FF4' else 6); D = min(D, 2) if more else D; starts = [str(e) for d in range(D + 1) for e in ((d, -d) if d else (0,))]
    best = ''; last = 'time'
    for st in starts:
        try: out = subprocess.run(['nice', './front3g', SHAPE[a], CLASS[n][1], str(M), '0' if s == '-' else '1', str(W), str(nt), *more], capture_output=True, text=True, timeout=float(sec), env=os.environ | {'START': st}).stdout
        except subprocess.TimeoutExpired: out = 'time'
        if len(starts) == 1: return out
        if ' tiles (' in out or out == 'time' or 'nothing found' in out: 
            if not more: return out                      # one gap is enough: nothing is proved
        elif 'COMPLETE' in out: last = out
        elif 'copies: ' in out: best = out; k = int(out.split('copies: ')[1].split()[0]); M = min(M, k); 
        if best and not more: return best
        if best: return best
    return best or last
if __name__ == '__main__':
    S = {frozenset([(1, 2, 3)])}; new = set(S)
    while new: new = {close(H | {a}) for H in new for a in ALL} - S; S |= new
    cl = set(map(frozenset, (conj(G) for G in S))); print(len(S), 'subgroups,', len(cl), 'classes, of even order', sum(len(next(iter(c))) % 2 == 0 for c in cl)); mine = {frozenset(c) for c in CONJ.values()}; print(len(mine), 'here, all among them:', mine <= cl, {n: len(G) for n, G in GROUP.items()})
