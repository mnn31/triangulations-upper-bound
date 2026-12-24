#!/bin/sh
# Checks for Theorem 3 of NOTE_V3.md (Section 7.1): core window counts and mu*, the torus triangulation, the cut-open disks.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p logs
$PY cores_mu.py | tee logs/cores_mu.txt
$PY verify_torus.py torus_mu300.json | tee logs/verify_torus.txt
$PY block_disk.py torus_mu300.json 3 | tee logs/block_disk.txt
grep -q "^OK$" logs/verify_torus.txt
grep -q "^embedded block 3 x 3 : all 5400 faces nondegenerate" logs/block_disk.txt
grep -q "^with Delta: all 213 outer triangles ccw" logs/block_disk.txt
echo "VERIFIED: mu* is the degree distribution of a periodic plane triangulation with disk blocks"
