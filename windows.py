#!/usr/bin/env python3
"""Enumerate all labelled rooted flip-subtree windows with <= J edges (root: 3 cyclically ordered slots,
other nodes: 2 ordered slots), canonical up to rotation and reflection, in the same key format as p1samp.cpp."""
import sys,itertools
def subtrees(k):  # all labelled ordered binary subtrees with exactly k edges (a branch hanging from an edge)
    if k==0: return ['-']
    out=[]
    for lab in 'RN':
        for a in range(k):
            for l in subtrees(a):
                for r in subtrees(k-1-a):
                    out.append(lab if (l=='-' and r=='-') else f"{lab}({l},{r})")
    return out
def mirror(s):
    if len(s)<=1: return s
    inner=s[2:-1]; d=0
    for i,ch in enumerate(inner):
        d+=(ch=='(')-(ch==')')
        if ch==',' and d==0: cut=i;break
    return f"{s[0]}({mirror(inner[cut+1:])},{mirror(inner[:cut])})"
def canon(a,b,c):
    r=[a,b,c]; o=[ '|'.join([r[k%3],r[(k+1)%3],r[(k+2)%3]]) for k in range(3)]
    m=[mirror(x) for x in r]
    o+=['|'.join([m[(3-k)%3],m[(5-k)%3],m[(4-k)%3]]) for k in range(3)]
    return min(o)
def windows(J):
    W=set()
    for s in range(J+1):
        for a in range(s+1):
            for b in range(s-a+1):
                c=s-a-b
                for x in subtrees(a):
                    for y in subtrees(b):
                        for z in subtrees(c): W.add(canon(x,y,z))
    return W
if __name__=='__main__':
    J=int(sys.argv[1]); W=windows(J); print(len(W))
    if len(sys.argv)>2:
        seen={l.split('\t')[0] for l in open(sys.argv[2])}
        miss=sorted(W-seen,key=lambda k:(k.count('R')+k.count('N'),k)); extra=seen-W
        print("seen",len(seen),"missing",len(miss),"extra(bug if >0)",len(extra))
        for k in miss: print("  NEVER SEEN",k)
