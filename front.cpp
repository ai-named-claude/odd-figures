// front SHAPE SYM WIDTH NMAX NOISE SEED [THREADS] : the smallest figure with symmetry SYM from an odd number (at most NMAX) of copies of SHAPE.
// All partial figures of 1, 2, 3 ... tiles side by side. A cell is open if it is an image of a covered cell and not covered itself. The open cell with the fewest possible tiles is covered in every possible way.
// Partial figures that cover the same cells (or mirrored ones) are kept once. If a level has more than WIDTH, those with the lowest score go on (score: open cells, tiles still needed, NOISE).
// "COMPLETE: none up to N" means that WIDTH was never reached: a proof, up to two different figures having the same 64-bit hash. Otherwise silence proves nothing.
// STOP=1: give up as soon as anything is cut. With a huge NMAX (2000) and a fixed beginning (mirror, or an odd tile around its centre) "COMPLETE" then says that there is no such figure at all.
// TSYM = i: only tilings that are unchanged by element i of the group (order as in the code); tiles are then placed in pairs.
#include <bits/stdc++.h>
#include <thread>
#include <atomic>
using namespace std; typedef uint64_t u64;
const int Z = 192, O = 96, NN = Z * Z; int k, ng, no, tsym = -1, N, W; double noise, lbw = 0; vector<vector<int>> ori; vector<int> gm[8]; vector<array<int, 8>> om; vector<u64> zob; vector<char> together;   // together: offsets at which one tile can cover both cells
struct Node { int parent, tile; }; struct Kid { u64 h; int parent; unsigned ts; };           // ts: tile (19 bits) and score (13 bits)
inline int id(int x, int y) { return (y + O) * Z + x + O; }
vector<vector<int>> dead; vector<int> start; vector<vector<Node>> lev; vector<vector<u64>> hs; const int B = 256; atomic<bool> cut{false};
inline int image(int t, int i) { int c = t / no, o = t % no, b = NN; for (int q : ori[o]) b = min(b, gm[i][c + q]); return b * no + om[i][o]; }
struct Work {
    vector<signed char> own, need, blk; vector<int> put, needed, T, have, op, mine, op2; mt19937_64 R; vector<Kid> kids[3][B]; long long grown = 0; int root = 0;
    Work() : own(NN), need(NN), blk(NN) {}
    void clear() { for (int q : put) own[q] = blk[q] = 0; for (int q : needed) need[q] = 0; put.clear(); needed.clear(); }
    void lay(int t) { int c = t / no; for (int q : ori[t % no]) { int d = c + q; own[d] = blk[d] = 1; put.push_back(d); if (!need[d]) { need[d] = 1; needed.push_back(d); } for (int i = 0; i < ng; i++) { int u = gm[i][d]; if (!need[u]) { need[u] = 1; needed.push_back(u); } } } }
    inline bool fr(int t) { int c = t / no; for (int q : ori[t % no]) if (blk[c + q]) return false; return true; }
    void bury(int r, bool on) { for (int q : dead[r]) { if (on) blk[q] |= 2; else blk[q] &= 1; for (int j = 0; j < ng; j++) if (on) blk[gm[j][q]] |= 2; else blk[gm[j][q]] &= 1; } }
    void child(int parent, int t, int depth) {
        int u = t, step = 1; if (tsym >= 0) { u = image(t, tsym); if (u != t) { step = 2; if (!fr(u)) return; for (int a : ori[t % no]) for (int b : ori[u % no]) if (t / no + a == u / no + b) return; } }
        if (depth + step > N) return; mine.clear(); int nu = 0; bool bad = false;
        for (int w = 0; w < step; w++) { int v = w ? u : t, c = v / no; if (abs(c % Z - O) > O - 14 || abs(c / Z - O) > O - 14) { cut = true; bad = true; break; } for (int q : ori[v % no]) { int d = c + q; if (!need[d]) nu++; if (need[d] != 3) { if (!need[d]) mine.push_back(d); else if (need[d] == 1) mine.push_back(-d); need[d] = 3; } for (int i = 0; i < ng; i++) { int y = gm[i][d]; if (!need[y]) { need[y] = 2; mine.push_back(y); nu++; } } } }
        // need: 1 needed before, 2 needed now, 3 covered by this step
        op2.clear(); if (!bad) { for (int q : op) if (need[q] == 1) op2.push_back(q); for (int q : mine) if (q > 0 && need[q] == 2) op2.push_back(q); }
        for (int q : mine) if (q > 0) need[q] = 0; else need[-q] = 1;
        if (bad || (int)needed.size() + nu > k * N) return; int o = op2.size(), lb = (o + k - 1) / k; if (lb + depth + step > N) return;
        if (o) { int ch[128], n = 0; for (int q : op2) { bool far = true; for (int j = 0; j < n && far; j++) { int dx = abs(q % Z - ch[j] % Z), dy = abs(q / Z - ch[j] / Z); if (dx < k && dy < k && together[dy * k + dx]) far = false; } if (far && n < 128) ch[n++] = q; } lb = max(lb, n); if (lb + depth + step > N) return; }
        bool all = true, other = false; for (int i = 0; i < ng && all; i++) { int v = image(t, i); if (v == t) continue; other = true; if (v != u && !binary_search(have.begin(), have.end(), v)) all = false; } if (all && other) return;
        u64 h[9]; if (parent >= 0) for (int i = 0; i <= ng; i++) h[i] = hs[depth][(size_t)parent * (ng + 1) + i]; else fill(h, h + 9, 0); add(t, h); if (step == 2) add(u, h); u64 m = *min_element(h, h + ng + 1);
        int s = o == 0 ? 0 : 1 + (int)(4 * (o + lbw * lb + noise * ((R() >> 40) / double(1 << 24)))); kids[(depth + step) % 3][m >> 56].push_back({m, parent, (unsigned)t | (unsigned)min(s, 8191) << 19});
    }
    static void add(int t, u64* h) { int c = t / no; for (int q : ori[t % no]) { int d = c + q; h[0] ^= zob[d]; for (int i = 0; i < ng; i++) h[i + 1] ^= zob[gm[i][d]]; } }
    void tiles(int d, int i) { T.clear(); while (true) { Node& n = lev[d][i]; T.push_back(n.tile); int step = 1; if (tsym >= 0) { int u = image(n.tile, tsym); if (u != n.tile) { T.push_back(u); step = 2; } } if (n.parent < 0) { root = -1 - n.parent; return; } d -= step; i = n.parent; } }
    void expand(int d, int i) {
        tiles(d, i); clear(); for (int t : T) lay(t); bury(root, true); have = T; sort(have.begin(), have.end()); grown++; op.clear(); for (int q : needed) if (!own[q]) op.push_back(q); int m = 1000, cell = -1;
        for (int q : op) { int c = 0; for (int o = 0; o < no && c < m; o++) for (int a : ori[o]) if (fr((q - a) * no + o) && ++c >= m) break; if (c < m) { m = c; cell = q; if (!m) break; } }
        if (!op.empty() && m > 0) for (int o = 0; o < no; o++) for (int a : ori[o]) { int t = (cell - a) * no + o; if (fr(t)) child(i, t, d); }
        bury(root, false);
    }
};
int main(int argc, char** argv) {
    string sh = argv[1], sym = argv[2]; W = atoi(argv[3]); N = atoi(argv[4]); noise = atof(argv[5]); int seed = atoi(argv[6]), nt = argc > 7 ? atoi(argv[7]) : 1; if (const char* q = getenv("TSYM")) tsym = atoi(q); if (const char* q = getenv("LB")) lbw = atof(q);
    vector<pair<int,int>> base; { int x = 0, y = 0; for (char ch : sh) { if (ch == '/') { y++; x = 0; } else { if (ch == '#') base.push_back({y, x}); x++; } } } k = base.size();
    auto norm = [](vector<pair<int,int>> d) { sort(d.begin(), d.end()); auto z = d[0]; vector<int> v; for (auto [y, x] : d) v.push_back((y - z.first) * Z + x - z.second); return v; };
    set<vector<int>> os; together.assign(k * k, 0); for (int f = 0; f < 8; f++) { vector<pair<int,int>> d; for (auto [y, x] : base) { int X = f & 1 ? -x : x, Y = f & 2 ? -y : y; if (f & 4) swap(X, Y); d.push_back({Y, X}); } os.insert(norm(d)); for (auto a : d) for (auto b : d) together[abs(a.first - b.first) * k + abs(a.second - b.second)] = 1; } ori.assign(os.begin(), os.end()); no = ori.size();
    typedef function<pair<int,int>(int,int)> M; vector<M> g; int e = sym.back() == 'E' || sym.back() == 'V', f = sym.back() == 'V'; auto P = [](int a, int b) { return pair(a, b); };
    if (sym.substr(0, 3) == "lat") g = {[=](int x, int y) { return P(-e - x, y); }};
    else if (sym.substr(0, 3) == "rot") g = {[=](int x, int y) { return P(-e - x, -f - y); }};
    else if (sym.substr(0, 2) == "dl") g = {[=](int x, int y) { return P(-e - x, y); }, [=](int x, int y) { return P(x, -f - y); }, [=](int x, int y) { return P(-e - x, -f - y); }};
    else if (sym == "diag") g = {[=](int x, int y) { return P(y, x); }};
    else if (sym.substr(0, 2) == "dd") g = {[=](int x, int y) { return P(y, x); }, [=](int x, int y) { return P(-f - y, -f - x); }, [=](int x, int y) { return P(-f - x, -f - y); }};
    else if (sym == "r4C") g = {[=](int x, int y) { return P(-y, x); }, [=](int x, int y) { return P(-x, -y); }, [=](int x, int y) { return P(y, -x); }};
    else if (sym == "fullC") g = {[=](int x, int y) { return P(-y, x); }, [=](int x, int y) { return P(-x, -y); }, [=](int x, int y) { return P(y, -x); }, [=](int x, int y) { return P(-x, y); }, [=](int x, int y) { return P(x, -y); }, [=](int x, int y) { return P(y, x); }, [=](int x, int y) { return P(-y, -x); }};
    else if (sym == "r4V") g = {[=](int x, int y) { return P(-1 - y, x); }, [=](int x, int y) { return P(-1 - x, -1 - y); }, [=](int x, int y) { return P(y, -1 - x); }};
    else if (sym == "fullV") g = {[=](int x, int y) { return P(-1 - y, x); }, [=](int x, int y) { return P(-1 - x, -1 - y); }, [=](int x, int y) { return P(y, -1 - x); }, [=](int x, int y) { return P(-1 - x, y); }, [=](int x, int y) { return P(x, -1 - y); }, [=](int x, int y) { return P(y, x); }, [=](int x, int y) { return P(-1 - y, -1 - x); }};
    else return 2;
    ng = g.size(); for (int i = 0; i < ng; i++) { gm[i].assign(NN, 0); for (int y = -O + 2; y < O - 2; y++) for (int x = -O + 2; x < O - 2; x++) { auto [X, Y] = g[i](x, y); gm[i][id(x, y)] = id(X, Y); } }
    om.assign(ng, {}); for (int i = 0; i < ng; i++) for (int o = 0; o < no; o++) { vector<pair<int,int>> d; for (int c : ori[o]) { int q = gm[i][id(0, 0) + c]; d.push_back({q / Z, q % Z}); } auto v = norm(d); om[i][o] = find(ori.begin(), ori.end(), v) - ori.begin(); }
    // a line of cells that every joined figure with this symmetry meets; the first cell of the figure on it, those before it dead (README, "How a complete search is possible")
    if (k % 2 && sym != "diag" && sym.substr(0, 3) != "lat") { if (sym.back() != 'C') return 0; dead.push_back({}); start.push_back(id(0, 0)); }
    else if (sym.substr(0, 3) == "lat") { vector<int> d; for (int y = -1; y > -O + 3; y--) d.push_back(id(0, y)); dead.push_back(d); start.push_back(id(0, 0)); }
    else if (sym == "diag") { vector<int> d; for (int y = -1; y > -O + 3; y--) d.push_back(id(y, y)); dead.push_back(d); start.push_back(id(0, 0)); }
    else { bool dd = sym.substr(0, 2) == "dd"; vector<int> d; for (int q = 0; 4 * q <= k * N + 4; q++) { dead.push_back(d); start.push_back(dd ? id(q, q) : id(q, 0)); d.push_back(start.back()); } }
    mt19937_64 R(seed); zob.resize(NN); for (auto& z : zob) z = R(); lev.resize(N + 3); hs.resize(N + 3); vector<Work> w(nt); for (auto& x : w) x.R.seed(R());
    for (size_t s = 0; s < start.size(); s++) { w[0].bury(s, true); for (int o = 0; o < no; o++) for (int q : ori[o]) { int t = (start[s] - q) * no + o; if (w[0].fr(t)) w[0].child(-1 - (int)s, t, 0); } w[0].bury(s, false); }
    auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }; size_t peak = 0; auto par = [&](auto fn) { vector<thread> th; for (int i = 1; i < nt; i++) th.emplace_back([&, i] { fn(i); }); fn(0); for (auto& t : th) t.join(); };
    for (int d = 1; d <= N; d++) {
        vector<vector<Kid>> bk(B); vector<array<unsigned, 8192>> hist(nt); for (auto& h : hist) h.fill(0); atomic<int> nx{0};
        par([&](int me) { for (int b; (b = nx++) < B;) { auto& v = bk[b]; size_t n = 0; for (auto& x : w) n += x.kids[d % 3][b].size(); v.reserve(n); for (auto& x : w) { auto& y = x.kids[d % 3][b]; v.insert(v.end(), y.begin(), y.end()); vector<Kid>().swap(y); }
                sort(v.begin(), v.end(), [](const Kid& a, const Kid& b) { return a.h != b.h ? a.h < b.h : a.ts != b.ts ? a.ts < b.ts : a.parent < b.parent; }); v.erase(unique(v.begin(), v.end(), [](const Kid& a, const Kid& b) { return a.h == b.h; }), v.end()); for (auto& c : v) hist[me][c.ts >> 19]++; } });
        size_t tot = 0; unsigned lim = 8191; size_t rest = 0; for (unsigned s = 0; s < 8192; s++) { size_t n = 0; for (auto& h : hist) n += h[s]; if (tot + n > (size_t)W) { lim = s; rest = W - tot; tot = W; cut = true; break; } tot += n; if (s == 8191) { lim = 8192; } }
        vector<size_t> off(B + 1, 0); vector<size_t> part(B, 0); for (int b = 0; b < B; b++) { size_t n = 0; for (auto& c : bk[b]) { unsigned s = c.ts >> 19; if (s < lim) n++; else if (s == lim && rest) { rest--; n++; part[b]++; } } off[b + 1] = off[b] + n; }
        lev[d].resize(off[B]); hs[d].resize(off[B] * (ng + 1)); peak = max(peak, off[B]); nx = 0; atomic<int> win{-1};
        par([&](int) { for (int b; (b = nx++) < B;) { size_t j = off[b], p = part[b]; for (auto& c : bk[b]) { unsigned s = c.ts >> 19; if (s > lim || (s == lim && !p)) continue; if (s == lim) p--; int t = c.ts & ((1 << 19) - 1), step = 1, u = t; if (tsym >= 0) { u = image(t, tsym); if (u != t) step = 2; } lev[d][j] = {c.parent, t}; if (s == 0 && (d & 1)) win = (int)j;
                    u64* h = &hs[d][j * (ng + 1)]; if (c.parent >= 0) for (int i = 0; i <= ng; i++) h[i] = hs[d - step][(size_t)c.parent * (ng + 1) + i]; else for (int i = 0; i <= ng; i++) h[i] = 0; Work::add(t, h); if (step == 2) Work::add(u, h); j++; } vector<Kid>().swap(bk[b]); } });
        if (d >= 2) vector<u64>().swap(hs[d - 2]); if (d >= 1 && tsym < 0) vector<u64>().swap(hs[d - 1]);
        if (const char* q = getenv("SHOW")) if (atoi(q) == d) for (size_t j = 0; j < min(lev[d].size(), (size_t)6); j++) {   // look at a level: tiles as letters, open cells as '+'
            w[0].tiles(d, (int)j); map<int, char> mm; int n = 0, a = 999, b = -1, c = 999, e = -1; for (int t : w[0].T) { for (int q : ori[t % no]) mm[t / no + q] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"[n % 52]; n++; } vector<int> k0; for (auto& x : mm) k0.push_back(x.first); for (int x : k0) for (int i = 0; i < ng; i++) if (!mm.count(gm[i][x])) mm[gm[i][x]] = '+';
            for (auto& x : mm) { a = min(a, x.first % Z); b = max(b, x.first % Z); c = min(c, x.first / Z); e = max(e, x.first / Z); } printf("level %d, no. %zu\n", d, j); for (int y = c; y <= e; y++) { printf("  "); for (int x = a; x <= b; x++) putchar(mm.count(y * Z + x) ? mm[y * Z + x] : '.'); puts(""); } }
        if (getenv("STOP") && cut) { printf("%s %s STOP at level %d: %s\n", sh.c_str(), sym.c_str(), d, lim < 8192 ? "too many" : "edge of the board"); return 0; }
        if (getenv("LOUD")) fprintf(stderr, "level %d: %zu%s %.0fs\n", d, off[B], lim < 8192 ? " (cut)" : "", sec());
        if (win >= 0 && getenv("ALL")) {   // how many different figures of this size: cells, up to moving, turning and flipping
            map<vector<pair<int,int>>, vector<int>> fig; for (size_t j = 0; j < lev[d].size(); j++) { w[0].clear(); w[0].tiles(d, (int)j); for (int t : w[0].T) w[0].lay(t); bool open = false; for (int q : w[0].needed) open |= !w[0].own[q]; if (open) continue;
                vector<pair<int,int>> best; for (int f = 0; f < 8; f++) { vector<pair<int,int>> v; for (int q : w[0].put) { int x = q % Z, y = q / Z; if (f & 1) x = -x; if (f & 2) y = -y; if (f & 4) swap(x, y); v.push_back({y, x}); } int a = 1e9, b = 1e9; for (auto& p : v) a = min(a, p.first), b = min(b, p.second); for (auto& p : v) p.first -= a, p.second -= b; sort(v.begin(), v.end()); if (best.empty() || v < best) best = v; } fig.emplace(best, w[0].T); }
            printf("%s %s n=%d DIFFERENT %zu%s\n", sh.c_str(), sym.c_str(), d, fig.size(), cut ? " at least" : ""); int shown = 0; for (auto& [c, T] : fig) { if (shown++ == atoi(getenv("ALL"))) break; int h = 0, b = 0; for (auto& p : c) h = max(h, p.first), b = max(b, p.second); vector<string> g(h + 1, string(b + 1, '.')); for (auto& p : c) g[p.first][p.second] = '#'; for (auto& r : g) printf("  %s\n", r.c_str()); puts(""); } return 0; }
        if (win >= 0) { w[0].tiles(d, win); map<int, char> mm; int a = 999, b = -1, c = 999, e = -1, j = 0; for (int t : w[0].T) { for (int q : ori[t % no]) { int x = t / no + q; mm[x] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~"[min(j, 87)]; a = min(a, x % Z); b = max(b, x % Z); c = min(c, x / Z); e = max(e, x / Z); } j++; }
            printf("%s %s window %dx%d n=%d SAT %.1fs front %d noise %g seed %d%s\n", sh.c_str(), sym.c_str(), b - a + 1, e - c + 1, d, sec(), W, noise, seed, cut || tsym >= 0 ? "" : " MINIMAL"); for (int y = c; y <= e; y++) { printf("  "); for (int x = a; x <= b; x++) putchar(mm.count(y * Z + x) ? mm[y * Z + x] : '.'); puts(""); } return 0; }
        atomic<size_t> ni{0}; size_t n = lev[d].size(); par([&](int me) { for (size_t i; (i = ni.fetch_add(256)) < n;) for (size_t j = i; j < min(n, i + 256); j++) w[me].expand(d, j); });
        bool more = false; for (auto& x : w) for (int q = 1; q <= 2; q++) for (auto& v : x.kids[(d + q) % 3]) more |= !v.empty(); if (!more) break;
    }
    long long gr = 0; for (auto& x : w) gr += x.grown; printf("%s %s front %d noise %g seed %d: %s up to %d (%lld grown, at most %zu at once, %.1fs)\n", sh.c_str(), sym.c_str(), W, noise, seed, cut ? "nothing found" : tsym >= 0 ? "COMPLETE for tilings with this symmetry: none" : "COMPLETE: none", N, gr, peak, sec());
}
