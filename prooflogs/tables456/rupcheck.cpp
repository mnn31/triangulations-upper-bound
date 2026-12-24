// TRUSTED forward RUP checker, written from scratch.  usage: rupcheck FORMULA.cnf PROOF.drup
// Every added proof clause must be RUP w.r.t. the formula plus the earlier proof clauses: assigning the negation of
// its literals and unit-propagating yields a conflict.  Deletion lines ("d ...") are ignored, which is sound
// (RUP is monotone in the clause set).  Accepts ("s VERIFIED") iff the empty clause is derived this way, i.e. the
// clause set is refuted by unit propagation after the proof.  Exit 0 iff VERIFIED.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
using namespace std;
static int nv=0; static vector<vector<int>> cls; static vector<vector<int>> watch; static vector<signed char> val;
static vector<int> trail; static size_t qhead=0;
static inline int idx(int l){ return 2*abs(l)+(l<0); }
static inline int value(int l){ int v=val[abs(l)]; return l>0? v : -v; }   // 1 true, -1 false, 0 unassigned
static void grow(int v){ if(v>nv){ nv=v; val.resize(nv+1,0); watch.resize(2*nv+2); } }
static inline void assign(int l){ val[abs(l)]= l>0?1:-1; trail.push_back(l); }
static bool propagate(){   // returns false on conflict
  while(qhead<trail.size()){
    int l=trail[qhead++]; int fl=-l; vector<int>& ws=watch[idx(fl)];
    size_t i=0,j=0;
    for(;i<ws.size();i++){
      int c=ws[i]; vector<int>& C=cls[c];
      if(C[0]==fl) swap(C[0],C[1]);
      if(value(C[0])==1){ ws[j++]=c; continue; }
      bool moved=false;
      for(size_t k=2;k<C.size();k++) if(value(C[k])!=-1){ swap(C[1],C[k]); watch[idx(C[1])].push_back(c); moved=true; break; }
      if(moved) continue;
      ws[j++]=c;
      if(value(C[0])==-1){ for(i++;i<ws.size();i++) ws[j++]=ws[i]; ws.resize(j); return false; }
      if(value(C[0])==0) assign(C[0]);
    }
    ws.resize(j);
  }
  return true;
}
static bool topconflict=false;
static void addclause(vector<int> C){   // add at top level (all current assignments are top-level)
  if(topconflict) return;
  // drop duplicate literals; skip tautologies
  vector<int> D; for(int l:C){ bool dup=false,taut=false; for(int x:D){ if(x==l) dup=true; if(x==-l) taut=true; } if(taut) return; if(!dup) D.push_back(l); }
  for(int l:D) grow(abs(l));
  // order: non-false literals first
  vector<int> nf,f; for(int l:D){ if(value(l)==1) return; (value(l)==0?nf:f).push_back(l); }
  if(nf.empty()){ topconflict=true; return; }
  if(nf.size()==1){ assign(nf[0]); if(!propagate()) topconflict=true; if(D.size()==1) return; }
  D=nf; D.insert(D.end(),f.begin(),f.end());
  if(D.size()>=2){ cls.push_back(D); int c=cls.size()-1; watch[idx(D[0])].push_back(c); watch[idx(D[1])].push_back(c); }
}
static bool rup(const vector<int>& C){
  if(topconflict) return true;
  size_t save=trail.size(), sq=qhead; bool conflict=false;
  for(int l:C){ grow(abs(l)); int v=value(l); if(v==1){ conflict=true; break; } if(v==0) assign(-l); }
  if(!conflict) conflict=!propagate();
  for(size_t i=save;i<trail.size();i++) val[abs(trail[i])]=0;
  trail.resize(save); qhead=sq; return conflict;
}
static bool readclause(FILE* f, vector<int>& C, bool& del, bool proof){
  C.clear(); del=false; int c;
  for(;;){ c=fgetc(f); if(c==EOF) return false;
    if(c=='c'||c=='p'){ if(!proof||c=='c'){ while(c!='\n'&&c!=EOF) c=fgetc(f); continue; } }
    if(c=='d'&&proof){ del=true; continue; }
    if(c==' '||c=='\n'||c=='\t'||c=='\r') continue;
    ungetc(c,f); break; }
  int l; while(fscanf(f,"%d",&l)==1){ if(l==0) return true; C.push_back(l); }
  return false;
}
int main(int argc,char**argv){
  if(argc<3){ fprintf(stderr,"usage: rupcheck F.cnf P.drup\n"); return 2; }
  FILE* f=fopen(argv[1],"r"); if(!f){ printf("s ERROR cannot open formula\n"); return 2; }
  vector<int> C; bool del; long nc=0;
  while(readclause(f,C,del,false)){ addclause(C); nc++; } fclose(f);
  if(qhead<trail.size() && !topconflict && !propagate()) topconflict=true;
  FILE* p=fopen(argv[2],"r"); if(!p){ printf("s ERROR cannot open proof\n"); return 2; }
  long nl=0,nd=0; bool empty=false;
  while(readclause(p,C,del,true)){
    if(del){ nd++; continue; }
    nl++;
    if(!rup(C)){ printf("s NOT VERIFIED: lemma %ld is not RUP\n",nl); return 1; }
    if(C.empty()){ empty=true; break; }
    addclause(C);
  }
  fclose(p);
  if(!empty && !topconflict){ printf("s NOT VERIFIED: no empty clause derived (%ld lemmas)\n",nl); return 1; }
  printf("s VERIFIED  clauses %ld  lemmas %ld  deletions ignored %ld\n",nc,nl,nd); return 0;
}
