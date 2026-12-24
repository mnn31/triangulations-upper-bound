"""Own S2E block-mode certificate at c (exact, equality allowed).
  blocks: key <tab> M (M_S2E from mks2e.py).  TAB7 env: the exact 7-edge window table (optional).
1. fast pass (fams2e block mode, long double): Phi_K with the bound g(s,r) for s >= 7, delta = Phi_K - M rounded down;
   it is an upper bound on step 2 (the table only lowers terms, and the same terms cancel inside K).
2. exact recheck of every tree whose fast bound is > c - 1e-9:  min( Phi*(T), min over embedded block images K of
   Phi*(T) - Phi*_K + M(K) ), where Phi* uses the S2E tables, TAB7 (min with g(7,r)) and the chain bonus
   (bonus only in Phi*(T)).   usage: [TAB7=file] cert_s2e_own.py blocks.tsv c"""
import sys, subprocess, collections
from fractions import Fraction as F
import relax_eval as r, phis2e as P
fn,C=sys.argv[1],F(sys.argv[2])
B={}
for l in open(fn):
    if l.startswith('#') or not l.strip(): continue
    k,M=l.rstrip('\n').split('\t')[:2]; B[k]=F(M)
TERM={}
def term(U):
    q=r.to_q1(U)
    if q not in TERM: TERM[q]=P.term(U)
    return TERM[q]
# Phi_K with g(s,r) only (no TAB7), for the fast pass
tab7,P.tab7=P.tab7,{}
with open('logs/cert_own_delta.tsv','w') as o:
    for k,M in B.items():
        pk=sum(P.term(U) for U in r.windows(r.from_q1(k))); assert M<=pk, k
        o.write(f"{k}\t{float(pk-M)-1e-12:.17g}\n")
P.tab7=tab7
res=subprocess.run(['./fams2e','99','logs/cert_own_delta.tsv',f"{float(C):.15f}"],capture_output=True,text=True)
assert res.returncode==0, res.stderr
print("fast:",res.stderr.strip().split('\n')[-1])
cand=[l.split('\t')[0] for l in res.stdout.split('\n') if l and float(l.split('\t')[1])>float(C)-1e-9]
print("trees for the exact recheck:",len(cand), "  TAB7 rows:",len(P.tab7))
PK={}; IM={}
for k in B:
    PK[k]=sum(term(U) for U in r.windows(r.from_q1(k)))
    IM[k]=set(r.to_q1(o) for o in r.orbit(r.from_q1(k)))
rows=[]
for key in cand:
    t=r.from_q1(key); W=list(r.windows(t)); wk=set(r.to_q1(U) for U in W)
    tot=sum(term(U) for U in W); ph=P.phi(t)-sum(P.term(U) for U in W)+tot   # bonus + windows
    best,bb=ph,'-'
    for k in B:
        if IM[k]&wk:
            v=ph-PK[k]+B[k]
            if v<best: best,bb=v,k
    rows.append((best,key,bb))
rows.sort(reverse=True)
cl=lambda k: min(r.to_q1(o) for o in r.orbit(r.from_q1(k)))
above=[x for x in rows if x[0]>C]; eq=[x for x in rows if x[0]==C]
print(f"exact: max {rows[0][0]} = {float(rows[0][0]):.12f}" if rows else "exact: none")
print(f"ordered trees above c: {len(above)} (classes {len(set(cl(x[1]) for x in above))}); at equality: {len(eq)} (classes {len(set(cl(x[1]) for x in eq))})")
print("CERTIFIED c =",C if not above else "NOT CERTIFIED")
for b_,k,blk in rows[:14]: print(f"  {float(b_):.12f}  {'=' if b_==C else '>' if b_>C else '<'}  {k}  via {blk}")
