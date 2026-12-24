// second3g SHAPE GROUP NMAX REFLECT : a second, simple program for the same question as front3g.cpp, sharing nothing with it (GROUP and SHAPE are written in the same way). Depth first, coordinates instead of cell numbers, no number for a set of cubes (whole sets are remembered),
// no turning or reflecting of partial figures, no tile left out because its images are there, no forbidden cubes. It begins with a tile over a cube that the group keeps in place, and always covers the open cube that comes first in reading order.
// Prints how many different figures (moving, turning, and reflecting if allowed) it met for each odd number of tiles. The smallest number and its count must agree with front3g; for larger numbers it does not see all, because it stops at the first symmetric set.
#include <cstdio>
#include <cstdlib>
#include <set>
#include <map>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
typedef std::array<signed char, 3> C; typedef std::vector<C> V; typedef std::array<std::array<int, 3>, 3> Mat; std::vector<V> way; std::vector<Mat> rot, grp; int nmax, k; std::set<V> been; std::map<int, std::set<V>> figs;
C mul(const Mat& r, C a) { C b; for (int i = 0; i < 3; i++) b[i] = r[i][0] * a[0] + r[i][1] * a[1] + r[i][2] * a[2]; return b; }
Mat times(const Mat& a, const Mat& b) { Mat c{}; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int l = 0; l < 3; l++) c[i][j] += a[i][l] * b[l][j]; return c; }
V low(V v) { C m = v[0]; for (C a : v) for (int i = 0; i < 3; i++) m[i] = std::min(m[i], a[i]); for (C& a : v) for (int i = 0; i < 3; i++) a[i] -= m[i]; std::sort(v.begin(), v.end()); return v; }
void go(std::set<C>& own) {
    if (!been.insert(V(own.begin(), own.end())).second) return; std::set<C> open; for (const C& a : own) for (auto& g : grp) { C b = mul(g, a); if (!own.count(b)) open.insert(b); } int n = own.size() / k;
    if (open.empty()) { if (n % 2) { V best; for (auto& r : rot) { V v; for (const C& a : own) v.push_back(mul(r, a)); v = low(v); if (best.empty() || v < best) best = v; } figs[n].insert(best); } return; }
    if (n == nmax || (int)(own.size() + open.size() + k - 1) / k > nmax) return; C c = *open.begin();
    for (const V& w : way) for (const C& a : w) { V t; bool ok = true; for (const C& b : w) { C d; for (int i = 0; i < 3; i++) d[i] = c[i] + b[i] - a[i]; if (own.count(d)) { ok = false; break; } t.push_back(d); } if (!ok) continue; for (C d : t) own.insert(d); go(own); for (C d : t) own.erase(d); } }
int main(int argc, char** argv) {
    std::string s = argv[1], g = argv[2]; nmax = atoi(argv[3]); int refl = atoi(argv[4]); V base; int x = 0, y = 0, z = 0; for (char c : s) { if (c == '|') z++, x = y = 0; else if (c == '/') y++, x = 0; else { if (c == '#') base.push_back({(signed char)x, (signed char)y, (signed char)z}); x++; } } k = base.size();
    int e[3] = {-1, 0, 1}; for (int a = 0; a < 19683; a++) { Mat r; int q = a; for (auto& l : r) for (int& v : l) v = e[q % 3], q /= 3; Mat t; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) t[i][j] = r[j][i]; if (times(r, t) != Mat{{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}}) continue; int det = r[0][0] * (r[1][1] * r[2][2] - r[1][2] * r[2][1]) - r[0][1] * (r[1][0] * r[2][2] - r[1][2] * r[2][0]) + r[0][2] * (r[1][0] * r[2][1] - r[1][1] * r[2][0]); if (det == 1 || refl) rot.push_back(r); }
    { Mat m{}; int row = 0, sg = 1; std::set<Mat> G; for (char c : g + "+") { if (c == '+') { G.insert(m); m = Mat{}; row = 0; } else if (c == '-') sg = -1; else { m[row++][c - 'x'] = sg; sg = 1; } } for (size_t n = 0; n != G.size();) { n = G.size(); std::vector<Mat> l(G.begin(), G.end()); for (auto& a : l) for (auto& b : l) G.insert(times(a, b)); } grp.assign(G.begin(), G.end()); }
    std::set<V> S; for (auto& r : rot) { V v; for (C a : base) v.push_back(mul(r, a)); S.insert(low(v)); } way.assign(S.begin(), S.end());
    for (const V& w : way) for (const C& a : w) { std::set<C> own; for (const C& b : w) own.insert({(signed char)(b[0] - a[0]), (signed char)(b[1] - a[1]), (signed char)(b[2] - a[2])}); go(own); }
    printf("%s %s %s, up to %d, group of %zu, %zu sets seen:", s.c_str(), g.c_str(), refl ? "with" : "without", nmax, grp.size(), been.size()); if (figs.empty()) printf(" none"); for (auto& [n, f] : figs) printf("  n=%d: %zu different", n, f.size()); puts("");
}
