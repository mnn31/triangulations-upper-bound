"""UNTRUSTED enumerator + proof producer, and the CHECK driver.
cert(key, mode, outdir): enumerate every model class of F(K) with blocking clauses on alpha (all dv literals of all
windows, plus the f literal of every quadrilateral whose 5 segments are valid in the model), record (value, alpha)
per model in KEY.sets.gz, store the argmax model, then refute F(K) + {B_i} afresh with pysat's CaDiCaL 1.5.3 writing
a DRUP proof.  check(key, mode, sets, model, proof, M): the trusted check (see CHECK.md)."""
import sys, os, gzip, time, hashlib, subprocess, tempfile, ctypes
from fractions import Fraction as F
from pysat.solvers import Cadical153
import plgen, pleval
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'checker2_s2e'))
import mks2e
HERE = os.path.dirname(os.path.abspath(__file__))

def fname(key): return hashlib.sha256(key.encode()).hexdigest()[:16]

def alpha_of(meta, pos):
    """pos: set of true variables.  Untrusted: the evaluator re-derives what it needs and fails if absent."""
    A = set()
    for v in meta['proj']: A.add(v if v in pos else -v)
    for W in meta['windows']:
        cy = W['cy']; k = len(cy); side = {frozenset((cy[i], cy[(i + 1) % k])) for i in range(k)}
        def ok(p): return p in side or p in W['fixed'] or (p in W['dv'] and W['dv'][p] in pos)
        for (ij, mo), v in W['f'].items():
            i, j = tuple(ij); m, o = tuple(mo)
            if ok(ij) and all(ok(frozenset(e)) for e in ((i, m), (m, j), (i, o), (o, j))): A.add(v if v in pos else -v)
    return A

def enum_value(meta, pos):
    """untrusted value, computed the old way (mks2e.wsum, flips read through Lemma 2)"""
    tot = F(0)
    for W in meta['windows']:
        ok = set(W['fixed']) | {p for p, v in W['dv'].items() if v in pos}
        s, w, nR = W['s'], W['w'], W['nR']
        tot += w * F(2 ** (s - nR), mks2e.wsum(W['cy'], ok, (2, 1))) if w > 0 else w * F(2 ** nR, mks2e.wsum(W['cy'], ok, (1, 2)))
    return tot

def cert(key, mode, outdir):
    t0 = time.time(); nv, cl, meta = plgen.gen(key, mode); base = os.path.join(outdir, fname(key))
    sol = Cadical153(bootstrap_with=cl); rows = []; best = None
    while sol.solve():
        m = sol.get_model(); pos = set(l for l in m if l > 0); A = alpha_of(meta, pos); v = enum_value(meta, pos)
        rows.append((v, sorted(A, key=abs)))
        if best is None or v > best[0]: best = (v, m)
        sol.add_clause([-l for l in A])
    sol.delete(); t1 = time.time()
    with gzip.open(base + '.sets.gz', 'wt') as o:
        o.write(f"c key {key}\nc mode {mode}\nc models {len(rows)}\n")
        for v, A in rows: o.write(f"{v} " + ' '.join(map(str, A)) + ' 0\n')
    with gzip.open(base + '.model.gz', 'wt') as o: o.write(' '.join(map(str, best[1])) + ' 0\n')
    s2 = Cadical153(bootstrap_with=cl + [[-l for l in A] for _, A in rows], with_proof=True)
    assert s2.solve() is False
    ctypes.CDLL(None).fflush(None)   # python-sat reads the proof file without flushing it; the last lemmas could be missing
    with open(base + '.drup', 'w') as o:
        for line in s2.get_proof(): o.write(line + '\n')
    s2.delete()
    return dict(M=best[0], models=len(rows), t_enum=t1 - t0, t_proof=time.time() - t1, base=base)

def check(key, mode, sets, model, proof, M):
    """TRUSTED.  1 regenerate F(K); 2 every recorded value equals the evaluator's value from alpha alone, and is <= M;
    3 F(K) + {B_i} (built here from the alphas) is refuted by the DRUP proof (rupcheck); 4 the argmax model satisfies
    F(K) and has value M.  Returns (ok, message)."""
    nv, cl, meta = plgen.gen(key, mode)
    lines = [l for l in gzip.open(sets, 'rt') if not l.startswith('c')]
    Bs = []; mx = None
    for i, l in enumerate(lines):
        x = l.split(); v = F(x[0]); A = [int(t) for t in x[1:-1]]
        if x[-1] != '0': return False, f'line {i}: malformed'
        try: e = pleval.value(meta, set(A))
        except pleval.Missing as ex: return False, f'line {i}: literal {ex} needed but absent from alpha'
        if e != v: return False, f'line {i}: recorded value {v} != evaluated {e}'
        if e > M: return False, f'line {i}: value {e} > claimed M {M}'
        mx = e if mx is None or e > mx else mx
        Bs.append([-a for a in A])
    mdl = [int(t) for t in gzip.open(model, 'rt').read().split()[:-1]]; pos = set(l for l in mdl if l > 0)
    if sorted(abs(l) for l in mdl) != list(range(1, len(mdl) + 1)) or len(mdl) < nv: return False, 'argmax model not a full assignment'
    S = set(mdl)
    if not all(any(l in S for l in c) for c in cl): return False, 'argmax model does not satisfy F(K)'
    if pleval.value(meta, S) != M: return False, f'argmax model value {pleval.value(meta, S)} != M'
    fd, cnf = tempfile.mkstemp(suffix='.cnf'); os.close(fd)
    with open(cnf, 'w') as o:
        o.write(f"p cnf {nv} {len(cl) + len(Bs)}\n")
        for c in cl + Bs: o.write(' '.join(map(str, c)) + ' 0\n')
    r = subprocess.run([os.environ.get('RUPCHECK') or os.path.join(HERE, 'rupcheck'), cnf, proof], capture_output=True, text=True); os.unlink(cnf)
    if r.returncode != 0: return False, 'proof: ' + r.stdout.strip()
    return True, f'OK models {len(lines)} max {mx} ; ' + r.stdout.strip()
