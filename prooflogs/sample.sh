#!/bin/sh
# A short sample of both proof-log pipelines (about a minute on 4 cores). usage: sh sample.sh
# Needs python3 with python-sat and a C++ compiler (CXX, default g++). Part 3 also needs CADICAL (CaDiCaL with --lrat)
# and LRAT_CHECK (lrat-check from drat-trim); it is skipped when they are not set.
set -e
here=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
bad() { echo "SAMPLE FAILED: $1"; exit 1; }
echo "1. tables456: the first 40 rows of table 4 (enumerate, DRUP proof, own RUP checker, own evaluator)"
LIMIT=40 sh "$here/tables456/run_all.sh" "$T/t" 4 > "$T/t.txt" 2>&1 || { cat "$T/t.txt"; bad "tables456"; }
tail -n 2 "$T/t.txt"; [ "$(tail -n 1 "$T/t.txt")" = "ALL CHECKED" ] || bad "tables456"
echo "2. cross-check: the tables456 evaluator and RUP checker on 5 sample certificates of the other pipeline"
for c in c0 c1 c2 c5 c7; do
  RUPCHECK="$T/t/rupcheck" ${PY:-python3} "$here/tables456/crosscheck.py" "$here/decisive/samples/$c" > "$T/x.txt" 2>&1 || { cat "$T/x.txt"; bad "cross-check $c"; }
  sed "s|^$here/decisive/samples/||" "$T/x.txt" | cut -c1-150; grep -q "	PASS " "$T/x.txt" || bad "cross-check $c"
done
if [ -n "$CADICAL" ] && [ -n "$LRAT_CHECK" ]; then
  echo "3. decisive: 3 blocks and 3 rows (enumerate, LRAT proof, lrat-check, regenerated CNF, values from alpha)"
  LIMIT=3 sh "$here/decisive/run_all.sh" "$T/d" 4 > "$T/d.txt" 2>&1 || { cat "$T/d.txt"; bad "decisive"; }
  tail -n 2 "$T/d.txt"; [ "$(tail -n 1 "$T/d.txt")" = "ALL CHECKED" ] || bad "decisive"
else echo "3. decisive: skipped (set CADICAL and LRAT_CHECK to run it)"; fi
rm -rf "$T"; echo "SAMPLE PASSED"
