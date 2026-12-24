"""Q1: proved UPPER bound maxsupp_ub for canonical windows with 5 or 6 edges (<= 10 points).
Search space: all labelled uniform acyclic rank-3 chirotopes satisfying the flip-tree tests of
METHOD.md (a superset of real point sets, the safe direction for an upper bound).
Support is monotone in the set of valid diagonals, so the max is attained at an inclusion-maximal
valid pattern: repeat { take a model, grow its valid set to a maximal one with assumption calls,
record its support, add the clause 'some diagonal outside this set is valid' } until UNSAT.
Keys: canonical form (windows.py: rotation and reflection, '|' between branches).
usage: q1.py out.tsv [kmax]"""
import sys, time, itertools
from multiprocessing import Pool
from pysat.solvers import Cadical153
import minsupp as M


def subtrees(k):
    if k == 0: return ['-']
    out = []
    for lab in 'RN':
        for a in range(k):
            for l in subtrees(a):
                for r in subtrees(k - 1 - a):
                    out.append(lab if (l == '-' and r == '-') else f"{lab}({l},{r})")
    return out


def split2(inner):
    d = 0
    for i, ch in enumerate(inner):
        d += (ch == '(') - (ch == ')')
        if ch == ',' and d == 0: return inner[:i], inner[i + 1:]


def mirror(s):
    if len(s) <= 1: return s
    l, r = split2(s[2:-1])
    return f"{s[0]}({mirror(r)},{mirror(l)})"


def images(a, b, c):
    r = [a, b, c]; o = [[r[k % 3], r[(k + 1) % 3], r[(k + 2) % 3]] for k in range(3)]
    m = [mirror(x) for x in r]
    o += [[m[(3 - k) % 3], m[(5 - k) % 3], m[(4 - k) % 3]] for k in range(3)]
    return o


def canon(a, b, c):
    return min('|'.join(x) for x in images(a, b, c))


def to_U(key):
    """canonical key -> (edge set, labels) in minsupp.py ids."""
    lab = {}
    def go(s, e):
        if s == '-': return
        lab[e] = s[0]
        if len(s) > 1:
            l, r = split2(s[2:-1]); go(l, e + 'L'); go(r, e + 'R')
    for i, br in enumerate(key.split('|')): go(br, str(i))
    return frozenset(lab), lab


def from_U(lab):
    def build(e):
        if e not in lab: return '-'
        l, r = build(e + 'L'), build(e + 'R')
        return lab[e] if (l == '-' and r == '-') else f"{lab[e]}({l},{r})"
    return canon(build('0'), build('1'), build('2'))


def windows_k(k):
    W = set()
    for a in range(k + 1):
        for b in range(k - a + 1):
            c = k - a - b
            for x in subtrees(a):
                for y in subtrees(b):
                    for z in subtrees(c):
                        W.add(canon(x, y, z))
    return W


def class_a(kmax):
    """windows containing K5 or K6 (any rotation/reflection) as a rooted part, plus 1 or 2 edges."""
    out = set()
    for core in ('R(R,R)|R|R', 'R(-,R)|R|R(R,R)'):
        for img in images(*core.split('|')):
            S, lab = to_U('|'.join(img))
            frontier = [dict(lab)]
            out.add(from_U(lab))
            for _ in range(2):
                nf = []
                for L in frontier:
                    slots = [e for e in ['0', '1', '2'] if e not in L] + \
                            [e + s for e in L for s in 'LR' if e + s not in L]
                    for sl in slots:
                        for l in 'RN':
                            L2 = dict(L); L2[sl] = l
                            if len(L2) <= kmax:
                                out.add(from_U(L2)); nf.append(L2)
                frontier = nf
    return out


def maxsupp(key):
    S, lab = to_U(key)
    C, cl, dv, poly, info = M.build_cnf(S, lab)
    k = len(poly)
    sol = Cadical153(bootstrap_with=cl)
    keys = list(dv)
    best = None; nmax = 0
    while sol.solve():
        m = set(sol.get_model())
        D = {d for d in keys if dv[d] in m}
        grown = True
        while grown:
            grown = False
            for d in keys:
                if d in D: continue
                if sol.solve(assumptions=[dv[x] for x in D] + [dv[d]]):
                    m = set(sol.get_model()); D = {x for x in keys if dv[x] in m}; grown = True
                    break
        def valid(i, j):
            if i > j: i, j = j, i
            return (j - i) in (1, k - 1) or (i, j) in D
        sp = M.count_from_valid(k, valid)
        best = sp if best is None else max(best, sp); nmax += 1
        rest = [dv[d] for d in keys if d not in D]
        if not rest: break
        sol.add_clause(rest)
    sol.delete()
    return key, len(S), sum(1 for v in lab.values() if v == 'N'), best, nmax


if __name__ == '__main__':
    out = sys.argv[1]; kmax = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    t0 = time.time()
    A = {w for w in class_a(kmax) if 5 <= len(to_U(w)[0]) <= kmax}
    allw = set()
    if len(sys.argv) > 3 and sys.argv[3] == 'only_a':
        allw = set(A)
    elif len(sys.argv) > 3 and sys.argv[3] == 'only_b':
        allw = {w for w in windows_k(kmax) if sum(1 for ch in w if ch == 'N') <= 2}
    else:
        for k in range(5, kmax + 1): allw |= windows_k(k)
    Bc = {w for w in allw - A if sum(1 for ch in w if ch == 'N') <= 2}
    Cc = allw - A - Bc
    order = [(w, 'a') for w in sorted(A)] + [(w, 'b') for w in sorted(Bc)] + [(w, 'c') for w in sorted(Cc)]
    print(f'windows: a {len(A)}, b {len(Bc)}, c {len(Cc)}', flush=True)
    cls = dict(order)
    with open(out, 'w') as f, Pool(4) as pool:
        f.write('#key\tk\tnN\toccurs\tmaxsupp_ub\tmaximal_patterns\tclass\n')
        for i, (key, k, nN, best, nmax) in enumerate(pool.imap(maxsupp, [w for w, _ in order], chunksize=4)):
            f.write(f'{key}\t{k}\t{nN}\t{1 if best is not None else 0}\t{best if best is not None else "-"}\t{nmax}\t{cls[key]}\n')
            f.flush()
            if i % 500 == 0: print(i, f'{time.time()-t0:.0f}s', flush=True)
    print('done', f'{time.time()-t0:.0f}s')
