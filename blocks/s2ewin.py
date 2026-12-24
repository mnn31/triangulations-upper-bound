"""Per-window S2E table: exact max over abstract order types of the single-window S2E term
    w * 2^(s e(v)) / sum over t in Supp(H) of 2^(s e(t)),  s = -1 if w > 0, s = +1 if w < 0,
for the window U = the whole key (all its nodes). Same CNF, hole, diagonal variables and flippability
variables as blocks/s2emine.py (built on checker/j3mine.py, imported unchanged).
Enumerates every validity pattern of U's own hole diagonals (blocking clause = that pattern plus every
flippability literal read), so no monotonicity is assumed. The flip lemma (PQ flippable iff the
opposite pair xy is a valid diagonal of H) is asserted at every evaluation.
Self-check columns: min and max support over the same patterns (must equal the uniform tables).
usage: python3 s2ewin.py CHECKER_DIR KEYS.txt b_num b_den OUT.tsv [procs]"""
import sys, os, time, importlib.util
from fractions import Fraction as F
from multiprocessing import Pool
CH = os.path.abspath(sys.argv[1]) + '/'
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
jm = load('jm', CH + 'j3mine.py'); q = jm.q
from pysat.solvers import Solver
b = F(int(sys.argv[3]), int(sys.argv[4]))

def run(key):
    t0 = time.time()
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
    U = frozenset(range(len(nodes))); s = len(U); w = 1 + b * (3 - s)
    assert w != 0
    poly = jm.hole(nodes, roots, U); m = len(poly); assert m == s + 3
    dv = jm.diag_vars(M, poly)
    er = sum(1 for k in U if nodes[k]['lab'] == 'R')
    sg = 1 if w < 0 else -1
    own = 2 ** (er if sg == 1 else s - er)          # w > 0: 2^-e = 2^(flip - (m-3)); same ratio
    fq = {}
    for i in range(m):
        for k in range(i + 2, m):
            if i == 0 and k == m - 1: continue
            for a in range(i + 1, k):
                for o in list(range(0, i)) + list(range(k + 1, m)):
                    fq[(i, k, a, o)] = fvar(poly[i], poly[k], poly[a], poly[o])
    Z = sorted(dv.values())
    S = Solver(name='cd15', bootstrap_with=M.cl)
    best = None; worst = None; npat = 0; zp = set(); smin = smax = None
    while S.solve():
        mod = set(S.get_model()); npat += 1; used = set()
        def ok(i, j): return j == i + 1 or (i == 0 and j == m - 1) or dv[(i, j)] in mod
        Fm = {}; Um = {}
        def G(i, k, o):
            if k == i + 1: return 1, 1
            tot = 0; cnt = 0
            for a, (c, u) in Fm[(i, k)].items():
                fl = fq[(i, k, a, o)]; used.add(fl); flip = fl in mod
                x, y = min(a, o), max(a, o)
                xy = not (y == x + 1 or (x == 0 and y == m - 1)) and ok(x, y)
                assert flip == xy, ('lemma fails', key, i, k, a, o)
                tot += c * ((1 if flip else 2) if sg == 1 else (2 if flip else 1)); cnt += u
            return tot, cnt
        for d in range(2, m):
            for i in range(0, m - d):
                j = i + d; r = {}
                if ok(i, j):
                    for k in range(i + 1, j):
                        if ok(i, k) and ok(k, j):
                            (c1, u1), (c2, u2) = G(i, k, j), G(k, j, i)
                            if u1 * u2: r[k] = (c1 * c2, u1 * u2)
                Fm[(i, j)] = r
        tot = sum(c for c, u in Fm[(0, m - 1)].values()); sup = sum(u for c, u in Fm[(0, m - 1)].values())
        assert sup >= 1 and tot >= own
        if er == s: assert sup == 1 and tot == own
        val = w * F(own, tot)
        best = val if best is None or val > best else best
        worst = val if worst is None or val < worst else worst
        smin = sup if smin is None or sup < smin else smin; smax = sup if smax is None or sup > smax else smax
        zp.add(frozenset(z for z in Z if z in mod))
        S.add_clause([(-z if z in mod else z) for z in Z] + [(-f if f in mod else f) for f in used])
    return key, s, er, w, best, worst, smin, smax, npat, len(zp), time.time() - t0

if __name__ == '__main__':
    keys = [l.split('\t')[0].strip() for l in open(sys.argv[2]) if l.strip() and not l.startswith('#')]
    procs = int(sys.argv[6]) if len(sys.argv) > 6 else 4
    with open(sys.argv[5], 'w') as o, Pool(procs) as p:
        o.write(f'#key\tedges\te_v\tw\tS2E_max_exact\tS2E_max\tmax_share_exact\tS2E_min_exact\tminsupp\tmaxsupp\tpatterns\tvalidity_patterns\tseconds\t(b={b})\n')
        for (key, s, er, w, best, worst, smin, smax, npat, nz, dt) in p.imap_unordered(run, keys, chunksize=4):
            o.write(f'{key}\t{s}\t{er}\t{w}\t{best}\t{float(best):.12f}\t{best / w}\t{worst}\t{smin}\t{smax}\t{npat}\t{nz}\t{dt:.2f}\n'); o.flush()
