#!/bin/sh
# Rerun both certificates with the separately written checker. Needs a C++17 compiler and python3;
# --blocks also needs python-sat. Runs from the release folder and reads ../data/.
set -e
cd "$(dirname "$0")/.."
CXX=${CXX:-c++}
$CXX -O2 -std=c++17 -o checker/mineblk checker/mineblk.cpp
./checker/mineblk 1 1 5 801 28 data/blocks_b1.tsv checker/out_b1.tsv
python3 -I checker/recheck.py 1 801/28 data/blocks_b1.tsv checker/out_b1.tsv
./checker/mineblk 10 11 5 283 10 data/blocks_b1011.tsv checker/out_b1011.tsv
python3 -I checker/recheck.py 10/11 283/10 data/blocks_b1011.tsv checker/out_b1011.tsv
# optional, about 90 CPU-minutes: recompute every block maximum
if [ "$1" = "--blocks" ]; then
  python3 -I checker/checkblocks.py data/blocks_b1.tsv 1
  python3 -I checker/checkblocks.py data/blocks_b1011.tsv 10/11
fi
