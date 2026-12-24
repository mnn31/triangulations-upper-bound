#!/bin/sh
# Proof logs for all 12,600 rows of tables 4 to 6 (s2e/s2e_tab4.tsv, s2e_tab5.tsv, s2e_tab6.tsv).
# usage: sh run_all.sh OUT [procs]      LIMIT=k: only the first k rows (a test run).
# Builds the RUP checker, then per row: enumerate, refute with a DRUP proof, check, delete the proof.
# The last line printed is ALL CHECKED when every row passes and every M equals the published table.
set -e
here=$(cd "$(dirname "$0")" && pwd); out=${1:?usage: sh run_all.sh OUT [procs]}; P=${2:-4}; mkdir -p "$out"
${CXX:-g++} -O2 -std=c++17 -o "$out/rupcheck" "$here/rupcheck.cpp"
for t in 4 5 6; do grep -v '^#' "$here/../../s2e/s2e_tab$t.tsv" | cut -f1 | grep .; done > "$out/keys.txt"
if [ -n "$LIMIT" ]; then head -n "$LIMIT" "$out/keys.txt" > "$out/k" && mv "$out/k" "$out/keys.txt"; fi
RUPCHECK="$out/rupcheck" PL_OUT="$out/models" NPROC=$P ${PY:-python3} "$here/plrun.py" "$out/keys.txt" "$out/results.tsv"
${PY:-python3} "$here/summary.py" "$out/results.tsv"
