"""Min and max support of every canonical window with <= KMAX edges, split by the ROOT
REFLEX BITS. For a rigid root edge e = (x, y) (x before y counterclockwise around v) with apex q and
opposite root vertex w, Q(e) = quadrilateral x, q, y, w is not convex and exactly one of x, y is reflex
(Lemma A). Bit 'x' means x is reflex, i.e. x lies inside triangle (y, q, w); 'y' means y is reflex.
Non-rigid root edges and absent root edges carry '.'. Bits are written per root slot of the canonical
key (slot order = the key's branch order). Symmetries: a rotation permutes the slots with the branches;
a reflection reverses the slot order AND swaps x <-> y in every bit (it reverses counterclockwise order).
Search space: abstract order types with the window tests of METHOD.md plus the bit tests (superset of
real point sets): max is a valid upper bound, min a valid lower bound; both exact for <= 4 edges.
Max via inclusion-maximal valid-diagonal patterns, min via inclusion-minimal ones (q1.py method),
under assumptions for the bit pattern. Patterns that cannot occur are reported with occurs = 0.
Also checks Lemma AR: every rigid NON-root edge has its reflex endpoint at the parent's apex
(column AR_ok = 1 if no model violates it).
usage: rbits.py KMIN KMAX out.tsv"""
import sys, time, itertools
from multiprocessing import Pool
from pysat.solvers import Cadical153
import minsupp as M
import q1


def inside(C, p, a, b, c):
    """literal-function: p strictly inside triangle (a, b, c)."""
    args = [C.lit(a, b, c), C.lit(a, b, p), C.lit(b, c, p), C.lit(c, a, p)]
    return C.fn(lambda s, s1, s2, s3: s1 == s and s2 == s and s3 == s, args)


def window(key):
    S, lab = q1.to_U(key)
    C, cl, dv, poly, info = M.build_cnf(S, lab)
    k = len(poly)
    slots = []
    for e in '012':
        if e in S and lab[e] == 'R':
            x, y, w, q = info[e]
            slots.append((e, inside(C, x, y, q, w), inside(C, y, x, q, w)))
    # Lemma AR check literals: rigid non-root edge e = parent.L = (x, q_par) or parent.R = (q_par, y)
    ar_bad = []
    for e, (x, y, w, q) in info.items():
        if len(e) == 1 or lab[e] != 'R': continue
        qpar = info[e[:-1]][3]
        other = y if x == qpar else x
        ar_bad.append(inside(C, other, qpar, q, w))      # the non-apex endpoint reflex = violation
    return S, lab, C, cl, dv, k, slots, ar_bad


def run(key):
    S, lab, C, cl, dv, k, slots, ar_bad = window(key)
    sol = Cadical153(bootstrap_with=cl)
    keys = list(dv); out = []
    ar_ok = 1
    for bad in ar_bad:
        if sol.solve(assumptions=[bad]): ar_ok = 0
    for bits in itertools.product('xy', repeat=len(slots)):
        assum = []
        for (e, lx, ly), bt in zip(slots, bits):
            assum.append(lx if bt == 'x' else ly)
        pat = ['.', '.', '.']
        for (e, lx, ly), bt in zip(slots, bits): pat[int(e)] = bt
        pat = ''.join(pat)
        if not sol.solve(assumptions=assum):
            out.append((key, len(S), pat, 0, None, None, 0, 0, ar_ok)); continue
        res = {}
        for sense in ('max', 'min'):
            act = C.new()
            L = [dv[d] for d in keys] if sense == 'max' else [-dv[d] for d in keys]
            best = None; nx = 0
            while sol.solve(assumptions=assum + [act]):
                m = set(sol.get_model()); T = [l for l in L if l in m]; Ts = set(T)
                while True:               # grow with one guarded 'at least one more literal' query per step
                    more = [l for l in L if l not in Ts]
                    if not more: break
                    g = C.new(); sol.add_clause([-g] + more)
                    if sol.solve(assumptions=assum + [act] + T + [g]):
                        m = set(sol.get_model()); T = [z for z in L if z in m]; Ts = set(T); sol.add_clause([-g])
                    else:
                        sol.add_clause([-g]); break
                sp = q1.M.count_from_valid(k, lambda i, j: (j - i if i < j else i - j) in (1, k - 1)
                                           or dv[(min(i, j), max(i, j))] in m)
                best = sp if best is None else (max(best, sp) if sense == 'max' else min(best, sp)); nx += 1
                Ts = set(T); rest = [l for l in L if l not in Ts]
                if not rest: break
                sol.add_clause([-act] + rest)
            res[sense] = (best, nx)
        out.append((key, len(S), pat, 1, res['min'][0], res['max'][0], res['min'][1], res['max'][1], ar_ok))
    sol.delete()
    return out


if __name__ == '__main__':
    kmin, kmax, fn = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    W = []
    for kk in range(kmin, kmax + 1): W += sorted(q1.windows_k(kk))
    t0 = time.time(); print('windows', len(W), flush=True)
    with open(fn, 'w') as f, Pool(4) as pool:
        f.write('#key\tk\tbits\toccurs\tminsupp\tmaxsupp\tminimal_sets\tmaximal_sets\tAR_ok\n')
        for i, rows in enumerate(pool.imap(run, W, chunksize=4)):
            for r in rows:
                f.write('\t'.join('-' if v is None else str(v) for v in r) + '\n')
            f.flush()
            if i % 500 == 0: print(i, f'{time.time()-t0:.0f}s', flush=True)
    print('done', f'{time.time()-t0:.0f}s')
