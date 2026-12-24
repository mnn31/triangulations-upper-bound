"""P1: minsupp(U) for every rooted labelled flip-subtree U with at most 4 edges (exhaustive, exact).

Points: v = 0 (the degree-3 point), a, b, c = 1, 2, 3 (its neighbours, counterclockwise), and one new
point q per edge of U. Edge ids: root edges '0' = (a,b), '1' = (b,c), '2' = (c,a); the children of an
edge with endpoints (x, y) (x before y counterclockwise around v) and new vertex q are 'L' = (x, q)
and 'R' = (q, y). w(e) = third vertex of the triangle on v's side of e (paper: for root edges the
triangle abc, not the triangle with v; for e = parent.L it is parent's y, for parent.R it is x).

Constraints (chi = orientation, + = counterclockwise):
  chi(a,b,c) = +, chi(v,a,b) = chi(v,b,c) = chi(v,c,a) = +              (v inside abc)
  for every edge e = (x, y) of U with new vertex q:
    chi(x,y,q) = -                     (triangle xqy is a face beyond xy, away from v)
    chi(v,x,q) = + and chi(v,q,y) = +  (with the above: quadrilateral x,q,y,v convex = child exists)
    rigid      <=> chi(w,q,x) = chi(w,q,y)   (e not flippable inside triangle xyw u triangle xqy)
    non-rigid  <=> chi(w,q,x) != chi(w,q,y)
  plus the abstract order type axioms (chiro.py). With these, the triangles of U tile a polygon that is
  star-shaped from v (SS Section 4) and U is exactly a root subtree of the flip-tree with these labels.
Support = number of triangulations of the hole (the boundary of the union, vertices in angular order
around v). Diagonal (i,j) valid <=> InCone at both ends and no proper crossing with a boundary edge
(O'Rourke), all as orientation formulas. We enumerate every achievable pattern of valid diagonals
(SAT with blocking clauses on the diagonal variables only) and run the interval DP on each pattern.
Exhaustive over all labelled acyclic uniform chirotopes, all realisable for <= 8 points.

Output TSV: U (edges 'id:label' joined by ','), k, occurs, minsupp, maxsupp, supports (all achievable),
patterns.
"""
import sys, time, itertools
from pysat.solvers import Cadical153
from chiro import Chiro

V, A_, B_, C_ = 0, 1, 2, 3


def shapes(maxe):
    """all rooted subtrees: sets of edge ids closed under parent, <= maxe edges."""
    out = set([frozenset()])
    frontier = [frozenset()]
    for _ in range(maxe):
        nf = []
        for S in frontier:
            cands = ['0', '1', '2'] + [e + s for e in S for s in 'LR']
            for c in cands:
                if c not in S:
                    T = S | {c}
                    if T not in out:
                        out.add(T); nf.append(T)
        frontier = nf
    return sorted(out, key=lambda S: (len(S), sorted(S)))


def geometry(S):
    """assign points; return dict edge -> (x, y, w, q), the hole polygon (ccw), number of points."""
    info = {}; nxt = [4]
    def build(eid, x, y, w):
        if eid not in S:
            return []
        q = nxt[0]; nxt[0] += 1
        info[eid] = (x, y, w, q)
        return build(eid + 'L', x, q, y) + [q] + build(eid + 'R', q, y, x)
    poly = [A_] + build('0', A_, B_, C_) + [B_] + build('1', B_, C_, A_) + [C_] + build('2', C_, A_, B_)
    return info, poly, nxt[0]


def count_from_valid(k, valid):
    N = {}
    for L in range(1, k):
        for i in range(k - L):
            j = i + L
            if L == 1:
                N[(i, j)] = 1; continue
            s = 0
            for m in range(i + 1, j):
                if valid(i, m) and valid(m, j):
                    s += N[(i, m)] * N[(m, j)]
            N[(i, j)] = s if (L == k - 1 or valid(i, j)) else 0
    return N[(0, k - 1)]


def build_cnf(S, labels):
    info, poly, n = geometry(S)
    C = Chiro(n); C.axioms()
    cl = C.clauses
    unit = lambda l: cl.append([l])
    unit(C.lit(A_, B_, C_)); unit(C.lit(V, A_, B_)); unit(C.lit(V, B_, C_)); unit(C.lit(V, C_, A_))
    for e, (x, y, w, q) in info.items():
        unit(-C.lit(x, y, q)); unit(C.lit(V, x, q)); unit(C.lit(V, q, y))
        l1, l2 = C.lit(w, q, x), C.lit(w, q, y)
        if labels[e] == 'R':
            cl.append([-l1, l2]); cl.append([l1, -l2])
        else:
            cl.append([l1, l2]); cl.append([-l1, -l2])
    k = len(poly)
    bnd = [(poly[i], poly[(i + 1) % k]) for i in range(k)]
    dv = {}
    for i, j in itertools.combinations(range(k), 2):
        if (j - i) in (1, k - 1):
            continue
        parts = []
        for (s, t) in ((i, j), (j, i)):
            a0, a, a1, b = poly[(s - 1) % k], poly[s], poly[(s + 1) % k], poly[t]
            args = [C.lit(a0, a, a1), C.lit(a, b, a0), C.lit(b, a, a1), C.lit(a, b, a1), C.lit(b, a, a0)]
            parts.append(C.fn(lambda cv, x2, x3, x4, x5: (x2 and x3) if cv else not (x4 and x5), args))
        P, Q = poly[i], poly[j]
        for (x, y) in bnd:
            if len({P, Q, x, y}) < 4:
                continue
            args = [C.lit(P, Q, x), C.lit(P, Q, y), C.lit(x, y, P), C.lit(x, y, Q)]
            parts.append(C.fn(lambda s1, s2, s3, s4: not ((s1 != s2) and (s3 != s4)), args))
        z = C.new()
        for p_ in parts:
            cl.append([-z, p_])
        cl.append([z] + [-p_ for p_ in parts])
        dv[(i, j)] = z
    return C, cl, dv, poly, info


def solve(S, labels):
    C, cl, dv, poly, info = build_cnf(S, labels)
    k = len(poly)
    sol = Cadical153(bootstrap_with=cl)
    supports = {}; pats = 0
    while sol.solve():
        m = set(sol.get_model())
        val = {key: (z in m) for key, z in dv.items()}
        def valid(i, j):
            if i > j: i, j = j, i
            if (j - i) in (1, k - 1):
                return True
            return val[(i, j)]
        sp = count_from_valid(k, valid)
        supports[sp] = supports.get(sp, 0) + 1; pats += 1
        sol.add_clause([(-z if val[key] else z) for key, z in dv.items()])
    sol.delete()
    return supports, pats, poly, info


def ustr(S, labels):
    return ','.join(f'{e}:{labels[e]}' for e in sorted(S, key=lambda e: (len(e), e))) or 'root'


if __name__ == '__main__':
    maxe = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    out = open(sys.argv[2] if len(sys.argv) > 2 else 'minsupp.tsv', 'w')
    out.write('#U\tk\toccurs\tminsupp\tmaxsupp\tsupports\tpatterns\n')
    t0 = time.time(); cnt = 0; occ = 0
    for S in shapes(maxe):
        Sl = sorted(S, key=lambda e: (len(e), e))
        for labs in itertools.product('RN', repeat=len(Sl)):
            labels = dict(zip(Sl, labs))
            sup, pats, poly, info = solve(S, labels)
            cnt += 1
            if sup:
                occ += 1
                out.write(f'{ustr(S, labels)}\t{len(S)}\t1\t{min(sup)}\t{max(sup)}\t{" ".join(map(str, sorted(sup)))}\t{pats}\n')
            else:
                out.write(f'{ustr(S, labels)}\t{len(S)}\t0\t-\t-\t-\t0\n')
            out.flush()
        print(f'edges {len(S)} shape done, total {cnt}, occurring {occ}, {time.time()-t0:.0f}s', flush=True) if len(S) == maxe and Sl == sorted(Sl) and False else None
    print(f'labelled subtrees {cnt}, occurring {occ}, {time.time()-t0:.0f}s')
