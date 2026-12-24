"""Own recomputation of maxsupp over abstract order types for windows given by canonical keys.
Model: uniform alternating map on the window points satisfying all 3-term Grassmann-Pluecker
relations (uniform chirotope) and acyclicity (no all-equal 4-point circuit), plus the window tests
(v inside abc; each child triangle beyond its edge and inside the wedge from v; R/N by the
flip test). Support = triangulations of the hole polygon (in-order vertex sequence), diagonal
valid iff InCone at both ends and no proper crossing with a boundary edge.
Enumerates every inclusion-maximal valid-diagonal pattern; maxsupp = max support over them.
Usage: python3 -I check_q1_maxsupp.py TSV NROWS SEED [empty]
"""
import sys, itertools, random
from pysat.solvers import Solver

def parse(s, i=0):
    if s[i] == '-': return None, i + 1
    lab = s[i]; i += 1
    if i < len(s) and s[i] == '(':
        l, i = parse(s, i + 1); assert s[i] == ','
        r, i = parse(s, i + 1); assert s[i] == ')'
        return (lab, l, r), i + 1
    return (lab, None, None), i

class Model:
    def __init__(self, npts):
        self.n = npts; self.var = {}; self.nv = 0; self.cl = []
        for t in itertools.combinations(range(npts), 3):
            self.nv += 1; self.var[t] = self.nv
    def lit(self, i, j, k):
        """literal that is true iff chi(i,j,k) = +"""
        t = [i, j, k]; sgn = 1
        for x in range(3):
            for y in range(2 - x):
                if t[y] > t[y + 1]: t[y], t[y + 1] = t[y + 1], t[y]; sgn = -sgn
        v = self.var[tuple(t)]
        return v if sgn > 0 else -v
    def new(self):
        self.nv += 1; return self.nv
    def define(self, lits, fn):
        """new var z with z <-> fn(values of lits) (truth table)."""
        z = self.new(); k = len(lits)
        for bits in itertools.product([False, True], repeat=k):
            val = fn(bits)
            clause = [(-l if b else l) for l, b in zip(lits, bits)]
            self.cl.append(clause + ([z] if val else [-z]))
        return z
    def axioms(self):
        n = self.n
        # 3-term GP: for x and a<b<c<d (all != x): terms chi(xab)chi(xcd), -chi(xac)chi(xbd), chi(xad)chi(xbc) not all equal
        for x in range(n):
            others = [y for y in range(n) if y != x]
            for a, b, c, d in itertools.combinations(others, 4):
                L = [self.lit(x, a, b), self.lit(x, c, d), self.lit(x, a, c), self.lit(x, b, d), self.lit(x, a, d), self.lit(x, b, c)]
                for bits in itertools.product([False, True], repeat=6):
                    s = [1 if q else -1 for q in bits]
                    t1 = s[0] * s[1]; t2 = -s[2] * s[3]; t3 = s[4] * s[5]
                    if t1 == t2 == t3:
                        self.cl.append([(-l if q else l) for l, q in zip(L, bits)])
        # acyclic: circuit signs (chi(bcd), -chi(acd), chi(abd), -chi(abc)) not all equal
        for a, b, c, d in itertools.combinations(range(n), 4):
            L = [self.lit(b, c, d), self.lit(a, c, d), self.lit(a, b, d), self.lit(a, b, c)]
            for bits in itertools.product([False, True], repeat=4):
                s = [1 if q else -1 for q in bits]
                if s[0] == -s[1] == s[2] == -s[3]:
                    self.cl.append([(-l if q else l) for l, q in zip(L, bits)])
    def force(self, i, j, k, positive):
        l = self.lit(i, j, k); self.cl.append([l if positive else -l])

def build(key, empty=False):
    br = key.split('|'); assert len(br) == 3
    trees = []
    for b_ in br:
        t, j = parse(b_); assert j == len(b_); trees.append(t)
    V, A, B, C = 0, 1, 2, 3
    pts = 4; nodes = []  # (x, y, q, w, label)
    def walk(t, x, y, w):
        nonlocal pts
        if t is None: return []
        q = pts; pts += 1
        nodes.append((x, y, q, w, t[0]))
        return walk(t[1], x, q, y) + [q] + walk(t[2], q, y, x)
    poly = [A] + walk(trees[0], A, B, C) + [B] + walk(trees[1], B, C, A) + [C] + walk(trees[2], C, A, B)
    M = Model(pts); M.axioms()
    M.force(A, B, C, True); M.force(V, A, B, True); M.force(V, B, C, True); M.force(V, C, A, True)
    for x, y, q, w, lab in nodes:
        M.force(x, y, q, False); M.force(V, x, q, True); M.force(V, q, y, True)
        l1, l2 = M.lit(w, q, x), M.lit(w, q, y)
        if lab == 'R': M.cl += [[-l1, l2], [l1, -l2]]
        else: M.cl += [[l1, l2], [-l1, -l2]]
    if empty:
        tris = [(A, B, C, {V})] + [(x, q, y, set()) for x, y, q, w, lab in nodes]
        for (p1, p2, p3, skip) in tris:
            for z in range(pts):
                if z in (p1, p2, p3) or z in skip: continue
                L = [M.lit(p1, p2, z), M.lit(p2, p3, z), M.lit(p3, p1, z)]
                # triangle orientation: abc is +, xqy: chi(x,q,y) = chi(x,y,q) reversed = +
                M.cl.append([-L[0], -L[1], -L[2]])
    m = len(poly)
    assert m == len(nodes) + 3 and pts == m + 1
    # diagonal validity vars
    def left(i, j, k): return M.lit(poly[i] if False else i, j, k)
    dv = {}
    for i in range(m):
        for j in range(i + 2, m):
            if i == 0 and j == m - 1: continue
            P, Q = poly[i], poly[j]
            conds = []
            for (s, t_, idx) in ((P, Q, i), (Q, P, j)):
                a0, a1 = poly[(idx - 1) % m], poly[(idx + 1) % m]
                # O'Rourke InCone(s; t): convex if Left(s, a1, a0)
                Ls = [M.lit(s, a1, a0), M.lit(s, t_, a0), M.lit(t_, s, a1), M.lit(s, t_, a1), M.lit(t_, s, a0)]
                conds.append(M.define(Ls, lambda bt: (bt[1] and bt[2]) if bt[0] else not (bt[3] and bt[4])))
            for e in range(m):
                r, s2 = poly[e], poly[(e + 1) % m]
                if len({P, Q, r, s2}) < 4: continue
                Ls = [M.lit(P, Q, r), M.lit(P, Q, s2), M.lit(r, s2, P), M.lit(r, s2, Q)]
                conds.append(M.define(Ls, lambda bt: not ((bt[0] != bt[1]) and (bt[2] != bt[3]))))
            z = M.new()
            for c in conds: M.cl.append([-z, c])
            M.cl.append([z] + [-c for c in conds])
            dv[(i, j)] = z
    return M, poly, dv, nodes

def support(m, valid):
    from functools import lru_cache
    def ok(i, j):
        if j == i + 1 or (i == 0 and j == m - 1): return True
        return (i, j) in valid
    @lru_cache(None)
    def cnt(i, j):
        if j == i + 1: return 1
        return sum(cnt(i, k) * cnt(k, j) for k in range(i + 1, j) if ok(i, k) and ok(k, j))
    return cnt(0, m - 1)

def maxsupp(key, empty=False):
    M, poly, dv, nodes = build(key, empty)
    S = Solver(name='cd15', bootstrap_with=M.cl)
    best = 0; npat = 0; D = list(dv.items())
    if not S.solve(): S.delete(); return None, 0
    while S.solve():
        mod = set(l for l in S.get_model() if l > 0)
        V = {d for d, z in D if z in mod}
        # grow to an inclusion-maximal pattern
        for d, z in D:
            if d in V: continue
            if S.solve(assumptions=[dv[e] for e in V] + [z]): V.add(d)
        best = max(best, support(len(poly), V)); npat += 1
        S.add_clause([z for d, z in D if d not in V])
        if not [z for d, z in D if d not in V]: break
    S.delete()
    return best, npat

if __name__ == '__main__':
    tsv, nrows, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); empty = len(sys.argv) > 4
    rows = [l.rstrip('\n').split('\t') for l in open(tsv) if not l.startswith('#')]
    rnd = random.Random(seed); pick = rnd.sample(rows, nrows)
    agree = 0
    for r in pick:
        key, k, nN, occ, ub, npat_t, cls = r
        mine, npat = maxsupp(key, empty)
        tag = 'OK' if mine == int(ub) else ('MINE LOWER' if mine is not None and mine < int(ub) else 'DIFF')
        agree += mine == int(ub)
        print(f'{key}\tk={k} N={nN} class={cls}\ttable {ub} ({npat_t} pat)\tmine {mine} ({npat} pat)\t{tag}', flush=True)
    print('agree', agree, 'of', nrows)
