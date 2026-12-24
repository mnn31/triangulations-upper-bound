"""Recompute values of this folder's tables with mks2e.py (own model: 3-term Grassmann-Pluecker relations plus 4-point
acyclicity, every pattern enumerated) and compare them, as exact rationals, with the shipped values.
usage: python3 recompute2.py windows|tab7|blocks (--sample N [--seed S] | --all | --key KEY) [--procs P]
  windows: tables/s2e_b1011.tsv (single-window maxima, s <= 6, and 4-edge windows of depth 4), column 5
  tab7:    tables/s2e_tab7.tsv (928 decisive 7-edge windows), column 2
  blocks:  tables/blocks_s2e.tsv (1,002 block maxima M_S2E), column 2
Exit status 0 only if every recomputed row matches."""
import sys, os, random, time
from fractions import Fraction as F
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import relax_eval as r, mks2e
SRC = {'windows': ('tables/s2e_b1011.tsv', 4, 'single'), 'tab7': ('tables/s2e_tab7.tsv', 1, 'single'),
       'blocks': ('tables/blocks_s2e.tsv', 1, 'block')}
def opt(n, d=None, cast=str): return cast(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
def job(a):
    key, mode = a; t0 = time.time()
    M = mks2e.run(r.from_q1(key), F(10, 11), mode, False)[0]
    return key, M, time.time() - t0
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in SRC: raise SystemExit(__doc__)
    fn, col, mode = SRC[sys.argv[1]]
    want = {}
    for l in open(fn):
        if l.startswith('#') or not l.strip(): continue
        x = l.rstrip('\n').split('\t'); want[x[0]] = F(x[col])
    keys = sorted(want); seed = None
    if opt('--key'): sel = [opt('--key')]; assert sel[0] in want, 'key not in the table (use the canonical form shown there)'
    elif '--all' in sys.argv: sel = keys
    elif opt('--sample'):
        seed = opt('--seed', random.SystemRandom().randrange(10**9), int)
        sel = random.Random(seed).sample(keys, min(opt('--sample', cast=int), len(keys)))
    else: raise SystemExit(__doc__)
    procs = opt('--procs', os.cpu_count() or 4, int)
    print(f'# {sys.argv[1]}: {fn}, {len(sel)} of {len(keys)} rows' + (f', seed {seed}' if seed is not None else ''), flush=True)
    bad = 0; t0 = time.time()
    with Pool(procs) as p:
        for key, M, dt in p.imap_unordered(job, [(k, mode) for k in sel]):
            ok = M == want[key]; bad += not ok
            print(f'{"OK  " if ok else "FAIL"}\t{key}\t{M} = {float(M):.12f}\t{dt:.1f}s', flush=True)
    print(f'# {len(sel)} rows recomputed, {bad} mismatches, {time.time() - t0:.0f}s wall on {procs} processes')
    sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
