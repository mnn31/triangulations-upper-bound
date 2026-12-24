"""Own recomputation of the whole-tree maximum M(K) over abstract order types.
Own CNF (check_q1_maxsupp.Model: 3-term GP + acyclic; own window tests), every window's diagonal validity from
the SAME chirotope. Method 'full': enumerate every distinct joint pattern of ALL windows' diagonal
variables (block each exact pattern), evaluate exactly, take the max; no monotonicity is assumed.
All-rigid windows are variables too (their support is read from the model, and checked to be 1).
usage: python3 -I j3mine.py KEY b_num b_den [maxpatterns]"""
import sys, os, itertools, time
from fractions import Fraction as F
import importlib.util
H = os.path.dirname(os.path.abspath(__file__)) + '/'
spec = importlib.util.spec_from_file_location('q', H + 'check_q1_maxsupp.py'); q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
from pysat.solvers import Solver

def tree(key):
    br = key.split('|'); V, A, B, C = 0, 1, 2, 3; pts = [4]; nodes = []
    def walk(t, x, y, w, par):
        if t is None: return
        qid = pts[0]; pts[0] += 1; k = len(nodes)
        nodes.append(dict(x=x, y=y, q=qid, w=w, lab=t[0], par=par, kids=[None, None]))
        kids = []
        c = len(nodes); walk(t[1], x, qid, y, k); nodes[k]['kids'][0] = c if t[1] is not None else None
        c = len(nodes); walk(t[2], qid, y, x, k); nodes[k]['kids'][1] = c if t[2] is not None else None
    roots = []
    for (x, y, w), s in zip(((A, B, C), (B, C, A), (C, A, B)), br):
        t, j = q.parse(s); assert j == len(s)
        roots.append(len(nodes) if t is not None else None); walk(t, x, y, w, None)
    return nodes, roots, pts[0]

def hole(nodes, roots, U):
    def seq(k):
        if k is None or k not in U: return []
        n = nodes[k]; return seq(n['kids'][0]) + [n['q']] + seq(n['kids'][1])
    return [1] + seq(roots[0]) + [2] + seq(roots[1]) + [3] + seq(roots[2])

def windows(nodes):
    out = {frozenset()}; fr = [frozenset()]
    while fr:
        nf = []
        for U in fr:
            for k, n in enumerate(nodes):
                if k not in U and (n['par'] is None or n['par'] in U):
                    V = U | {k}
                    if V not in out: out.add(V); nf.append(V)
        fr = nf
    return sorted(out, key=len)

def diag_vars(M, poly):
    m = len(poly); dv = {}
    for i in range(m):
        for j in range(i + 2, m):
            if i == 0 and j == m - 1: continue
            P, Q = poly[i], poly[j]; conds = []
            for (s, t, idx) in ((P, Q, i), (Q, P, j)):
                a0, a1 = poly[(idx - 1) % m], poly[(idx + 1) % m]
                Ls = [M.lit(s, a1, a0), M.lit(s, t, a0), M.lit(t, s, a1), M.lit(s, t, a1), M.lit(t, s, a0)]
                conds.append(M.define(Ls, lambda bt: (bt[1] and bt[2]) if bt[0] else not (bt[3] and bt[4])))
            for e in range(m):
                r, s2 = poly[e], poly[(e + 1) % m]
                if len({P, Q, r, s2}) < 4: continue
                Ls = [M.lit(P, Q, r), M.lit(P, Q, s2), M.lit(r, s2, P), M.lit(r, s2, Q)]
                conds.append(M.define(Ls, lambda bt: not ((bt[0] != bt[1]) and (bt[2] != bt[3]))))
            z = M.new()
            for c in conds: M.cl.append([-z, c])
            M.cl.append([z] + [-c for c in conds]); dv[(i, j)] = z
    return dv

def run(key, b, maxpat=10**7):
    t0 = time.time()
    nodes, roots, npts = tree(key)
    M = q.Model(npts); M.axioms()
    M.force(1, 2, 3, True); M.force(0, 1, 2, True); M.force(0, 2, 3, True); M.force(0, 3, 1, True)
    for n in nodes:
        x, y, qq, w = n['x'], n['y'], n['q'], n['w']
        M.force(x, y, qq, False); M.force(0, x, qq, True); M.force(0, qq, y, True)
        l1, l2 = M.lit(w, qq, x), M.lit(w, qq, y)
        if n['lab'] == 'R': M.cl += [[-l1, l2], [l1, -l2]]
        else: M.cl += [[l1, l2], [-l1, -l2]]
    W = windows(nodes); var = []
    for U in W:
        s = len(U); w = 1 + b * (3 - s)
        if w == 0: continue
        poly = hole(nodes, roots, U)
        var.append((U, w, len(poly), diag_vars(M, poly), all(nodes[k]['lab'] == 'R' for k in U)))
    Z = sorted({z for (_, _, _, dv, _) in var for z in dv.values()})
    S = Solver(name='cd15', bootstrap_with=M.cl)
    best = None; npat = 0; arg = None
    while S.solve():
        mod = set(S.get_model()); npat += 1
        val = F(0); sup = []
        for (U, w, m, dv, allr) in var:
            sp = q.support(m, {d for d, z in dv.items() if z in mod})
            if allr: assert sp == 1, ('all-rigid window with support', sp)
            val += w / sp; sup.append(sp)
        if best is None or val > best: best = val; arg = sup
        S.add_clause([(-z if z in mod else z) for z in Z])
        if npat >= maxpat: return None, npat, len(W), time.time() - t0
    return best, npat, len(W), time.time() - t0

if __name__ == '__main__':
    key = sys.argv[1]; b = F(int(sys.argv[2]), int(sys.argv[3]))
    mp = int(sys.argv[4]) if len(sys.argv) > 4 else 10**7
    best, npat, nw, dt = run(key, b, mp)
    print(f'{key}\tb={b}\tM={best}\t{float(best) if best is not None else None}\twindows={nw}\tjoint patterns={npat}\t{dt:.0f}s', flush=True)
