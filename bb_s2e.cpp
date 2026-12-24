// S2E variant of bb.cpp (window terms under the S2E split, METHOD_S2E.md). Changes, and nothing else:
//   s <= 6: window term = exact S2E table max (s2e/s2e_tab*.tsv, column S2E_max_exact, read as float + 1e-12).
//   s >= 7 (w < 0): w if all-rigid, else w 2^r / (2^r + (C_{s+1} - 1) 2^(s-1)), r = number of R edges (S2E_TABLES.md, part 2).
//   chain bonus: per depth-3 node and child slot, max(0, max_l S2E table max of the depth-4 path).
//   block mode (BB5): Phi_K uses the same S2E window terms; the 'ideal caps' and 'UNFIXABLE' lines are uniform-only, ignore them.
// EXHAUSTIVE maximiser of the relaxed charge over the family F_3 (METHOD.md).
// Family: rooted trees of depth <= 3, root 3 cyclically ordered branches, each node <= 2 ordered children, edges R/N or absent.
// Why depth 3 suffices (METHOD.md, BB1 and BB2): windows using depth >= 4 nodes have s >= 4. For b >= 1 (J = 3) they are all
// non-positive and are dropped (safe). For 1/2 <= b < 1 (J = 4) the only positive ones are root-to-depth-4 paths (s = 4);
// each is added by an exact "chain bonus": per depth-3 node and per child slot, max(0, max_{l in R,N} w(4)/minsupp(path+l)).
// Per-window bounds (proved directions):
//   w > 0 (s <= J): w / max(matchings, minsupp)      [exhaustive table, <= 4 edges]
//   w < 0, s <= 6 : w / maxsupp_ub                    [SAT tables, <= 6 edges]
//   w < 0, s >= 7 : w if all-rigid (supp = 1), else w / C_{s+1}   [SS Lemmas 4.2, 3.1]
// Decomposition: charge(B1,B2,B3) = sum over sub-branch triples (x,y,z). Small part (|x|+|y|+|z| <= 6) via
// G12[z] = sum_{x,y} f(x,y,z); large part (>= 7) via size/all-rigid polynomials. Doubles with an a-priori rounding bound;
// trees within MARGIN of the target are re-evaluated exactly by bbcheck.py.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
#include <thread>
#ifndef SM
#define SM 6   // largest window size read from tables (6, or 7 with s2e_tab7.tsv: 7-edge keys not in it use the 7+ bound)
#endif
#ifndef S2E_DIR
#define S2E_DIR "s2e"
#endif
#include <mutex>
using namespace std;
double b; int J; double Cat[80]; double TARGET; 
double w(int s){return 1+b*(3-s);}
double parseB(const char* s){ const char* sl=strchr(s,'/'); char* e; double v;
  if(sl){ double p=strtod(s,&e); if(e!=sl){fprintf(stderr,"bad b\n"); exit(1);} double q=strtod(sl+1,&e); if(*e||q<=0){fprintf(stderr,"bad b\n"); exit(1);} v=p/q; }
  else { v=strtod(s,&e); if(*e){fprintf(stderr,"bad b\n"); exit(1);} }
  if(!(v>=0&&v<100)){ fprintf(stderr,"b out of range\n"); exit(1);} return v; }

unordered_map<string,pair<long,long>> TB; unordered_map<string,double> TS, TS7;
string mirror(const string&s){ if(s.size()<=1) return s; int d=0; size_t cm=0; for(size_t i=2;i+1<s.size();i++){ if(s[i]=='(')d++; else if(s[i]==')')d--; else if(s[i]==','&&d==0){cm=i;break;} }
  return string(1,s[0])+"("+mirror(s.substr(cm+1,s.size()-cm-2))+","+mirror(s.substr(2,cm-2))+")"; }
string canon(string a,string b2,string c){ vector<string> o; string r[3]={a,b2,c}; for(int k=0;k<3;k++) o.push_back(r[k%3]+"|"+r[(k+1)%3]+"|"+r[(k+2)%3]);
  string m[3]={mirror(a),mirror(b2),mirror(c)}; for(int k=0;k<3;k++) o.push_back(m[(3-k)%3]+"|"+m[(5-k)%3]+"|"+m[(4-k)%3]); return *min_element(o.begin(),o.end()); }
struct Grp{int sz; long ma,mc; bool r; double cnt;};
struct Atom{ vector<Grp> grp; string s; int sz; bool allR; char lab; int L,R; long ma, mc; vector<int> sub; double A[8],Rg[8]; double AR[8][8]; int nr; double chain; };
vector<Atom> At; map<string,int> id;
string fmt(char l,const string&x,const string&y){ if(x=="-"&&y=="-") return string(1,l); return string(1,l)+"("+x+","+y+")"; }
int mk(char l,int x,int y){ string s= l=='-'? "-" : fmt(l,At[x].s,At[y].s); auto it=id.find(s); if(it!=id.end()) return it->second;
  Atom a; a.s=s; a.lab=l; a.L=x; a.R=y;
  if(l=='-'){ a.sz=0; a.nr=0; a.allR=true; a.ma=1; a.mc=0; }
  else { a.sz=1+At[x].sz+At[y].sz; a.nr=(l=='R')+At[x].nr+At[y].nr; a.allR=(l=='R')&&At[x].allR&&At[y].allR;
    long F=At[x].ma*At[y].ma, T=At[x].ma*At[y].ma + At[x].mc*At[y].ma + At[x].ma*At[y].mc; // node used at most once by children
    a.ma=T; a.mc= l=='N'? F:0; }
  id[s]=At.size(); At.push_back(a); return At.size()-1; }
int main(int ac,char**av){ b=parseB(av[1]); TARGET= string(av[2])=="eval"? 0 : atof(av[2]); int TOPK= (ac>3&&string(av[2])!="eval")?atoi(av[3]):20; FILE* DUMP= (ac>4&&string(av[4])!="-")? fopen(av[4],"w"):nullptr;
  J=0; while(w(J+1)>1e-12) J++; if(J>4||b<0.5){ fprintf(stderr,"only 1/2 <= b supported (J <= 4)\n"); return 1; }
  Cat[0]=1; for(int i=1;i<80;i++) Cat[i]=Cat[i-1]*2*(2*i-1)/(i+1);
  for(const char* fn:{"data/tab4_canon.tsv","data/supp5_canon.tsv","data/supp6_canon.tsv"}){ ifstream f(fn); string k; long mn,mx; while(f>>k>>mn>>mx) TB[k]={mn,mx}; }
  for(const char* fn:{S2E_DIR "/s2e_tab4.tsv",S2E_DIR "/s2e_tab5.tsv",S2E_DIR "/s2e_tab6.tsv"}){ ifstream f(fn); if(!f){ fprintf(stderr,"missing %s\n",fn); return 1; } string line; while(getline(f,line)){ if(line.empty()||line[0]=='#') continue; stringstream ss(line); string k,e,er,ww,ex; double fl; ss>>k>>e>>er>>ww>>ex>>fl; TS[k]=fl+1e-12; } }
  if(SM==7){ ifstream f(S2E_DIR "/s2e_tab7.tsv"); if(!f){ fprintf(stderr,"missing s2e_tab7.tsv\n"); return 1; } string line; long n7=0; while(getline(f,line)){ if(line.empty()||line[0]=='#') continue; stringstream ss(line); string k,e,er,ww,ex; double fl; ss>>k>>e>>er>>ww>>ex>>fl; if(e!="7"){ fprintf(stderr,"tab7 row not 7 edges\n"); return 1;} TS7[k]=fl+1e-12; n7++; } fprintf(stderr,"tab7: %ld exact 7-edge windows\n",n7); }
  if(TS.size()!=TB.size()){ fprintf(stderr,"S2E table has %zu keys, uniform tables %zu\n",TS.size(),TB.size()); return 1; }
  // atoms: all ordered labelled branches of depth <= 3
  int E=mk('-',0,0); At[E].L=At[E].R=E; vector<int> lv={E};
  for(char l:{'R','N'}) lv.push_back(mk(l,E,E));
  for(int d=2;d<=3;d++){ vector<int> nl={E}; for(char l:{'R','N'}) for(int x:lv) for(int y:lv) nl.push_back(mk(l,x,y)); lv=nl; }
  int NA=At.size(); vector<int> branches=lv; // depth-3 branch types (incl. empty)
  // sub-branches
  function<vector<int>(int)> subs=[&](int a)->vector<int>{ if(At[a].lab=='-') return {E}; vector<int> r={E}; for(int x:subs(At[a].L)) for(int y:subs(At[a].R)) r.push_back(mk(At[a].lab,x,y)); return r; };
  for(int a=0;a<NA;a++) At[a].sub=subs(a);
  if((int)At.size()!=NA){ fprintf(stderr,"atom closure failed\n"); return 1; }
  for(auto&a:At){ for(int s=0;s<8;s++){a.A[s]=0;a.Rg[s]=0; for(int r=0;r<8;r++) a.AR[s][r]=0;} for(int x:a.sub){ a.A[At[x].sz]+=1; if(At[x].allR) a.Rg[At[x].sz]+=1; a.AR[At[x].sz][At[x].nr]+=1; } }
  for(auto&a:At){ map<tuple<int,long,long,bool>,double> M; for(int x:a.sub) M[{At[x].sz,At[x].ma,At[x].mc,At[x].allR}]+=1; for(auto&[k,c]:M) a.grp.push_back({get<0>(k),get<1>(k),get<2>(k),get<3>(k),c}); }
  // window value
  auto g2=[&](int s,int r)->double{ double ww=w(s); if(r==s) return ww;
#ifdef UNIFORM_TEST
  return ww/Cat[s+1];
#endif
  return ww*ldexp(1.0,r)/(ldexp(1.0,r)+(Cat[s+1]-1)*ldexp(1.0,s-1)); };
  auto fval=[&](int x,int y,int z)->double{ int s=At[x].sz+At[y].sz+At[z].sz; double ww=w(s); if(fabs(ww)<1e-15) return 0;
    if(s<=6){ string k=canon(At[x].s,At[y].s,At[z].s); auto it=TB.find(k); if(it==TB.end()){ fprintf(stderr,"missing %s\n",k.c_str()); exit(1);} 
      auto jt=TS.find(k); if(jt==TS.end()){ fprintf(stderr,"missing S2E %s\n",k.c_str()); exit(1);} return jt->second; }
    if(SM==7&&s==7){ string k=canon(At[x].s,At[y].s,At[z].s); auto jt=TS7.find(k); if(jt!=TS7.end()) return min(jt->second, g2(7,At[x].nr+At[y].nr+At[z].nr)); return g2(7,At[x].nr+At[y].nr+At[z].nr); }
    fprintf(stderr,"fval called with s>SM\n"); exit(1); };
  // chain bonus (J = 4): per depth-3 node, per child slot
  for(auto&a:At) a.chain=0;
  if(J==4){ for(int bi:branches){ if(At[bi].lab=='-') continue; double tot=0;
      // walk depth-3 nodes: branch = l1(x2,y2), x2 = l2(x3,y3)...
      for(int s2=0;s2<2;s2++){ int n2= s2==0? At[bi].L : At[bi].R; if(At[n2].lab=='-') continue;
        for(int s3=0;s3<2;s3++){ int n3= s3==0? At[n2].L : At[n2].R; if(At[n3].lab=='-') continue;
          for(int s4=0;s4<2;s4++){ double best=0; for(char l4:{'R','N'}){
              string leaf(1,l4); string p3= s4==0? fmt(At[n3].lab,leaf,"-") : fmt(At[n3].lab,"-",leaf);
              string p2= s3==0? fmt(At[n2].lab,p3,"-") : fmt(At[n2].lab,"-",p3);
              string p1= s2==0? fmt(At[bi].lab,p2,"-") : fmt(At[bi].lab,"-",p2);
              string k=canon(p1,"-","-"); auto it=TB.find(k); if(it==TB.end()){ fprintf(stderr,"missing chain %s\n",k.c_str()); exit(1);}
              // matchings of a path: count matchings of N edges along the path (path graph), lower bound anyway <= minsupp
              auto jt=TS.find(k); if(jt==TS.end()){ fprintf(stderr,"missing S2E chain %s\n",k.c_str()); exit(1);} best=max(best,jt->second); }
            tot+=best; } } }
      At[bi].chain=tot; } }
  // small-triple lists: for each (x,y) with sz(x)+sz(y) <= 6, list of (z,f)
  vector<int> bySize[8]; for(int a=0;a<NA;a++) if(At[a].sz<=SM) bySize[At[a].sz].push_back(a);
  // memo f for triples via lazily built per-pair lists
  vector<vector<pair<int,double>>> lst(NA*NA);
  { long cnt=0; for(int x=0;x<NA;x++) for(int y=0;y<NA;y++){ int s=At[x].sz+At[y].sz; if(s>SM) continue; auto&L=lst[x*NA+y];
      for(int t=0;t+s<=SM;t++) for(int z:bySize[t]){ double f=fval(x,y,z); if(f!=0) L.push_back({z,f}); cnt++; } }
    fprintf(stderr,"b=%g J=%d atoms=%d branches=%zu small triples=%ld\n",b,J,NA,branches.size(),cnt); }
  auto gl=[&](int s,bool allR)->double{ double ww=w(s); return allR? ww : ww/Cat[s+1]; };
  // per third branch: H[k][s12][r12] = sum over its sub-branches (u,r3) with s12+u >= 7 of AR*g2
  vector<array<array<double,15>,15>> HK(NA); for(int a=0;a<NA;a++){ for(int s=0;s<15;s++) for(int r=0;r<15;r++){ double h=0; for(int u=0;u<8;u++) for(int r3=0;r3<=u;r3++) if(At[a].AR[u][r3]&&s+u>SM&&r<=s) h+=At[a].AR[u][r3]*g2(s+u,r+r3); HK[a][s][r]=h; } }
  // EVAL mode: av[2] = "eval" and av[3] = "A|B|C": direct window-by-window sum (independent of the G12 decomposition)
  if(string(av[2])=="eval"){ string t=av[3]; vector<string> br; size_t p=0; for(int q=0;q<3;q++){ size_t e=t.find('|',p); br.push_back(t.substr(p,e==string::npos?string::npos:e-p)); p=e+1; }
    int ids[3]; for(int q=0;q<3;q++){ auto it=id.find(br[q]); if(it==id.end()){ fprintf(stderr,"branch %s not a depth<=3 atom\n",br[q].c_str()); return 1;} ids[q]=it->second; }
    double v=At[ids[0]].chain+At[ids[1]].chain+At[ids[2]].chain; long nw=0;
    for(int x:At[ids[0]].sub) for(int y:At[ids[1]].sub) for(int z:At[ids[2]].sub){ int s=At[x].sz+At[y].sz+At[z].sz; nw++;
      if(s<=SM) v+=fval(x,y,z); else v+= g2(s,At[x].nr+At[y].nr+At[z].nr); }
    printf("EVAL b=%.9f %s : relaxed value %.12f over %ld windows (chain bonus %.6f)\n",b,t.c_str(),v,nw,At[ids[0]].chain+At[ids[1]].chain+At[ids[2]].chain); return 0; }
  // BLOCK mode (BB5): av[5] = file "key  M_col1  M_col2 ...", av[6] = column (1-based). delta(K) = Phi_K - M(K), current and ideal-cap versions.
  const int BMAX=8; FILE* REM= ac>7? fopen(av[7],"w"):nullptr;  // av[7]: trees still within 1e-5 of or above target after BB5
  unordered_map<long,pair<double,double>> DEL; bool BLOCKS=false;
  if(ac>6){ BLOCKS=true; int col=atoi(av[6]); unordered_map<string,double> MB; { ifstream f(av[5]); string line; while(getline(f,line)){ if(line.empty()||line[0]=='#') continue; stringstream ss(line); string k; ss>>k; double v=0; for(int c=0;c<col;c++) ss>>v; MB[k]=v; } }
    vector<int> bySz[BMAX+1]; for(int a=0;a<NA;a++) if(At[a].sz<=BMAX) bySz[At[a].sz].push_back(a);
    long nk=0; for(int s1=0;s1<=BMAX;s1++) for(int s2=0;s1+s2<=BMAX;s2++) for(int s3=0;s1+s2+s3<=BMAX;s3++) for(int x:bySz[s1]) for(int y:bySz[s2]) for(int z:bySz[s3]){
      string k=canon(At[x].s,At[y].s,At[z].s); auto it=MB.find(k); if(it==MB.end()) continue;
      double pc=0, pi=0; for(int a:At[x].sub) for(int bb_:At[y].sub) for(int c:At[z].sub){ int s=At[a].sz+At[bb_].sz+At[c].sz;
        if(s<=SM){ double f=fval(a,bb_,c); pc+=f; pi+=f; } else { bool r=At[a].allR&&At[bb_].allR&&At[c].allR; double ww=w(s);
          long m=At[a].ma*At[bb_].ma*At[c].ma + At[a].mc*At[bb_].ma*At[c].ma + At[a].ma*At[bb_].mc*At[c].ma + At[a].ma*At[bb_].ma*At[c].mc;
          (void)r; pc+= g2(s,At[a].nr+At[bb_].nr+At[c].nr); pi+= pc*0; (void)m; } }   // S2E: same 7+ bound as the main pass
      DEL[((long)x*NA+y)*NA+z]={pc-it->second, pi-it->second}; nk++; }
    fprintf(stderr,"blocks: %zu keys loaded, %ld ordered block triples\n",MB.size(),nk); }
  long remCur=0, remIdeal=0; double worstCur=-1e18, worstIdeal=-1e18; array<int,3> wtc{0,0,0}, wti{0,0,0};
  int NB=branches.size(); mutex mu; double gbest=-1e18; long above=0, unfix=0; double worstOpt=-1e18; array<int,3> worstT{0,0,0}; vector<pair<double,array<int,3>>> top;
  atomic<int> nexti(0); vector<thread> th; auto t0=chrono::steady_clock::now();
  for(int t=0;t<4;t++) th.emplace_back([&]{ vector<double> G(NA); double lbest=-1e18; long labove=0, lunfix=0; double lwo=-1e18; array<int,3> lwt{0,0,0}; vector<pair<double,array<int,3>>> ltop;
    while(true){ int i=nexti++; if(i>=NB) break; int bi=branches[i];
      for(int j=i;j<NB;j++){ int bj=branches[j]; fill(G.begin(),G.end(),0.0);
        for(int x:At[bi].sub) for(int y:At[bj].sub){ if(At[x].sz+At[y].sz>SM) continue; for(auto&[z,f]:lst[x*NA+y]) G[z]+=f; }
        double AR12[15][15]={{0}}; for(int s=0;s<8;s++) for(int r=0;r<=s;r++) if(At[bi].AR[s][r]) for(int u=0;u<8;u++) for(int r2=0;r2<=u;r2++) AR12[s+u][r+r2]+=At[bi].AR[s][r]*At[bj].AR[u][r2];
        double ch12=At[bi].chain+At[bj].chain;
        for(int k=i;k<NB;k++){ int bk=branches[k]; double v=ch12+At[bk].chain;
          for(int z:At[bk].sub) v+=G[z];
          for(int s=0;s<15;s++) for(int r=0;r<=s;r++) if(AR12[s][r]) v+=AR12[s][r]*HK[bk][s][r];
          if(v>lbest) lbest=v;
          if(v>TARGET-1e-5){ if(false){} // (uniform-only) best case: every non-rigid window with s >= 7 gets the smallest conceivable cap, m(U) <= maxsupp
            double opt=v; for(auto&x:At[bi].grp) for(auto&y:At[bj].grp) for(auto&z:At[bk].grp){ int s=x.sz+y.sz+z.sz; if(s<7||(x.r&&y.r&&z.r)) continue;
              double m=x.ma*y.ma*z.ma + x.mc*y.ma*z.ma + x.ma*y.mc*z.ma + x.ma*y.ma*z.mc; opt+=w(s)*x.cnt*y.cnt*z.cnt*(1.0/m-1.0/Cat[s+1]); }
            if(opt>TARGET+1e-6){ lunfix++; if(opt>lwo){lwo=opt; lwt={bi,bj,bk};} }
            if(BLOCKS){ double dc=0, di=0; for(int x:At[bi].sub){ if(At[x].sz>BMAX) continue; for(int y:At[bj].sub){ if(At[x].sz+At[y].sz>BMAX) continue; for(int z:At[bk].sub){ if(At[x].sz+At[y].sz+At[z].sz>BMAX) continue;
                  auto it=DEL.find(((long)x*NA+y)*NA+z); if(it!=DEL.end()){ dc=max(dc,it->second.first); di=max(di,it->second.second);} } } }
              double bc=v-dc, bi_=opt-di; lock_guard<mutex> g(mu);
              if(bc>TARGET-1e-5){ remCur++; if(bc>worstCur){worstCur=bc; wtc={bi,bj,bk};} if(REM) fprintf(REM,"%.9f\t%.9f\t%s|%s|%s\n",bc,v,At[bi].s.c_str(),At[bj].s.c_str(),At[bk].s.c_str()); }
              if(bi_>TARGET+1e-6){ remIdeal++; if(bi_>worstIdeal){worstIdeal=bi_; wti={bi,bj,bk};} } }
            labove++; if(DUMP){ lock_guard<mutex> g(mu); fprintf(DUMP,"%.9f\t%d\t%d\t%d\n",v,bi,bj,bk);}  ltop.push_back({v,{bi,bj,bk}}); if((int)ltop.size()>4*TOPK){ sort(ltop.rbegin(),ltop.rend()); ltop.resize(TOPK);} } } }
    }
    lock_guard<mutex> g(mu); gbest=max(gbest,lbest); above+=labove; unfix+=lunfix; if(lwo>worstOpt){worstOpt=lwo; worstT=lwt;} for(auto&x:ltop) top.push_back(x); });
  for(auto&x:th) x.join(); if(REM){ fprintf(REM,"#END\tb=%s\ttarget=%s\tblocks=%s\trows=%ld\n",av[1],av[2],av[5],(long)remCur); fclose(REM); } if(DUMP){ fclose(DUMP); FILE* f=fopen((string(av[4])+".atoms").c_str(),"w"); for(int a=0;a<NA;a++) fprintf(f,"%d\t%s\n",a,At[a].s.c_str()); fclose(f);}  double secs=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
  sort(top.rbegin(),top.rend()); if((int)top.size()>TOPK) top.resize(TOPK);
  printf("b=%.6f J=%d  family: %d depth-3 branch types, %.3e ordered triples visited (i<=j<=k is NOT used; i<=j, i<=k covers every cyclic class)\n",b,J,NB,(double)NB*NB*NB/3);
  printf("EXACT-FAMILY MAX (double, rounding bound in METHOD.md BB4) = %.9f   trees within 1e-5 of or above target %.4f: %ld   time %.1fs\n",gbest,TARGET,above,secs);
  printf("UNFIXABLE by any caps on 7+ edge windows (best case still > target): %ld trees", unfix); if(unfix) printf("; worst best-case %.6f  %s | %s | %s",worstOpt,At[worstT[0]].s.c_str(),At[worstT[1]].s.c_str(),At[worstT[2]].s.c_str()); printf("\n");
  if(BLOCKS){ printf("BLOCKS (current caps): trees still above target %ld; worst %.6f  %s | %s | %s\n",remCur,worstCur,At[wtc[0]].s.c_str(),At[wtc[1]].s.c_str(),At[wtc[2]].s.c_str());
    printf("BLOCKS + ideal caps on 7+ windows: trees still above target %ld; worst %.6f  %s | %s | %s\n",remIdeal,worstIdeal,At[wti[0]].s.c_str(),At[wti[1]].s.c_str(),At[wti[2]].s.c_str()); }
  for(auto&[v,t]:top) printf("  %.9f  %s | %s | %s\n",v,At[t[0]].s.c_str(),At[t[1]].s.c_str(),At[t[2]].s.c_str()); }
