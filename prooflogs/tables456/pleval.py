"""TRUSTED evaluator, written separately from the enumerator.  value(alpha) = sum over the windows of
    w>0:  w 2^(s-nR) / sum_T 2^flip(T)        w<0:  w 2^nR / sum_T 2^(s-flip(T))
T runs over the triangulations of the window cycle (all triangulations of the convex k-gon, listed explicitly,
kept if every diagonal is valid).  A pair is valid if it is a cycle side, one of K's edges, or its dv literal is
TRUE in alpha.  A diagonal ij of T with triangles ijm, ijo is flippable iff its f(i,j|m,o) literal is TRUE in alpha.
Any literal needed but absent from alpha raises Missing (the value is then not determined by alpha)."""
from fractions import Fraction as F
from functools import lru_cache

class Missing(Exception): pass

@lru_cache(None)
def triangulations(k):
    """all triangulations of the convex polygon 0..k-1, each a tuple of triangles (sorted index triples)"""
    def rec(i, j):
        if j - i < 2: return [()]
        out = []
        for m in range(i + 1, j):
            for A in rec(i, m):
                for Bt in rec(m, j): out.append(A + Bt + ((i, m, j),))
        return out
    return tuple(rec(0, k - 1))

def lit(alpha, v):
    if v in alpha: return True
    if -v in alpha: return False
    raise Missing(v)

def prepare(W):
    """per triangulation T of the window cycle: None if T uses a pair that is never valid here; else
    (dv variables that must be TRUE, f variables of its s diagonals)"""
    cy = W['cy']; k = len(cy); s = W['s']
    assert k == s + 3
    side = {frozenset((cy[i], cy[(i + 1) % k])) for i in range(k)}
    out = []
    for T in triangulations(k):
        diag = {}
        for t in T:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])):
                if (b - a) % k in (1, k - 1): continue
                diag.setdefault((a, b), []).append(t[0] + t[1] + t[2] - a - b)
        if len(diag) != s or any(len(m) != 2 for m in diag.values()): raise AssertionError('bad triangulation')
        need = []; never = False
        for a, b in diag:
            p = frozenset((cy[a], cy[b]))
            if p in side or p in W['fixed']: continue
            if p not in W['dv']: never = True; break      # not a candidate diagonal of this window (path leaves it)
            need.append(W['dv'][p])
        if never: out.append(None); continue
        fv = [W['f'][(frozenset((cy[a], cy[b])), frozenset((cy[m[0]], cy[m[1]])))] for (a, b), m in diag.items()]
        out.append((need, fv))
    return out

def window_value(W, alpha):
    if '_pre' not in W: W['_pre'] = prepare(W)
    s = W['s']; tot = 0
    for P in W['_pre']:
        if P is None: continue
        need, fv = P
        if not all(lit(alpha, v) for v in need): continue
        fl = sum(lit(alpha, v) for v in fv)
        tot += 2 ** fl if W['w'] > 0 else 2 ** (s - fl)
    if tot == 0: raise AssertionError('no triangulation')
    return W['w'] * F(2 ** (s - W['nR']) if W['w'] > 0 else 2 ** W['nR'], tot)

def value(meta, alpha):
    return sum((window_value(W, alpha) for W in meta['windows']), F(0))
