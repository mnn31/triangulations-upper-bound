#!/usr/bin/env python3
"""certify_s2e.py: the block certificate under the S2E split at b = 10/11 (METHOD_S2E.md). It is certify.py with
three changes: bb -> bb_s2e (S2E window terms, with the exact 7-edge window table s2e/s2e_tab7.tsv: build with -DSM=7;
Phi_K in block mode uses the same terms as Phi(T)), bbcheck.phi -> phi_s2e (the same window enumeration with only
the term replaced), and the S2E tables and code are hashed. Equality with c is allowed. Classes attaining c are listed.
Original description:
certify.py: assemble the block certificate (BB1, BB2, BB4, BB5, BB7) at b = 1 or 10/11.
At b = 10/11 (J = 4) Phi(T) includes the BB2 chain bonus, and Phi_K never does (the bonus terms are not windows of K).
Usage: certify.py BLOCKS_TSV c_num c_den [bb_binary] [b, default 1]
BLOCKS_TSV: block table format (#key, edges, Phi, M_exact, M_float, ...). Only M_exact is trusted.
Steps:
 1. sha256 of every input (tables, blocks file, bb.cpp, bbcheck.py); the git HEAD.
 2. Check each block: |M_float - M_exact| < 1e-8 (consistency only; bb reads float(M_exact) + 1e-9); recompute Phi_K exactly (bbcheck) against the file's Phi.
 3. Run bb in block mode with target c, reading M rounded UP by 1e-9. Every tree of F_3 with Phi > c - 1e-5 must have
    bc < c - 1e-5 (BB7), or it is listed in the remainder.
 4. Exact recheck of each remainder tree: Phi(T) - max_K (Phi_K - M_exact(K)) <= c in Fractions, over every embedded
    certified block (bbcheck enumerates the embeddings).
 5. Print CERTIFIED or NOT CERTIFIED with the reasons."""
import sys,subprocess,hashlib,os,tempfile,shutil
from fractions import Fraction as F
import bbcheck as BC
sys.argv_save=list(sys.argv); sys.argv=['phi_s2e.py','s2e']
import phi_s2e as PS
sys.argv=sys.argv_save
PHI=PS.phi_s2e
exec(open('windows.py').read().split("if __name__")[0])
blocks_fn=sys.argv[1]; c=F(int(sys.argv[2]),int(sys.argv[3])); BB=sys.argv[4] if len(sys.argv)>4 else './bb_s2e'
bs=sys.argv[5] if len(sys.argv)>5 else '10/11'; b=BC.parseB(bs)
sha=lambda fn: hashlib.sha256(open(fn,'rb').read()).hexdigest()[:16]
try: head=subprocess.run(['git','rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip() or 'none'
except OSError: head='none'
print(f"# certify_s2e b={b}, c = {c} = {float(c):.9f}; git HEAD {head}")
for fn in ['data/tab4_canon.tsv','data/supp5_canon.tsv','data/supp6_canon.tsv','s2e/s2e_tab4.tsv','s2e/s2e_tab5.tsv','s2e/s2e_tab6.tsv','s2e/s2e_tab7.tsv',blocks_fn,'bb_s2e.cpp','bbcheck.py','phi_s2e.py','windows.py','certify_s2e.py']:
    print(f"#   sha256[:16] {sha(fn)}  {fn}")
M={}; bad=[]
for l in open(blocks_fn):
    if l.startswith('#') or not l.strip(): continue
    f=l.rstrip('\n').split('\t'); k=f[0]; Mex=F(f[3]); Mfl=float(f[4]); M[k]=Mex
    if abs(Mfl-float(Mex))>1e-8: bad.append(f"M_float inconsistent with M_exact for {k}")   # bb reads float(M_exact)+1e-9, never M_float
    ph=PHI(b,k,bonus=False)[0]
    if abs(float(ph)-float(f[2]))>1e-8: bad.append(f"Phi mismatch for {k}: {float(ph)} vs {f[2]}")
print(f"# {len(M)} certified blocks read; problems: {len(bad)}"); [print("#  ",x) for x in bad]
tmpd=tempfile.mkdtemp(prefix='certify_')    # private to this run: concurrent runs cannot share files
up=os.path.join(tmpd,'blocks_up.tsv'); rem=os.path.join(tmpd,'remainder.tsv')
with open(up,'w') as o:
    for k,v in M.items(): o.write(f"{k}\t{float(v)+1e-9:.12f}\n")
target=f"{float(c):.12f}"
run=subprocess.run([BB,bs,target,'1','-',up,'1',rem],capture_output=True,text=True)
out=run.stdout
print('\n'.join('# bb: '+x for x in out.split('\n') if x.startswith(('EXACT','BLOCKS','UNFIX'))))
lines=open(rem).read().split('\n') if os.path.exists(rem) else []
shutil.rmtree(tmpd)
rows=[l for l in lines if l and not l.startswith('#')]
end=[l for l in lines if l.startswith('#END')]
want=f"#END\tb={bs}\ttarget={target}\tblocks={up}\trows={len(rows)}"
if run.returncode!=0 or len(end)!=1 or end[0]!=want:
    print(f"# bb run or remainder file does not match this run (exit {run.returncode}; trailer {end}; expected {want!r})")
    print("NOT CERTIFIED", f"c = {c} at b = {b}"); sys.exit(1)
remaining=[l.split('\t')[2] for l in rows]
print(f"# remainder (bc >= c - 1e-5): {len(remaining)} ordered trees")
fail=[]; worst=None; eq=[]
for T in sorted(set(canon(*t.split('|')) for t in remaining)):
    ph=PHI(b,T)[0]; nodes,roots=BC.build(T); best=F(0)
    for S in BC.windows_of(nodes,roots):
        K=canon(*[BC.subkey(nodes,r,S) for r in roots])
        if K in M: best=max(best,PHI(b,K,bonus=False)[0]-M[K])
    bound=ph-best
    if worst is None or bound>worst[0]: worst=(bound,T)
    if bound==c: eq.append(T)
    if bound>c: fail.append((float(bound),T))   # the claim is charge <= c (METHOD.md, part 1), so equality is allowed
if os.environ.get("CERT_DUMP"):
    with open(os.environ["CERT_DUMP"],"w") as fd:
        for x in sorted(fail,reverse=True): fd.write(f"{x[1]}\t{x[0]:.9f}\n")
if worst: print(f"# exact worst remainder bound {worst[0]} = {float(worst[0]):.9f} on {worst[1]}")
print(f"# classes attaining c exactly (equality, allowed): {len(eq)}"); [print("#   =",T) for T in eq]
print(f"# exact failures: {len(fail)}"); [print("#  ",x) for x in sorted(fail,reverse=True)[:20]]
ok=not fail and not bad
print("CERTIFIED" if ok else "NOT CERTIFIED", f"c = {c} at b = {b}")
sys.exit(0 if ok else 1)
