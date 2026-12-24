#!/bin/sh
# Proof logs for what c = 300/11 (b = 10/11) needs beyond tables 4 to 6: the 62 decisive blocks (blocks_62.tsv) and
# the 928 decisive 7-edge rows (rows_928.tsv). Each item is enumerated, refuted by CaDiCaL with an LRAT proof, and
# checked (values from alpha alone, regenerated CNF, lrat-check). Then every M is compared with the published value
# (data/blocks_s2e_b1011.tsv and s2e/s2e_tab7.tsv of this release).
# usage: CADICAL=.../cadical LRAT_CHECK=.../lrat-check sh run_all.sh OUT [procs]     LIMIT=k: k blocks and k rows only.
set -e
here=$(cd "$(dirname "$0")" && pwd); rel=$(cd "$here/../.." && pwd); out=${1:?usage: sh run_all.sh OUT [procs]}; P=${2:-4}; mkdir -p "$out"
${PY:-python3} - "$here" "$out" <<'PY'
import sys, os
here, out = sys.argv[1:]
J = []
for l in open(f'{here}/blocks_62.tsv'):
    if l.strip() and not l.startswith('#'): J.append(('B%03d' % len(J), l.split('\t')[0], 'block'))
n = len(J)
for l in open(f'{here}/rows_928.tsv'):
    if l.strip() and not l.startswith('#'): J.append(('T%03d' % (len(J) - n), l.split('\t')[0], 'single'))
lim = int(os.environ.get('LIMIT', 0))
if lim: J = [j for j in J if j[2] == 'block'][-lim:] + [j for j in J if j[2] == 'single'][:lim]
open(f'{out}/jobs.tsv', 'w').write(''.join('\t'.join(j) + '\n' for j in J))
PY
GZIP_SETS=1 ${PY:-python3} "$here/runlogs.py" "$out/jobs.tsv" "$out" "$out/results.tsv" "$P"
${PY:-python3} - "$rel" "$out" <<'PY'
import sys, os
from fractions import Fraction as F
rel, out = sys.argv[1:]
pub = {}
for l in open(f'{rel}/data/blocks_s2e_b1011.tsv'):
    if l.strip() and not l.startswith('#'): f = l.split('\t'); pub[(f[0], 'block')] = F(f[3])
for l in open(f'{rel}/s2e/s2e_tab7.tsv'):
    if l.strip() and not l.startswith('#'): f = l.split('\t'); pub[(f[0], 'single')] = F(f[4])
R = [l.rstrip('\n').split('\t') for l in open(f'{out}/results.tsv') if not l.startswith('#')]
ok = sum(r[3] == 'OK' for r in R); eq = sum(r[3] == 'OK' and F(r[4]) == pub[(r[1], r[2])] for r in R)
print(f'items {len(R)}  checked OK {ok}  M equal to published {eq}')
N = 2 * int(os.environ['LIMIT']) if os.environ.get('LIMIT') else 990
print('ALL CHECKED' if ok == eq == len(R) == N else 'NOT ALL CHECKED')
PY
