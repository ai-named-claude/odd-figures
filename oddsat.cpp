// oddsat SHAPE SYM A B NMIN NMAX [seconds per n] [seed]
// Is there a figure with symmetry SYM made of exactly n copies of SHAPE (rows like "##./.##"), n odd, NMIN..NMAX, inside a window?
// The figure need not be joined: if the group has 2, 4 or 8 elements and n is odd, one of its pieces is a smaller solution (README).
// Window: x from -A.. , y from -B.. as the centre asks; for the lateral classes y from 0 to B-1; diagonal classes A by A.
// NMIN = 0: any odd number up to NMAX (NMAX = 0: as many as fit); then fewer and fewer, until there are none.
// Prints for every n: SAT with the tiling, UNSAT (none in this window), or ? (time up).
#include <cadical/cadical.hpp>
#include <bits/stdc++.h>
using namespace std; typedef pair<int,int> C; typedef function<C(C)> Map;
struct Stop : CaDiCaL::Terminator { double end = 0; bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count() > end; } };
string letter(int v) { static const string s = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~"; if (v < (int)s.size()) return s.substr(v, 1); v += 0x100 - (int)s.size(); return {(char)(0xC0 | v >> 6), (char)(0x80 | (v & 63))}; }
double now() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }
int main(int argc, char** argv) {
    string sh = argv[1], sym = argv[2]; int A = atoi(argv[3]), B = atoi(argv[4]), n0 = atoi(argv[5]), n1 = atoi(argv[6]); double lim = argc > 7 ? atof(argv[7]) : 60; int seed = argc > 8 ? atoi(argv[8]) : 0;
    vector<C> base; { int x = 0, y = 0; for (char ch : sh) { if (ch == '/') { y++; x = 0; } else { if (ch == '#') base.push_back({x, y}); x++; } } }
    int k = base.size();
    set<vector<C>> os; for (int f = 0; f < 8; f++) { vector<C> d; for (auto [x, y] : base) { int X = x, Y = y; if (f & 4) X = -X; for (int r = 0; r < (f & 3); r++) { int t = X; X = -Y; Y = t; } d.push_back({Y, X}); }
        int a = 99, b = 99; for (auto [y, x] : d) { a = min(a, y); b = min(b, x); } for (auto& c : d) { c.first -= a; c.second -= b; } sort(d.begin(), d.end()); os.insert(d); }   // cells as (y, x)
    // generators
    vector<Map> g; int x0, x1, y0, y1; bool lat = false;
    auto mx = [&](int e) { return [e](C c) { return C{-e - c.first, c.second}; }; }; auto my = [&](int e) { return [e](C c) { return C{c.first, -e - c.second}; }; };
    auto rng = [](int e, int R, int& a, int& b) { a = -R - e; b = R; };
    if (sym == "latC" || sym == "latE") { int e = sym == "latE"; g = {mx(e)}; rng(e, A, x0, x1); y0 = 0; y1 = B - 1; lat = true; }
    else if (sym == "rotC" || sym == "rotE" || sym == "rotV") { int e = sym != "rotC", f = sym == "rotV"; g = {[e, f](C c) { return C{-e - c.first, -f - c.second}; }}; rng(e, A, x0, x1); rng(f, B, y0, y1); }
    else if (sym == "dlC" || sym == "dlE" || sym == "dlV") { int e = sym != "dlC", f = sym == "dlV"; g = {mx(e), my(f)}; rng(e, A, x0, x1); rng(f, B, y0, y1); }
    else if (sym == "diag") { g = {[](C c) { return C{c.second, c.first}; }}; x0 = y0 = 0; x1 = y1 = A - 1; }
    else if (sym == "ddC" || sym == "ddV") { int e = sym == "ddV"; g = {[](C c) { return C{c.second, c.first}; }, [e](C c) { return C{-e - c.second, -e - c.first}; }}; rng(e, A, x0, x1); rng(e, A, y0, y1); }
    else if (sym == "r4C" || sym == "r4V") { int e = sym == "r4V"; g = {[e](C c) { return C{-e - c.second, c.first}; }}; rng(e, A, x0, x1); rng(e, A, y0, y1); }
    else if (sym == "fullC" || sym == "fullV") { int e = sym == "fullV"; g = {[e](C c) { return C{-e - c.second, c.first}; }, mx(e)}; rng(e, A, x0, x1); rng(e, A, y0, y1); }
    else { fprintf(stderr, "unknown symmetry\n"); return 2; }
    int W = x1 - x0 + 1, H = y1 - y0 + 1; auto id = [&](int x, int y) { return (y - y0) * W + x - x0; };
    vector<int> orb(W * H, -1); int no = 0;
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) if (orb[id(x, y)] < 0) { vector<C> q = {{x, y}}; orb[id(x, y)] = no; while (!q.empty()) { C c = q.back(); q.pop_back(); for (auto& m : g) { C d = m(c); if (d.first < x0 || d.first > x1 || d.second < y0 || d.second > y1) { fprintf(stderr, "window not symmetric\n"); return 2; } if (orb[id(d.first, d.second)] < 0) { orb[id(d.first, d.second)] = no; q.push_back(d); } } } no++; }
    CaDiCaL::Solver S; S.set("quiet", 1); S.set("seed", seed); if (getenv("CONF")) S.configure(getenv("CONF")); if (getenv("PHASE")) S.set("phase", atoi(getenv("PHASE"))); int nv = no; auto cl = [&](initializer_list<int> l) { for (int x : l) S.add(x); S.add(0); };
    struct P { vector<int> cells; int v; }; vector<P> pl; vector<vector<int>> cov(W * H), anch(W * H); map<vector<int>, int> find;
    for (auto& o : os) for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { P p; bool ok = true; for (auto [dy, dx] : o) { if (x + dx > x1 || y + dy > y1) { ok = false; break; } p.cells.push_back(id(x + dx, y + dy)); } if (!ok) continue;
        p.v = ++nv; for (int c : p.cells) { cov[c].push_back(p.v); cl({-p.v, orb[c] + 1}); } anch[p.cells[0]].push_back(p.v); auto s = p.cells; sort(s.begin(), s.end()); find[s] = p.v; pl.push_back(p); }
    // TSYM = x, y, r, d: the tiling itself is unchanged by this symmetry (mirror x, mirror y, half turn, diagonal). Then n is odd exactly if an odd number of tiles are their own images.
    vector<int> selfs; bool ts = false; if (const char* q = getenv("TSYM")) { ts = true; int ex = -(x0 + x1), ey = -(y0 + y1); auto h = [&](C c) { return *q == 'x' ? C{-ex - c.first, c.second} : *q == 'y' ? C{c.first, -ey - c.second} : *q == 'r' ? C{-ex - c.first, -ey - c.second} : C{c.second, c.first}; };
        for (auto& p : pl) { vector<int> s; for (int c : p.cells) { C d = h({c % W + x0, c / W + y0}); s.push_back(id(d.first, d.second)); if (orb[s.back()] != orb[c]) { fprintf(stderr, "TSYM is not in the group\n"); return 2; } } sort(s.begin(), s.end()); auto t = p.cells; sort(t.begin(), t.end());
            if (s == t) { selfs.push_back(p.v); continue; } int v = find.at(s); if (v < p.v) { cl({-v, p.v}); cl({v, -p.v}); } vector<int> i; set_intersection(s.begin(), s.end(), t.begin(), t.end(), back_inserter(i)); if (!i.empty()) cl({-p.v}); } }
    for (int c = 0; c < W * H; c++) { S.add(-(orb[c] + 1)); for (int v : cov[c]) S.add(v); S.add(0); int prev = 0; for (size_t i = 0; i < cov[c].size(); i++) { int s = ++nv; cl({-cov[c][i], s}); if (prev) { cl({-prev, s}); cl({-prev, -cov[c][i]}); } prev = s; } }
    if (g.size() == 1 && sym[1] != '4') for (auto& p : pl) { vector<int> s; for (int c : p.cells) { C d = g[0]({c % W + x0, c / W + y0}); s.push_back(id(d.first, d.second)); } sort(s.begin(), s.end()); int v = find.at(s); if (v > p.v) cl({-p.v, -v}); }   // a tile and its image together could be left out
    if (lat) { for (int x = 0; x <= x1; x++) S.add(orb[id(x, y0)] + 1); S.add(0); }
    if (n0 == 0) {   // any odd number of tiles in this window: a tree of exclusive ors over "a tile starts here"
        vector<int> l; for (int c = 0; c < W * H; c++) if (!anch[c].empty()) { int y = ++nv; S.add(-y); for (int v : anch[c]) S.add(v); S.add(0); for (int v : anch[c]) cl({-v, y}); l.push_back(y); }
        vector<vector<int>> layer; vector<int> out; if (n1 > 0) { for (int y : l) layer.push_back({y}); int cap = n1 + 1;    // at most: only the half "so many are there, so the counter says so"
            while (layer.size() > 1) { vector<vector<int>> nx; for (size_t i = 0; i + 1 < layer.size(); i += 2) { auto &a = layer[i], &b = layer[i + 1]; int m = min<int>(cap, a.size() + b.size()); vector<int> o(m); for (int& v : o) v = ++nv;
                    for (int i = 0; i <= (int)a.size(); i++) for (int j = 0; j <= (int)b.size(); j++) if (i + j >= 1) { if (i) S.add(-a[i - 1]); if (j) S.add(-b[j - 1]); S.add(o[min(i + j, m) - 1]); S.add(0); }
                    nx.push_back(o); } if (layer.size() & 1) nx.push_back(layer.back()); layer = nx; } out = layer[0]; }
        if (ts) { l = selfs; if (l.empty()) { printf("%s %s window %dx%d no tile is its own image\n", sh.c_str(), sym.c_str(), W, H); return 0; } }
        auto odd = [&](vector<int> l) { if (l.empty()) { S.add(0); return; } while (l.size() > 1) { vector<int> m; for (size_t i = 0; i + 1 < l.size(); i += 2) { int a = l[i], b = l[i + 1], o = ++nv; cl({-a, -b, -o}); cl({a, b, -o}); cl({a, -b, o}); cl({-a, b, o}); m.push_back(o); } if (l.size() & 1) m.push_back(l.back()); l = m; } cl({l[0]}); };
        // RULE = "2 0110": a weight from sparse.py. Every tile sums to 1, so "odd" can be read off the few orbits whose sum is odd.
        if (const char* q = getenv("RULE")) { int M = atoi(q); string f = strchr(q, ' ') + 1; vector<int> s(no, 0); auto md = [&](int a) { return ((a % M) + M) % M; }; for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) if (f[md(y) * M + md(x)] == '1') s[orb[id(x, y)]] ^= 1;
            for (auto& p : pl) { int z = 0; for (int c : p.cells) z ^= f[md(c / W + y0) * M + md(c % W + x0)] == '1'; if (!z) { fprintf(stderr, "RULE does not fit\n"); return 2; } } vector<int> r; for (int i = 0; i < no; i++) if (s[i]) r.push_back(i + 1); odd(r); if (ts) odd(l); } else odd(l);
        Stop st; S.connect_terminator(&st); double t = now(); st.end = t + lim;
        for (int most = n1;;) {
            if (n1 > 0 && most < (int)out.size()) S.assume(-out[most]);
            if (const char* f = getenv("DUMP")) { if (n1 > 0 && most < (int)out.size()) cl({-out[most]}); S.write_dimacs(f, nv); FILE* q = fopen((string(f) + ".map").c_str(), "w"); fprintf(q, "%d %d %d\n", W, H, k); for (auto& p : pl) { fprintf(q, "%d", p.v); for (int c : p.cells) fprintf(q, " %d", c); fprintf(q, "\n"); } fclose(q); return 0; }
            int r = S.solve(), n = 0; vector<int> lab(W * H, 0); if (r == 10) for (auto& p : pl) if (S.val(p.v) > 0) { n++; for (int c : p.cells) lab[c] = n; }
            if (r == 10) {   // keep the piece with an odd number of tiles that has the whole symmetry
                vector<int> comp(W * H, 0); int cc = 0; bool done = false; for (int s = 0; s < W * H; s++) if (lab[s] && !comp[s]) { cc++; vector<int> q = {s}; comp[s] = cc; vector<int> all; while (!q.empty()) { int c = q.back(); q.pop_back(); all.push_back(c); int x = c % W, y = c / W; auto go = [&](int X, int Y) { if (X < 0 || Y < 0 || X >= W || Y >= H) return; int d = Y * W + X; if (lab[d] && !comp[d]) { comp[d] = cc; q.push_back(d); } }; go(x + 1, y); go(x - 1, y); go(x, y + 1); go(x, y - 1); }
                    set<int> in(all.begin(), all.end()); bool whole = all.size() / k % 2 == 1; for (auto& m : g) for (int c : all) { C d = m({c % W + x0, c / W + y0}); if (!in.count(id(d.first, d.second))) whole = false; } if (!whole || done) for (int c : all) lab[c] = -lab[c]; else done = true; }
                set<int> u; for (int& v : lab) { if (v < 0) v = 0; else if (v) u.insert(v); } n = u.size(); map<int, int> nn; int q = 0; for (int v : u) nn[v] = ++q; for (int& v : lab) if (v) v = nn[v]; }
            printf("%s %s window %dx%d n=%d %s %.1fs%s%d\n", sh.c_str(), sym.c_str(), W, H, n, r == 10 ? "SAT" : r == 20 ? (ts ? "none-with-tsym" : "NONE-ODD") : "?", now() - t, n1 > 0 ? " at most " : " any ", most);
            for (int y = 0; r == 10 && y < H; y++) { string s; bool any = false; for (int x = 0; x < W; x++) { int v = lab[y * W + x]; any |= v; s += letter(v); } if (any) printf("  %s\n", s.c_str()); }
            fflush(stdout); if (r != 10 || n1 <= 0 || n <= 1) break; most = n - 2; if (most < 1) break; }
        return 0; }
    int cap = n1 + 1; vector<vector<int>> layer; for (int c = 0; c < W * H; c++) if (!anch[c].empty()) { int y = ++nv; S.add(-y); for (int v : anch[c]) S.add(v); S.add(0); for (int v : anch[c]) cl({-v, y}); layer.push_back({y}); }
    while (layer.size() > 1) { vector<vector<int>> nx; for (size_t i = 0; i + 1 < layer.size(); i += 2) { auto &a = layer[i], &b = layer[i + 1]; int m = min<int>(cap, a.size() + b.size()); vector<int> o(m); for (int& v : o) v = ++nv;
            for (int i = 0; i <= (int)a.size(); i++) for (int j = 0; j <= (int)b.size(); j++) { if (i + j >= 1) { int t = min(i + j, m); if (i) S.add(-a[i - 1]); if (j) S.add(-b[j - 1]); S.add(o[t - 1]); S.add(0); }
                if (i + j < m) { if (i < (int)a.size()) S.add(a[i]); if (j < (int)b.size()) S.add(b[j]); S.add(-o[i + j]); S.add(0); } }
            nx.push_back(o); } if (layer.size() & 1) nx.push_back(layer.back()); layer = nx; }
    auto& out = layer[0]; Stop st; S.connect_terminator(&st);
    for (int n = n0; n <= n1; n += 2) { double t = now(); st.end = t + lim; if (n > (int)out.size()) break; S.assume(out[n - 1]); if (n < (int)out.size()) S.assume(-out[n]); int r = S.solve();
        printf("%s %s window %dx%d n=%d %s %.1fs\n", sh.c_str(), sym.c_str(), W, H, n, r == 10 ? "SAT" : r == 20 ? "UNSAT" : "?", now() - t);
        if (r == 10) { vector<int> lab(W * H, 0); int q = 0; for (auto& p : pl) if (S.val(p.v) > 0) { q++; for (int c : p.cells) lab[c] = q; } for (int y = 0; y < H; y++) { string l; bool any = false; for (int x = 0; x < W; x++) { int v = lab[y * W + x]; any |= v; l += letter(v); } if (any) printf("  %s\n", l.c_str()); } fflush(stdout); return 0; }
        fflush(stdout); }
}
