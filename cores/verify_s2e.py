"""Exact check of a 3-vint's charge under the S2E split (and the uniform split), for a real point configuration.
Same input format and the same flip-tree code as appendixA/verify_cfg.py. For every window U (s edges, weight
w = 1 + b(3 - s)) the S2E term is w x^{e(t_U)} / sum_t x^{e(t)} over the triangulations t of the hole of U, with
x = 2 if w < 0 and x = 1/2 if w > 0. Here e(t) is the number of diagonals of t that cannot be flipped, i.e. whose
two triangles form a non-convex quadrilateral, decided by exact orientation tests on the real points, and t_U is the
triangulation of the hole given by the configuration (e(t_U) = number of R labels in U, asserted).
Usage: verify_s2e.py file.cfg [b ...]   (default b = 10/11)"""
import sys
from fractions import Fraction as Fr
from itertools import combinations
L=[l.split() for l in open(sys.argv[1]) if l.strip()]
N=int(L[0][0]); P=[(int(a),int(b)) for a,b in L[1:1+N]]; M=int(L[1+N][0]); F=int(L[2+N][0])
T=[tuple(int(x) for x in l) for l in L[3+N:3+N+F]]; assert len(T)==F and M==N-1
def o(i,j,k):
    (ax,ay),(bx,by),(cx,cy)=P[i],P[j],P[k]; d=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); assert d!=0; return 1 if d>0 else -1
# general position of all points
for i,j,k in combinations(range(N),3): o(i,j,k)
# validity of triangulation of 0..M-1: ccw orientation, edge multiplicities, area sum, no point inside a face
T=[t if o(*t)>0 else (t[0],t[2],t[1]) for t in T]
area2=lambda t:(P[t[1]][0]-P[t[0]][0])*(P[t[2]][1]-P[t[0]][1])-(P[t[1]][1]-P[t[0]][1])*(P[t[2]][0]-P[t[0]][0])
assert sum(area2(t) for t in T)==area2((0,1,2))
from collections import Counter
de=Counter((t[i],t[(i+1)%3]) for t in T for i in range(3))
for (x,y),c in de.items():
    assert c==1
    if {x,y}<= {0,1,2}: assert (y,x) not in de
    else: assert (y,x) in de, (x,y)
inside=lambda q,t: all(o(t[i],t[(i+1)%3],q)>0 for i in range(3))
for t in T:
    for q in range(M):
        if q not in t: assert not inside(q,t)
p=M; face=[t for t in T if inside(p,t)]; assert len(face)==1; a,b,c=face[0]
# faces of T_v: T minus abc plus (p,a,b),(p,b,c),(p,c,a)
opp={}  # directed edge (x,y) -> apex z of the ccw triangle (x,y,z)
for t in [u for u in T if u!=face[0]]+[(p,a,b),(p,b,c),(p,c,a)]:
    for i in range(3): opp[(t[i],t[(i+1)%3])]=t[(i+2)%3]
deg_p=sum(1 for (x,y) in opp if x==p); assert deg_p==3
# flip-tree: node via edge (x,y) on p's side with third vertex w; the triangle beyond is (y,x,q)
def child(x,y,w):
    q=opp.get((y,x))
    if q is None: return None
    if not (o(x,y,q)<0 and o(p,x,q)>0 and o(p,q,y)>0): return None
    lab='R' if o(w,q,x)==o(w,q,y) else 'N'
    return (q,lab)
edges={}   # id -> (x,y,w,q,label,parent)
def grow(eid,x,y,w,par):
    r=child(x,y,w)
    if r is None: return
    q,lab=r; edges[eid]=(x,y,w,q,lab,par)
    grow(eid+'L',x,q,y,eid); grow(eid+'R',q,y,x,eid)
grow('0',a,b,c,None); grow('1',b,c,a,None); grow('2',c,a,b,None)
def key(eid):
    if eid not in edges: return '-'
    l,r=key(eid+'L'),key(eid+'R'); lab=edges[eid][4]
    return lab if l=='-' and r=='-' else f"{lab}({l},{r})"
print("flip-tree:",'|'.join(key(e) for e in '012'), f"({len(edges)} edges)")
# rooted subtrees
E=list(edges)
def rooted(U): return all(edges[e][5] is None or edges[e][5] in U for e in U)
def hole(U):
    def seq(e,x,y):
        if e not in U: return []
        q=edges[e][3]; return seq(e+'L',x,q)+[q]+seq(e+'R',q,y)
    return [a]+seq('0',a,b)+[b]+seq('1',b,c)+[c]+seq('2',c,a)
def ntri(poly):
    k=len(poly)
    def cross(i,j,s,t):
        A,B,C,D=poly[i],poly[j],poly[s],poly[t]
        return o(A,B,C)!=o(A,B,D) and o(C,D,A)!=o(C,D,B)
    def incone(i,j):
        a0,a1,a2=poly[(i-1)%k],poly[i],poly[(i+1)%k]; bb=poly[j]
        if o(a0,a1,a2)>0: return o(a1,bb,a0)>0 and o(bb,a1,a2)>0
        return not (o(a1,bb,a2)>=0 and o(bb,a1,a0)>=0)
    V={}
    for i,j in combinations(range(k),2):
        if j-i in (1,k-1): V[(i,j)]=True; continue
        ok=incone(i,j) and incone(j,i)
        if ok:
            for s in range(k):
                t=(s+1)%k
                if len({i,j,s,t})==4 and cross(i,j,s,t): ok=False; break
        V[(i,j)]=ok
    from functools import lru_cache
    @lru_cache(None)
    def cnt(i,j):
        if j-i<2: return 1
        return sum(cnt(i,m)*cnt(m,j) for m in range(i+1,j) if V[(i,m)] and V[(m,j)])
    return cnt(0,k-1)
wins=[frozenset(U) for r in range(len(E)+1) for U in combinations(E,r) if rooted(U)]
def valid_pairs(poly):
    k=len(poly)
    def cross(i,j,s,t):
        A,B,C,D=poly[i],poly[j],poly[s],poly[t]
        return o(A,B,C)!=o(A,B,D) and o(C,D,A)!=o(C,D,B)
    def incone(i,j):
        a0,a1,a2=poly[(i-1)%k],poly[i],poly[(i+1)%k]; bb=poly[j]
        if o(a0,a1,a2)>0: return o(a1,bb,a0)>0 and o(bb,a1,a2)>0
        return not (o(a1,bb,a2)>=0 and o(bb,a1,a0)>=0)
    V={}
    for i,j in combinations(range(k),2):
        if j-i in (1,k-1): V[(i,j)]=True; continue
        ok=incone(i,j) and incone(j,i)
        if ok:
            for s in range(k):
                t=(s+1)%k
                if len({i,j,s,t})==4 and cross(i,j,s,t): ok=False; break
        V[(i,j)]=ok
    return V
def weighted(poly,x):
    """sum over triangulations t of poly of x^(number of non-flippable diagonals of t), exact."""
    k=len(poly); V=valid_pairs(poly)
    def flippable(P,Q,a,c):   # diagonal PQ with apexes a, c: the quadrilateral P a Q c is convex
        return o(a,c,P)!=o(a,c,Q) and o(P,Q,a)!=o(P,Q,c)
    from functools import lru_cache
    @lru_cache(None)
    def top(i,j):     # apex m -> weighted count of the sub-polygon i..j whose triangle on chord (i,j) is (i,m,j)
        r={}
        for m in range(i+1,j):
            if V[(i,m)] and V[(m,j)]: r[m]=side(i,m,j)*side(m,j,i)
        return r
    def side(i,m,o_):  # chord (i,m) seen from the apex o_ beyond it
        if m-i<2 and i-m<2: return Fr(1)
        lo,hi=min(i,m),max(i,m)
        if hi-lo<2: return Fr(1)
        tot=Fr(0)
        for a,c in top(lo,hi).items():
            tot+=c*(1 if flippable(poly[lo],poly[hi],poly[a],poly[o_]) else x)
        return tot
    return sum(top(0,k-1).values())
def own_e(U):
    return sum(1 for e in U if edges[e][4]=='R')
bs=[Fr(s) for s in sys.argv[2:]] or [Fr(10,11)]
for U in wins:
    if all(edges[e][4]=='R' for e in U): assert weighted(hole(U),Fr(2))==2**len(U)   # unique triangulation, all rigid
for bb in bs:
    uni=Fr(0); s2e=Fr(0)
    for U in wins:
        w=1+bb*(3-len(U))
        if w==0: continue
        poly=hole(U); x=Fr(2) if w<0 else Fr(1,2)
        uni+=w/weighted(poly,Fr(1))
        s2e+=w*x**own_e(U)/weighted(poly,x)
    print(f"b = {bb}: uniform charge = {uni} = {float(uni):.9f}; S2E charge = {s2e} = {float(s2e):.9f}")
