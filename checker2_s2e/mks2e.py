"""M_S2E(K): maximum over abstract order types realising K of the total S2E charge of K's windows, at b.
S2E (written from the definition only): window U with s edges, w = 1 + b(3 - s) != 0,
hole H(U) with valid-diagonal set V; for a triangulation t of H, e(t) = number of diagonals d = xy of t whose two
neighbouring triangles xyw, xyq have wq NOT in V (rigid). term(U) = w x^{n_R(U)} / sum_t x^{e(t)}, x = 1/2 if w > 0,
x = 2 if w < 0, n_R = number of R labels of U.  Integer form used: for w > 0, term = w 2^{s-n_R} / sum_t 2^{s-e(t)};
for w < 0, term = w 2^{n_R} / sum_t 2^{e(t)}.
The chirotope model, the diagonal variables and the pattern enumeration are mk.py's (README.md), unchanged.
mode 'block': sum over all windows of K.  mode 'single': only the window U = K (the per-window table value).
usage: python3 mks2e.py TREE b [single]"""
import sys
from fractions import Fraction as F
from functools import lru_cache
from pysat.solvers import Cadical153
import mk, relax_eval as r

def wsum(cy,ok,flexw):
    """sum over triangulations t of polygon cy (ok = valid pairs incl. boundary) of prod over diagonals d of
    (flexw if d is flippable in t else 1).  flexw=2, rigidw=1 gives sum 2^{#flexible}; flexw=1/2 handled by caller."""
    k=len(cy)
    def valid(i,j): return frozenset((cy[i],cy[j])) in ok
    @lru_cache(None)
    def f(i,j,o):   # sub-polygon cy[i..j], base chord (i,j); o = index of the apex beyond (i,j), or -1 at the top
        if j-i<2: return (1,1)   # (weight with rigid=1,flex=flexw ; unused second)
        tot=0
        for m in range(i+1,j):
            if not ((m==i+1 or valid(i,m)) and (m==j-1 or valid(m,j))): continue
            a=f(i,m,j)[0]; b=f(m,j,i)[0]
            fac=1
            if o>=0: fac = flexw[0] if valid(m,o) else flexw[1]
            tot+=fac*a*b
        return (tot,1)
    return f(0,k-1,-1)[0]

def run(tree,b,mode='block',verbose=True):
    n,tri,edges,order,C,pairs,kedges=mk.setup(tree)
    Ws=[]
    full=frozenset(tree)
    for U in r.windows(tree):
        if mode=='single' and frozenset(U)!=full: continue
        s=len(U); w=1+b*(3-s)
        if w==0: continue
        cy=mk.cyc(U,edges); tris={0}|{order[q] for q in U}
        loc=[(u,v) for (u,v),(I,pth) in pairs.items() if u in cy and v in cy and pth<=tris]
        nR=sum(1 for q in U if tree[q]=='R')
        Ws.append((U,s,w,cy,loc,nR,{}))
    sol=Cadical153(bootstrap_with=C.cl); proj=sorted(pairs); pats=[]
    while sol.solve():
        m=sol.get_model(); D=frozenset(pv for pv in proj if m[pairs[pv][0]-1]>0); pats.append(D)
        sol.add_clause([-pairs[pv][0] if pv in D else pairs[pv][0] for pv in proj])
    best=None; worst=None
    for D in pats:
        tot=F(0); det=[]
        for U,s,w,cy,loc,nR,cache in Ws:
            key=frozenset(pv for pv in loc if pv in D)
            if key not in cache:
                ok=set(kedges)|{frozenset(pv) for pv in key}
                if w>0: cache[key]=w*F(2**(s-nR), wsum(cy,ok,(2,1)))      # flexible diagonal weight 2, rigid 1
                else:   cache[key]=w*F(2**nR, wsum(cy,ok,(1,2)))          # rigid diagonal weight 2, flexible 1
            t=cache[key]; tot+=t
        if best is None or tot>best[0]: best=(tot,D)
        if worst is None or tot<worst[0]: worst=(tot,D)
    if verbose:
        print(f"K={r.to_q1(tree)} b={b} mode={mode} points={n} pairs={len(pairs)} patterns={len(pats)}")
        print(f"M_S2E = {best[0]} = {float(best[0]):.12f}   (min over patterns {float(worst[0]):.12f})")
    return best[0],worst[0],len(pats)

if __name__=="__main__":
    run(r.from_q1(sys.argv[1]),F(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'block')
