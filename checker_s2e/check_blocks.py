"""Recompute S2E block maxima with s2e_aot.block_max, smallest blocks first (or a given key list), and compare with
column 4 of a block file. usage: python3 -I check_blocks.py BLOCKS.tsv NPROC OUT.tsv [KEYS.txt] [MAXEDGES]"""
import sys, os, importlib.util
from fractions import Fraction as F
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)) + '/'
A = None
def work(key):
    global A
    if A is None:
        sp = importlib.util.spec_from_file_location('s2e_aot', H + 's2e_aot.py'); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
    r = A.block_max(key); return key, r['M'], r['patterns'], r['secs']
if __name__ == '__main__':
    fn, npr, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    rows = {f[0]: (int(f[1]), F(f[3])) for f in (l.rstrip('\n').split('\t') for l in open(fn) if l.strip() and not l.startswith('#'))}
    keys = [l.split()[0] for l in open(sys.argv[4]) if l.strip()] if len(sys.argv) > 4 and sys.argv[4] != '-' else sorted(rows, key=lambda k: (rows[k][0], k))
    if len(sys.argv) > 5: keys = [k for k in keys if rows[k][0] <= int(sys.argv[5])]
    done = set()
    if os.path.exists(out): done = {l.split('\t')[0] for l in open(out) if not l.startswith('#')}
    keys = [k for k in keys if k not in done]
    with Pool(npr) as p, open(out, 'a') as f:
        for key, M, n, s in p.imap(work, keys):
            ok = 'OK' if M == rows[key][1] else 'MISMATCH'
            f.write(f'{key}\t{rows[key][0]}\t{M}\t{rows[key][1]}\t{ok}\t{n}\t{s:.1f}\n'); f.flush()
