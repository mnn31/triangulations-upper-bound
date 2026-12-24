"""TRUSTED generator F(K) for the S2E proof logs of tables 4 to 6.  F(K) = mk.py's chirotope CNF for the labelled tree K
(root/child/label tests, all 3-term Grassmann-Pluecker relations, 4-point acyclicity), whose diagonal variables
dv(u,v) are defined in mk.py (../../checker2_s2e/README.md), plus flip variables
    f(i,j | m,o)  <=>  chi(m,o,i) xor chi(m,o,j)     (the segment mo separates i from j)
for every 4 points of a window cycle with {m,o} interleaving {i,j}.  The f variables are definitions only.
gen(key, mode) returns (nvars, clauses, meta); meta['windows'] = list of dicts
    cy (boundary cycle, point labels), s, w, nR, fixed (always-valid pairs: K's own edges), dv {pair: var}, f {quad: var}
with pair = frozenset{u,v}, quad = (frozenset{i,j}, frozenset{m,o})."""
import sys, os, itertools
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'checker2_s2e'))
os.environ['ACYC'] = '1'
import mk, relax_eval as r
B = F(10, 11)

def gen(key, mode='single'):
    tree = r.from_q1(key)
    n, tri, edges, order, C, pairs, kedges = mk.setup(tree)
    full = frozenset(tree); W = []
    for U in r.windows(tree):
        if mode == 'single' and frozenset(U) != full: continue
        s = len(U); w = 1 + B * (3 - s)
        if w == 0: continue
        cy = mk.cyc(U, edges); tris = {0} | {order[q] for q in U}; cs = set(cy)
        dv = {frozenset(pv): I for pv, (I, pth) in pairs.items() if pv[0] in cs and pv[1] in cs and pth <= tris}
        fixed = {e for e in kedges if e <= cs}
        k = len(cy); fq = {}
        for a, b_, c, d in itertools.combinations(range(k), 4):
            for (i, j), (m, o) in (((a, c), (b_, d)), ((b_, d), (a, c))):
                P = cy
                fq[(frozenset((P[i], P[j])), frozenset((P[m], P[o])))] = C.xor(C.chi(P[m], P[o], P[i]), C.chi(P[m], P[o], P[j]))
        nR = sum(1 for q in U if tree[q] == 'R')
        W.append(dict(cy=cy, s=s, w=w, nR=nR, fixed=fixed, dv=dv, f=fq))
    return C.nv, C.cl, dict(key=key, mode=mode, n=n, windows=W, proj=sorted(set(v for x in W for v in x['dv'].values())))
