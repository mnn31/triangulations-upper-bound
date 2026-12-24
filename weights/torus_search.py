"""Simulated annealing over edge flips: search for a triangulation of the torus whose vertex degrees have a prescribed histogram.
Edges carry lattice offsets (period units), so the lift to the plane is a periodic plane triangulation.
usage: python3 torus_search.py A B "3:11,4:33,..." seed out.json"""
import sys, random, json, math
A,B=int(sys.argv[1]),int(sys.argv[2]); tgt={int(k):int(v) for k,v in (x.split(':') for x in sys.argv[3].split(','))}
seed=int(sys.argv[4]); out=sys.argv[5]; rnd=random.Random(seed)
N=A*B; assert sum(tgt.values())==N and sum(d*c for d,c in tgt.items())==6*N
def vid(i,j): return (i%A)*B+(j%B), (i//A, j//B)
apex={}   # (u,v,dx,dy) -> (w, ax, ay) : face u, v+d, w+a is ccw (offsets relative to u)
def addface(p,q,r):   # each = (vertex, offset)
    for (u,ou),(v,ov),(w,ow) in ((p,q,r),(q,r,p),(r,p,q)):
        d=(ov[0]-ou[0],ov[1]-ou[1]); a=(ow[0]-ou[0],ow[1]-ou[1])
        k=(u,v)+d; assert k not in apex; apex[k]=(w,)+a
for i in range(A):
    for j in range(B):
        P=[vid(i,j),vid(i+1,j),vid(i,j+1),vid(i+1,j+1)]
        addface(P[0],P[1],P[2]); addface(P[1],P[3],P[2])
deg=[0]*N
for k in apex: deg[k[0]]+=1
assert all(d==6 for d in deg)
# edges of the two cut cycles (row 0 and column 0) are never flipped
FORB=set()
for i in range(A):
    (u,_),(v,o)=vid(i,0),vid(i+1,0); FORB|={(u,v)+o,(v,u,-o[0],-o[1])}
for j in range(B):
    (u,_),(v,o)=vid(0,j),vid(0,j+1); FORB|={(u,v)+o,(v,u,-o[0],-o[1])}
assert all(k in apex for k in FORB) and len(FORB)==2*(A+B)
hist={}
for d in deg: hist[d]=hist.get(d,0)+1
def energy(h): return sum(abs(h.get(d,0)-tgt.get(d,0)) for d in set(h)|set(tgt))
E0=energy(hist); T=2.0; it=0; best=E0
keys=list(apex)
def flip(k):
    u,v,dx,dy=k; w=apex[k]; x,ax,ay=w
    k2=(v,u,-dx,-dy); y,cx,cy=apex[k2]   # face v, u-d, y+c (relative to v)
    # offsets relative to u: x at a; y at d+c
    yx,yy=dx+cx,dy+cy
    nd=(yx-ax,yy-ay)   # x -> y
    if x==y and nd==(0,0): return None
    if (x,y)+nd in apex: return None
    if deg[u]<=3 or deg[v]<=3: return None
    return (u,v,(dx,dy),x,(ax,ay),y,(yx,yy),nd)
def do(f):
    u,v,d,x,a,y,yo,nd=f
    for kk in ((u,v)+d,(v,u)+(-d[0],-d[1]),(v,x)+(a[0]-d[0],a[1]-d[1]),(x,u)+(-a[0],-a[1]),(u,y)+yo,(y,v)+(d[0]-yo[0],d[1]-yo[1])):
        del apex[kk]
    # new faces: (u, y@yo, x@a) and (y@yo, v@d, x@a), relative to u
    addface((u,(0,0)),(y,yo),(x,a)); addface((y,yo),(v,d),(x,a))
    deg[u]-=1; deg[v]-=1; deg[x]+=1; deg[y]+=1
while True:
    it+=1
    k=rnd.choice(keys) if keys else None
    if k not in apex: keys=list(apex); continue
    if k in FORB: continue
    f=flip(k)
    if f is None: continue
    u,v,d,x,a,y,yo,nd=f
    ch={}
    for z,s in ((u,-1),(v,-1),(x,1),(y,1)):
        ch[z]=ch.get(z,0)+s
    h=dict(hist)
    for z,s in ch.items():
        h[deg[z]]-=1; h[deg[z]+s]=h.get(deg[z]+s,0)+1
    if any(d<3 or d>9 for d,c in h.items() if c>0): continue
    E1=energy(h)
    if E1<=E0 or rnd.random()<math.exp((E0-E1)/T):
        do(f); hist={d:c for d,c in h.items() if c}; E0=E1; keys=list(apex)
        if E0<best: best=E0; print(it,'energy',E0,flush=True)
        if E0==0: break
    T=max(0.05,T*0.99995)
json.dump({'A':A,'B':B,'cut':sorted(list(k) for k in FORB),'edges':[list(k)+list(v) for k,v in apex.items()],'deg':deg},open(out,'w'))
print('done',it,'hist',sorted(hist.items()))
