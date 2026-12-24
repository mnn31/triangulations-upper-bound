"""Counts for a results file of plrun.py: rows done, checked (PASS), failed, and M against the published tables
../../s2e/s2e_tab4.tsv, s2e_tab5.tsv, s2e_tab6.tsv (column S2E_max_exact).   usage: summary.py results.tsv"""
import os, sys
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
pub = {}
for t in (4, 5, 6):
    for l in open(os.path.join(here, '..', '..', 's2e', f's2e_tab{t}.tsv')):
        if l.strip() and not l.startswith('#'): x = l.split('\t'); pub[x[0]] = F(x[4])
n = p = f = eq = 0; fails = []
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip(): continue
    x = l.split('\t'); n += 1
    if x[3] != 'PASS': f += 1; fails.append(x[0] + ' ' + x[4]); continue
    p += 1; eq += F(x[1]) == pub[x[0]]
print(f"rows {n}; checked PASS {p}; FAIL {f}; M equal to the published table {eq}")
for s in fails[:10]: print("  FAIL", s)
N = int(os.environ['LIMIT']) if os.environ.get('LIMIT') else len(pub)          # LIMIT: a test run on the first rows
print('ALL CHECKED' if n == p == eq == N else 'NOT ALL CHECKED')
