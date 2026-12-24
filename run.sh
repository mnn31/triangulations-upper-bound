#!/bin/sh
# One command: check the file hashes, compile, run all certificates (version 1: 28.3, version 2: 5879/210, b = 1:
# 801/28, version 3: 300/11 under the S2E split), run the separately written checkers on them, and verify the explicit
# point sets (Appendix A, and the two configurations that attain 300/11). Needs a C++17 compiler and Python 3 with
# python-sat. Works with g++ (Linux) and clang++ (macOS). Stops at the first failure. Usage: sh run.sh
set -e
cd "$(dirname "$0")"
start=$(date +%s)
CXX=${CXX:-c++}
PY=${PY:-python3}
fail() { echo "FAILED: $1"; exit 1; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "== 1. file hashes"
if command -v sha256sum >/dev/null 2>&1; then sha256sum -c SHA256SUMS > "$TMP/sha.txt" 2>&1 || { grep -v ': OK$' "$TMP/sha.txt"; fail "hash mismatch"; }
else shasum -a 256 -c SHA256SUMS > "$TMP/sha.txt" 2>&1 || { grep -v ': OK$' "$TMP/sha.txt"; fail "hash mismatch"; }; fi
echo "all $(grep -c ': OK$' "$TMP/sha.txt") files match SHA256SUMS"

echo "== 2. compile"
$CXX -O3 -std=c++17 -o bb bb.cpp -pthread || fail "compile bb.cpp"
$CXX -O3 -std=c++17 -DSM=7 -o bb_s2e bb_s2e.cpp -pthread || fail "compile bb_s2e.cpp"
$CXX -O2 -std=c++17 -o checker/mineblk checker/mineblk.cpp || fail "compile checker/mineblk.cpp"

echo "== 3. certificates (search + exact recheck)"
cert() {  # LABEL command...
  lab=$1; shift
  "$@" > "$TMP/cert.txt" || { cat "$TMP/cert.txt"; fail "$lab"; }
  tail -n 1 "$TMP/cert.txt"
}
cert "version 3, S2E, b = 10/11" $PY certify_s2e.py data/blocks_s2e_b1011.tsv 300 11 ./bb_s2e 10/11
grep '^#   = ' "$TMP/cert.txt" | sed 's/^#   = /  attains 300\/11 exactly: /'
cert "version 2, b = 10/11" $PY certify.py data/blocks_b1011_v2.tsv 5879 210 ./bb 10/11
cert "version 1, b = 10/11" $PY certify.py data/blocks_b1011.tsv 283 10 ./bb 10/11
cert "b = 1" $PY certify.py data/blocks_b1.tsv 801 28 ./bb 1

echo "== 4. separately written checkers"
check() {  # P Q CP CQ BLOCKS B_LABEL
  ./checker/mineblk "$1" "$2" 5 "$3" "$4" "$5" "$TMP/band.tsv" > "$TMP/mine.txt" 2>&1 || fail "checker pass b = $1/$2"
  grep '^BLOCK MODE' "$TMP/mine.txt"
  $PY -I checker/recheck.py "$1/$2" "$3/$4" "$5" "$TMP/band.tsv" > "$TMP/re.txt" || fail "checker recheck b = $1/$2"
  cat "$TMP/re.txt"
  grep -q 'bound > c: 0$' "$TMP/re.txt" || fail "checker finds a tree above c at b = $1/$2"
  echo "CERTIFIED (separately written checker) c = $3/$4 at b = $6"
}
check 10 11 5879 210 data/blocks_b1011_v2.tsv 10/11
check 1 1 801 28 data/blocks_b1.tsv 1
CXX="$CXX" PY="$PY" sh checker_s2e/run.sh > "$TMP/s2echeck.txt" 2>&1 || { cat "$TMP/s2echeck.txt"; fail "separately written S2E checker"; }
tail -n 3 "$TMP/s2echeck.txt"
grep -q '^CERTIFIED (separately written S2E checker) c = 300/11 at b = 10/11$' "$TMP/s2echeck.txt" || fail "S2E checker result line"

echo "== 5. Appendix A configuration (exact)"
$PY -I appendixA/verify_cfg.py appendixA/appendixA.cfg > "$TMP/cfg.txt" || fail "appendixA verifier"
grep -q '^b = 1: charge = 801/28 ' "$TMP/cfg.txt" || fail "Appendix A charge at b = 1"
grep -q '^b = 10/11: charge = 5879/210 ' "$TMP/cfg.txt" || fail "Appendix A charge at b = 10/11"
grep '^b = ' "$TMP/cfg.txt"
echo "VERIFIED Appendix A: charge 801/28 at b = 1 and 5879/210 at b = 10/11 (uniform split)"

echo "== 6. the floor 300/11: two explicit point sets (exact)"
for c in core5 core6; do
  $PY -I cores/verify_s2e.py cores/$c.cfg 10/11 > "$TMP/$c.txt" || fail "cores/verify_s2e.py $c"
  cat "$TMP/$c.txt"
  grep -q '^b = 10/11: uniform charge = 300/11 = 27.272727273; S2E charge = 300/11 ' "$TMP/$c.txt" || fail "$c charge"
done
echo "VERIFIED: both configurations have a 3-vint with charge exactly 300/11 at b = 10/11 under every split"
PY="$PY" sh weights/run.sh > "$TMP/weights.txt" 2>&1 && tail -n 1 "$TMP/weights.txt" || { cat "$TMP/weights.txt"; fail "weights/run.sh (Theorem 3)"; }

echo "== 7. proof logs: a one-minute sample (the full runs: prooflogs/README.md)"
CXX="$CXX" PY="$PY" sh prooflogs/sample.sh > "$TMP/prooflogs.txt" 2>&1 && tail -n 1 "$TMP/prooflogs.txt" || { cat "$TMP/prooflogs.txt"; fail "prooflogs/sample.sh"; }

echo "== all checks passed in $(( $(date +%s) - start )) s"
