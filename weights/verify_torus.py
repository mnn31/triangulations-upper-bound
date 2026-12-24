"""Exact check of a periodic triangulation file: (1) combinatorial torus (every vertex link one cycle, Euler 0),
(2) degree histogram, (3) a straight-line periodic embedding with integer coordinates: every face strictly ccw and the
face areas summing to the area of the period cell, so the lift is an embedded periodic plane triangulation.
usage: python3 verify_torus.py file.json"""
import sys, json
D=json.load(open(sys.argv[1])); A,B=D['A'],D['B']; S=D['scale']
X={int(k):tuple(v) for k,v in D['pos'].items()}
ap={}
for u,v,dx,dy,w,ax,ay in D['edges']: ap[(u,v,dx,dy)]=(w,ax,ay)
N=A*B; assert set(X)==set(range(N))
for (u,v,dx,dy),(w,ax,ay) in ap.items():
    assert not (u==v and (dx,dy)==(0,0))
    assert (v,u,-dx,-dy) in ap
    assert ap[(v,w,ax-dx,ay-dy)]==(u,-dx,-dy), 'face not closed'
    assert ap[(w,u,-ax,-ay)]==(v,dx-ax,dy-ay)
E_=len(ap)//2; F_=len(ap)//3
deg=[0]*N
for k in ap: deg[k[0]]+=1
# link of each vertex: rotation (v,d) -> (w,a) must be one cycle through all its edges
out={}
for k in ap: out.setdefault(k[0],[]).append(k)
for u,ks in out.items():
    start=ks[0]; cur=start; n=0
    while True:
        w,ax,ay=ap[cur]; cur=(u,w,ax,ay); n+=1
        if cur==start: break
        assert n<=len(ks)
    assert n==len(ks), ('link not one cycle', u)
assert N-E_+F_==0
h={}
for d in deg: h[d]=h.get(d,0)+1
print('vertices',N,'edges',E_,'faces',F_,'Euler',N-E_+F_,'histogram',sorted(h.items()))
P1=(A*S,0); P2=(0,B*S)
def pos(v,d): return (X[v][0]+d[0]*P1[0]+d[1]*P2[0], X[v][1]+d[0]*P1[1]+d[1]*P2[1])
tot=0; mn=None
for (u,v,dx,dy),(w,ax,ay) in ap.items():
    p,q,r=pos(u,(0,0)),pos(v,(dx,dy)),pos(w,(ax,ay))
    a2=(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    assert a2>0, ('face not ccw',u,v,w)
    mn=a2 if mn is None else min(mn,a2); tot+=a2
tot//=3   # each face counted from its 3 directed edges
assert tot==2*(P1[0]*P2[1]-P1[1]*P2[0]), (tot,)
print('embedding: all',F_,'faces strictly ccw, total area = period cell; min doubled area',mn,'(scale',S,')')
for c in D['cut']: assert tuple(c[:4]) in ap
print('cut cycle edges present:',len(D['cut'])//2)
print('OK')
