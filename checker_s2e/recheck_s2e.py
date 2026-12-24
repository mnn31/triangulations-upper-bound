"""Exact (Fraction) S2E recheck of trees listed by mineblk_s2e: bound(T) = Phi_S2E(T) + chain - max over embedded blocks K
of (Phi_S2E(K) - M_S2E(K)); embeddings enumerated from scratch. Windows with <= 6 edges: exact S2E maxima from TABLE
(key -> p/q); 7+ edges: w if all-rigid else w 2^r / (2^r + (C_{s+1} - 1) 2^(s-1)); chain: per depth-3 node and child slot,
max(0, max over the leaf label of the 4-edge path's S2E maximum).
usage: python3 -I recheck_s2e.py TABLE.tsv CP/CQ BLOCKS.tsv TREES.tsv [b] [TAB7.tsv]
TAB7 (key -> p/q): exact 7-edge window maxima; a listed 7-edge window gets min(table, bound). Equality with c passes."""
import sys
from fractions import Fraction as F
from math import comb
TS = {}
for l in open(sys.argv[1]):
    k, v = l.split(); TS[k] = F(v)
class ex:   # tree helpers (same notation as ../cert_audit/exact.py)
    @staticmethod
    def parse(s, i=0):
        if s[i] == '-': return None, i + 1
        lab = s[i]; i += 1
        if i < len(s) and s[i] == '(':
            l, i = ex.parse(s, i + 1); assert s[i] == ','
            r, i = ex.parse(s, i + 1); assert s[i] == ')'
            return (lab, l, r), i + 1
        return (lab, None, None), i
    @staticmethod
    def P(s):
        t, j = ex.parse(s); assert j == len(s); return t
    @staticmethod
    def S(t):
        if t is None: return '-'
        l, r = ex.S(t[1]), ex.S(t[2])
        return t[0] if l == '-' and r == '-' else t[0] + '(' + l + ',' + r + ')'
    @staticmethod
    def mirror(t): return None if t is None else (t[0], ex.mirror(t[2]), ex.mirror(t[1]))
    @staticmethod
    def size(t): return 0 if t is None else 1 + ex.size(t[1]) + ex.size(t[2])
    @staticmethod
    def subs(t):
        if t is None: return [None]
        return [None] + [(t[0], x, y) for x in ex.subs(t[1]) for y in ex.subs(t[2])]
    @staticmethod
    def canon(a, b, c):
        s = [ex.S(a), ex.S(b), ex.S(c)]; m = [ex.S(ex.mirror(a)), ex.S(ex.mirror(b)), ex.S(ex.mirror(c))]
        o = [s[r % 3] + '|' + s[(r + 1) % 3] + '|' + s[(r + 2) % 3] for r in range(3)]
        o += [m[(2 - r) % 3] + '|' + m[(1 - r) % 3] + '|' + m[(0 - r) % 3] for r in range(3)]
        return min(o)
bb = F(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != '-' else F(10, 11)
T7 = {}
if len(sys.argv) > 6:
    for l in open(sys.argv[6]):
        k, v = l.split(); T7[k] = F(v)
c = F(sys.argv[2])
def W(n): return 1 + bb * (3 - n)
def cat(k): return comb(2 * k, k) // (k + 1)
def nR(t): return 0 if t is None else (t[0] == 'R') + nR(t[1]) + nR(t[2])
def g2(n, r):
    w = W(n)
    return w if r == n else w * 2 ** r / (2 ** r + (cat(n + 1) - 1) * 2 ** (n - 1))
def value(tree):
    br = [ex.P(x) for x in tree.split('|')]; SB = [ex.subs(t) for t in br]; tot = F(0)
    cnt = []
    for L in SB:
        d = {}
        for x in L: d[(ex.size(x), nR(x))] = d.get((ex.size(x), nR(x)), 0) + 1
        cnt.append(d)
    small = [[x for x in L if ex.size(x) <= 6] for L in SB]
    if T7:
        s7 = [[x for x in L if ex.size(x) <= 7] for L in SB]
        for x in s7[0]:
            for y in s7[1]:
                if ex.size(x) + ex.size(y) > 7: continue
                for z in s7[2]:
                    if ex.size(x) + ex.size(y) + ex.size(z) == 7:
                        k = ex.canon(x, y, z)
                        if k in T7:
                            g = g2(7, nR(x) + nR(y) + nR(z))
                            if T7[k] < g: tot += T7[k] - g
    for x in small[0]:
        for y in small[1]:
            if ex.size(x) + ex.size(y) > 6: continue
            for z in small[2]:
                if ex.size(x) + ex.size(y) + ex.size(z) <= 6: tot += TS[ex.canon(x, y, z)]
    for (s1, r1), a1 in cnt[0].items():
        for (s2, r2), a2 in cnt[1].items():
            for (s3, r3), a3 in cnt[2].items():
                n = s1 + s2 + s3
                if n >= 7: tot += a1 * a2 * a3 * g2(n, r1 + r2 + r3)
    return tot
def chain(tree):
    tot = F(0)
    for t in (ex.P(x) for x in tree.split('|')):
        if t is None: continue
        for s2, n2 in ((0, t[1]), (1, t[2])):
            if n2 is None: continue
            for s3, n3 in ((0, n2[1]), (1, n2[2])):
                if n3 is None: continue
                for s4 in (0, 1):
                    best = F(0)
                    for l in 'RN':
                        leaf = (l, None, None)
                        p3 = (n3[0], leaf, None) if s4 == 0 else (n3[0], None, leaf)
                        p2 = (n2[0], p3, None) if s3 == 0 else (n2[0], None, p3)
                        p1 = (t[0], p2, None) if s2 == 0 else (t[0], None, p2)
                        best = max(best, TS[ex.canon(p1, None, None)])
                    tot += best
    return tot
if __name__ == '__main__':
    M = {}
    for l in open(sys.argv[3]):
        if l.startswith('#') or not l.strip(): continue
        f = l.rstrip('\n').split('\t'); M[f[0]] = F(f[3])
    PK = {}; worst = None; fails = []; n = 0
    if not any(l.strip() and not l.startswith('#') for l in open(sys.argv[4])): print('no trees to recheck'); sys.exit(0)
    for l in open(sys.argv[4]):
        if l.startswith('#') or not l.strip(): continue
        T = l.split('\t')[0]; n += 1
        br = [ex.P(x) for x in T.split('|')]
        ph = value(T) + chain(T); best = F(0); bk = '-'
        for x in ex.subs(br[0]):
            for y in ex.subs(br[1]):
                for z in ex.subs(br[2]):
                    K = ex.canon(x, y, z)
                    if K not in M: continue
                    if K not in PK: PK[K] = value(K)
                    d = PK[K] - M[K]
                    if d > best: best, bk = d, K
        bd = ph - best
        if worst is None or bd > worst[0]: worst = (bd, T, bk)
        if bd > c: fails.append((T, bd))
        elif bd == c: print('EQUAL', T, bk, flush=True)
    for T, bd in fails: print('ABOVE', T, float(bd))
    print(f'b={bb} c={c}: trees rechecked {n}; exact worst bound {float(worst[0]):.12f} on {worst[1]} (block {worst[2]}); bound > c: {len(fails)}')
    sys.exit(1 if fails else 0)
