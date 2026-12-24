"""Recompute every block maximum M(K) in a block file with j3mine.py (own CNF, full joint-pattern
enumeration, no monotonicity) and compare with the file's exact M (column 4).
usage: python3 -I checkblocks.py BLOCKS.tsv P/Q [NPROC]   (rows of the file; b = P/Q)"""
import sys, os, importlib.util
from fractions import Fraction as F
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)) + '/'
s = importlib.util.spec_from_file_location('jm', H + 'j3mine.py'); jm = importlib.util.module_from_spec(s); s.loader.exec_module(jm)
b = F(sys.argv[2])
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
def job(r): return r[0], F(r[3]), jm.run(r[0], b)[0]
if __name__ == '__main__':
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as P:
        bad = 0
        for k, fM, mM in P.imap_unordered(job, rows):
            if fM != mM: bad += 1; print('MISMATCH', k, fM, mM, flush=True)
    print(f'{sys.argv[1]} b={b}: {len(rows)} blocks, mismatches {bad}')
