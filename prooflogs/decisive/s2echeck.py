"""CHECKER. Trusts only s2ecnf.py (generator), this file, and lrat-check.
1. regenerate F(K) and compare with OUT.cnf byte for byte;
2. recompute every model value from alpha_i ALONE (independent DP: weight 2^(sg) per rigid diagonal,
   flips read from the f literals; fails if a needed literal is absent); check value == recorded <= M;
3. build F(K) + blocking clauses itself and run lrat-check on OUT.lrat;
4. check the argmax model satisfies F(K) and has value M.
usage: LRAT_CHECK=... python3 s2echeck.py KEY b_num b_den block|single OUT"""
import sys, os, time, subprocess, hashlib
from fractions import Fraction as F
import s2ecnf
LC = os.environ.get('LRAT_CHECK', 'lrat-check')
key, b, mode, out = sys.argv[1], F(int(sys.argv[2]), int(sys.argv[3])), sys.argv[4], sys.argv[5]
t0 = time.time()
M, wins, text = s2ecnf.build(key, b, mode)
assert open(out + '.cnf').read() == text, 'CNF differs from the generator'
def value(alpha):
    A = {abs(l): l > 0 for l in alpha}
    def get(z):
        assert z in A, 'alpha does not fix a literal the value needs'
        return A[z]
    tot = F(0)
    for W in wins:
        m, w = W['m'], W['w']; sg = -1 if w < 0 else 1          # term = w 2^(-sg... ) written as below
        edge = lambda i, j: j == i + 1 or (i == 0 and j == m - 1)
        val = lambda i, j: edge(i, j) or get(W['dv'][(i, j)])
        rig = F(2) if w < 0 else F(1, 2)                         # factor per rigid diagonal: 2^(+1) or 2^(-1)
        memo = {}
        def S(i, j, o):                                          # sub-polygon i..j on chord (i,j), outer apex o
            if j == i + 1: return F(1)
            if (i, j, o) in memo: return memo[(i, j, o)]
            r = F(0)
            for a in range(i + 1, j):
                if val(i, a) and val(a, j):
                    x = S(i, a, j) * S(a, j, i)
                    if x:
                        fl = get(W['fq'][(i, j, a, o)])
                        r += x * (1 if fl else rig)
            memo[(i, j, o)] = r; return r
        top = F(0)
        for a in range(1, m - 1):
            if val(0, a) and val(a, m - 1): top += S(0, a, m - 1) * S(a, m - 1, 0)
        assert top > 0
        tot += w * rig ** W['er'] / top
    return tot
lines = open(out + '.sets').read().split('\n')
hdr = lines[0]; Mc = F(hdr.split('M=')[1].split('\t')[0])
rows = [l.split('\t') for l in lines[1:] if l]
alphas = []; mx = None
for v, a in rows:
    al = list(map(int, a.split())); val_ = value(al); assert val_ == F(v), ('value mismatch', v, val_)
    assert val_ <= Mc; mx = val_ if mx is None or val_ > mx else mx; alphas.append(al)
assert mx == Mc
t1 = time.time()
allc = M.cl + [[-l for l in a] for a in alphas]
with open(out + '.chk.cnf', 'w') as o:
    o.write(f'p cnf {M.nv} {len(allc)}\n'); o.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in allc))
def up_conflict(cls):                      # plain unit propagation; True if it reaches a conflict
    asg = set(); ch = True
    while ch:
        ch = False
        for c in cls:
            if any(l in asg for l in c): continue
            free = [l for l in c if -l not in asg]
            if not free: return True
            if len(free) == 1: asg.add(free[0]); ch = True
    return False
if not open(out + '.lrat').read().strip():   # empty proof: the solver refuted the input by propagation alone
    assert up_conflict(allc), 'empty LRAT proof but no unit-propagation conflict'
else:
    r = subprocess.run([LC, out + '.chk.cnf', out + '.lrat'], capture_output=True, text=True)
    ok = ('VERIFIED' in r.stdout) or ('VERIFIED' in r.stderr)
    assert ok and 'NOT VERIFIED' not in (r.stdout + r.stderr), (r.stdout[-400:], r.stderr[-400:])
t2 = time.time()
mod = set(map(int, open(out + '.model').read().split()))
assert all(any(l in mod for l in c) for c in M.cl), 'argmax model violates F(K)'
Z = sorted({z for W in wins for z in W['dv'].values()}); fs = sorted({z for W in wins for z in W['fq'].values()})
assert value([(z if z in mod else -z) for z in Z + fs]) == Mc
os.remove(out + '.chk.cnf')
print(f"CHECKED\t{key}\t{mode}\tM={Mc}\tmodels={len(rows)}\tvalues={t1 - t0:.1f}s\tlrat-check={t2 - t1:.1f}s", flush=True)
