// all3 SHAPE REFLECT GROUPS... : every solid in one piece made of three copies of SHAPE, by trying them all, and how many of them have each symmetry (GROUPS as for front3g, but found in any position). A check of front3g without any of its reasoning, for three pieces.
#include <cstdio>
#include <cstdlib>
#include <set>
#include <vector>
#include <array>
#include <string>
#include <map>
#include <algorithm>
typedef std::array<signed char, 3> C; typedef std::vector<C> V; typedef std::array<int, 3> M;
C act(const M& m, C a) { C b; for (int i = 0; i < 3; i++) b[i] = (m[i] < 0 ? -1 : 1) * a[abs(m[i]) - 1]; return b; }
M mul(const M& a, const M& b) { M c; for (int i = 0; i < 3; i++) { int j = b[abs(a[i]) - 1]; c[i] = a[i] < 0 ? -j : j; } return c; }
int det(const M& m) { int d = 1; for (int i = 0; i < 3; i++) { if (m[i] < 0) d = -d; for (int j = i + 1; j < 3; j++) if (abs(m[i]) > abs(m[j])) d = -d; } return d; }
V low(V v) { C m = v[0]; for (C& a : v) for (int i = 0; i < 3; i++) m[i] = std::min(m[i], a[i]); for (C& a : v) for (int i = 0; i < 3; i++) a[i] -= m[i]; std::sort(v.begin(), v.end()); return v; }
int main(int argc, char** argv) {
    std::string s = argv[1]; bool refl = atoi(argv[2]); V base; signed char x = 0, y = 0, z = 0; for (char c : s) { if (c == '|') z++, x = y = 0; else if (c == '/') y++, x = 0; else { if (c == '#') base.push_back({x, y, z}); x++; } }
    std::vector<M> all; int p[3] = {1, 2, 3}; do for (int q = 0; q < 8; q++) { M m; for (int i = 0; i < 3; i++) m[i] = q >> i & 1 ? -p[i] : p[i]; all.push_back(m); } while (std::next_permutation(p, p + 3));
    std::set<V> W; for (auto& m : all) if (refl || det(m) > 0) { V v; for (C a : base) v.push_back(act(m, a)); W.insert(low(v)); }
    auto touch = [&](const std::set<C>& own, std::set<V>& out) { std::set<C> next; for (C a : own) for (int i = 0; i < 3; i++) for (int e : {1, -1}) { C b = a; b[i] += e; if (!own.count(b)) next.insert(b); } for (C c : next) for (const V& w : W) for (C a : w) { V t; bool ok = true; for (C b : w) { C d; for (int i = 0; i < 3; i++) d[i] = c[i] + b[i] - a[i]; if (own.count(d)) { ok = false; break; } t.push_back(d); } if (ok) { std::sort(t.begin(), t.end()); out.insert(t); } } };
    std::set<V> two, three; { std::set<C> o(base.begin(), base.end()); std::set<V> n; touch(o, n); for (auto& t : n) { V v(base); v.insert(v.end(), t.begin(), t.end()); two.insert(low(v)); } }
    for (auto& v : two) { std::set<C> o(v.begin(), v.end()); std::set<V> n; touch(o, n); for (auto& t : n) { V u(v); u.insert(u.end(), t.begin(), t.end()); three.insert(low(u)); } }
    std::map<std::string, std::set<V>> R; std::vector<std::vector<M>> G; for (int i = 3; i < argc; i++) { std::vector<M> g; M m; int n = 0, sg = 1; for (char c : std::string(argv[i]) + "+") { if (c == '-') sg = -1; else if (c == '+') { g.push_back(m); n = 0; } else m[n++] = sg * (c - 'x' + 1), sg = 1; } G.push_back(g); }
    for (auto& v : three) { std::set<M> sym; for (auto& m : all) { V u; for (C a : v) u.push_back(act(m, a)); if (low(u) == v) sym.insert(m); } if (sym.size() < 2) continue; V best;
        for (size_t i = 0; i < G.size(); i++) { bool has = false; for (auto& a : all) { M inv; for (auto& b : all) if (mul(a, b) == M{1, 2, 3}) inv = b; bool ok = true; for (auto& g : G[i]) ok &= sym.count(mul(mul(a, g), inv)) > 0; if (ok) { has = true; break; } }
            if (has) { if (best.empty()) for (auto& m : all) if (refl || det(m) > 0) { V u; for (C a : v) u.push_back(act(m, a)); u = low(u); if (best.empty() || u < best) best = u; } R[argv[i + 3]].insert(best); } } }
    printf("%s %s %zu solids:", s.c_str(), refl ? "with" : "without", three.size()); for (int i = 3; i < argc; i++) printf(" %zu", R[argv[i]].size()); puts("");
}
