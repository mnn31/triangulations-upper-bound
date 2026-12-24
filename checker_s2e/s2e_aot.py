"""Own S2E maxima over abstract order types (b = 10/11 by default), written separately from the certificate's S2E programs.
CNF and window holes: j3mine.py (in this folder, or ../cert_audit/) (check_q1_maxsupp.Model: 3-term GP + acyclic, own window and diagonal
tests). Objective: S2E term w x^{e(t_v)} / sum_t x^{e(t)}, x = 1/2 (w > 0) or 2 (w < 0), where for an abstract order
type e(t) counts diagonals d = xy of t whose apex pair wq is NOT a valid diagonal (flip identity; for real points this
is non-convexity of xwyq). Every distinct pattern of the relevant diagonal variables is enumerated (no monotonicity).
e(t_v) is computed from the pattern and checked against the number of R labels.
usage: python3 -I s2e_aot.py window KEY [b]    (single whole-tree window: max and min of the term, max share)
       python3 -I s2e_aot.py block KEY [b]     (exact S2E block maximum M_S2E(K))"""
import sys, os, time, importlib.util
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)) + '/'
J3 = H + 'j3mine.py' if os.path.exists(H + 'j3mine.py') else H + '../cert_audit/j3mine.py'
sp = importlib.util.spec_from_file_location('j3', J3); j3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(j3)
q = j3.q
from pysat.solvers import Solver

def wcount(m, V, lam):
    """sum over triangulations t of the m-gon (vertices 0..m-1 in order) using valid diagonals V of lam^e_V(t)"""
    def ok(i, j):
        if i > j: i, j = j, i
        return j == i + 1 or (i == 0 and j == m - 1) or (i, j) in V
    G = {}
    def g(i, j, o):     # sub-polygon i..j closed by chord ij; the triangle on the other side of ij has apex o
        if j == i + 1: return F(1)
        k = (i, j, o)
        if k in G: return G[k]
        s = F(0)
        for a in range(i + 1, j):
            if ok(i, a) and ok(a, j):
                f = g(i, a, j) * g(a, j, i)
                if not ok(o, a): f *= lam          # apex pair (o, a) not valid: ij rigid
                s += f
        G[k] = s; return s
    return sum((g(0, a, m - 1) * g(a, m - 1, 0) for a in range(1, m - 1) if ok(0, a) and ok(a, m - 1)), F(0))

def build(key):
    nodes, roots, npts = j3.tree(key)
    M = q.Model(npts); M.axioms()
    M.force(1, 2, 3, True); M.force(0, 1, 2, True); M.force(0, 2, 3, True); M.force(0, 3, 1, True)
    for n in nodes:
        x, y, qq, w = n['x'], n['y'], n['q'], n['w']
        M.force(x, y, qq, False); M.force(0, x, qq, True); M.force(0, qq, y, True)
        l1, l2 = M.lit(w, qq, x), M.lit(w, qq, y)
        if n['lab'] == 'R': M.cl += [[-l1, l2], [l1, -l2]]
        else: M.cl += [[l1, l2], [-l1, -l2]]
    return nodes, roots, M

def window_data(nodes, roots, M, U, b):
    s = len(U); w = 1 + b * (3 - s)
    poly = j3.hole(nodes, roots, U); pos = {v: i for i, v in enumerate(poly)}
    dv = j3.diag_vars(M, poly)
    pairs = [tuple(sorted((pos[nodes[k]['w']], pos[nodes[k]['q']]))) for k in U]   # apex pairs of t_v's diagonals
    nR = sum(1 for k in U if nodes[k]['lab'] == 'R')
    return dict(U=U, w=w, m=len(poly), dv=dv, pairs=pairs, nR=nR, allR=(nR == s))

def term(wd, V):
    w, m = wd['w'], wd['m']
    ev = sum(1 for pr in wd['pairs'] if pr not in V)
    assert ev == wd['nR'], ('e(t_v) from pattern differs from the R count', ev, wd['nR'])
    if len(wd['U']) == 0: return w, F(1), 1
    lam = F(1, 2) if w > 0 else F(2)
    Z = wcount(m, V, lam); share = lam ** ev / Z
    return w * share, share, q.support(m, V)

def enum(M, wds, f):
    Z = sorted({z for wd in wds for z in wd['dv'].values()})
    S = Solver(name='cd15', bootstrap_with=M.cl); n = 0
    while S.solve():
        mod = set(S.get_model()); n += 1
        f([{d for d, z in wd['dv'].items() if z in mod} for wd in wds])
        if not Z: break
        S.add_clause([(-z if z in mod else z) for z in Z])
    S.delete(); return n

def window_ext(key, b=F(10, 11)):
    t0 = time.time(); nodes, roots, M = build(key)
    wd = window_data(nodes, roots, M, frozenset(range(len(nodes))), b)
    R = dict(mx=None, mn=None, shmax=None, smin=None, smax=None)
    def f(Vs):
        t, sh, sp = term(wd, Vs[0])
        R['mx'] = t if R['mx'] is None else max(R['mx'], t); R['mn'] = t if R['mn'] is None else min(R['mn'], t)
        R['shmax'] = sh if R['shmax'] is None else max(R['shmax'], sh)
        R['smin'] = sp if R['smin'] is None else min(R['smin'], sp); R['smax'] = sp if R['smax'] is None else max(R['smax'], sp)
    n = enum(M, [wd], f)
    return dict(key=key, edges=len(nodes), e_v=wd['nR'], w=wd['w'], **R, patterns=n, secs=time.time() - t0)

def block_max(key, b=F(10, 11)):
    t0 = time.time(); nodes, roots, M = build(key)
    wds = [window_data(nodes, roots, M, U, b) for U in j3.windows(nodes) if 1 + b * (3 - len(U)) != 0]
    best = [None]
    def f(Vs):
        v = sum((term(wd, V)[0] for wd, V in zip(wds, Vs)), F(0))
        if best[0] is None or v > best[0]: best[0] = v
    n = enum(M, wds, f)
    return dict(key=key, M=best[0], windows=len(wds), patterns=n, secs=time.time() - t0)

if __name__ == '__main__':
    mode, key = sys.argv[1], sys.argv[2]; b = F(sys.argv[3]) if len(sys.argv) > 3 else F(10, 11)
    if mode == 'window':
        r = window_ext(key, b)
        print(f"{key}\tedges={r['edges']}\te_v={r['e_v']}\tw={r['w']}\tmax={r['mx']}\tmaxshare={r['shmax']}\tmin={r['mn']}\tminsupp={r['smin']}\tmaxsupp={r['smax']}\tpatterns={r['patterns']}\t{r['secs']:.1f}s", flush=True)
    else:
        r = block_max(key, b)
        print(f"{key}\tM={r['M']}\t{float(r['M']):.12f}\twindows={r['windows']}\tpatterns={r['patterns']}\t{r['secs']:.1f}s", flush=True)
