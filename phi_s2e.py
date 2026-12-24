"""Exact S2E relaxed value of one tree of F_3 (independent of bb_s2e.cpp's decomposition and doubles).
Takes bbcheck.phi (window enumeration, canonical keys, BB2 chain bonus) and swaps only the
per-window term: s <= 6 -> exact S2E table max; s >= 7 -> w if all-rigid else w 2^r/(2^r + (C_{s+1}-1) 2^(s-1)).
If S2E_DIR/s2e_tab7.tsv exists (and env S2E_SM is not 6), 7-edge windows use min(exact table, bound).
usage (from the release dir): python3 phi_s2e.py S2E_DIR b KEY..."""
import sys, inspect
from fractions import Fraction as F
import bbcheck as BC
S2E = {}
for n in (4, 5, 6):
    for l in open(f'{sys.argv[1]}/s2e_tab{n}.tsv'):
        if l.startswith('#'): continue
        r = l.split('\t'); S2E[r[0]] = F(r[4])
import os
S2E7 = {}                     # optional exact 7-edge table (s2e_tab7.tsv); keys not in it use the proved 7+ bound
if os.path.exists(f'{sys.argv[1]}/s2e_tab7.tsv') and os.environ.get('S2E_SM', '7') == '7':
    for l in open(f'{sys.argv[1]}/s2e_tab7.tsv'):
        if l.startswith('#'): continue
        r = l.split('\t'); assert r[1] == '7'; S2E7[r[0]] = F(r[4])
src = inspect.getsource(BC.phi).replace('def phi(', 'def phi_s2e(')
def rep(a, b):
    global src
    assert src.count(a) == 1, a; src = src.replace(a, b)
rep("tot+=F(ww)/cap", "tot+=TERM")
rep("cap=max(matchings(nodes,S),mn) if ww>0 else mx;", "TERM=S2E[k]; cap=None;")
rep("cap=1 if allR else catalan(s+1);", "r=sum(1 for v in S if nodes[v][0]=='R'); TERM=F(ww) if allR else F(ww)*2**r/(2**r+(catalan(s+1)-1)*2**(s-1)); TERM=min(TERM, S2E7.get(k, TERM)) if s==7 else TERM; cap=None;")
rep("best=max(best,w(4)/max(1,TB[k][0]))", "best=max(best,S2E[k])")
rep("if listw is not None: listw.append((k,s,ww,cap,src,F(ww)/cap))", "pass")
g = dict(vars(BC)); g['S2E'] = S2E; g['S2E7'] = S2E7; exec(src, g); phi_s2e = g['phi_s2e']
if __name__ == '__main__':
    b = BC.parseB(sys.argv[2])
    for key in sys.argv[3:]:
        v, nw = phi_s2e(b, key); print(f'{key}\t{v}\t{float(v):.12f}\twindows={nw}')
