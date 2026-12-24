// S2E variant of my mineblk.cpp: exhaustive maximiser of the S2E relaxed value over depth-3 trees (+ S2E chain bonus).
// Per-window values: s <= 6: exact S2E maximum over abstract order types from data_s2e/s2e_tab.tsv (my own recomputation,
// key -> p/q, rounded up by 1e-12); s >= 7: w if all-rigid, else w 2^r / (2^r + (C_{s+1} - 1) 2^(s-1)), r = number of R
// edges (NOTE_V3.md Lemma 4.1). Chain bonus per depth-3 node and slot: max(0, max over the
// leaf label of the 4-edge path's S2E value).
// Optional data_s2e/s2e_tab7.tsv (key -> p/q, exact 7-edge window maxima): a listed 7-edge window gets min(table, bound).
// Branch = 7 slots: 0 depth-1; 1,2 its children (first, second); 3,4 children of 1; 5,6 children of 2.
// Labels 0 absent, 1 R, 2 N.
// BLOCK MODE (BB5 recheck): ./mineblk P Q TOP CP CQ BLOCKS.tsv OUT.tsv  (b = P/Q, target c = CP/CQ).
// For every tree with Phi > c - 1e-4: bound = Phi - max over embedded blocks K of (Phi_K - M(K)); M(K) from column 4 (exact p/q).
// Trees with bound > c - 0.05 are written to OUT.tsv for an exact recheck.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;
typedef long double LD;
LD b; int Jc;
LD W(int s){ return 1 + b*(3 - s); }
const int PAR[7] = {-1, 0, 0, 1, 1, 2, 2};
const int CH[7][2] = {{1,2},{3,4},{5,6},{-1,-1},{-1,-1},{-1,-1},{-1,-1}};
const int MIR[7] = {0, 2, 1, 6, 5, 4, 3};
typedef array<int,7> Br;
string str(const Br& x, int t){
  if (t < 0 || x[t] == 0) return "-";
  string l = x[t] == 1 ? "R" : "N";
  string a = str(x, CH[t][0]), c = str(x, CH[t][1]);
  if (a == "-" && c == "-") return l;
  return l + "(" + a + "," + c + ")";
}
Br mir(const Br& x){ Br y; for (int t = 0; t < 7; t++) y[MIR[t]] = x[t]; return y; }
unordered_map<string, LD> TS;
string canonKey(const Br& x, const Br& y, const Br& z){
  string s[3] = {str(x,0), str(y,0), str(z,0)};
  string m[3] = {str(mir(x),0), str(mir(y),0), str(mir(z),0)};
  vector<string> v;
  for (int r = 0; r < 3; r++) v.push_back(s[r] + "|" + s[(r+1)%3] + "|" + s[(r+2)%3]);
  // reflection: mirrored branches in reversed cyclic order
  for (int r = 0; r < 3; r++) v.push_back(m[(2-r+3)%3] + "|" + m[(1-r+3)%3] + "|" + m[(0-r+3)%3]);
  return *min_element(v.begin(), v.end());
}
long matchings(const Br* br){ // brute force: N edges of the window; nodes: root = 0, (q,t) = 1 + 7q + t
  vector<pair<int,int>> E;
  for (int q = 0; q < 3; q++) for (int t = 0; t < 7; t++) if (br[q][t] == 2)
    E.push_back({PAR[t] < 0 ? 0 : 1 + 7*q + PAR[t], 1 + 7*q + t});
  long c = 0; int m = E.size();
  for (int mask = 0; mask < (1 << m); mask++){
    set<int> u; bool ok = true;
    for (int i = 0; i < m && ok; i++) if (mask >> i & 1){
      if (u.count(E[i].first) || u.count(E[i].second)) ok = false;
      u.insert(E[i].first); u.insert(E[i].second);
    }
    c += ok;
  }
  return c;
}
int main(int ac, char** av){
  long P = atol(av[1]), Q = atol(av[2]); int TOP = atoi(av[3]);
  b = (LD)P / (LD)Q;
  Jc = 0; while (W(Jc+1) > 0) Jc++;
  { ifstream in("data_s2e/s2e_tab.tsv"); string k, v; while (in >> k >> v){ size_t sl = v.find('/');
      LD x = sl == string::npos ? stold(v) : stold(v.substr(0, sl)) / stold(v.substr(sl+1)); TS[k] = x + 1e-12L; } }
  unordered_map<string, LD> T7;
  { ifstream in("data_s2e/s2e_tab7.tsv"); string k, v; while (in >> k >> v){ size_t sl = v.find('/');
      LD x = sl == string::npos ? stold(v) : stold(v.substr(0, sl)) / stold(v.substr(sl+1)); T7[k] = x + 1e-12L; } }
  fprintf(stderr, "7-edge table rows %zu\n", T7.size());
  LD Cat[40]; Cat[0] = 1; for (int i = 1; i < 40; i++) Cat[i] = Cat[i-1]*2*(2*i-1)/(i+1);
  // all branches
  vector<Br> B; map<Br,int> idx;
  for (int code = 0; code < 2187; code++){
    Br x; int c = code; for (int t = 0; t < 7; t++){ x[t] = c % 3; c /= 3; }
    bool ok = true; for (int t = 1; t < 7; t++) if (x[t] && !x[PAR[t]]) ok = false;
    if (ok){ idx[x] = B.size(); B.push_back(x); }
  }
  int NB = B.size(); fprintf(stderr, "branches %d J %d\n", NB, Jc);
  vector<int> sz(NB); vector<char> allR(NB);
  for (int i = 0; i < NB; i++){ sz[i] = 0; allR[i] = 1; for (int t = 0; t < 7; t++) if (B[i][t]){ sz[i]++; if (B[i][t] != 1) allR[i] = 0; } }
  vector<vector<int>> subs(NB);
  for (int i = 0; i < NB; i++){
    vector<int> pres; for (int t = 0; t < 7; t++) if (B[i][t]) pres.push_back(t);
    for (int mask = 0; mask < (1 << pres.size()); mask++){
      Br y{}; for (size_t u = 0; u < pres.size(); u++) if (mask >> u & 1) y[pres[u]] = B[i][pres[u]];
      bool ok = true; for (int t = 1; t < 7; t++) if (y[t] && !y[PAR[t]]) ok = false;
      if (ok) subs[i].push_back(idx[y]);
    }
  }
  // chain bonus per branch
  vector<LD> chain(NB, 0);
  if (Jc == 4){
    for (int i = 0; i < NB; i++){
      for (int t = 3; t < 7; t++){ if (!B[i][t]) continue;
        for (int side = 0; side < 2; side++){
          LD best = 0;
          for (int l4 = 1; l4 <= 2; l4++){
            // path string: depth1 -> depth2 (slot PAR[t]) -> depth3 (t) -> leaf on side
            string leaf = l4 == 1 ? "R" : "N";
            auto L = [&](int s){ return string(B[i][s] == 1 ? "R" : "N"); };
            string p3 = L(t) + "(" + (side == 0 ? leaf + ",-" : "-," + leaf) + ")";
            int t2 = PAR[t]; bool first3 = (t == CH[t2][0]);
            string p2 = L(t2) + "(" + (first3 ? p3 + ",-" : "-," + p3) + ")";
            bool first2 = (t2 == 1);
            string p1 = L(0) + "(" + (first2 ? p2 + ",-" : "-," + p2) + ")";
            Br e{}; // canonical with two empty branches: compute via string variants directly
            vector<string> v = {p1 + "|-|-", "-|" + p1 + "|-", "-|-|" + p1};
            // mirror of a string: reuse by building Br is not possible at depth 4; mirror by hand
            function<string(const string&)> ms = [&](const string& s)->string{
              if (s.size() <= 1) return s; int d = 0; size_t cm = 0;
              for (size_t k = 2; k + 1 < s.size(); k++){ if (s[k]=='(') d++; else if (s[k]==')') d--; else if (s[k]==',' && d==0){ cm = k; break; } }
              return s.substr(0,1) + "(" + ms(s.substr(cm+1, s.size()-cm-2)) + "," + ms(s.substr(2, cm-2)) + ")"; };
            string mp = ms(p1); v.push_back(mp + "|-|-"); v.push_back("-|" + mp + "|-"); v.push_back("-|-|" + mp);
            string k = *min_element(v.begin(), v.end());
            auto it = TS.find(k); if (it == TS.end()){ fprintf(stderr, "missing chain %s\n", k.c_str()); return 1; }
            best = max(best, it->second);
          }
          chain[i] += best;
        }
      }
    }
  }
  // small windows: phi for (x, y, z) with total size <= 6, as pair lists
  vector<vector<pair<int,LD>>> PL((size_t)NB * NB);
  vector<vector<int>> bySize(8); for (int i = 0; i < NB; i++) bySize[sz[i]].push_back(i);
  long nsmall = 0;
  for (int x = 0; x < NB; x++) for (int y = 0; y < NB; y++){
    int s0 = sz[x] + sz[y]; if (s0 > 6) continue;
    for (int t = 0; s0 + t <= 6; t++) for (int z : bySize[t]){
      int s = s0 + t; LD w = W(s); if (w == 0) continue;
      string k = canonKey(B[x], B[y], B[z]); auto it = TS.find(k);
      if (it == TS.end()){ fprintf(stderr, "missing %s\n", k.c_str()); return 1; }
      LD phi = it->second;
      PL[(size_t)x*NB + y].push_back({z, phi}); nsmall++;
    }
  }
  fprintf(stderr, "small windows %ld\n", nsmall);
  // size polynomials
  vector<int> nr(NB); for (int i = 0; i < NB; i++){ nr[i] = 0; for (int t = 0; t < 7; t++) if (B[i][t] == 1) nr[i]++; }
  vector<array<array<LD,8>,8>> cN(NB);   // cN[i][size][R count] over sub-branches
  for (int i = 0; i < NB; i++){ for (auto& a : cN[i]) a.fill(0); for (int x : subs[i]) cN[i][sz[x]][nr[x]] += 1; }
  LD g2[22][22]; for (int S = 0; S < 22; S++) for (int r = 0; r < 22; r++){ g2[S][r] = 0; if (S < 7 || r > S) continue;
    LD w = W(S); g2[S][r] = (r == S) ? w : w * powl(2, r) / (powl(2, r) + (Cat[S+1] - 1) * powl(2, S - 1)); }
  // 7-edge windows listed in T7: correction min(T7, g2) - g2 (<= 0), as pair lists
  vector<vector<pair<int,LD>>> PL7((size_t)NB * NB); long n7 = 0;
  if (!T7.empty()) for (int x = 0; x < NB; x++) for (int y = 0; y < NB; y++){
    int s0 = sz[x] + sz[y]; if (s0 > 7) continue;
    for (int z : bySize[7 - s0]){
      string k = canonKey(B[x], B[y], B[z]); auto it = T7.find(k); if (it == T7.end()) continue;
      LD g = g2[7][nr[x] + nr[y] + nr[z]]; if (it->second < g){ PL7[(size_t)x*NB + y].push_back({z, it->second - g}); n7++; } } }
  fprintf(stderr, "7-edge corrections %ld\n", n7);

  // ---- block mode ----
  LD cT = (LD)atol(av[4]) / (LD)atol(av[5]);
  auto phiW = [&](int x, int y, int z)->LD{ int s = sz[x] + sz[y] + sz[z]; LD w = W(s); if (w == 0) return 0;
    if (s >= 7){ LD g = g2[s][nr[x] + nr[y] + nr[z]];
      if (s == 7 && !T7.empty()){ auto it = T7.find(canonKey(B[x], B[y], B[z])); if (it != T7.end() && it->second < g) g = it->second; }
      return g; }
    string k = canonKey(B[x], B[y], B[z]); auto it = TS.find(k); if (it == TS.end()){ fprintf(stderr, "missing %s\n", k.c_str()); exit(1); }
    return it->second; };
  map<string,int> sidx; for (int i = 0; i < NB; i++) sidx[str(B[i],0)] = i;
  // ordered triple (x,y,z) -> delta = Phi_K - M_up
  unordered_map<long long, pair<LD,string>> DEL; unordered_set<int> FX; unordered_set<long long> FXY;
  { ifstream f(av[6]); string line; int nb = 0;
    while (getline(f, line)){ if (line.empty() || line[0] == '#') continue;
      stringstream ss(line); string key, e, ph, mex; ss >> key >> e >> ph >> mex; nb++;
      size_t sl = mex.find('/'); LD M = sl == string::npos ? (LD)stold(mex) : stold(mex.substr(0, sl)) / stold(mex.substr(sl+1));
      M += 1e-12L; // round up
      vector<string> br; { size_t p = 0; for (int q = 0; q < 3; q++){ size_t e2 = key.find('|', p); br.push_back(key.substr(p, e2 == string::npos ? string::npos : e2 - p)); p = e2 + 1; } }
      int id3[3]; bool ok = true; for (int q = 0; q < 3; q++){ auto it = sidx.find(br[q]); if (it == sidx.end()){ ok = false; break; } id3[q] = it->second; }
      if (!ok){ fprintf(stderr, "block %s not depth<=3, skipped\n", key.c_str()); continue; }
      if (canonKey(B[id3[0]], B[id3[1]], B[id3[2]]) != key){ fprintf(stderr, "NONCANONICAL block key %s (unused, as in bb)\n", key.c_str()); continue; }
      LD phk = 0; for (int a : subs[id3[0]]) for (int bb : subs[id3[1]]) for (int c : subs[id3[2]]) phk += phiW(a, bb, c);
      // all 6 images, as ordered atom triples
      int m3[3]; for (int q = 0; q < 3; q++) m3[q] = idx[mir(B[id3[q]])];
      vector<array<int,3>> im;
      for (int r = 0; r < 3; r++) im.push_back({id3[r], id3[(r+1)%3], id3[(r+2)%3]});
      for (int r = 0; r < 3; r++) im.push_back({m3[(2-r+3)%3], m3[(1-r+3)%3], m3[(0-r+3)%3]});
      for (auto& t : im){ if (canonKey(B[t[0]], B[t[1]], B[t[2]]) != key){ fprintf(stderr, "image error %s\n", key.c_str()); exit(1); }
        long long kk = ((long long)t[0]*NB + t[1])*NB + t[2]; DEL[kk] = {phk - M, key}; FX.insert(t[0]); FXY.insert((long long)t[0]*NB + t[1]); }
    }
    fprintf(stderr, "blocks read %d, ordered images %zu\n", nb, DEL.size()); }
  FILE* OUT = fopen(av[7], "w"); map<string,long> USE; long nband = 0, nout = 0; LD worstB = -1e30; string worstT;
  // exhaustive over triples up to rotation: (i, j, k) with i = min index
  LD best = -1e30; vector<pair<LD,array<int,3>>> top; long n = 0;
  vector<LD> H(NB);
  for (int i = 0; i < NB; i++) for (int j = i; j < NB; j++){
    fill(H.begin(), H.end(), 0);
    for (int x : subs[i]) for (int y : subs[j]){ if (sz[x] + sz[y] > 6) continue; for (auto& [z, f] : PL[(size_t)x*NB + y]) H[z] += f; }
    if (n7) for (int x : subs[i]) for (int y : subs[j]){ if (sz[x] + sz[y] > 7) continue; for (auto& [z, f] : PL7[(size_t)x*NB + y]) H[z] += f; }
    static LD a2[15][15]; for (auto& a : a2) for (auto& x : a) x = 0;
    for (int s = 0; s < 8; s++) for (int r = 0; r <= s; r++){ LD ci = cN[i][s][r]; if (ci == 0) continue;
      for (int u = 0; u < 8; u++) for (int r2 = 0; r2 <= u; r2++) a2[s+u][r+r2] += ci * cN[j][u][r2]; }
    static LD G[8][8];   // G[u][r'] = sum over (s, r) of a2[s][r] g2(s+u, r+r')
    for (int u = 0; u < 8; u++) for (int r2 = 0; r2 <= u; r2++){ LD g = 0;
      for (int s = 0; s < 15; s++){ if (s + u < 7) continue; for (int r = 0; r <= s; r++) if (a2[s][r] != 0) g += a2[s][r] * g2[s+u][r+r2]; }
      G[u][r2] = g; }
    for (int k = i; k < NB; k++){
      LD v = chain[i] + chain[j] + chain[k];
      for (int z : subs[k]) v += H[z];
      for (int u = 0; u < 8; u++) for (int r2 = 0; r2 <= u; r2++){ LD ck = cN[k][u][r2]; if (ck != 0) v += ck * G[u][r2]; }
      n++;
      if (v > cT - 1e-4L){ nband++; LD md = 0; string mk = "-";
        for (int x : subs[i]){ if (!FX.count(x)) continue; for (int y : subs[j]){ if (!FXY.count((long long)x*NB + y)) continue;
          for (int z : subs[k]){ auto it = DEL.find(((long long)x*NB + y)*NB + z); if (it != DEL.end() && it->second.first > md){ md = it->second.first; mk = it->second.second; } } } }
        if (v - md > cT - 1.0L) USE[mk]++; LD bd = v - md; string tk = str(B[i],0) + "|" + str(B[j],0) + "|" + str(B[k],0);
        if (bd > worstB){ worstB = bd; worstT = tk; }
        if (bd > cT - 0.05L){ nout++; fprintf(OUT, "%s\t%.12Lf\t%.12Lf\t%s\n", tk.c_str(), v, bd, mk.c_str()); } }
      if ((int)top.size() < TOP || v > top.back().first){
        top.push_back({v, {i,j,k}}); sort(top.rbegin(), top.rend()); if ((int)top.size() > TOP) top.pop_back(); }
    }
  }
  fclose(OUT); { FILE* U = fopen((string(av[7]) + ".use").c_str(), "w"); for (auto& [k, c] : USE) fprintf(U, "%s\t%ld\n", k.c_str(), c); fclose(U); }
  printf("b=%ld/%ld J=%d triples %ld\n", P, Q, Jc, n);
  printf("BLOCK MODE c=%s/%s: trees with Phi > c - 1e-4: %ld; max bound %.12Lf on %s; trees with bound > c - 0.05: %ld\n", av[4], av[5], nband, worstB, worstT.c_str(), nout);
  for (auto& [v, t] : top) printf("%.12Lf\t%s|%s|%s\n", v, str(B[t[0]],0).c_str(), str(B[t[1]],0).c_str(), str(B[t[2]],0).c_str());
}
