#!/bin/sh
# Rerun both certificates with the separately written checker. Needs a C++17 compiler and python3;
# --blocks also needs python-sat. Runs from the release folder and reads ../data/.
set -e
cd "$(dirname "$0")/.."
CXX=${CXX:-c++}
$CXX -O2 -std=c++17 -o checker/mineblk checker/mineblk.cpp
./checker/mineblk 1 1 5 801 28 data/blocks_b1.tsv checker/out_b1.tsv
python3 -I checker/recheck.py 1 801/28 data/blocks_b1.tsv checker/out_b1.tsv
./checker/mineblk 10 11 5 5879 210 data/blocks_b1011_v2.tsv checker/out_b1011.tsv
python3 -I checker/recheck.py 10/11 5879/210 data/blocks_b1011_v2.tsv checker/out_b1011.tsv
# optional: recompute the block maxima with at most 8 edges at b = 10/11, and all at b = 1 (about 90 CPU-minutes).
# The 11 nine-edge blocks of blocks_b1011_v2.tsv are not recomputed here; that takes much longer with this program.
if [ "$1" = "--blocks" ]; then
  python3 checker/checkblocks.py data/blocks_b1.tsv 1
  python3 checker/checkblocks.py data/blocks_b1011.tsv 10/11
fi
