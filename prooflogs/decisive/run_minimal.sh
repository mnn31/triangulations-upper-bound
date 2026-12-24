#!/bin/sh
# Certify c = 300/11 at b = 10/11 from the minimal set: tables 4 to 6 in full, s2e/s2e_tab7.tsv cut to the 928 rows
# of rows_928.tsv, and only the 62 blocks of blocks_62.tsv (Phi_K recomputed for the cut table).
# Works on a temporary copy of this release; nothing here is changed.   usage: sh run_minimal.sh
set -e
here=$(cd "$(dirname "$0")" && pwd); rel=$(cd "$here/../.." && pwd); d=$(mktemp -d); cp -r "$rel"/. "$d"; cd "$d"
${PY:-python3} - "$here" <<'PY'
import sys
need = {l.split('\t')[0] for l in open(sys.argv[1] + '/rows_928.tsv') if l.strip() and not l.startswith('#')}
L = open('s2e/s2e_tab7.tsv').read().split('\n')
open('s2e/s2e_tab7.tsv', 'w').write('\n'.join(l for l in L if l.startswith('#') or not l or l.split('\t')[0] in need))
PY
${CXX:-g++} -O3 -std=c++17 -DSM=7 -o bb_s2e bb_s2e.cpp -pthread
cp "$here/blocks_62.tsv" blocks_62.tsv
${PY:-python3} certify_s2e.py blocks_62.tsv 300 11 ./bb_s2e 10/11
cd /; rm -rf "$d"
