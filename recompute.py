#!/usr/bin/env python3
"""recompute.py: recompute the certificate's inputs from scratch and compare them with the shipped files.

Block maxima M(K) (data/blocks_*.tsv):
  python3 recompute.py blocks data/blocks_b1011.tsv 10 11 --sample 20 [--seed S] [--ref] [--procs P]
  python3 recompute.py blocks data/blocks_b1.tsv 1 1 --all [--ref] [--procs P]
  Default solver: blocks/j3fast.py. With --ref: blocks/j3.py (slower first program). With --checker:
  checker/j3mine.py, the separately written checker (its own CNF, full enumeration of joint patterns).
  A row passes when the recomputed M(K) equals the shipped M_exact as an exact rational.

Support tables (data/tab4_canon.tsv, supp5_canon.tsv, supp6_canon.tsv):
  python3 recompute.py tables --sample 50 [--seed S] [--procs P]
  python3 recompute.py tables --all [--procs P]
  <= 4 edges: minsupp.solve enumerates every valid-diagonal pattern; min and max must equal the table.
  5-6 edges: q1.maxsupp (maximum over maximal patterns); it must equal the table's upper bound.
  (The lower-bound column for 5-6 edges is never used: those windows have negative weight for b >= 1/2.)

Exit status 0 only if every recomputed row matches.
"""
import sys, os, random, time
from fractions import Fraction
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'blocks'))


def opt(name, default=None, cast=str):
    if name in sys.argv:
        return cast(sys.argv[sys.argv.index(name) + 1])
    return default


def pick(rows):
    if '--all' in sys.argv:
        return rows, None
    n = opt('--sample', None, int)
    if n is None:
        raise SystemExit('give --sample N or --all')
    seed = opt('--seed', random.SystemRandom().randrange(10**9), int)
    rng = random.Random(seed)
    return rng.sample(rows, min(n, len(rows))), seed


def block_job(args):
    key, b, ref = args
    t0 = time.time()
    if ref == 'checker':
        import importlib.util
        sp = importlib.util.spec_from_file_location('j3mine', os.path.join(HERE, 'checker', 'j3mine.py'))
        jm = importlib.util.module_from_spec(sp); sp.loader.exec_module(jm)
        M = jm.run(key, b, 10**7)[0]
    elif ref:
        import j3
        M = j3.j3(key, b, verbose=False)[0]
    else:
        import j3fast
        M = j3fast.certify(key, b, procs=1, verbose=False)['M']
    return key, M, time.time() - t0


def table_job(args):
    key, k, mn, mx = args
    import q1, minsupp
    t0 = time.time()
    if k <= 4:
        S, lab = q1.to_U(key)
        sup = minsupp.solve(S, lab)[0]
        got = (min(sup), max(sup)) if sup else (None, None)
        ok = got == (mn, mx)
    else:
        got = (None, q1.maxsupp(key)[3])
        ok = got[1] == mx
    return key, k, (mn, mx), got, ok, time.time() - t0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    procs = opt('--procs', os.cpu_count() or 4, int)
    if mode == 'blocks':
        fn = sys.argv[2]; b = Fraction(int(sys.argv[3]), int(sys.argv[4])); ref = 'checker' if '--checker' in sys.argv else ('--ref' in sys.argv)
        rows = [l.rstrip('\n').split('\t') for l in open(fn) if l.strip() and not l.startswith('#')]
        want = {r[0]: Fraction(r[3]) for r in rows}
        sel, seed = pick([r[0] for r in rows])
        print(f'# blocks: {fn}, b = {b}, solver {"checker/j3mine.py" if ref == 'checker' else ("j3.py" if ref else "j3fast.py")}, {len(sel)} of {len(rows)} rows'
              + (f', seed {seed}' if seed is not None else ''), flush=True)
        jobs = [(k, b, ref) for k in sel]
        check = lambda r: r[1] == want[r[0]]
        fmt = lambda r: f'{"OK  " if check(r) else "FAIL"}\t{r[0]}\tM = {r[1]} = {float(r[1]):.9f}\t{r[2]:.0f}s'
        job = block_job
    elif mode == 'tables':
        rows = []
        for f in ('data/tab4_canon.tsv', 'data/supp5_canon.tsv', 'data/supp6_canon.tsv'):
            for l in open(os.path.join(HERE, f)):
                if not l.strip() or l.startswith('#'): continue
                key, mn, mx = l.split()
                k = sum(ch in 'RN' for ch in key)
                rows.append((key, k, int(mn), int(mx)))
        sel, seed = pick(rows)
        print(f'# tables: {len(sel)} of {len(rows)} rows' + (f', seed {seed}' if seed is not None else ''), flush=True)
        jobs = sel
        check = lambda r: r[4]
        fmt = lambda r: f'{"OK  " if r[4] else "FAIL"}\t{r[0]}\tedges {r[1]}\ttable (min,max) {r[2]}\trecomputed {r[3]}\t{r[5]:.1f}s'
        job = table_job
    else:
        raise SystemExit(__doc__)
    t0 = time.time(); bad = 0; n = 0
    with Pool(procs) as pool:
        for r in pool.imap_unordered(job, jobs):
            n += 1; ok = check(r); bad += (not ok)
            print(fmt(r), flush=True)
    print(f'# {n} rows recomputed, {bad} mismatches, {time.time() - t0:.0f}s wall on {procs} processes')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
