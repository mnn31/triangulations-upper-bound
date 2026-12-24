"""Compare an S2E window table (the table format of s2e/) with my s2e_aot.window_ext on all rows or a seeded random sample.
usage: python3 -I check_tables.py TABLE.tsv NSAMPLE(0 = all) SEED NPROC OUT.tsv"""
import sys, os, random, importlib.util
from fractions import Fraction as F
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)) + '/'
def load():
    sp = importlib.util.spec_from_file_location('s2e_aot', H + 's2e_aot.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A = None
def work(row):
    global A
    if A is None: A = load()
    r = A.window_ext(row[0])
    got = (str(r['mx']), str(r['mn']), str(r['smin']), str(r['smax']), str(r['patterns']))
    want = (row[4], row[7], row[8], row[9], row[10])
    eq = [F(got[0]) == F(want[0]), F(got[1]) == F(want[1]), got[2] == want[2], got[3] == want[3], got[4] == want[4]]
    return row[0], got, want, eq, r['secs']
if __name__ == '__main__':
    fn, ns, seed, npr, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    rows = [l.rstrip('\n').split('\t') for l in open(fn) if l.strip() and not l.startswith('#')]
    if ns: random.seed(seed); rows = random.sample(rows, ns)
    with Pool(npr) as p, open(out, 'w') as f:
        f.write('#key\tmax mine/theirs\tmin mine/theirs\tminsupp\tmaxsupp\tpatterns\tequal(max,min,minsupp,maxsupp,patterns)\tsecs\n')
        bad = [0] * 5; n = 0
        for key, got, want, eq, s in p.imap_unordered(work, rows):
            n += 1; bad = [b + (not e) for b, e in zip(bad, eq)]
            f.write('\t'.join([key] + [f'{g}/{w}' if g != w else g for g, w in zip(got, want)] + [''.join('1' if e else '0' for e in eq), f'{s:.1f}']) + '\n')
    print(f'{fn}: rows {n}; mismatches max {bad[0]} min {bad[1]} minsupp {bad[2]} maxsupp {bad[3]} patterns {bad[4]}')
