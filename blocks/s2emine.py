"""Exact block maximum under the S2E split (METHOD_S2E.md), by full joint-pattern
enumeration (no monotonicity assumed). Built on the published checker/j3mine.py (same CNF, same windows, same
diagonal-validity variables), imported unchanged from CHECKER_DIR.

Window term (w = 1 + b(3 - |U|) != 0, hole H with m vertices, v = the block's own triangulation of H):
    w * 2^(s e(v)) / sum over triangulations t of H of 2^(s e(t)),    s = +1 if w < 0, s = -1 if w > 0,
e(t) = number of non-flippable diagonals of t (diagonals only, not edges of H). Computed with integers:
for w > 0 we use 2^(flip(t)) = 2^(m-3-e(t)), the same ratio.
A diagonal PQ of t with apexes x, y (the third vertices of its two triangles in t) is flippable iff P and Q lie on
opposite sides of line xy, i.e. chi(x,y,P) != chi(x,y,Q). This is a function of 4 points only: one extra variable
f{PQ|xy} per pair of point pairs, defined in the CNF. e(v) is read off the block labels: R = non-flippable.

Lemma (checked by an assertion at every evaluation): if triangles PQx and PQy both lie in H (all their sides are edges
or valid diagonals of H), then PQ is flippable iff xy is a valid diagonal of H. Proof: if PxQy is convex, xy lies in
it, inside H. If it has a reflex angle at P, the exterior of H near P lies in the wedge xPy, inside triangle Pxy;
the exterior is connected to infinity and cannot cross the open segments Px, Py (sides of triangles of H), so it
crosses the open segment xy, which is then not a diagonal of H (if xy is an edge of H, PxQy cannot be convex).
So the validity pattern alone fixes e(t) for every t; the f variables are read only for pairs of triangles that lie
in H, so the enumeration below visits exactly one model per validity pattern.

Enumeration: every model gives a value; the blocking clause forbids its diagonal-validity pattern (all windows) TOGETHER
WITH the values of every f the evaluation read. Any model agreeing on those literals has the same value, so the
maximum over the enumerated models is the exact maximum. --uniform sets s = 0 (reproduces j3mine's M).
usage: python3 -I s2emine.py CHECKER_DIR KEY b_num b_den [--uniform]"""
import sys, os, time, importlib.util
from fractions import Fraction as F
CH = os.path.abspath(sys.argv[1]) + '/'
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.path.insert(0, CH)
jm = load('jm', CH + 'j3mine.py'); q = jm.q
from pysat.solvers import Solver

def run(key, b, uniform=False):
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
    def fvar(P, Q, x, y):                       # true iff PQ is flippable with apexes x, y
        k = (frozenset((P, Q)), frozenset((x, y)))
        if k not in fv: fv[k] = M.define([M.lit(x, y, P), M.lit(x, y, Q)], lambda bt: bt[0] != bt[1])
        return fv[k]
    var = []
    for U in jm.windows(nodes):
        s = len(U); w = 1 + b * (3 - s)
        if w == 0: continue
        poly = jm.hole(nodes, roots, U); m = len(poly)
        dv = jm.diag_vars(M, poly)
        allr = all(nodes[k]['lab'] == 'R' for k in U)
        er = sum(1 for k in U if nodes[k]['lab'] == 'R'); assert len(U) == m - 3
        sg = 0 if uniform else (1 if w < 0 else -1)
        own = 2 ** (er if sg == 1 else (len(U) - er if sg == -1 else 0))
        fq = {}
        for i in range(m):
            for k in range(i + 2, m):
                if i == 0 and k == m - 1: continue
                for a in range(i + 1, k):
                    for o in list(range(0, i)) + list(range(k + 1, m)):
                        fq[(i, k, a, o)] = fvar(poly[i], poly[k], poly[a], poly[o])
        var.append((w, m, dv, allr, sg, own, fq))
    Z = sorted({z for v in var for z in v[2].values()})
    S = Solver(name='cd15', bootstrap_with=M.cl)
    best = None; npat = 0; zpats = set(); arg = None; vals = {}
    while S.solve():
        mod = set(S.get_model()); npat += 1
        used = set(); val = F(0)
        for (w, m, dv, allr, sg, own, fq) in var:
            def ok(i, j):
                return j == i + 1 or (i == 0 and j == m - 1) or dv[(i, j)] in mod
            Fm = {}
            def G(i, k, o):
                if k == i + 1: return 1
                tot = 0
                for a, c in Fm[(i, k)].items():
                    fl = fq[(i, k, a, o)]; used.add(fl)
                    flip = fl in mod
                    x, y = min(a, o), max(a, o)                     # Lemma: flippable iff xy is a valid diagonal of H
                    xy = not (y == x + 1 or (x == 0 and y == m - 1)) and ok(x, y)
                    assert flip == xy, ('lemma fails', key, i, k, a, o)
                    if sg == 1: c = c * (1 if flip else 2)
                    elif sg == -1: c = c * (2 if flip else 1)
                    tot += c
                return tot
            for d in range(2, m):
                for i in range(0, m - d):
                    j = i + d; r = {}
                    if not ok(i, j): Fm[(i, j)] = r; continue     # sub-polygon cut by an invalid chord: never used
                    for k in range(i + 1, j):
                        if ok(i, k) and ok(k, j):
                            c = G(i, k, j) * G(k, j, i)
                            if c: r[k] = c
                    Fm[(i, j)] = r
            tot = sum(Fm[(0, m - 1)].values())
            if allr: assert tot == own, (tot, own)
            val += w * F(own, tot)
        zp = frozenset(z for z in Z if z in mod); zpats.add(zp); vals.setdefault(zp, set()).add(val)
        if best is None or val > best: best = val
        lits = [(-z if z in mod else z) for z in Z] + [(-f if f in mod else f) for f in used]
        S.add_clause(lits)
    split = sum(1 for v in vals.values() if len(v) > 1)          # validity patterns whose value is NOT fixed by them
    zbest = max(min(v) for v in vals.values())                     # what a validity-pattern-only enumeration would miss
    return best, npat, len(zpats), len(var), time.time() - t0, split, zbest

if __name__ == '__main__':
    key = sys.argv[2]; b = F(int(sys.argv[3]), int(sys.argv[4])); uni = '--uniform' in sys.argv
    best, npat, nz, nw, dt, split, zbest = run(key, b, uni)
    print(f"{'UNIFORM' if uni else 'S2E'}\t{key}\tb={b}\tM={best}\t{float(best):.9f}\twindows={nw}\tpatterns={npat}\tvalidity-patterns={nz}\tnot-determined={split}\t{dt:.1f}s", flush=True)
