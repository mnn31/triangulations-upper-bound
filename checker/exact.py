"""Exact (Fraction) relaxed value of labelled trees of ANY depth, window by window (by branch
decomposition), and my own chain bonus for depth-3 trees. Independent of bb.cpp.
Tree: 'A|B|C' with branches in table notation."""
import sys, os, itertools
from fractions import Fraction as F
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
TB = {}
for f in ('tab4_canon', 'supp5_canon', 'supp6_canon'):
    for line in open(HERE + '../data/' + f + '.tsv'):
        k, a, c = line.split(); TB[k] = (int(a), int(c))

def parse(s, i=0):
    if s[i] == '-': return None, i + 1
    lab = s[i]; i += 1
    if i < len(s) and s[i] == '(':
        l, i = parse(s, i + 1); assert s[i] == ','
        r, i = parse(s, i + 1); assert s[i] == ')'
        return (lab, l, r), i + 1
    return (lab, None, None), i
def P(s):
    t, j = parse(s); assert j == len(s); return t
def S(t):
    if t is None: return '-'
    l, r = S(t[1]), S(t[2])
    return t[0] if l == '-' and r == '-' else t[0] + '(' + l + ',' + r + ')'
def mirror(t): return None if t is None else (t[0], mirror(t[2]), mirror(t[1]))
def size(t): return 0 if t is None else 1 + size(t[1]) + size(t[2])
def allR(t): return t is None or (t[0] == 'R' and allR(t[1]) and allR(t[2]))
def depth(t): return 0 if t is None else 1 + max(depth(t[1]), depth(t[2]))
def trunc(t, d):
    if t is None or d == 0: return None
    return (t[0], trunc(t[1], d - 1), trunc(t[2], d - 1))
def subs(t):
    if t is None: return [None]
    return [None] + [(t[0], x, y) for x in subs(t[1]) for y in subs(t[2])]
def canon(a, b, c):
    s = [S(a), S(b), S(c)]; m = [S(mirror(a)), S(mirror(b)), S(mirror(c))]
    o = [s[r % 3] + '|' + s[(r + 1) % 3] + '|' + s[(r + 2) % 3] for r in range(3)]
    o += [m[(2 - r) % 3] + '|' + m[(1 - r) % 3] + '|' + m[(0 - r) % 3] for r in range(3)]
    return min(o)
def nedges(t, parent, out, ctr):
    if t is None: return
    me = ctr[0]; ctr[0] += 1
    if t[0] == 'N': out.append((parent, me))
    nedges(t[1], me, out, ctr); nedges(t[2], me, out, ctr)
def matchings(a, b, c):
    E = []; ctr = [1]
    for t in (a, b, c): nedges(t, 0, E, ctr)
    n = 0
    for r in range(len(E) + 1):
        for A in itertools.combinations(E, r):
            ns = [x for e in A for x in e]; n += len(ns) == len(set(ns))
    return n
def cat(k): return comb(2 * k, k) // (k + 1)
MEMO = {}
def phi(a, b, c, bb):
    key = (S(a), S(b), S(c), bb)
    if key in MEMO: return MEMO[key]
    MEMO[key] = v = phi0(a, b, c, bb)
    return v
def phi0(a, b, c, bb):
    s = size(a) + size(b) + size(c); w = 1 + bb * (3 - s)
    if w == 0: return F(0)
    if s <= 6:
        mn, mx = TB[canon(a, b, c)]
        return w / max(matchings(a, b, c), mn) if w > 0 else w / mx
    assert w < 0
    return w if (allR(a) and allR(b) and allR(c)) else w / cat(s + 1)
def value(tree, bb):
    """exact relaxed value: sum over all rooted subtrees (windows)."""
    br = [P(x) for x in tree.split('|')]
    SB = [subs(t) for t in br]
    # small part: sizes <= 6, explicit; large part: by (size, allR) counts
    small = [[x for x in L if size(x) <= 6] for L in SB]
    tot = F(0)
    for x in small[0]:
        sx = size(x)
        for y in small[1]:
            sy = size(y)
            if sx + sy > 6: continue
            for z in small[2]:
                if sx + sy + size(z) <= 6: tot += phi(x, y, z, bb)
    cnt = []
    for L in SB:
        dA = {}; dR = {}
        for x in L:
            k = size(x); dA[k] = dA.get(k, 0) + 1
            if allR(x): dR[k] = dR.get(k, 0) + 1
        cnt.append((dA, dR))
    for s1, a1 in cnt[0][0].items():
        for s2, a2 in cnt[1][0].items():
            for s3, a3 in cnt[2][0].items():
                s = s1 + s2 + s3
                if s <= 6: continue
                w = 1 + bb * (3 - s); r = cnt[0][1].get(s1, 0) * cnt[1][1].get(s2, 0) * cnt[2][1].get(s3, 0)
                tot += w * r + F(w, 1) / cat(s + 1) * (a1 * a2 * a3 - r)
    return tot
def chain(tree, bb):
    """my chain bonus for a depth-3 tree (J = 4): per depth-3 node, per child slot."""
    w4 = 1 + bb * (3 - 4)
    if w4 <= 0: return F(0)
    tot = F(0)
    for t in (P(x) for x in tree.split('|')):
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
                        best = max(best, w4 / TB[canon(p1, None, None)][0])
                    tot += best
    return tot
def bound3(tree, bb):
    """bb's quantity for a tree: value of its depth-3 truncation plus chain bonus."""
    br = [S(trunc(P(x), 3)) for x in tree.split('|')]
    t3 = '|'.join(br)
    return value(t3, bb) + chain(t3, bb), t3
if __name__ == '__main__':
    bb = F(sys.argv[1]); tree = sys.argv[2]
    v = value(tree, bb); print('value', v, float(v)); print('bound3', float(bound3(tree, bb)[0]))
