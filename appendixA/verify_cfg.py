"""Independent exact check of a 3-vint's charge (Sharir-Sheffer flip-tree, weights 1 + b(6 - i)).
Input cfg: N; N lines 'x y' (points 0,1,2 = enclosing triangle); M = number of points triangulated (0..M-1);
F; F triangles of those M points. Point p = M (the next point) is inserted as a degree-3 point into the face holding it.
Everything in exact integers / Fractions. Usage: verify_cfg.py file.cfg"""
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
sup={U:ntri(hole(U)) for U in wins}
for U in wins:
    if all(edges[e][4]=='R' for e in U): assert sup[U]==1
for bn,bd in ((1,1),(10,11)):
    bb=Fr(bn,bd); ch=sum((1+bb*(3-len(U)))/sup[U] for U in wins)
    print(f"b = {bb}: charge = {ch} = {float(ch):.9f}")
print("supports of non-all-rigid windows by edge count:")
for s in range(len(E)+1):
    v=sorted(sup[U] for U in wins if len(U)==s and any(edges[e][4]=='N' for e in U))
    if v: print(f"  {s} edges: {v}")
