# Counting triangulations: a new upper bound of (300/11)^n

**Status.** This is a computer-assisted proof. It has not been peer reviewed. Every SAT-solver answer it needs (the window tables and the decisive block maxima) has a checked proof log, in `prooflogs/`. Everything needed to rerun the computation is in this folder.

Author: Manan Gupta, 24 December 2026. Search and verification assisted with Claude (Anthropic).

**What is proved.** Take n points in the plane, no three on a line. A triangulation splits their convex hull into triangles with corners at the points. The number of triangulations depends on the points, but it is at most **(300/11)^n**, for every n ≥ 1, where 300/11 = 27.2727...

The previous bounds were 30^n (Sharir and Sheffer, 2011) and, in the earlier versions of this folder, 28.3^n and then (5879/210)^n = 27.9952...^n. The best known lower bound is about 9.08^n, so the true growth rate is still far from settled.

## What changed since 5879/210

Sharir and Sheffer's method:
- each point of each triangulation sends a weight to the triangulations in which that point has only three neighbours;
- if no such "degree-3" point ever receives more than c, there are at most c^n triangulations.

The weights are as in version 2: a point with i neighbours sends 1 + b(6 - i), with b = 10/11.

**The new idea: send the weight unevenly.** Versions 1 and 2, like Sharir and Sheffer, split each point's weight evenly among the triangulations it reaches. The counting argument works for any split whose shares add up to 1. Version 3 uses a split we call S2E:
- in each target triangulation, count the diagonals that cannot be flipped (rigid diagonals);
- a positive weight goes mostly to triangulations with few rigid diagonals, a negative weight mostly to those with many (shares proportional to 2^(-rigid) and 2^(+rigid) respectively).

The worst case under the even split, the configuration of Appendix A with charge 5879/210, receives only 27.03 under S2E.

**The check.** It is the same exhaustive computer check as in version 2, with the window values recomputed for S2E:
- every local picture is examined: a labelled tree of depth 3, about 126 million of them up to rotation;
- each is bounded using exact tables of the largest S2E term over all order types, for windows with up to 7 edges, and a proved bound beyond;
- 1,002 small pictures ("blocks") are maximised exactly, as a whole.

Every picture ends at or below 300/11. Five pictures reach exactly 300/11.

## Limits

**300/11 is the end of this method.** For every b and every split whose shares add up to 1, some degree-3 point receives at least max(20 + 8b, 30 - 3b), which is at least 300/11, with equality only at b = 10/11. The reason is two small pictures in which every flip is blocked, so that the split does not matter. Explicit integer point sets for both are in `cores/`, and their charge is checked exactly: 300/11 at b = 10/11 under both splits. So no choice of b and no split in this family can give a bound below 300/11. Going lower needs a different idea, for example bounding the *average* weight a point receives rather than the worst case, as Sharir and Sheffer already noted.

The same floor holds for any weights that depend only on the number of neighbours, not just 1 + b(6 - i), under any split: Theorem 3 of `NOTE_V3.md`, with its one computer check in `weights/` (a triangulation of the torus whose degrees match the two pictures). It does not cover schemes that move weight between different points of one triangulation.

**What is not yet done.**
- An interval-arithmetic rerun of the floating-point pass. The pass uses a proved rounding margin, and every tree it does not clear by 1e-5 is rechecked in exact rational arithmetic.
- In version 2, all 11 blocks with 9 edges have been recomputed by the separately written program `checker/j3mine.py`, with equal values. All 11 were also computed by `blocks/j3fast.py` and by a separately written program that is not in this folder, with equal results. The log is `logs/recompute_blocks_b1011_v2_9edge_checker.txt`. Version 3 does not use these blocks.

## Trust

- Proof logs (`prooflogs/`): all 12,600 rows of tables 4 to 6, the 928 decisive 7-edge rows and the 62 decisive blocks, which alone give 300/11, are checked by a proof checker (LRAT with `lrat-check`, and DRUP with a separately written RUP checker), with every value recomputed by a short evaluator. 0 failures. This removes the SAT solvers from what must be trusted. Still trusted: the CNF generators (the definition of the model), the short evaluators, the proof checkers, the pass that combines the values, and the pen-and-paper lemmas. `sh prooflogs/sample.sh` runs a sample in about a minute; `prooflogs/README.md` says how to run everything (about 2 hours on 4 cores).
- All final comparisons are done in exact rational arithmetic. Floating point is used only with a proved error margin.
- A separately written program (`checker_s2e/`) recomputes the S2E window tables and block values with its own enumeration and evaluation code, repeats the whole pass at 300/11, and rechecks the remaining trees exactly. It finds nothing above 300/11, and the same 10 trees in the same 5 classes at exactly 300/11. It is not separate in every respect: like `blocks/s2emine.py` and `blocks/s2ewin.py`, it takes its description of order types from the version 2 checker (`checker/j3mine.py`).
- The S2E window values for at most 6 edges (12,600 rows) and all 1,002 S2E block values were each computed by at least two programs, with equal results.
- The 7-edge window table has 3,185 rows, but only 928 are decisive: with the proved bound in place of the others, the certificate still passes. The 928 were recomputed by `checker_s2e/` and by a second separately written program, `checker2_s2e/`: 928 of 928 equal in both.
- That second program (`checker2_s2e/`) has its own description of order types as well, and shares no code or data with the rest of this folder. `sh checker2_s2e/run.sh` runs it (about 4 minutes), and `checker2_s2e/README.md` states exactly what it shares with the main certificate: the definitions, the bound for windows with 7 or more edges, the lists of what to compute, and the SAT solver. With it, it recomputed every window value with at most 6 edges that the search uses (4,088 windows), the 928 decisive 7-edge windows and all 1,002 block values, all equal, and it repeated the whole pass at 300/11 from its own data: nothing above 300/11, and the same 5 classes at exactly 300/11.
- The point sets in `appendixA/` and `cores/` are checked in exact integer arithmetic.
- The earlier certificates are kept and still run: 28.3 and 5879/210 at b = 10/11, and 801/28 at b = 1 (the exact limit of Sharir and Sheffer's own weights, attained by `appendixA/`).

NOTE_V3.md gives the argument for version 3, and NOTE.md the argument for versions 1 and 2. METHOD_S2E.md describes the version 3 programs; METHOD.md describes the rest.

Reference: M. Sharir and A. Sheffer, *Counting triangulations of planar point sets*, Electron. J. Combin. 18(1) (2011), #P70, arXiv:0911.3352.

## Consequences for other plane graphs

Several published bounds are proved from tr(n) < 30^n. With 300/11 in place of 30, the same theorems give, up to polynomial factors:

| crossing-free straight-line graphs on n points | published | version 2 (5879/210) | version 3 (300/11) | theorem used |
|---|---|---|---|---|
| all plane graphs | 187.53^n | 176.62^n | 172.67^n | arXiv 1209.0194, Thm 2.9 |
| connected plane graphs | 186.46^n | 175.60^n | 171.66^n | arXiv 1209.0194, Cor 2.13 |
| spanning trees | 141.07^n | 131.64^n | 128.25^n | arXiv 1012.0591, Thm 3.2 |
| pseudo-triangulations | 120^n | 111.99^n | 109.10^n | arXiv 1210.7126, Thm 2.4 |
| pointed pseudo-triangulations | 89.1^n | 83.14^n | 80.99^n | arXiv 1210.7126, Thm 5.3 |
| spanning cycles | 54.55^n | 50.90^n | 49.59^n | arXiv 1109.5596, Thm 5.5 |

The first two are not a simple rescaling: a parameter c in the theorem is optimised again. `corollaries.py` reproduces the published values and computes the new ones. The published bound for cycle-free graphs (160.55^n) also uses 30^n, but we could not reproduce its constant exactly, so we do not state a new value. These bounds rest on the bound above, so they are not peer reviewed either.

---

## Running it

Requirements:
- a C++17 compiler: g++ or clang++, including clang with libc++ on macOS;
- Python 3.8 or later;
- `pip install python-sat`, needed only by `recompute.py`, by `checker2_s2e/`, and to recompute values with `checker_s2e/s2e_aot.py`.

One command:

```bash
sh run.sh
```

It checks every file against `SHA256SUMS`, compiles the programs, runs the four certificates (300/11 under S2E; 5879/210 and 28.3 at b = 10/11; 801/28 at b = 1), runs the separately written checkers, and verifies the three explicit point sets. It prints one CERTIFIED or VERIFIED line per check and stops at the first failure. The expected output is in `logs/run.txt`.

The version 3 certificate by hand:

```bash
c++ -O3 -std=c++17 -DSM=7 -o bb_s2e bb_s2e.cpp -pthread
```
```bash
python3 certify_s2e.py data/blocks_s2e_b1011.tsv 300 11 ./bb_s2e 10/11
```

The two point sets of the floor:

```bash
python3 cores/verify_s2e.py cores/core5.cfg 10/11 1
```
```bash
python3 cores/verify_s2e.py cores/core6.cfg 10/11 1
```

The earlier versions, unchanged:

```bash
c++ -O3 -std=c++17 -o bb bb.cpp -pthread
```
```bash
python3 certify.py data/blocks_b1011_v2.tsv 5879 210 ./bb 10/11
```
```bash
python3 certify.py data/blocks_b1.tsv 801 28 ./bb 1
```
```bash
python3 certify.py data/blocks_b1011.tsv 283 10 ./bb 10/11
```

`certify_s2e.py` works like `certify.py`:
1. It checks every block row: Phi_K is recomputed exactly, and the decimal M is checked against the exact rational M.
2. It runs bb_s2e over all of F_3 with every block.
3. It rechecks exactly, in rationals, every tree that bb_s2e does not clear by a margin of 1e-5.
4. It fails if any tree's bound exceeds c, and lists the trees whose bound equals c.

## Recomputing the inputs from scratch

A row passes only if the recomputed value equals the shipped one exactly. `--sample N` picks N random rows (the seed is printed; `--seed S` repeats a run), `--all` takes every row, `--edges E` keeps the rows with E edges, and `--procs P` sets the number of processes.

S2E window tables (`s2e/`, 15,785 rows):
```bash
python3 recompute.py s2e-tables --sample 50
```
```bash
python3 recompute.py s2e-tables --all
```

S2E block maxima:
```bash
python3 recompute.py s2e-blocks data/blocks_s2e_b1011.tsv 10 11 --sample 20
```
```bash
python3 recompute.py s2e-blocks data/blocks_s2e_b1011.tsv 10 11 --all
```

For both, the default programs are `blocks/s2ewin.py` and `blocks/s2emine.py`; `--checker` uses the separately written program `checker_s2e/s2e_aot.py` instead.

Version 2 inputs, as before:
```bash
python3 recompute.py tables --all
```
```bash
python3 recompute.py blocks data/blocks_b1011.tsv 10 11 --sample 20
```
```bash
python3 recompute.py blocks data/blocks_b1.tsv 1 1 --all
```

For the version 2 blocks the default solver is `blocks/j3fast.py`; `--ref` selects `blocks/j3.py` and `--checker` the separately written `checker/j3mine.py`.

One key in `data/blocks_b1.tsv`, `R(N,N)|R(N,N)|R(-,R)`, is not in canonical form (the canonical form is `R(-,R)|R(N,N)|R(N,N)`). Neither bb, certify.py nor the checker matches it, so that block is unused. This is harmless: an unused block can only weaken the bound. The block data are left exactly as certified.

## Measured run times (Linux, 4 cores; the recompute samples ran with 2 processes)

| step | time |
|---|---|
| `sh run.sh` (all four certificates, the checkers and the three point sets) | about 5 min |
| certify, S2E, b = 10/11, c = 300/11 | about 20 s |
| `checker_s2e/run.sh` (separately written S2E pass and exact recheck) | about 30 s |
| `checker2_s2e/run.sh` (second separately written S2E pass and exact recheck, one core) | about 4 min |
| certify, b = 10/11, c = 5879/210 | about 30 s |
| certify, b = 10/11, c = 283/10 (first version) | 8 s |
| certify, b = 1 | 4 s |
| checker pass, each b (versions 1 and 2) | about 1 min |
| `cores/verify_s2e.py`, both point sets | under 1 s |
| `recompute.py s2e-tables --sample 50` (2 processes) | 39 s |
| `recompute.py s2e-tables --sample 20 --checker` (2 processes) | 15 s |
| `recompute.py s2e-blocks --sample 20` (2 processes) | 109 s |
| `recompute.py s2e-blocks --sample 6 --checker` (2 processes) | 116 s |
| `recompute.py tables --all` (12,600 rows) | 3.6 min |
| `recompute.py blocks --all`, b = 1 (71 rows, j3fast) | 56 s |
| `recompute.py blocks --all`, b = 10/11 (662 rows, at most 8 edges, j3fast) | 20 min |

Logs of the version 3 runs: `logs/certify_s2e_300_11.txt`, `logs/checker_s2e_300_11.txt`, `logs/cores_verify.txt`, `logs/recompute_s2e_*.txt`.

## Files

Version 3:
- `bb_s2e.cpp`: bb.cpp with the S2E window values (compile with `-DSM=7`).
- `phi_s2e.py`: exact rational evaluator of Phi(T) and Phi_K under S2E.
- `certify_s2e.py`: the version 3 certificate driver.
- `s2e/s2e_tab4.tsv` to `s2e_tab7.tsv`: exact S2E window maxima at b = 10/11 (296, 1,604, 10,700 and 3,185 rows).
- `data/blocks_s2e_b1011.tsv`: the 1,002 S2E block maxima (key, edges, Phi_K, M_exact, M_float).
- `blocks/s2ewin.py`, `blocks/s2emine.py`: the SAT programs for the S2E tables and blocks.
- `checker_s2e/`: the separately written program for version 3.
- `checker2_s2e/`: a second separately written program for version 3, with its own model of order types.
- `prooflogs/`: proof logs for the SAT-solver answers the certificate needs, and their checkers.
- `weights/`: the check for Theorem 3 (any degree weights): a triangulation of the torus and its exact verifiers.
- `cores/`: the two point sets of the floor (`core5.cfg`, `core6.cfg`) and their exact verifier (`verify_s2e.py`).
- `METHOD_S2E.md`, `NOTE_V3.md`.

Versions 1 and 2 (unchanged):
- `bb.cpp`, `bbcheck.py`, `windows.py`, `certify.py`: the uniform-split certificate.
- `data/tab4_canon.tsv`, `data/supp5_canon.tsv`, `data/supp6_canon.tsv`: support bounds for windows with at most 6 edges.
- `data/blocks_b1011_v2.tsv` (673 rows), `data/blocks_b1011.tsv` (662 rows, version 1), `data/blocks_b1.tsv` (71 rows): block maxima.
- `blocks/`: `j3.py`, `j3fast.py` (block maxima), `minsupp.py`, `q1.py` (tables), `chiro.py`, `rbits.py`.
- `checker/`: the separately written checker for versions 1 and 2.
- `appendixA/`: the explicit configuration with charge 801/28 at b = 1 and 5879/210 at b = 10/11, and its exact verifier.
- `NOTE.md`, `METHOD.md`.

Both:
- `run.sh`: the one-command check. `recompute.py`: recomputes the inputs. `corollaries.py`: bounds for other plane graphs.
- `logs/`: outputs of the runs listed above.
- `SHA256SUMS`: hashes of every file except itself.
