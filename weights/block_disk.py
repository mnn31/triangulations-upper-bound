"""From a torus triangulation with two cut cycles (row 0 and column 0, never flipped), build the cut-open tile T0
(one lift of every face, glued across non-cut edges only), check that T0 and the k x k blocks of its translates
are triangulated disks, re-embed a block with its boundary on a strictly convex polygon (convex-combination
embedding), round to integers and check exactly that it is a straight-line triangulation of its point set;
then put it inside a large triangle Delta, triangulate between, and check that exactly too.
usage: python3 block_disk.py torus.json k"""
import sys, json, math
D=json.load(open(sys.argv[1])); A,B=D['A'],D['B']; K=int(sys.argv[2])
ap={}
for u,v,dx,dy,w,ax,ay in D['edges']: ap[(u,v,dx,dy)]=(w,ax,ay)
CUT={tuple(c) for c in D['cut']}
def add(a,b): return (a[0]+b[0],a[1]+b[1])
# a lifted face = frozenset of 3 lifted vertices (v,(ox,oy)); start from one face
k0=next(iter(ap)); u,v,dx,dy=k0; w,ax,ay=ap[k0]
f0=((u,(0,0)),(v,(dx,dy)),(w,(ax,ay)))
tile={f0}; todo=[f0]; tdir={}
while todo:
    f=todo.pop()
    for i in range(3):
        (p,op),(q,oq)=f[i],f[(i+1)%3]
        d=(oq[0]-op[0],oq[1]-op[1])
        if (p,q)+d in CUT: continue
        # neighbour across p->q is the face on q->p
        r,rx,ry=ap[(q,p,-d[0],-d[1])]
        g=((q,oq),(p,op),(r,add(oq,(rx,ry))))
        key=frozenset(g)
        if key in tdir: continue
        tdir[key]=g; tile.add(g); todo.append(g)
tile={frozenset(f) for f in tile}
assert len(tile)==len(ap)//3, (len(tile),len(ap)//3)
def check_disk(F):
    V=set(); E={}
    for f in F:
        f=list(f); V|=set(f)
        for i in range(3):
            for j in range(i+1,3):
                e=frozenset((f[i],f[j])); E[e]=E.get(e,0)+1
    assert all(c in (1,2) for c in E.values())
    bd=[e for e,c in E.items() if c==1]
    # boundary is one simple cycle
    nb={}
    for e in bd:
        a,b=tuple(e); nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
    assert all(len(x)==2 for x in nb.values()), 'boundary vertex not on exactly 2 boundary edges'
    start=next(iter(nb)); prev=None; cur=start; cyc=[]
    while True:
        cyc.append(cur); nxt=[x for x in nb[cur] if x!=prev] if prev is not None else [nb[cur][0]]
        prev,cur=cur,nxt[0]
        if cur==start: break
    assert len(cyc)==len(nb), 'boundary not one cycle'
    # links: interior vertex link one cycle, boundary vertex link one path
    star={}
    for f in F:
        for x in f: star.setdefault(x,[]).append([y for y in f if y!=x])
    for x,lk in star.items():
        adj={}
        for a,b in lk: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
        ends=[y for y,z in adj.items() if len(z)==1]
        # connected
        seen={next(iter(adj))}; st=list(seen)
        while st:
            y=st.pop()
            for z in adj[y]:
                if z not in seen: seen.add(z); st.append(z)
        assert len(seen)==len(adj), ('link disconnected',x)
        assert (len(ends)==0 and x not in nb) or (len(ends)==2 and x in nb), ('bad link',x)
    chi=len(V)-len(E)+len(F)
    assert chi==1
    return V,E,F,cyc
for k in range(1,K+1):
    F={frozenset((x,add(o,(i,j))) for x,o in f) for f in tile for i in range(k) for j in range(k)}
    V,E,F,cyc=check_disk(F)
    print('block',k,'x',k,': disk; V',len(V),'E',len(E),'F',len(F),'boundary',len(cyc))
# convex-combination embedding of the K x K block: boundary on a circle (strictly convex), uniform weights
Vl=sorted(V); idx={x:i for i,x in enumerate(Vl)}; n=len(Vl)
bset=set(cyc); R=10**7
nbrs={x:set() for x in Vl}
for e in E:
    a,b=tuple(e); nbrs[a].add(b); nbrs[b].add(a)
bpos={}
for t,x in enumerate(cyc):
    bpos[x]=(R*math.cos(2*math.pi*t/len(cyc)),R*math.sin(2*math.pi*t/len(cyc)))
inner=[x for x in Vl if x not in bset]; iid={x:i for i,x in enumerate(inner)}
# solve deg(x) p(x) - sum of inner neighbours = sum of boundary neighbours, by conjugate gradients (pure Python)
rows=[[iid[y] for y in nbrs[x] if y in iid] for x in inner]; dg=[len(nbrs[x]) for x in inner]
def mul(v): return [dg[i]*v[i]-sum(v[j] for j in rows[i]) for i in range(len(v))]
P={x:list(bpos[x]) for x in cyc}
for x in inner: P[x]=[0.0,0.0]
for c in (0,1):
    bb=[sum(bpos[y][c] for y in nbrs[x] if y in bset) for x in inner]
    xv=[0.0]*len(inner); r=bb[:]; p=r[:]; rr=sum(t*t for t in r)
    for it in range(20000):
        Ap=mul(p); al=rr/sum(a*b for a,b in zip(p,Ap))
        xv=[a+al*b for a,b in zip(xv,p)]; r=[a-al*b for a,b in zip(r,Ap)]
        rn=sum(t*t for t in r)
        if rn<1e-6: break
        p=[a+(rn/rr)*b for a,b in zip(r,p)]; rr=rn
    assert rn<1e-6, 'conjugate gradients did not converge'
    for x in inner: P[x][c]=xv[iid[x]]
P=[P[x] for x in Vl]
Pi=[(int(round(p[0])),int(round(p[1]))) for p in P]
def o2(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
# boundary polygon strictly convex, in order; orient
H=[Pi[idx[x]] for x in cyc]; m=len(H)
sg=[o2(H[t],H[(t+1)%m],H[(t+2)%m]) for t in range(m)]
assert all(s>0 for s in sg) or all(s<0 for s in sg), 'boundary not strictly convex'
if sg[0]<0: H=H[::-1]
area_poly=sum(H[t][0]*H[(t+1)%m][1]-H[(t+1)%m][0]*H[t][1] for t in range(m))
tot=0; mn=None
for f in F:
    a,b,c=[Pi[idx[x]] for x in f]; s=abs(o2(a,b,c)); assert s>0; tot+=s
# all faces positively oriented w.r.t. one consistent orientation: use the oriented faces from the torus
def oriented(f):
    f=list(f)
    for p in f:
        for q in f:
            if p==q: continue
            d=(q[1][0]-p[1][0],q[1][1]-p[1][1])
            key=(p[0],q[0])+d
            if key in ap:
                r=ap[key]; rr=(r[0],add(p[1],(r[1],r[2])))
                if rr in f: return p,q,rr
    raise Exception
sgn=set()
for f in F:
    p,q,r=oriented(f); s=o2(Pi[idx[p]],Pi[idx[q]],Pi[idx[r]]); assert s!=0; sgn.add(s>0)
assert len(sgn)==1, 'faces with both orientations'
assert tot==area_poly, (tot,area_poly)
deg={x:len(nbrs[x]) for x in Vl}
h_in={}; h_bd={}
for x in Vl:
    hh=h_bd if x in bset else h_in; hh[deg[x]]=hh.get(deg[x],0)+1
print('embedded block',K,'x',K,': all',len(F),'faces nondegenerate, same orientation, areas sum to the strictly convex hull polygon')
print('  interior degree histogram',sorted(h_in.items()))
print('  hull degree histogram',sorted(h_bd.items()),' hull points',len(bset),' Euler check: sum(6-deg) =',sum(6-d for d in deg.values()),'= 2h+6 =',2*len(bset)+6)
# Add a triangle Delta = ABC far outside and triangulate between it and the hull polygon H (ccw):
# each hull edge goes to the corner whose direction best matches its outward normal (three contiguous arcs),
# each arc is joined to its corner, and the switching vertex x between the arcs of two corners U, W gets triangle U x W.
RB=10**9
cor=[(0,RB),(-866025404,-500000000),(866025404,-500000000)]      # ccw, directions 90, 210, 330 degrees
def nrm(a,b): return (b[1]-a[1],-(b[0]-a[0]))                    # outward normal of a ccw edge
def pick(a,b):
    n=nrm(a,b); return max(range(3),key=lambda t:n[0]*cor[t][0]+n[1]*cor[t][1])
lab=[pick(H[t],H[(t+1)%m]) for t in range(m)]
ch=[t for t in range(m) if lab[t]!=lab[t-1]]
assert len(ch)==3, 'arcs not contiguous'
T2=[]
for t in range(m): T2.append((H[(t+1)%m],H[t],cor[lab[t]]))
for t in ch: T2.append((H[t],cor[lab[t-1]],cor[lab[t]]))          # gap triangle at a switching vertex
tri_out=0
for a,b,c in T2:
    s=o2(a,b,c); assert s>0, 'outer triangle not ccw'; tri_out+=s
areaD=o2(*cor)
# every edge of the whole complex lies in two triangles, except the three sides of Delta
cnt={}
allt=[tuple(Pi[idx[x]] for x in f) for f in F]+T2
for t3 in allt:
    for i in range(3):
        e=frozenset((t3[i],t3[(i+1)%3])); cnt[e]=cnt.get(e,0)+1
ones={e for e,c in cnt.items() if c==1}
assert all(c in (1,2) for c in cnt.values()) and ones=={frozenset((cor[i],cor[(i+1)%3])) for i in range(3)}
assert tri_out+area_poly==areaD, (tri_out+area_poly,areaD)
extra={}
for t in range(m):
    extra[H[t]]=1+(1 if t in ch else 0)
degS=[]
pidx={Pi[idx[x]]:x for x in Vl}
for x in Vl:
    degS.append(deg[x]+extra.get(Pi[idx[x]],0))
print('with Delta: all',len(T2),'outer triangles ccw, areas of polygon + outer triangles = area of Delta;',
      'inner points',len(Vl),', their degrees',min(degS),'to',max(degS))
