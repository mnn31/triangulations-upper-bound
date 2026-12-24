"""Exact Phi_S2E(T) at b = 10/11 (no blocks), from tables/s2e_b1011.tsv (mks2e.py), the Lemma 4.4 bound g(s,r) for s >= 7,
and the S2E chain bonus.  usage: phis2e.py TREE..."""
import sys
from fractions import Fraction as F
from math import comb
import relax_eval as r
b=F(10,11)
tab={l.split('\t')[0]:F(l.split('\t')[4]) for l in open('tables/s2e_b1011.tsv')}
def canon(t): return min(r.to_q1(o) for o in r.orbit(t))
import os
tab7={}
if os.environ.get('TAB7'):   # exact 7-edge single-window maxima (mks2e.py single, acyclicity on); used as min(exact, g(7,r))
    for l in open(os.environ['TAB7']):
        if not l.startswith('#'): x=l.split('\t'); tab7[x[0]]=F(x[1])
def term(U):
    s=len(U); w=1+b*(3-s)
    if w==0: return F(0)
    if s<=6 or (s<=4): return tab[canon(U)]
    nR=sum(1 for v in U.values() if v=='R')
    if nR==s: return w
    C=comb(2*(s+1),s+1)//(s+2)
    ub=w*F(2**nR, 2**nR+(C-1)*2**(s-1))
    if s==7 and tab7:
        k=canon(U)
        if k in tab7: return min(ub,tab7[k])
    return ub
def phi(t):
    tot=sum(term(U) for U in r.windows(t))
    for v in t:
        if len(v)!=4: continue   # ids like '0LR' have length 3 = depth 3; depth-3 nodes have len(id)==3
    for v in t:
        if len(v)!=3: continue
        path={z:t[z] for z in t if v.startswith(z)}
        for side in 'LR':
            tot+=max(F(0),max(tab[canon({**path,v+side:l})] for l in 'RN'))
    return tot
if __name__=="__main__":
    for k in sys.argv[1:]:
        v=phi(r.from_q1(k)); print(k,v,float(v))
