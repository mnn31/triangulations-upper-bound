#!/bin/sh
# Second separately written S2E checker, with its own model of order types (mk.py): the whole pass at c = 300/11,
# b = 10/11, from this folder's data only, then an exact recheck (equality with c passes). Needs a C++17 compiler
# and Python 3 with python-sat (pip install python-sat). Works with g++ (Linux) and clang++ (macOS). About 4 minutes.
# Prints "CERTIFIED (second separately written S2E checker) c = 300/11 at b = 10/11" only if everything passes.
set -e
cd "$(dirname "$0")"
CXX=${CXX:-c++}
PY=${PY:-python3}
fail() { echo "FAILED: $1"; exit 1; }
if command -v sha256sum >/dev/null 2>&1; then sha256sum -c SHA256SUMS > /dev/null || fail "hash mismatch"; else shasum -a 256 -c SHA256SUMS > /dev/null || fail "hash mismatch"; fi
echo "all $(wc -l < SHA256SUMS | tr -d ' ') files match SHA256SUMS"
$CXX -O2 -std=c++17 -o fams2e fams2e.cpp || fail "compile fams2e.cpp"
mkdir -p logs
$PY s2e_flat.py || fail "s2e_flat.py"
TAB7=tables/s2e_tab7.tsv $PY cert_s2e_own.py tables/blocks_s2e.tsv 300/11 > logs/cert_300_11.txt || { cat logs/cert_300_11.txt; fail "cert_s2e_own.py"; }
head -n 5 logs/cert_300_11.txt
# The pass must find no tree above c, and must find the maximum exactly at c: the two all-rigid point sets of
# ../cores/ attain 300/11, so a smaller maximum would mean a broken input.
grep -q '^CERTIFIED c = 300/11$' logs/cert_300_11.txt || fail "not certified"
grep -q '^exact: max 300/11 = ' logs/cert_300_11.txt || fail "the exact maximum is not 300/11"
grep -q '^ordered trees above c: 0 (classes 0); at equality: 10 (classes 5)$' logs/cert_300_11.txt || fail "unexpected equality cases"
echo "CERTIFIED (second separately written S2E checker) c = 300/11 at b = 10/11"
