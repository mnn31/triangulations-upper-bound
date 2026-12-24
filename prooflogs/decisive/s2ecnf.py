"""TRUSTED generator: the base CNF F(K) of an S2E enumeration, built only from ../../checker/j3mine.py
(tree, hole, diag_vars, check_q1_maxsupp.Model) and the window tests of the S2E definition (METHOD_S2E.md), plus one flippability variable f{PQ|xy} = [chi(x,y,P) != chi(x,y,Q)] per
(window, diagonal (i,k), inner apex a, outer apex o). mode 'block': all windows of K; 'single': only U = K.
build(...) returns the Model, the window list and the DIMACS text (comment header = variable map)."""
import os, importlib.util
from fractions import Fraction as F
def _load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
CH = os.environ.get('S2E_CHECKER') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'checker')
jm = _load('jm', os.path.join(CH, 'j3mine.py')); q = jm.q

def build(key, b, mode):
    nodes, roots, npts = jm.tree(key)
    M = q.Model(npts); M.axioms()
    M.force(1, 2, 3, True); M.force(0, 1, 2, True); M.force(0, 2, 3, True); M.force(0, 3, 1, True)
    for n in nodes:
        x, y, qq, w = n['x'], n['y'], n['q'], n['w']
        M.force(x, y, qq, False); M.force(0, x, qq, True); M.force(0, qq, y, True)
        l1, l2 = M.lit(w, qq, x), M.lit(w, qq, y)
        if n['lab'] == 'R': M.cl += [[-l1, l2], [l1, -l2]]
        else: M.cl += [[l1, l2], [-l1, -l2]]
    fv = {}
    def fvar(P, Q, x, y):
        k = (frozenset((P, Q)), frozenset((x, y)))
        if k not in fv: fv[k] = M.define([M.lit(x, y, P), M.lit(x, y, Q)], lambda bt: bt[0] != bt[1])
        return fv[k]
    Us = [frozenset(range(len(nodes)))] if mode == 'single' else jm.windows(nodes)
    wins = []
    for U in Us:
        s = len(U); w = 1 + b * (3 - s)
        if w == 0: continue
        poly = jm.hole(nodes, roots, U); m = len(poly); assert m == s + 3
        dv = jm.diag_vars(M, poly)
        er = sum(1 for k in U if nodes[k]['lab'] == 'R')
        fq = {}
        for i in range(m):
            for k in range(i + 2, m):
                if i == 0 and k == m - 1: continue
                for a in range(i + 1, k):
                    for o in list(range(0, i)) + list(range(k + 1, m)):
                        fq[(i, k, a, o)] = fvar(poly[i], poly[k], poly[a], poly[o])
        wins.append(dict(s=s, w=w, er=er, m=m, dv=dv, fq=fq))
    out = [f'c s2e-cert key={key} b={b} mode={mode} windows={len(wins)}']
    for t, W in enumerate(wins):
        out.append(f"c W {t} s={W['s']} w={W['w']} er={W['er']} m={W['m']}")
        out.append('c D ' + str(t) + ' ' + ' '.join(f'{i},{j}:{z}' for (i, j), z in sorted(W['dv'].items())))
        out.append('c F ' + str(t) + ' ' + ' '.join(f'{i},{k},{a},{o}:{z}' for (i, k, a, o), z in sorted(W['fq'].items())))
    out.append(f'p cnf {M.nv} {len(M.cl)}')
    out += [' '.join(map(str, c)) + ' 0' for c in M.cl]
    return M, wins, '\n'.join(out) + '\n'
