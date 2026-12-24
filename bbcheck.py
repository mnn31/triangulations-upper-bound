#!/usr/bin/env python3
"""bbcheck: exact-rational re-evaluation of the relaxed value Phi(T) of single trees (METHOD.md, BB4).
Written separately from bb.cpp: windows are enumerated directly as rooted subtrees, matchings are counted by brute force
over subsets of N edges, and all arithmetic is in Fractions.
Usage: bbcheck.py b "A|B|C" ["A|B|C" ...]    or    bbcheck.py b -f file (first tab-separated column = tree key)."""
import sys
from fractions import Fraction as F
from itertools import combinations
sys.setrecursionlimit(10000)
exec(open('windows.py').read().split("if __name__")[0])
def parseB(s):
    if '/' in s: p,q=s.split('/'); return F(int(p),int(q))
    return F(s)
TB={}
for fn in ("data/tab4_canon.tsv","data/supp5_canon.tsv","data/supp6_canon.tsv"):
    for l in open(fn):
        k,mn,mx=l.split(); TB[k]=(int(mn),int(mx))
def catalan(n):
    c=1
    for i in range(n): c=c*2*(2*i+1)//(i+2)
    return c
def parse(s,i=0):          # returns (node, next index); node = None or (lab, left, right)
    if s[i]=='-': return None,i+1
    lab=s[i]; i+=1
    if i<len(s) and s[i]=='(':
        l,i=parse(s,i+1); assert s[i]==','; r,i=parse(s,i+1); assert s[i]==')'; return (lab,l,r),i+1
    return (lab,None,None),i
def build(key):
    parts=key.split('|'); assert len(parts)==3
    nodes=[]   # id -> (lab, parent id or -1, kids[2])
    def add(n,par):
        if n is None: return -1
        i=len(nodes); nodes.append([n[0],par,[-1,-1]]); nodes[i][2]=[add(n[1],i),add(n[2],i)]; return i
    roots=[]
    for p in parts:
        n,j=parse(p); assert j==len(p),p; roots.append(add(n,-1))
    return nodes,roots
def subkey(nodes,i,S):
    if i<0 or i not in S: return '-'
    l=subkey(nodes,nodes[i][2][0],S); r=subkey(nodes,nodes[i][2][1],S); lab=nodes[i][0]
    return lab if (l=='-' and r=='-') else f"{lab}({l},{r})"
def matchings(nodes,S):
    # edge v = (parent(v) or ROOT, v). Two edges touch iff they share an endpoint; all root edges share the root.
    Ns=[v for v in S if nodes[v][0]=='N']; ends={v:({('n',nodes[v][1])} if nodes[v][1]>=0 else {('root',)})|{('n',v)} for v in Ns}
    cnt=0
    for k in range(len(Ns)+1):
        for c in combinations(Ns,k):
            used=set(); ok=True
            for v in c:
                if ends[v]&used: ok=False;break
                used|=ends[v]
            cnt+=ok
    return cnt
def windows_of(nodes,roots):
    out=[]
    def rec(fr,S):
        out.append(frozenset(S))
        for f in range(len(fr)):
            v=fr[f]; nf=fr[f+1:]+[k for k in nodes[v][2] if k>=0]; S.add(v); rec(nf,S); S.discard(v)
    rec([r for r in roots if r>=0],set()); return out
def phi(b,key,J=None,listw=None,bonus=True):   # bonus=False: block value Phi_K (the chain bonus is not a window of K)
    nodes,roots=build(key)
    w=lambda s: 1+b*(3-s)
    if J is None: J=max(s for s in range(0,30) if w(s)>0)
    depth=[0]*len(nodes)
    for i,n in enumerate(nodes): depth[i]=1 if n[1]<0 else depth[n[1]]+1
    assert max(depth,default=0)<=3, "tree deeper than 3"
    tot=F(0); nw=0
    for S in windows_of(nodes,roots):
        s=len(S); ww=w(s); nw+=1
        if ww==0: continue
        if s<=6:
            k=canon(*[subkey(nodes,r,S) for r in roots]); mn,mx=TB[k]
            cap=max(matchings(nodes,S),mn) if ww>0 else mx; src='lower:max(m,minsupp)' if ww>0 else 'upper:maxsupp_table'
        else:
            assert ww<0
            k=canon(*[subkey(nodes,r,S) for r in roots]); allR=all(nodes[v][0]=='R' for v in S)
            cap=1 if allR else catalan(s+1); src='upper:all-rigid=1' if allR else 'upper:Catalan C_{s+1}'
        tot+=F(ww)/cap
        if listw is not None: listw.append((k,s,ww,cap,src,F(ww)/cap))
    if J==4 and bonus:   # BB2 chain bonus: per depth-3 node, per empty-or-not slot, the best depth-4 path value
        for v in range(len(nodes)):
            if depth[v]!=3: continue
            path=[v]
            while nodes[path[-1]][1]>=0: path.append(nodes[path[-1]][1])
            path=path[::-1]
            for slot in (0,1):
                best=F(0)
                for l4 in 'RN':
                    def sk(j):
                        u=path[j]; lab=nodes[u][0]
                        if j==len(path)-1: inner=l4; return f"{lab}({inner},-)" if slot==0 else f"{lab}(-,{inner})"
                        c=sk(j+1); side=nodes[u][2].index(path[j+1])
                        return f"{lab}({c},-)" if side==0 else f"{lab}(-,{c})"
                    k=canon(sk(0),'-','-'); best=max(best,w(4)/max(1,TB[k][0]))
                tot+=best
    elif J>4: raise SystemExit("J>4 not covered by BB1/BB2 at depth 3")
    return tot,nw
if __name__=='__main__':
    b=parseB(sys.argv[1]); keys=sys.argv[2:]
    if keys and keys[0]=='-w':   # per-window listing for one tree
        L=[]; v,nw=phi(b,keys[1],listw=L)
        print("# window_key(canonical)\tedges\tweight\tcap\tcap_source\tterm")
        for k,s_,ww,cap,src,t in sorted(L,key=lambda x:(x[1],x[0])): print(f"{k}\t{s_}\t{ww}\t{cap}\t{src}\t{t}")
        print(f"# total (without chain bonus if J=4: see phi) = {v} = {float(v):.9f}"); sys.exit()
    if keys and keys[0]=='-f': keys=[l.split('\t')[0] for l in open(keys[1]) if l.strip() and not l.startswith('#')]
    for k in keys:
        v,nw=phi(b,k); print(f"{k}\t{v}\t{float(v):.9f}\twindows={nw}")
