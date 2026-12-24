#!/bin/sh
# Separately written S2E checker: block-mode pass at c = 300/11, b = 10/11, from this folder's own data only,
# then an exact rational recheck (equality with c passes). Needs a C++17 compiler and python3 (no SAT solver).
# Prints "CERTIFIED (separately written S2E checker) c = 300/11 at b = 10/11" only if the recheck passes.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
if command -v sha256sum >/dev/null 2>&1; then sha256sum -c SHA256SUMS; else shasum -a 256 -c SHA256SUMS; fi
${CXX:-c++} -O2 -std=c++17 -o mineblk_s2e mineblk_s2e.cpp
./mineblk_s2e 10 11 5 300 11 blocks_s2e_mine.tsv out_300_11.tsv
if $PY -I recheck_s2e.py data_s2e/s2e_tab.tsv 300/11 blocks_s2e_mine.tsv out_300_11.tsv - data_s2e/s2e_tab7.tsv; then
  echo "CERTIFIED (separately written S2E checker) c = 300/11 at b = 10/11"
else
  echo "NOT CERTIFIED (separately written S2E checker) c = 300/11 at b = 10/11"; exit 1
fi
