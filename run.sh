#!/bin/sh
# One command: check the file hashes, compile, run both certificates, run the separately written
# checker on both, and verify the Appendix A configuration. Needs a C++17 compiler and Python 3.
# Stops at the first failure. Usage: sh run.sh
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
$CXX -O2 -std=c++17 -o checker/mineblk checker/mineblk.cpp || fail "compile checker/mineblk.cpp"

echo "== 3. certificates (bb.cpp + exact recheck)"
$PY certify.py data/blocks_b1011_v2.tsv 5879 210 ./bb 10/11 > "$TMP/cert_b1011.txt" || { cat "$TMP/cert_b1011.txt"; fail "certify b = 10/11"; }
tail -n 1 "$TMP/cert_b1011.txt"
$PY certify.py data/blocks_b1.tsv 801 28 ./bb 1 > "$TMP/cert_b1.txt" || { cat "$TMP/cert_b1.txt"; fail "certify b = 1"; }
tail -n 1 "$TMP/cert_b1.txt"

echo "== 4. separately written checker (checker/mineblk.cpp + checker/recheck.py)"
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

echo "== 5. Appendix A configuration (exact)"
$PY -I appendixA/verify_cfg.py appendixA/appendixA.cfg > "$TMP/cfg.txt" || fail "appendixA verifier"
grep -q '^b = 1: charge = 801/28 ' "$TMP/cfg.txt" || fail "Appendix A charge at b = 1"
grep -q '^b = 10/11: charge = 5879/210 ' "$TMP/cfg.txt" || fail "Appendix A charge at b = 10/11"
grep '^b = ' "$TMP/cfg.txt"
echo "VERIFIED Appendix A: charge 801/28 at b = 1 and 5879/210 at b = 10/11"

echo "== all checks passed in $(( $(date +%s) - start )) s"
