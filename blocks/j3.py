"""J3: exact tree-level maximum M(K) of the total relaxed charge of a labelled tree K,
   M(K) = max over abstract order types satisfying K's window tests of
          sum over rooted subtrees U of K of w(|U|) / supp(U),   w(s) = 1 + b(3 - s),
with every supp(U) read from the SAME chirotope. Abstract order types are a superset of real point
sets, so M(K) is a valid upper bound on the true charge of K's windows (BB5).

Tests (METHOD.md, one CNF for all of K): chi(a,b,c) = chi(v,a,b) = chi(v,b,c) = chi(v,c,a) = +; per edge
e = (x,y) with apex q and opposite vertex w: chi(x,y,q) = -, chi(v,x,q) = chi(v,q,y) = + (child exists),
rigid <=> chi(w,q,x) = chi(w,q,y); 3-term Grassmann-Pluecker + acyclic. Nothing outside K is mentioned.
For each window U (w != 0, not all-rigid) the hole of U gets its own diagonal-validity variables
(InCone at both ends, no crossing with U's hole boundary). All-rigid U have supp 1 (SS), so they are
constants (also checked: their holes admit only the forced pattern).

Method. supp(U) is monotone increasing in U's set of valid diagonals. So the objective is monotone in
the literal set L = {not d : d diagonal of a positive window} u {d : d diagonal of a negative window}.
The max is attained at an inclusion-maximal set of true L-literals. We visit every such maximal set:
take a model, grow its true L-set by assumption calls until maximal, evaluate exactly, then add the
clause 'some L-literal outside this set is true' (every model violating it is dominated). UNSAT => done.
usage: j3.py KEY b_num b_den"""
import sys, time, itertools
from fractions import Fraction
from pysat.solvers import Cadical153
from chiro import Chiro
import minsupp as M
import q1

V, A_, B_, C_ = 0, 1, 2, 3
import os
CHECK_RIGID = os.environ.get('J3_CHECK_RIGID') == '1'   # treat all-rigid windows as variables too (self-check)


def tree_cnf(key):
    S, lab = q1.to_U(key)
    info, poly, n = M.geometry(S)          # point ids for the whole tree K
    C = Chiro(n); C.axioms(); cl = C.clauses
    unit = lambda l: cl.append([l])
    unit(C.lit(A_, B_, C_)); unit(C.lit(V, A_, B_)); unit(C.lit(V, B_, C_)); unit(C.lit(V, C_, A_))
    for e, (x, y, w, q) in info.items():
        unit(-C.lit(x, y, q)); unit(C.lit(V, x, q)); unit(C.lit(V, q, y))
        l1, l2 = C.lit(w, q, x), C.lit(w, q, y)
        if lab[e] == 'R': cl.append([-l1, l2]); cl.append([l1, -l2])
        else: cl.append([l1, l2]); cl.append([-l1, -l2])
    return S, lab, info, n, C, cl


def hole(U, info):
    def seq(e, x, y):
        if e not in U: return []
        q = info[e][3]
        return seq(e + 'L', x, q) + [q] + seq(e + 'R', q, y)
    return [A_] + seq('0', A_, B_) + [B_] + seq('1', B_, C_) + [C_] + seq('2', C_, A_)


def diag_vars(C, cl, poly):
    k = len(poly); bnd = [(poly[i], poly[(i + 1) % k]) for i in range(k)]; dv = {}
    for i, j in itertools.combinations(range(k), 2):
        if (j - i) in (1, k - 1): continue
        parts = []
        for (s, t) in ((i, j), (j, i)):
            a0, a, a1, bb = poly[(s - 1) % k], poly[s], poly[(s + 1) % k], poly[t]
            args = [C.lit(a0, a, a1), C.lit(a, bb, a0), C.lit(bb, a, a1), C.lit(a, bb, a1), C.lit(bb, a, a0)]
            parts.append(C.fn(lambda cv, x2, x3, x4, x5: (x2 and x3) if cv else not (x4 and x5), args))
        P, Q = poly[i], poly[j]
        for (x, y) in bnd:
            if len({P, Q, x, y}) < 4: continue
            args = [C.lit(P, Q, x), C.lit(P, Q, y), C.lit(x, y, P), C.lit(x, y, Q)]
            parts.append(C.fn(lambda s1, s2, s3, s4: not ((s1 != s2) and (s3 != s4)), args))
        z = C.new()
        for p_ in parts: cl.append([-z, p_])
        cl.append([z] + [-p_ for p_ in parts])
        dv[(i, j)] = z
    return dv


def supp_of(k, dv, mset):
    def valid(i, j):
        if i > j: i, j = j, i
        return (j - i) in (1, k - 1) or dv[(i, j)] in mset
    return M.count_from_valid(k, valid)


def j3(key, b, verbose=True):
    t0 = time.time()
    S, lab, info, n, C, cl = tree_cnf(key)
    wins = [U for U in M.shapes(len(S)) if U <= S]
    const = Fraction(0); var = []           # var: (U, w, k, dv)
    for U in wins:
        w = 1 + b * (3 - len(U))
        if w == 0: continue
        if all(lab[e] == 'R' for e in U) and not CHECK_RIGID:
            const += w; continue
        poly = hole(U, info)
        var.append((U, w, len(poly), diag_vars(C, cl, poly)))
    L = []
    for (U, w, k, dv) in var:
        L += [(-z if w > 0 else z) for z in dv.values()]
    sol = Cadical153(bootstrap_with=cl)
    best = None; bestm = None; nmax = 0
    while sol.solve():
        m = set(sol.get_model()); T = [l for l in L if l in m]
        while True:
            grown = False
            Tset = set(T)
            for l in L:
                if l in Tset: continue
                if sol.solve(assumptions=T + [l]):
                    m = set(sol.get_model()); T = [x for x in L if x in m]; grown = True
                    break
            if not grown: break
        val = const + sum(w / supp_of(k, dv, m) for (U, w, k, dv) in var)
        nmax += 1
        if best is None or val > best:
            best = val; bestm = m
            sv = {M.ustr(U, lab): supp_of(k, dv, m) for (U, w, k, dv) in var}
            if verbose: print(f'  [{nmax}] new best {best} = {float(best):.6f}  ({time.time()-t0:.0f}s)', flush=True)
        rest = [l for l in L if l not in set(T)]
        if not rest: break
        sol.add_clause(rest)
    sol.delete()
    signs = {t: (1 if C.vid[t] in bestm else -1) for t in itertools.combinations(range(n), 3)}
    return best, nmax, len(wins), len(var), sv, signs, time.time() - t0


if __name__ == '__main__':
    key = sys.argv[1]; b = Fraction(int(sys.argv[2]), int(sys.argv[3]))
    best, nmax, nw, nv, sv, signs, dt = j3(key, b)
    print(f'RESULT\t{key}\tb={b}\tM={best}\t{float(best):.9f}\twindows={nw}\tvariable={nv}\tmaximal_sets={nmax}\t{dt:.0f}s')
    print('supports at the max:', sv)
