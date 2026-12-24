"""Flatten the S2E table for fams2e.cpp: one line per ORDERED window key in fam.cpp's format ("slot:label" sorted,
comma-joined; "" written as "EMPTY") with the S2E max term as a decimal (17 digits) plus the exact value.
Covers every ordered window of depth <= 3 with s <= 6 edges and every ordered window of depth <= 4 with s <= 4."""
from fractions import Fraction as F
import relax_eval as r, s2e_tables as st
import sys
UNI=len(sys.argv)>1 and sys.argv[1]=='uniform'
TT=r.load_tables() if UNI else None
tab={}
for l in open('tables/s2e_b1011.tsv'):
    x=l.rstrip('\n').split('\t'); tab[x[0]]=F(x[4])
def ordered(maxs,maxd):
    S=st.subtrees(maxd,maxs); out=[]
    for a in S:
        for b in S:
            if len(a)+len(b)>maxs: continue
            for c in S:
                if len(a)+len(b)+len(c)>maxs: continue
                t={}
                for pos,br in enumerate((a,b,c)):
                    for k,v in br.items(): t[str(pos)+k]=v
                out.append(t)
    return out
seen=set(); n=0; miss=0
with open('tables/uni_flat.tsv' if UNI else 'tables/s2e_flat.tsv','w') as o:
    for t in ordered(6,3)+ordered(4,4):
        fk=",".join(sorted(f"{k}:{v}" for k,v in t.items())) or "EMPTY"
        if fk in seen: continue
        seen.add(fk); ck=min(r.to_q1(z) for z in r.orbit(t))
        if UNI: v=r.term(t,F(10,11),TT)[0]
        elif ck not in tab: miss+=1; continue
        else: v=tab[ck]
        o.write(f"{fk}\t{float(v):.17g}\t{v}\n"); n+=1
print(n,"ordered windows written;",miss,"missing from the table")
