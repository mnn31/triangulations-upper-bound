"""Window counts n_s of the two all-rigid cores, and the degree distribution mu* = (3 n^K5 + 8 n^K6) / 300 on
degrees d = 3 + s. Exact. usage: python3 cores_mu.py"""
from fractions import Fraction as F
from itertools import product
def parse(s,i=0):
    if s[i]=='-': return None,i+1
    i+=1
    if i<len(s) and s[i]=='(':
        l,i=parse(s,i+1); r,i=parse(s,i+1); return (l,r),i+1
    return (None,None),i
def nodes(t,pre):   # list of (id, parent id)
    if t is None: return []
    l,r=t; out=[(pre,pre[:-1] if len(pre)>1 else None)]
    return out+nodes(l,pre+'L')+nodes(r,pre+'R')
def counts(key):
    N=[]
    for k,b in enumerate(key.split('|')): N+=nodes(parse(b)[0],str(k))
    ids=[n for n,_ in N]; par=dict(N); c={}
    for bits in product((0,1),repeat=len(ids)):
        U={ids[i] for i in range(len(ids)) if bits[i]}
        if all(par[u] is None or par[u] in U for u in U): c[len(U)]=c.get(len(U),0)+1
    return [c.get(s,0) for s in range(len(ids)+1)]
K5,K6=counts('R(R,R)|R|R'),counts('R(R,R)|R(R,-)|R')
print('n_s K5',K5,'K6',K6)
for b in (F(1),F(10,11)):
    print('b',b,'charges',sum(n*(1+b*(3-s)) for s,n in enumerate(K5)),sum(n*(1+b*(3-s)) for s,n in enumerate(K6)))
v=[F(3,11)*(K5[s] if s<len(K5) else 0)+F(8,11)*K6[s] for s in range(len(K6))]
tot=sum(v); mu={3+s:x/tot for s,x in enumerate(v)}
print('total',tot,'mu* (x300):',{d:m*300 for d,m in mu.items()},'mean degree',sum(d*m for d,m in mu.items()))
