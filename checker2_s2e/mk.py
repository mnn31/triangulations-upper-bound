"""M(K): maximum, over abstract order types (uniform rank-3 chirotopes) realising the labelled tree K,
of the total charge  sum over rooted subtrees U of K of w(|U|)/supp(U).   Written from the definitions only.

Model (all points of K: p = 0, root triangle a,b,c = 1,2,3, then one apex per present edge):
  * root triangle (a,b,c) ccw, p strictly inside;
  * edge (x,y) (x before y ccw around p) with apex q: triangle (x,q,y) ccw, child exists: chi(p,x,q)=chi(p,q,y)=+;
    children (x,q) [w = y] and (q,y) [w = x];
  * label N  <=>  chi(w,q,x) != chi(w,q,y)   (w,q is an internal diagonal: the edge is flippable), R otherwise;
  * chirotope axioms: alternating, uniform, all 3-term Grassmann-Pluecker relations, and 4-point acyclicity
    (on by default; ACYC=0 drops it, giving a looser model whose maxima are still upper bounds).
Supports: a pair u,v that is not an edge of K is an internal diagonal of K's polygon iff the segment uv crosses
every edge e = (a,b) on the dual path between the fans of u and v:  chi(u,v,a) != chi(u,v,b) and chi(a,b,u) != chi(a,b,v)
(proof in README.md). It is a diagonal of window U's polygon iff, in addition, that path lies in U. For a simple polygon,
two internal diagonals cross iff their endpoints interleave on the boundary, so supp(U) = number of triangulations
of U's boundary cycle using only K's edges in U and the allowed pairs (interval DP).
Method: enumerate every feasible diagonal pattern D (projection of the chirotope onto the 'internal' variables)
with a SAT solver and blocking clauses, evaluate the total charge of every D exactly, take the max.
usage: python3 mk.py TREE b       (TREE in q1 syntax, b like 1 or 10/11)"""
import sys, itertools
from fractions import Fraction as F
from functools import lru_cache
from pysat.solvers import Cadical153
import relax_eval as r

def build(tree):
    pts=4; tri=[(1,2,3)]; edges={}            # edges: slot id -> (x,y,q,w)
    order={}                                   # slot -> triangle index beyond it
    def rec(sid,x,y,w):
        nonlocal pts
        if sid not in tree: return
        q=pts; pts+=1; edges[sid]=(x,y,q,w); tri.append((x,q,y)); order[sid]=len(tri)-1
        rec(sid+'L',x,q,y); rec(sid+'R',q,y,x)
    rec('0',1,2,3); rec('1',2,3,1); rec('2',3,1,2)
    return pts,tri,edges,order

class CNF:
    def __init__(s,n):
        s.n=n; s.var={}; s.nv=0; s.cl=[]
        for t in itertools.combinations(range(n),3): s.nv+=1; s.var[t]=s.nv
    def chi(s,i,j,k):   # literal for chi(i,j,k)=+
        t=[i,j,k]; par=0
        for a in range(3):
            for b in range(a+1,3):
                if t[a]>t[b]: par^=1
        v=s.var[tuple(sorted(t))]; return -v if par else v
    def new(s): s.nv+=1; return s.nv
    def xor(s,a,b):     # z <=> a xor b
        z=s.new(); s.cl+= [[-z,a,b],[-z,-a,-b],[z,-a,b],[z,a,-b]]; return z
    def gp(s):
        n=s.n
        for a in range(n):
            rest=[x for x in range(n) if x!=a]
            for b in rest:
                for c,d,e in itertools.combinations([x for x in rest if x!=b],3):
                    # [abc][ade] - [abd][ace] + [abe][acd] = 0 : the three signed products are not all equal
                    P=[(s.chi(a,b,c),s.chi(a,d,e),1),(s.chi(a,b,d),s.chi(a,c,e),-1),(s.chi(a,b,e),s.chi(a,c,d),1)]
                    for target in (1,-1):
                        # forbid every assignment with all three products == target
                        opts=[]
                        for (l1,l2,sg) in P:
                            want=target*sg     # need sign(l1)*sign(l2) == want
                            opts.append([(v1,v2) for v1 in (1,-1) for v2 in (1,-1) if v1*v2==want])
                        for combo in itertools.product(*opts):
                            clause=[]
                            for (l1,l2,_),(v1,v2) in zip(P,combo):
                                clause.append(-l1 if v1==1 else l1); clause.append(-l2 if v2==1 else l2)
                            s.cl.append(clause)

def acyc(C):
    # 4-point acyclicity (planar point sets): the circuit signs (chi(bcd), -chi(acd), chi(abd), -chi(abc)) are not
    # all equal, because the affine dependence of a, b, c, d has coefficients summing to 0.  On unless ACYC=0.
    for a,b,c,d in itertools.combinations(range(C.n),4):
        L=[C.chi(b,c,d),-C.chi(a,c,d),C.chi(a,b,d),-C.chi(a,b,c)]
        C.cl.append([-x for x in L]); C.cl.append(list(L))

def setup(tree):
    import os
    n,tri,edges,order=build(tree); C=CNF(n)
    if os.environ.get('ACYC', '1') != '0': acyc(C)   # on by default; ACYC=0 gives the looser model without it
    C.cl.append([C.chi(1,2,3)])
    for (x,y) in ((1,2),(2,3),(3,1)): C.cl.append([C.chi(x,y,0)])
    for sid,(x,y,q,w) in edges.items():
        C.cl+= [[C.chi(x,q,y)],[C.chi(0,x,q)],[C.chi(0,q,y)]]
        z=C.xor(C.chi(w,q,x),C.chi(w,q,y)); C.cl.append([z] if tree[sid]=='N' else [-z])
    C.gp()
    # dual tree of K's triangles
    T=tri; adj={i:[] for i in range(len(T))}; shared={}
    for i,j in itertools.combinations(range(len(T)),2):
        com=set(T[i])&set(T[j])
        if len(com)==2: adj[i].append(j); adj[j].append(i); shared[(i,j)]=shared[(j,i)]=tuple(sorted(com))
    kedges=set()
    for t in T:
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): kedges.add(frozenset((a,b)))
    def path(i,j):
        prev={i:None}; st=[i]
        while st:
            x=st.pop()
            for y in adj[x]:
                if y not in prev: prev[y]=x; st.append(y)
        p=[j]
        while p[-1]!=i: p.append(prev[p[-1]])
        return p[::-1]
    pairs={}
    for u,v in itertools.combinations(range(1,n),2):
        if frozenset((u,v)) in kedges: continue
        fu=[i for i,t in enumerate(T) if u in t]; fv=[i for i,t in enumerate(T) if v in t]
        best=min((path(i,j) for i in fu for j in fv),key=len)
        assert all(u not in T[t] for t in best[1:]) and all(v not in T[t] for t in best[:-1])
        conds=[]
        for k in range(len(best)-1):
            a,b=shared[(best[k],best[k+1])]
            conds.append(C.xor(C.chi(u,v,a),C.chi(u,v,b))); conds.append(C.xor(C.chi(a,b,u),C.chi(a,b,v)))
        I=C.new(); C.cl.append([I]+[-c for c in conds])
        for c in conds: C.cl.append([-I,c])
        pairs[(u,v)]=(I,set(best))
    return n,tri,edges,order,C,pairs,kedges

def windows_of(tree):
    return r.windows(tree)

def cyc(U,edges):
    out=[1]
    def rec(sid):
        if sid not in U: return
        x,y,q,w=edges[sid]; rec(sid+'L'); out.append(q); rec(sid+'R')
    rec('0'); out.append(2); rec('1'); out.append(3); rec('2'); return out

def run(tree,b,verbose=True):
    n,tri,edges,order,C,pairs,kedges=setup(tree)
    Ws=[]
    for U in windows_of(tree):
        cy=cyc(U,edges); tris={0}|{order[s] for s in U}
        allowed=set(kedges)
        loc=[(u,v) for (u,v),(I,pth) in pairs.items() if u in cy and v in cy and pth<=tris]
        Ws.append((U,cy,loc,allowed))
    sol=Cadical153(bootstrap_with=C.cl); proj=sorted(pairs); pats=[]
    while sol.solve():
        m=sol.get_model(); D=frozenset(pv for pv in proj if m[pairs[pv][0]-1]>0); pats.append(D)
        sol.add_clause([-pairs[pv][0] if pv in D else pairs[pv][0] for pv in proj])
    best=None
    for D in pats:
        tot=F(0); det=[]
        for U,cy,loc,allowed in Ws:
            s=len(U); w=1+b*(3-s)
            if w==0: continue
            ok=set(kedges)|{frozenset(pv) for pv in loc if pv in D}
            k=len(cy)
            @lru_cache(None)
            def t(i,j):
                if j-i<2: return 1
                return sum(t(i,m)*t(m,j) for m in range(i+1,j) if (m==i+1 or frozenset((cy[i],cy[m])) in ok) and (m==j-1 or frozenset((cy[m],cy[j])) in ok))
            sp=t(0,k-1); tot+=w/sp; det.append((s,sp))
        if best is None or tot>best[0]: best=(tot,D,det)
    if verbose:
        print(f"K={tree} b={b} points={n} pairs={len(pairs)} feasible diagonal patterns={len(pats)}")
        print(f"M(K) = {best[0]} = {float(best[0]):.9f}")
        print("argmax diagonals:",sorted(best[1]))
    return best[0],len(pats),best

if __name__=="__main__":
    run(r.from_q1(sys.argv[1]),F(sys.argv[2]))
