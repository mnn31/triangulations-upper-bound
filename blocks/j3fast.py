"""Faster J3 (same M(K) as j3.py, the reference implementation).
Changes:
 1. Growth by one query per step: 'T and at least one L-literal outside T' (guarded clause); UNSAT
    means T is maximal. j3.py instead tries the literals one at a time.
 2. Cubes: the search space is split by the root reflex bits (Lemma A: for a rigid root edge
    e = (x, y) with apex q and opposite root vertex w, exactly one of x, y lies inside the triangle of
    the other three; checked here by SAT for every rigid root edge, so the cubes cover all models),
    optionally refined by the signs of SPLIT extra chirotope triples. M(K) = max over cubes of the max
    inside the cube; inside a cube the maximal-set enumeration is unchanged.
 3. Symmetry: an automorphism g of the ordered labelled tree (a rotation or reflection that maps the
    key to itself, from q1.images) maps models to models with the same total charge (relabel points;
    a reflection also negates the chirotope) and maps bit patterns to bit patterns (rotation: permute
    slots; reflection: permute slots and swap x <-> y). So only one cube per orbit is needed. The
    driver can also run every cube (--all) to check this.
usage: j3fast.py KEY b_num b_den [--all] [--split N]"""
import sys, time, itertools
from fractions import Fraction
from multiprocessing import Pool
from pysat.solvers import Cadical153
import minsupp as M
import q1
import j3
from rbits import inside


def setup(key, b):
    S, lab, info, n, C, cl = j3.tree_cnf(key)
    wins = [U for U in M.shapes(len(S)) if U <= S]
    const = Fraction(0); var = []
    for U in wins:
        w = 1 + b * (3 - len(U))
        if w == 0: continue
        if all(lab[e] == 'R' for e in U):
            const += w; continue
        poly = j3.hole(U, info)
        var.append((U, w, len(poly), j3.diag_vars(C, cl, poly)))
    slots = {}
    for e in '012':
        if e in S and lab[e] == 'R':
            x, y, w, q = info[e]
            slots[e] = (inside(C, x, y, q, w), inside(C, y, x, q, w))
    return S, lab, info, n, C, cl, wins, const, var, slots


def automorphisms(key):
    br = key.split('|'); out = []
    for idx, img in enumerate(q1.images(*br)):
        if '|'.join(img) == key: out.append(idx)
    return out


def act(idx, pat):
    """image of bit pattern pat (string over slots 0,1,2) under q1.images index idx."""
    if idx < 3:
        k = idx
        return ''.join(pat[(j + k) % 3] for j in range(3))
    k = idx - 3
    src = [(3 - k) % 3, (5 - k) % 3, (4 - k) % 3]
    sw = {'x': 'y', 'y': 'x', '.': '.'}
    return ''.join(sw[pat[src[j]]] for j in range(3))


def cube_job(args):
    key, b, pat, split_signs, verbose = args
    t0 = time.time()
    S, lab, info, n, C, cl, wins, const, var, slots = setup(key, b)
    assum = []
    for e, (lx, ly) in slots.items():
        assum.append(lx if pat[int(e)] == 'x' else ly)
    trip = [t for t in itertools.combinations(range(4, n), 3)]
    for t, s in zip(trip, split_signs):
        assum.append(C.lit(*t) if s > 0 else -C.lit(*t))
    L = []
    for (U, w, k, dv) in var:
        L += [(-z if w > 0 else z) for z in dv.values()]
    sol = Cadical153(bootstrap_with=cl)
    best = None; bestm = None; nmax = 0; calls = 0
    while sol.solve(assumptions=assum):
        m = set(sol.get_model()); T = [l for l in L if l in m]; Ts = set(T)
        while True:                       # grow: ask for at least one more L-literal in one call
            rest = [l for l in L if l not in Ts]
            if not rest: break
            g = C.new(); sol.add_clause([-g] + rest); calls += 1
            if sol.solve(assumptions=assum + T + [g]):
                m = set(sol.get_model()); T = [x for x in L if x in m]; Ts = set(T)
                sol.add_clause([-g])
            else:
                sol.add_clause([-g]); break
        val = const + sum(w / j3.supp_of(k, dv, m) for (U, w, k, dv) in var)
        nmax += 1
        if best is None or val > best:
            best = val; bestm = m
            if verbose: print(f'  cube {pat}{split_signs} [{nmax}] best {float(best):.6f} ({time.time()-t0:.0f}s)', flush=True)
        rest = [l for l in L if l not in Ts]
        if not rest: break
        sol.add_clause(rest)
    sv = None; signs = None
    if bestm is not None:
        sv = {M.ustr(U, lab): j3.supp_of(k, dv, bestm) for (U, w, k, dv) in var}
        signs = {t: (1 if C.vid[t] in bestm else -1) for t in itertools.combinations(range(n), 3)}
    sol.delete()
    return pat, split_signs, best, nmax, calls, time.time() - t0, sv, signs


def check_cover(key, b):
    S, lab, info, n, C, cl, wins, const, var, slots = setup(key, b)
    sol = Cadical153(bootstrap_with=cl); ok = True
    for e, (lx, ly) in slots.items():
        if sol.solve(assumptions=[-lx, -ly]) or sol.solve(assumptions=[lx, ly]): ok = False
    sol.delete()
    return ok, slots, len(wins), len(var)


def certify(key, b, all_cubes=False, split=0, procs=4, verbose=True):
    t0 = time.time()
    ok, slots, nw, nv = check_cover(key, b)
    assert ok, 'reflex bits do not partition the models'
    pats = []
    for bits in itertools.product('xy', repeat=len(slots)):
        p = ['.', '.', '.']
        for e, bt in zip(sorted(slots), bits): p[int(e)] = bt
        pats.append(''.join(p))
    auts = automorphisms(key)
    if all_cubes:
        reps = pats
    else:
        reps = []; seen = set()
        for p in pats:
            if p in seen: continue
            reps.append(p); seen |= {act(g, p) for g in auts}
    jobs = [(key, b, p, s, verbose) for p in reps for s in itertools.product((1, -1), repeat=split)]
    if procs == 1:
        res = [cube_job(j) for j in jobs]
    else:
        with Pool(procs) as pool:
            res = pool.map(cube_job, jobs, chunksize=1)
    best = max((r for r in res if r[2] is not None), key=lambda r: r[2])
    return dict(key=key, b=b, M=best[2], cubes=[(r[0], r[1], r[2], r[3], r[4], round(r[5])) for r in res],
                reps=reps, auts=auts, windows=nw, variable=nv, sv=best[6], signs=best[7], seconds=time.time() - t0)


if __name__ == '__main__':
    key = sys.argv[1]; b = Fraction(int(sys.argv[2]), int(sys.argv[3]))
    all_cubes = '--all' in sys.argv
    split = int(sys.argv[sys.argv.index('--split') + 1]) if '--split' in sys.argv else 0
    R = certify(key, b, all_cubes, split)
    for c in R['cubes']:
        print('cube', c[0], c[1], 'max', c[2], f'{float(c[2]) if c[2] is not None else "-"}', 'maximal_sets', c[3], 'calls', c[4], 's', c[5])
    print(f'RESULT\t{key}\tb={b}\tM={R["M"]}\t{float(R["M"]):.9f}\twindows={R["windows"]}\tvariable={R["variable"]}'
          f'\tcube_reps={R["reps"]}\tautomorphisms={R["auts"]}\t{R["seconds"]:.0f}s')
    print('supports at the max:', R['sv'])
