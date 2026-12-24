"""Exact (Fraction) recheck of the trees listed by mineblk: bound(T) = Phi(T) [+ chain] - max over embedded
certified blocks K of (Phi_K - M(K)); embeddings enumerated here from scratch.
usage: python3 -I recheck.py P/Q CP/CQ BLOCKS.tsv OUT.tsv"""
import sys, os, importlib.util
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)) + '/'
s = importlib.util.spec_from_file_location('ex', os.environ.get('EXACT', H + 'exact.py')); ex = importlib.util.module_from_spec(s); s.loader.exec_module(ex)
bb = F(sys.argv[1]); c = F(sys.argv[2])
M = {}
for l in open(sys.argv[3]):
    if l.startswith('#') or not l.strip(): continue
    f = l.rstrip('\n').split('\t'); M[f[0]] = F(f[3])
PK = {}
worst = None; fails = 0; n = 0
for l in open(sys.argv[4]):
    T = l.split('\t')[0]; n += 1
    br = [ex.P(x) for x in T.split('|')]
    ph = ex.value(T, bb) + ex.chain(T, bb)
    best = F(0); bk = '-'
    for x in ex.subs(br[0]):
        for y in ex.subs(br[1]):
            for z in ex.subs(br[2]):
                K = ex.canon(x, y, z)
                if K not in M: continue
                if K not in PK: PK[K] = ex.value(K, bb)      # Phi_K without chain bonus
                d = PK[K] - M[K]
                if d > best: best, bk = d, K
    bd = ph - best
    if worst is None or bd > worst[0]: worst = (bd, T, bk)
    if bd > c: fails += 1; print('FAIL', T, bd, float(bd))
print(f'b={bb} c={c}: trees rechecked {n}; exact worst bound {worst[0]} = {float(worst[0]):.12f} on {worst[1]} (block {worst[2]}); bound > c: {fails}' if worst else 'no trees')
