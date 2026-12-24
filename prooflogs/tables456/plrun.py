"""Proof-log driver for the S2E tables 4-6 (single-window rows): for each key, cert -> check -> delete the proof.
Keeps OUT/<hash>.sets.gz and .model.gz (OUT = env PL_OUT, default ./out).  Resumable; NPROC processes (default 3).
usage: plrun.py keys.txt results.tsv"""
import sys, os, time
from fractions import Fraction as F
from multiprocessing import Pool
import plcert
OUT = os.environ.get('PL_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
def job(key):
    t0 = time.time()
    try:
        c = plcert.cert(key, 'single', OUT); b = c['base']; t1 = time.time()
        ok, msg = plcert.check(key, 'single', b + '.sets.gz', b + '.model.gz', b + '.drup', c['M'])
        os.unlink(b + '.drup')
        return key, c['M'], c['models'], ok, msg, t1 - t0, time.time() - t1
    except Exception as e:
        return key, None, 0, False, 'ERROR ' + repr(e), time.time() - t0, 0
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    keys = [l.split('\t')[0].strip() for l in open(sys.argv[1]) if l.strip()]; out = sys.argv[2]
    done = set(l.split('\t')[0] for l in open(out) if not l.startswith('#')) if os.path.exists(out) else set()
    if not os.path.exists(out): open(out, 'w').write('#key\tM\tmodels\tcheck\tdetail\tcert_s\tcheck_s\n')
    with open(out, 'a') as o, Pool(int(os.environ.get("NPROC","3"))) as p:
        for key, M, nm, ok, msg, a, b in p.imap_unordered(job, [k for k in keys if k not in done], chunksize=4):
            o.write(f"{key}\t{M}\t{nm}\t{'PASS' if ok else 'FAIL'}\t{msg}\t{a:.1f}\t{b:.1f}\n"); o.flush()
