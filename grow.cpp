// grow SHAPE SYM N [THREADS] : is there a figure with symmetry SYM made of an odd number n <= N of copies of SHAPE? Complete, without any window.
// Every cell of the figure needs its images under the symmetry, and every needed cell needs a tile: so the figure grows by force from one cell.
// Why this is complete: README, "How a complete search is possible". Prints the number of solutions for each odd n, the number of steps, and one tiling of the smallest n. Shares no code with oddsat.
#include <bits/stdc++.h>
#include <thread>
#include <atomic>
#include <mutex>
using namespace std;
const int Z = 320, O = 160, NN = Z * Z;
int k, N, ng; vector<vector<int>> orient; vector<int> gmap[8];              // orientations as offsets of cells; images of every cell under the group (without the identity)
string sym; atomic<long long> steps{0}, sols[128]; mutex mu; string best; int bestn = 1000;
struct St { vector<signed char> own, need, dead; vector<int> open; vector<vector<int>> tiles; int total = 0; };
inline int id(int x, int y) { return (y + O) * Z + x + O; }
void show(const St& s, int n) { lock_guard<mutex> l(mu); if (n >= bestn) return; bestn = n; int a = 999, b = -1, c = 999, d = -1; map<int, char> m; int i = 0; for (auto& t : s.tiles) { char ch = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~"[i < 88 ? i : 87]; i++; for (int q : t) { m[q] = ch; a = min(a, q % Z); b = max(b, q % Z); c = min(c, q / Z); d = max(d, q / Z); } }
    best.clear(); for (int y = c; y <= d; y++) { best += "  "; for (int x = a; x <= b; x++) best += m.count(y * Z + x) ? m[y * Z + x] : '.'; best += "\n"; } }
int np; int poff[64][8];                                                    // every placement that covers a given cell, as offsets from it
inline bool freeat(const signed char* blk, int q, const int* o) { for (int i = 0; i < k; i++) if (blk[q + o[i]]) return false; return true; }
bool place(St& s, const int* c, vector<int>& added) {
    for (int i = 0; i < k; i++) s.own[c[i]] = s.dead[c[i]] = 1;
    s.tiles.emplace_back(c, c + k);
    for (int i = 0; i < k; i++) { auto put = [&](int q) { if (!s.need[q]) { s.need[q] = 1; s.total++; added.push_back(q); } }; put(c[i]); for (int g = 0; g < ng; g++) put(gmap[g][c[i]]); }
    if (s.total > k * N) return false;
    for (int i = 0; i < k; i++) if (abs(c[i] % Z - O) > O - 20 || abs(c[i] / Z - O) > O - 20) { fprintf(stderr, "the board is too small\n"); exit(3); }
    // an orbit of tiles that is completely there could be left out: not in a smallest figure
    vector<vector<int>> im; vector<int> t(c, c + k); sort(t.begin(), t.end());
    bool all = true, other = false; for (int g = 0; g < ng; g++) { vector<int> u; for (int q : t) u.push_back(gmap[g][q]); sort(u.begin(), u.end()); if (u == t) continue; other = true; bool in = false; for (auto& w : s.tiles) { if (!count(w.begin(), w.end(), u[0])) continue; auto v = w; sort(v.begin(), v.end()); if (v == u) in = true; } if (!in) { all = false; break; } }
    return !(other && all);
}
void undo(St& s, const int* c, vector<int>& added) { for (int q : added) { s.need[q] = 0; s.total--; } s.tiles.pop_back(); for (int i = 0; i < k; i++) s.own[c[i]] = s.dead[c[i]] = 0; }
struct Task { int start; vector<vector<int>> tiles; }; int curstart = 0; int tsym = -1;     // tsym: which element of the group leaves the tiling itself unchanged (-1: none asked)
bool step(St& s, const int* c, vector<int>& ad, bool& two, int* c2, vector<int>& ad2) {     // one tile, or with tsym the tile and its image
    two = false; if (tsym < 0) return place(s, c, ad);
    bool same = true; for (int i = 0; i < k; i++) { c2[i] = gmap[tsym][c[i]]; bool in = false; for (int j = 0; j < k; j++) in |= c[j] == c2[i]; same &= in; }
    if (same) return place(s, c, ad);
    for (int i = 0; i < k; i++) { if (s.dead[c2[i]]) return false; for (int j = 0; j < k; j++) if (c[j] == c2[i]) return false; }
    two = true; if (!place(s, c, ad)) { two = false; return false; } return place(s, c2, ad2);
}
void back(St& s, const int* c, vector<int>& ad, bool two, const int* c2, vector<int>& ad2) { if (two) undo(s, c2, ad2); undo(s, c, ad); }
//     // a task is only the tiles placed so far
void rec(St& s, int depth, int split, vector<Task>* tasks) {
    steps.fetch_add(1, memory_order_relaxed); int n = s.tiles.size(); int op[4096], no = 0;
    // the needed cell with the fewest possibilities. s.dead holds the dead cells and the taken ones
    for (auto& t : s.tiles) for (int q : t) for (int g = 0; g < ng; g++) { int d = gmap[g][q]; if (!s.own[d]) op[no++] = d; }
    if (!no) { if (n & 1) { sols[n]++; if (n < bestn) show(s, n); } return; }
    if (n >= N) return;
    if (ng > 1) { sort(op, op + no); no = unique(op, op + no) - op; } if ((no + k - 1) / k + n > N) return;
    int m = 1000, cell = -1; const signed char* blk = s.dead.data();
    for (int i = 0; i < no; i++) { int c = 0; for (int j = 0; j < np && c < m; j++) c += freeat(blk, op[i], poff[j]); if (c < m) { m = c; cell = op[i]; if (m == 0) return; if (m == 1) break; } }
    if (tasks && depth == split) { tasks->push_back({curstart, s.tiles}); return; }
    for (int j = 0; j < np; j++) if (freeat(blk, cell, poff[j])) { int c[8]; for (int i = 0; i < k; i++) c[i] = cell + poff[j][i]; vector<int> ad, ad2; int c2[8]; size_t was = s.tiles.size(); bool two; bool ok = step(s, c, ad, two, c2, ad2); if (ok) rec(s, depth + 1, split, tasks); if (s.tiles.size() > was) back(s, c, ad, two, c2, ad2); }
}
int main(int argc, char** argv) {
    string sh = argv[1]; sym = argv[2]; N = atoi(argv[3]); int nt = argc > 4 ? atoi(argv[4]) : 8;
    vector<pair<int,int>> base; { int x = 0, y = 0; for (char ch : sh) { if (ch == '/') { y++; x = 0; } else { if (ch == '#') base.push_back({x, y}); x++; } } } k = base.size();
    set<vector<int>> os; for (int f = 0; f < 8; f++) { vector<pair<int,int>> d; for (auto [x, y] : base) { int X = f & 1 ? -x : x, Y = f & 2 ? -y : y; if (f & 4) swap(X, Y); d.push_back({Y, X}); } sort(d.begin(), d.end()); auto z = d[0]; vector<int> v; for (auto [y, x] : d) v.push_back((y - z.first) * Z + x - z.second); os.insert(v); } orient.assign(os.begin(), os.end()); np = 0; for (auto& o : orient) for (int a = 0; a < k; a++) { for (int i = 0; i < k; i++) poff[np][i] = o[i] - o[a]; np++; }
    typedef function<pair<int,int>(int,int)> M; vector<M> g; int e = sym.back() == 'E' || sym.back() == 'V', f = sym.back() == 'V';
    if (sym.substr(0, 3) == "lat") g = {[=](int x, int y) { return pair(-e - x, y); }};
    else if (sym.substr(0, 3) == "rot") g = {[=](int x, int y) { return pair(-e - x, -f - y); }};
    else if (sym.substr(0, 2) == "dl") g = {[=](int x, int y) { return pair(-e - x, y); }, [=](int x, int y) { return pair(x, -f - y); }, [=](int x, int y) { return pair(-e - x, -f - y); }};
    else if (sym == "diag") g = {[](int x, int y) { return pair(y, x); }};
    else if (sym.substr(0, 2) == "dd") g = {[](int x, int y) { return pair(y, x); }, [=](int x, int y) { return pair(-f - y, -f - x); }, [=](int x, int y) { return pair(-f - x, -f - y); }};
    else if (sym == "r4C") g = {[](int x, int y) { return pair(-y, x); }, [](int x, int y) { return pair(-x, -y); }, [](int x, int y) { return pair(y, -x); }};
    else if (sym == "fullC") g = {[](int x, int y) { return pair(-y, x); }, [](int x, int y) { return pair(-x, -y); }, [](int x, int y) { return pair(y, -x); }, [](int x, int y) { return pair(-x, y); }, [](int x, int y) { return pair(x, -y); }, [](int x, int y) { return pair(y, x); }, [](int x, int y) { return pair(-y, -x); }};
    else return 2;
    ng = g.size(); if (const char* q = getenv("TSYM")) tsym = atoi(q); for (int i = 0; i < ng; i++) { gmap[i].assign(NN, 0); for (int y = -O + 2; y < O - 2; y++) for (int x = -O + 2; x < O - 2; x++) { auto [X, Y] = g[i](x, y); gmap[i][id(x, y)] = id(X, Y); } }
    // where to begin. A line of cells that every joined figure with this symmetry must meet; the first cell of the figure on it, those before it are dead.
    vector<vector<int>> dead; vector<int> start;
    if (k % 2 && sym != "diag" && sym.substr(0, 3) != "lat") { if (sym.back() != 'C') { printf("%s %s impossible: the centre is no cell\n", sh.c_str(), sym.c_str()); return 0; } dead.push_back({}); start.push_back(id(0, 0)); }   // an odd number of cells: the centre cell is in the figure
    else if (sym.substr(0, 3) == "lat") { vector<int> d; for (int y = -1; y > -O + 3; y--) d.push_back(id(0, y)); dead.push_back(d); start.push_back(id(0, 0)); }          // topmost cell beside the axis
    else if (sym == "diag") { vector<int> d; for (int y = -1; y > -O + 3; y--) d.push_back(id(y, y)); dead.push_back(d); start.push_back(id(0, 0)); }
    else if (sym.substr(0, 2) == "dd") { vector<int> d; for (int q = 0; 4 * q <= k * N + 4; q++) { dead.push_back(d); start.push_back(id(q, q)); d.push_back(id(q, q)); } }  // along the diagonal from the centre
    else { vector<int> d; for (int q = 0; 4 * q <= k * N + 4; q++) { dead.push_back(d); start.push_back(id(q, 0)); d.push_back(id(q, 0)); } }                               // along the row from the centre
    auto t0 = chrono::steady_clock::now(); vector<Task> tasks;
    auto blank = [&](int i) { St s; s.own.assign(NN, 0); s.need = s.dead = s.own; for (int q : dead[i]) { s.dead[q] = 1; for (int j = 0; j < ng; j++) s.dead[gmap[j][q]] = 1; } return s; };
    for (size_t i = 0; i < start.size(); i++) { curstart = i; St s; s = blank(i); for (int j = 0; j < np; j++) if (freeat(s.dead.data(), start[i], poff[j])) { int c[8]; for (int q = 0; q < k; q++) c[q] = start[i] + poff[j][q]; vector<int> ad, ad2; int c2[8]; bool two; bool ok = step(s, c, ad, two, c2, ad2); if (ok) rec(s, 1, 4, &tasks); if (s.tiles.size()) back(s, c, ad, two, c2, ad2); } }
    { mt19937 r(1); shuffle(tasks.begin(), tasks.end(), r); } atomic<size_t> nx{0}; vector<thread> th; for (int i = 0; i < nt; i++) th.emplace_back([&] { vector<St> b; for (size_t i = 0; i < start.size(); i++) b.push_back(blank(i)); for (size_t j; (j = nx++) < tasks.size();) { St& s = b[tasks[j].start]; vector<vector<int>> ad(tasks[j].tiles.size()); size_t i = 0; for (; i < ad.size(); i++) place(s, tasks[j].tiles[i].data(), ad[i]); rec(s, 5, -1, nullptr); while (i--) { auto c = tasks[j].tiles[i]; undo(s, c.data(), ad[i]); } } }); for (auto& t : th) t.join();
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count(); if (tsym >= 0) printf("only tilings with symmetry %d of their own: ", tsym);
    printf("%s %s up to %d:", sh.c_str(), sym.c_str(), N); for (int n = 1; n <= N; n += 2) printf(" %d:%lld", n, (long long)sols[n]); printf("  (%lld steps, %.1fs)\n", (long long)steps, sec); if (bestn < 1000) printf("%s %s window - n=%d SAT\n%s", sh.c_str(), sym.c_str(), bestn, best.c_str());
}
