"""Relaxed charge of an ordered labelled flip-tree, in exact rationals, printing every window term.
Written from the definitions only. In this folder it supplies the tree format, windows and symmetries; the uniform
term below is not used by the S2E check (its tables are not shipped here).

Tree: dict id -> 'R'/'N'. Ids: root edges '0','1','2' (sides ab, bc, ca of the root triangle, ccw);
the children of edge e are e+'L' (side x-q) and e+'R' (side q-y). A window U is a rooted subtree: a set of ids closed
under taking the parent (the empty set is the 3-vint itself). s = |U|, w(s) = 1 + b(3 - s).
Uniform term of U (not used by the S2E check):
  w > 0 : w / L(U),    L(U) = max(matchings(U), minsupp(U) if U is in minsupp.tsv)      [lower bound on supp]
  w < 0 : w / Ucap(U), Ucap(U) = min(C_{s+1}, 1 if all-rigid, maxsupp_ub from supp5.tsv (s=5),
                                     maxsupp_ub from q1_maxsupp.tsv (s=5,6; key up to rotation+reflection),
                                     maxsupp from minsupp.tsv (s<=4, exact))                [upper bound on supp]
  w = 0 : 0.
matchings(U): number of sets of N-edges of U, no two sharing a triangle (siblings share their parent triangle, an edge
and its child share the child's triangle); the empty set counts.
Fail-closed: a key missing from a table means that table gives nothing (fallback = matchings / C_{s+1} / 1);
a malformed table aborts.
usage: python3 relax_eval.py TREE b [D]   TREE as 'id:label,...' or a q1-style string like 'R(R,R)|R|R'; D truncates depth.
"""
import sys, os
from fractions import Fraction as Fr
from math import comb
HERE=os.path.dirname(os.path.abspath(__file__))
def catalan(n): return comb(2*n,n)//(n+1)

# ---------- tree strings ----------
def parse_branch(s,i):
    """parse '-' or Label[(child,child)] starting at s[i]; return (subtree as dict rel_id->label or None, next i)"""
    if s[i]=='-': return None,i+1
    lab=s[i]; assert lab in 'RN', s; i+=1; d={'':lab}
    if i<len(s) and s[i]=='(':
        L,i=parse_branch(s,i+1); assert s[i]==',', s; R,i=parse_branch(s,i+1); assert s[i]==')', s; i+=1
        if L: d.update({'L'+k:v for k,v in L.items()})
        if R: d.update({'R'+k:v for k,v in R.items()})
    return d,i
def from_q1(key):
    parts=key.split('|'); assert len(parts)==3, key; t={}
    for r,p in enumerate(parts):
        d,i=parse_branch(p,0); assert i==len(p), key
        if d: t.update({str(r)+k:v for k,v in d.items()})
    return t
def from_ids(s):
    if s in ('root',''): return {}
    return {a:b for a,b in (x.split(':') for x in s.split(','))}
def to_ids(t): return ','.join(f"{k}:{t[k]}" for k in sorted(t)) or 'root'
def to_q1(t):
    def br(e):
        if e not in t: return '-'
        a,b=e+'L',e+'R'
        if a not in t and b not in t: return t[e]
        return f"{t[e]}({br(a)},{br(b)})"
    return '|'.join(br(str(r)) for r in range(3))
def valid_tree(t):
    for k,v in t.items():
        assert v in 'RN' and k[0] in '012' and all(c in 'LR' for c in k[1:]), k
        assert len(k)==1 or k[:-1] in t, ("parent missing",k)
    return True

# ---------- symmetries (rotation of the root, reflection) ----------
def rotate(t,r): return {str((int(k[0])+r)%3)+k[1:]:v for k,v in t.items()}
def reflect(t):
    # mirror image: ccw order reverses. Root sides ab,bc,ca become (relabelled) ac,cb,ba: side 0 stays 0 reversed,
    # sides 1 and 2 swap; inside every subtree left and right swap.
    m={'0':'0','1':'2','2':'1'}
    return {m[k[0]]+''.join('R' if c=='L' else 'L' for c in k[1:]):v for k,v in t.items()}
def orbit(t):
    out=[]
    for base in (t,reflect(t)):
        for r in range(3): out.append(rotate(base,r))
    return out

# ---------- tables ----------
def load_tables():
    T={'min':{}, 'max4':{}, 'max5':{}, 'q1':{}}
    def rows(fn,ncol):
        for line in open(os.path.join(HERE,'tables',fn)):
            if line.startswith('#') or not line.strip(): continue
            c=line.rstrip('\n').split('\t'); assert len(c)>=ncol, (fn,line); yield c
    for c in rows('minsupp.tsv',7):
        U=from_ids(c[0]); valid_tree(U); k=int(c[1]); assert k==len(U), c
        if c[2]!='1': continue
        mn,mx=int(c[3]),int(c[4]); assert 1<=mn<=mx, c
        T['min'][to_ids(U)]=mn; T['max4'][to_ids(U)]=mx
    for c in rows('supp5.tsv',7):
        U=from_ids(c[0]); valid_tree(U); assert int(c[1])==len(U)==5, c
        if c[2]!='1': continue
        lb,ub=int(c[3]),int(c[4]); assert 1<=lb<=ub, c
        T['max5'][to_ids(U)]=ub
        T['min'].setdefault(to_ids(U),lb)
    for c in rows('q1_maxsupp.tsv',7):
        U=from_q1(c[0]); valid_tree(U); assert int(c[1])==len(U), c
        if c[3]!='1': continue
        ub=int(c[4]); assert ub>=1, c
        for V in orbit(U):
            key=to_ids(V); old=T['q1'].get(key)
            T['q1'][key]=ub if old is None else min(old,ub)
    return T

# ---------- window terms ----------
def matchings(U):
    """N-edges of U; conflict graph: two edges conflict if siblings or parent-child. Count independent sets (DP)."""
    kids={}
    for e in U: kids.setdefault(e[:-1] if len(e)>1 else '',[]).append(e)
    # f(node triangle t): returns (a, b) = (#matchings in subtree below triangle t with t free, with t used)
    # triangle '' = root triangle; triangle of edge e = its child triangle, keyed by e.
    def below(t):
        # matchings of edges hanging from triangle t and everything under them.
        # free: t not covered by a chosen edge from its parent (so one child edge of t may be chosen)
        ch=kids.get(t,[]); stats=[]
        for e in ch:
            f,u=below(e)            # f: e's triangle not covered from below... see below
            stats.append((f+u, f if U[e]=='N' else 0))   # (e not chosen, e chosen -> e's triangle must be unused below)
        # t free: choose at most one child edge e of t (chosen edges at t would share t)
        notake=1
        for a,_ in stats: notake*=a
        take=0
        for i,(a,c) in enumerate(stats):
            if c==0: continue
            p=c
            for j,(a2,_) in enumerate(stats):
                if j!=i: p*=a2
            take+=p
        return notake, take          # (t not used by its child edges, t used by exactly one child edge)
    f,u=below('')
    return f+u
def term(U,b,T,detail=False):
    s=len(U); w=1+b*(3-s)
    key=to_ids(U)
    if w>0:
        m=matchings(U); mn=T['min'].get(key); L=max(m,mn) if mn else m
        return w/L, f"w={w} L=max(matchings {m}, minsupp {mn})={L}"
    if w<0:
        caps=[('C_s+1',catalan(s+1))]
        if all(v=='R' for v in U.values()): caps.append(('all-rigid',1))
        if s<=4 and key in T['max4']: caps.append(('maxsupp4',T['max4'][key]))
        if s==5 and key in T['max5']: caps.append(('supp5',T['max5'][key]))
        if key in T['q1']: caps.append(('q1',T['q1'][key]))
        name,cap=min(caps,key=lambda x:x[1])
        return w/cap, f"w={w} Ucap={cap} ({name})"
    return Fr(0), "w=0"
def windows(t):
    ids=sorted(t,key=lambda k:(len(k),k)); out=[]
    def rec(i,cur):
        if i==len(ids): out.append(dict(cur)); return
        e=ids[i]; rec(i+1,cur)
        if len(e)==1 or e[:-1] in cur:
            cur[e]=t[e]; rec(i+1,cur); del cur[e]
    rec(0,{}); return out
def relaxed(t,b,T,D=None,verbose=False):
    if D is not None: t={k:v for k,v in t.items() if len(k)<=D}
    tot=Fr(0); W=windows(t)
    for U in W:
        v,why=term(U,b,T)
        tot+=v
        if verbose: print(f"  s={len(U)} {to_ids(U):60s} {str(v):>14s}  {why}")
    return tot,len(W)
if __name__=="__main__":
    T=load_tables(); s=sys.argv[1]; b=Fr(sys.argv[2]); D=int(sys.argv[3]) if len(sys.argv)>3 else None
    t=from_q1(s) if '|' in s else from_ids(s); valid_tree(t)
    v,n=relaxed(t,b,T,D,verbose=True)
    print(f"tree {to_q1(t)}  b={b}  D={D}  windows={n}  relaxed charge = {v} = {float(v):.6f}")

def windows_upto(t,smax):
    """rooted subtrees of t with at most smax edges (grown by adding a child of the current set)"""
    out=set(); start=frozenset(); stack=[start]; seen={start}
    while stack:
        U=stack.pop(); out.add(U)
        if len(U)==smax: continue
        for e in t:
            if e in U: continue
            if len(e)==1 or e[:-1] in U:
                V=U|{e}
                if V not in seen: seen.add(V); stack.append(V)
    return out
