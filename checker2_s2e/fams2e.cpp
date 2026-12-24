// fams2e: exhaustive S2E pass over F_3 at b = 10/11, no blocks (written from the definitions).
// Phi_S2E(T) = sum over windows U of T of phi(U) + chain bonus, with
//   s <= 6: phi(U) = exact max over abstract order types of the S2E term (tables/s2e_flat.tsv, from mks2e.py);
//   s >= 7 (w < 0): phi = w if U is all-rigid (r = s), else w 2^r / (2^r + (C_{s+1} - 1) 2^(s-1))  (the bound g(s,r) of Lemma 4.4);
//   chain bonus (BB2 with the S2E term): per depth-3 node and child slot, max(0, max over l of the S2E max of path+l).
// Same enumeration as fam.cpp (triples i <= j, i <= k of the 723 branch types), long double arithmetic (numerical;
// the top trees are rechecked exactly by phis2e.py).  usage: fams2e thr [WIN] > list   (thr decimal)
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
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
using namespace std; typedef long long ll; typedef long double LD;
const ll bnum=10,bden=11;
unordered_map<string,LD> tab;
const char* REL[7]={"","L","R","LL","LR","RL","RR"}; const int PAR[7]={-1,0,0,1,1,2,2};
struct Br{ int lab[7]; int size; int nR; };
vector<Br> B; int code2id[2187];
int enc(const int* l){ int c=0; for(int s=0;s<7;s++) c=c*3+l[s]; return c; }
LD wv(int s){ return 1.0L + (LD)bnum/bden*(3-s); }
LD catalanL(int n){ LD c=1; for(int k=0;k<n;k++) c=c*2*(2*k+1)/(k+2); return c; }
LD term(const vector<pair<string,char>>& U){
  vector<string> v; for(auto& e:U) v.push_back(e.first+":"+e.second); sort(v.begin(),v.end());
  string key; for(auto& x:v){ if(!key.empty()) key+=","; key+=x; } if(key.empty()) key="EMPTY";
  auto it=tab.find(key); if(it==tab.end()){ fprintf(stderr,"missing S2E key %s\n",key.c_str()); exit(1); } return it->second; }
vector<pair<string,char>> win(int a,int b,int c){ vector<pair<string,char>> U; int t[3]={a,b,c};
  for(int r=0;r<3;r++) for(int s=0;s<7;s++) if(B[t[r]].lab[s]) U.push_back({to_string(r)+REL[s], B[t[r]].lab[s]==1?'R':'N'}); return U; }
string brStr(int id){ function<string(int)> f=[&](int s)->string{ if(s>=7||!B[id].lab[s]) return "-"; char c=B[id].lab[s]==1?'R':'N';
    int L=2*s+1,R=2*s+2; string a=f(L),b=f(R); if(a=="-"&&b=="-") return string(1,c); return string(1,c)+"("+a+","+b+")"; }; return f(0); }
int main(int argc,char**argv){
  LD thr=strtold(argv[1],0);
  { ifstream f(getenv("TABLE")?getenv("TABLE"):"tables/s2e_flat.tsv"); string k,d,e; while(f>>k>>d>>e) tab[k]=strtold(d.c_str(),0); fprintf(stderr,"S2E table rows %zu\n",tab.size()); }
  memset(code2id,-1,sizeof code2id);
  for(int c=0;c<2187;c++){ int l[7],x=c; for(int s=6;s>=0;s--){ l[s]=x%3; x/=3; } bool ok=true; for(int s=1;s<7;s++) if(l[s]&&!l[PAR[s]]) ok=false; if(!ok) continue;
    Br b; memcpy(b.lab,l,sizeof l); b.size=0; b.nR=0; for(int s=0;s<7;s++) if(l[s]){ b.size++; if(l[s]==1) b.nR++; } code2id[c]=B.size(); B.push_back(b); }
  int NB=B.size();
  vector<vector<int>> sub(NB);
  for(int t=0;t<NB;t++){ vector<int> pres; for(int s=0;s<7;s++) if(B[t].lab[s]) pres.push_back(s);
    for(int m=0;m<(1<<pres.size());m++){ int l[7]={0}; for(size_t q=0;q<pres.size();q++) if(m>>q&1) l[pres[q]]=B[t].lab[pres[q]];
      bool ok=true; for(int s=1;s<7;s++) if(l[s]&&!l[PAR[s]]) ok=false; if(ok) sub[t].push_back(code2id[enc(l)]); } }
  vector<int> small; for(int t=0;t<NB;t++) if(B[t].size<=6) small.push_back(t);
  unordered_map<ll,LD> phis; phis.reserve(1<<20);
  for(int a:small) for(int b:small){ if(B[a].size+B[b].size>6) continue; for(int c:small){ if(B[a].size+B[b].size+B[c].size>6) continue;
    phis[((ll)a*NB+b)*NB+c]=term(win(a,b,c)); } }
  fprintf(stderr,"small windows: %zu\n",phis.size());
  // large part: G[s][r] for s >= 7
  const int S=22; vector<array<LD,22>> G(S); for(int s=0;s<S;s++) for(int r=0;r<S;r++){ G[s][r]=0; if(s<7||r>s) continue;
    LD w=wv(s); if(r==s) G[s][r]=w; else if(getenv("UNIFORM")) G[s][r]=w/catalanL(s+1); else G[s][r]=w*powl(2,r)/(powl(2,r)+(catalanL(s+1)-1)*powl(2,s-1)); }
  // counts of sub-branches by (size, nR)
  vector<array<array<ll,8>,8>> T(NB); for(int t=0;t<NB;t++){ for(auto& a:T[t]) a.fill(0); for(int u:sub[t]) T[t][B[u].size][B[u].nR]++; }
  // chain bonus
  vector<array<LD,3>> bonus(NB);
  for(int t=0;t<NB;t++) for(int r=0;r<3;r++){ LD tot=0;
    for(int s3=3;s3<7;s3++){ if(!B[t].lab[s3]) continue;
      vector<pair<string,char>> path; for(int x=s3;x>=0;x=PAR[x]) path.push_back({to_string(r)+REL[x],B[t].lab[x]==1?'R':'N'});
      string base=to_string(r)+REL[s3];
      for(const char* side:{"L","R"}){ LD best=0; for(char l:{'R','N'}){ auto U=path; U.push_back({base+side,l}); LD v=term(U); if(v>best) best=v; } tot+=best; } }
    bonus[t][r]=tot; }
  vector<int> sidx(NB,-1); sort(small.begin(),small.end(),[&](int x,int y){ return B[x].size<B[y].size; });
  for(size_t q=0;q<small.size();q++) sidx[small[q]]=q; int NS=small.size();
  int upto[8]; for(int s=0;s<8;s++){ upto[s]=0; for(int t:small) if(B[t].size<=s) upto[s]++; }
  vector<LD> P1((size_t)NS*NS), P2((size_t)NB*NS);
  // ---- block mode: argv[2] = file (key, delta = Phi_K - M_S2E(K), rounded down), argv[3] = C (decimal) ----
  bool blockMode=argc>3; vector<array<int,3>> img; vector<LD> imgD; vector<string> imgKey; LD Cb=0;
  unordered_map<string,int> idOf; for(int t=0;t<NB;t++) idOf[brStr(t)]=t;
  vector<int> mir(NB); for(int t=0;t<NB;t++){ int l[7]; const int M7[7]={0,2,1,6,5,4,3}; for(int q=0;q<7;q++) l[M7[q]]=B[t].lab[q]; mir[t]=code2id[enc(l)]; }
  vector<vector<char>> isSub(NB,vector<char>(NB,0)); for(int t=0;t<NB;t++) for(int u:sub[t]) isSub[t][u]=1;
  if(blockMode){ ifstream f(argv[2]); string key,dg; Cb=strtold(argv[3],0);
    while(f>>key>>dg){ LD d=strtold(dg.c_str(),0); vector<string> br; size_t a=0; for(int q=0;q<3;q++){ size_t bp=(q<2)?key.find('|',a):key.size(); br.push_back(key.substr(a,bp-a)); a=bp+1; }
      int x[3]; for(int q=0;q<3;q++){ auto it=idOf.find(br[q]); if(it==idOf.end()){ fprintf(stderr,"bad block branch %s\n",br[q].c_str()); return 1; } x[q]=it->second; }
      int ims[6][3]={{x[0],x[1],x[2]},{x[1],x[2],x[0]},{x[2],x[0],x[1]},{mir[x[2]],mir[x[1]],mir[x[0]]},{mir[x[1]],mir[x[0]],mir[x[2]]},{mir[x[0]],mir[x[2]],mir[x[1]]}};
      for(auto& m:ims){ img.push_back({m[0],m[1],m[2]}); imgD.push_back(d); imgKey.push_back(key); } }
    fprintf(stderr,"block images: %zu\n",img.size()); }
  long nAbove=0,nNo=0; LD maxB=-1e30; string maxBT;
  long listed=0; LD best=-1e30; string bestKey; vector<long> above(4,0); LD th[4]={27.9952L,27.6L,27.28L,29.0L};
  for(int i=0;i<NB;i++){
    fill(P1.begin(),P1.end(),(LD)0);
    for(int a:sub[i]){ if(B[a].size>6) continue; int ra=6-B[a].size;
      for(int qb=0;qb<upto[ra];qb++){ int b=small[qb]; int rb=ra-B[b].size;
        for(int qc=0;qc<upto[rb];qc++){ int c=small[qc]; P1[(size_t)qb*NS+qc]+=phis[((ll)a*NB+b)*NB+c]; } } }
    for(int j=i;j<NB;j++){ LD* row=&P2[(size_t)j*NS]; for(int q=0;q<NS;q++) row[q]=0;
      for(int b:sub[j]){ if(B[b].size>6) continue; int qb=sidx[b]; int rb=6-B[b].size; const LD* src=&P1[(size_t)qb*NS]; for(int qc=0;qc<upto[rb];qc++) row[qc]+=src[qc]; } }
    for(int j=i;j<NB;j++){
      static LD TT[15][15]; for(auto& a:TT) for(auto& x:a) x=0;
      for(int x=0;x<8;x++) for(int rx=0;rx<=x;rx++){ ll cx=T[i][x][rx]; if(!cx) continue; for(int y=0;y<8;y++) for(int ry=0;ry<=y;ry++){ ll cy=T[j][y][ry]; if(cy) TT[x+y][rx+ry]+=(LD)cx*cy; } }
      LD VT[8][8]; for(int s3=0;s3<8;s3++) for(int r3=0;r3<=s3;r3++){ LD v=0; for(int s12=0;s12<15;s12++){ int s=s12+s3; if(s<7) continue; for(int r12=0;r12<=s12;r12++) if(TT[s12][r12]!=0) v+=TT[s12][r12]*G[s][r12+r3]; } VT[s3][r3]=v; }
      const LD* row=&P2[(size_t)j*NS];
      for(int k=i;k<NB;k++){
        LD v=0; for(int c:sub[k]) if(B[c].size<=6) v+=row[sidx[c]];
        for(int s3=0;s3<8;s3++) for(int r3=0;r3<=s3;r3++) if(T[k][s3][r3]) v+=(LD)T[k][s3][r3]*VT[s3][r3];
        v+=bonus[i][0]+bonus[j][1]+bonus[k][2];
        for(int q=0;q<4;q++) if(v>th[q]) above[q]++;
        if(blockMode){ if(v>Cb-0.05L){ LD bd=0; int bi=-1; for(size_t q=0;q<img.size();q++) if(imgD[q]>bd && isSub[i][img[q][0]] && isSub[j][img[q][1]] && isSub[k][img[q][2]]){ bd=imgD[q]; bi=q; }
            LD bound=v-bd; if(bound>Cb) nAbove++; if(v>Cb&&bi<0) nNo++; if(bound>maxB){ maxB=bound; maxBT=brStr(i)+"|"+brStr(j)+"|"+brStr(k); }
            if(bound>Cb-0.05L || (getenv("PRINTALL")&&v>Cb)) printf("%s|%s|%s\t%.12Lf\t%s\n",brStr(i).c_str(),brStr(j).c_str(),brStr(k).c_str(),bound,bi<0?"-":imgKey[bi].c_str()); }
          if(v>best){ best=v; bestKey=brStr(i)+"|"+brStr(j)+"|"+brStr(k); } continue; }
        if(v>thr){ listed++; printf("%s|%s|%s\t%.12Lf\n",brStr(i).c_str(),brStr(j).c_str(),brStr(k).c_str(),v); }
        if(v>best){ best=v; bestKey=brStr(i)+"|"+brStr(j)+"|"+brStr(k); } } }
  }
  if(blockMode){ fprintf(stderr,"S2E block mode C=%Lf: max bound %.12Lf at %s; trees with bound > C: %ld; trees above C with no block: %ld\n",Cb,maxB,maxBT.c_str(),nAbove,nNo); return 0; }
  fprintf(stderr,"S2E b=10/11 no blocks: max %.12Lf at %s; ordered trees > 27.9952: %ld, > 27.6: %ld, > 27.28: %ld, > 29: %ld; listed > %Lf: %ld\n",best,bestKey.c_str(),above[0],above[1],above[2],above[3],thr,listed);
}
