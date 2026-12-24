"""UNTRUSTED enumerator + proof producer. Writes OUT.cnf (base F(K), from s2ecnf), OUT.sets (value and
alpha per visited model; blocking clause = negation of alpha), OUT.model (argmax full model), and
OUT.lrat (CaDiCaL --lrat proof that F(K) + blocking clauses is UNSAT; the combined CNF is OUT.all.cnf).
usage: CADICAL=... python3 s2ecert.py KEY b_num b_den block|single OUT"""
import sys, os, time, subprocess
from fractions import Fraction as F
import s2ecnf
from pysat.solvers import Solver
CAD = os.environ.get('CADICAL', 'cadical')
key, b, mode, out = sys.argv[1], F(int(sys.argv[2]), int(sys.argv[3])), sys.argv[4], sys.argv[5]
t0 = time.time()
M, wins, text = s2ecnf.build(key, b, mode)
open(out + '.cnf', 'w').write(text)
Z = sorted({z for W in wins for z in W['dv'].values()})
sol = Solver(name='cd15', bootstrap_with=M.cl); sets = []; best = None; bestm = None
while sol.solve():
    mod = set(sol.get_model()); used = set(); val = F(0)
    for W in wins:
        m, dv, fq, w = W['m'], W['dv'], W['fq'], W['w']; neg = w < 0
        ok = lambda i, j: j == i + 1 or (i == 0 and j == m - 1) or dv[(i, j)] in mod
        T = {}
        def G(i, k, o):
            if k == i + 1: return 1
            tot = 0
            for a, c in T[(i, k)].items():
                fl = fq[(i, k, a, o)]; used.add(fl); flip = fl in mod
                tot += c * ((1 if flip else 2) if neg else (2 if flip else 1))
            return tot
        for d in range(2, m):
            for i in range(0, m - d):
                j = i + d; r = {}
                if ok(i, j):
                    for a in range(i + 1, j):
                        if ok(i, a) and ok(a, j):
                            c = G(i, a, j) * G(a, j, i)
                            if c: r[a] = c
                T[(i, j)] = r
        tot = sum(T[(0, m - 1)].values()); own = 2 ** (W['er'] if neg else W['s'] - W['er'])
        val += w * F(own, tot)
    alpha = [(z if z in mod else -z) for z in Z] + sorted((f if f in mod else -f) for f in used)
    sets.append((val, alpha))
    if best is None or val > best: best, bestm = val, sorted(mod, key=abs)
    sol.add_clause([-l for l in alpha])
t1 = time.time()
with open(out + '.sets', 'w') as o:
    o.write(f'# key={key}\tb={b}\tmode={mode}\tM={best}\tmodels={len(sets)}\n')
    for v, a in sets: o.write(f"{v}\t{' '.join(map(str, a))}\n")
open(out + '.model', 'w').write(' '.join(map(str, bestm)) + '\n')
allc = M.cl + [[-l for l in a] for v, a in sets]
with open(out + '.all.cnf', 'w') as o:
    o.write(f'p cnf {M.nv} {len(allc)}\n'); o.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in allc))
r = subprocess.run([CAD, '-q', '--lrat', '--binary=false', out + '.all.cnf', out + '.lrat'], capture_output=True, text=True)
assert r.returncode == 20, (r.returncode, r.stdout[-300:])
t2 = time.time()
print(f"CERT\t{key}\t{mode}\tM={best}\t{float(best):.9f}\tmodels={len(sets)}\tvars={M.nv}\tclauses={len(allc)}\t"
      f"lrat_MB={os.path.getsize(out + '.lrat') / 1e6:.2f}\tenum={t1 - t0:.1f}s\tproof={t2 - t1:.1f}s", flush=True)
