"""Cross-check: run this folder's evaluator (pleval.py) and RUP checker on the certificate files of the other
pipeline (format: ../decisive/samples/README.md; its scripts are not used).  Per item: every recorded value = the
value from alpha alone and <= M, max = M; the argmax model satisfies that F(K) and has value M; that F(K) + all
blocking clauses is refuted by a fresh DRUP proof
(pysat CaDiCaL 1.5.3) that rupcheck verifies.   usage: crosscheck.py ../decisive/samples/cN ..."""
import sys, gzip, os, subprocess, tempfile, time, ctypes
from fractions import Fraction as F
from pysat.solvers import Cadical153
import pleval
HERE = os.path.dirname(os.path.abspath(__file__))
def parse(cnfgz):
    W = {}; cl = []; nv = 0; key = mode = None
    for l in gzip.open(cnfgz, 'rt'):
        if l.startswith('c '):
            x = l.split()
            if x[1] == 's2e-cert': d = dict(t.split('=', 1) for t in x[2:]); key, mode = d['key'], d['mode']
            elif x[1] == 'W':
                d = dict(t.split('=') for t in x[3:]); W[int(x[2])] = dict(cy=list(range(int(d['m']))), s=int(d['s']), w=F(d['w']), nR=int(d['er']), fixed=set(), dv={}, f={})
            elif x[1] == 'D':
                for t in x[3:]: p, v = t.split(':'); i, j = map(int, p.split(',')); W[int(x[2])]['dv'][frozenset((i, j))] = int(v)
            elif x[1] == 'F':
                for t in x[3:]: p, v = t.split(':'); i, k, a, o = map(int, p.split(',')); W[int(x[2])]['f'][(frozenset((i, k)), frozenset((a, o)))] = int(v)
        elif l.startswith('p '): nv = int(l.split()[2])
        elif l.strip():
            c = [int(t) for t in l.split()]; assert c[-1] == 0; cl.append(c[:-1])
    for w in W.values(): assert w['w'] == 1 + F(10, 11) * (3 - w['s'])
    return key, mode, nv, cl, dict(windows=[W[t] for t in sorted(W)])
def run(base):
    t0 = time.time(); key, mode, nv, cl, meta = parse(base + '.cnf.gz')
    L = list(gzip.open(base + '.sets.gz', 'rt')); h = dict(t.split('=', 1) for t in L[0][1:].split()); M = F(h['M'])
    Bs = []; mx = None
    for i, l in enumerate(L[1:]):
        v, a = l.rstrip('\n').split('\t'); A = [int(t) for t in a.split()]
        try: e = pleval.value(meta, set(A))
        except pleval.Missing as ex: return key, f'FAIL line {i}: literal {ex} missing'
        if e != F(v): return key, f'FAIL line {i}: recorded {v} != evaluated {e}'
        if e > M: return key, f'FAIL line {i}: {e} > M'
        mx = e if mx is None or e > mx else mx; Bs.append([-t for t in A])
    if mx != M: return key, f'FAIL max {mx} != M {M}'
    mdl = set(int(t) for t in gzip.open(base + '.model.gz', 'rt').read().split() if t != '0')
    if not all(any(l in mdl for l in c) for c in cl): return key, 'FAIL model does not satisfy F(K)'
    if pleval.value(meta, mdl) != M: return key, 'FAIL model value != M'
    s = Cadical153(bootstrap_with=cl + Bs, with_proof=True)
    if s.solve(): return key, 'FAIL F(K) + blocking clauses is SATISFIABLE'
    ctypes.CDLL(None).fflush(None)   # python-sat reads the proof file without flushing it
    fd, pf = tempfile.mkstemp(suffix='.drup'); os.close(fd); open(pf, 'w').write('\n'.join(s.get_proof()) + '\n'); s.delete()
    fd, cf = tempfile.mkstemp(suffix='.cnf'); os.close(fd)
    with open(cf, 'w') as o:
        o.write(f'p cnf {nv} {len(cl) + len(Bs)}\n')
        for c in cl + Bs: o.write(' '.join(map(str, c)) + ' 0\n')
    r = subprocess.run([os.environ.get('RUPCHECK') or os.path.join(HERE, 'rupcheck'), cf, pf], capture_output=True, text=True); os.unlink(cf); os.unlink(pf)
    if r.returncode: return key, 'FAIL proof: ' + r.stdout.strip()
    return key, f'PASS {mode} M={M} models={len(L)-1} windows={len(meta["windows"])} ; {r.stdout.strip()} ; {time.time()-t0:.1f}s'
if __name__ == '__main__':
    for b in sys.argv[1:]: k, m = run(b); print(f'{os.path.basename(b)}\t{k}\t{m}', flush=True)
