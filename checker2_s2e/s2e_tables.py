"""Per-window S2E table at b = 10/11 (from the S2E definition only): for every canonical window U
(rotation/reflection class) with s <= 6 edges and depth <= 3, plus every 4-edge window of any depth (needed by the
depth-4 chain bonus), the exact max of term(U) over abstract order types (mks2e.py, mode single). Output
tables/s2e_b1011.tsv: canonical key, s, n_R, w, max term (exact), float, min term (exact), patterns."""
import sys, time, os
from fractions import Fraction as F
from multiprocessing import Pool
import relax_eval as r, mks2e
b=F(10,11)
def subtrees(maxd,maxs):
    # all rooted labelled subtrees hanging at one slot ('' = the slot itself), depth <= maxd, size <= maxs
    def rec(pref,d,cap):
        res=[{}]
        if d>=maxd or cap<=0: return res
        for lab in 'RN':
            for L in rec(pref+'L',d+1,cap-1):
                for R in rec(pref+'R',d+1,cap-1-len(L)):
                    t={pref:lab}; t.update(L); t.update(R); res.append(t)
        return res
    return rec('',0,maxs)
def windows(maxs,maxd):
    S=subtrees(maxd,maxs)
    seen=set(); out=[]
    for a in S:
        for bb in S:
            if len(a)+len(bb)>maxs: continue
            for c in S:
                if len(a)+len(bb)+len(c)>maxs: continue
                t={}
                for pos,br in enumerate((a,bb,c)):
                    for k,v in br.items(): t[str(pos)+k]=v
                key=min(r.to_q1(o) for o in r.orbit(t))
                if key not in seen: seen.add(key); out.append(key)
    return out
def job(key):
    t=r.from_q1(key); s0=time.time(); M,mn,np_=mks2e.run(t,b,'single',False)
    s=len(t); nR=sum(1 for v in t.values() if v=='R'); w=1+b*(3-s)
    return f"{key}\t{s}\t{nR}\t{w}\t{M}\t{float(M):.15f}\t{mn}\t{np_}\t{time.time()-s0:.1f}"
if __name__=="__main__":
    keys=windows(6,3)
    k4=[k for k in windows(4,4) if k not in set(keys)]
    keys=keys+k4
    from collections import Counter
    print(len(keys),"canonical windows; by edges:",sorted(Counter(len(r.from_q1(k)) for k in keys).items()),flush=True)
    if len(sys.argv)>1 and sys.argv[1]=='count': sys.exit()
    out='tables/s2e_b1011.tsv'; done=set()
    if os.path.exists(out): done={l.split('\t')[0] for l in open(out)}
    todo=sorted([k for k in keys if k not in done],key=lambda k:len(r.from_q1(k)))
    with open(out,'a') as o, Pool(4) as p:
        for line in p.imap_unordered(job,todo,chunksize=4): o.write(line+"\n"); o.flush()
