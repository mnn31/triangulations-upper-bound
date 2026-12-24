# Counting triangulations: a new upper bound of (5879/210)^n, below 28^n

**Status.** This is a computer-assisted proof. It has not been peer reviewed. The SAT-solver answers it relies on (the support tables and the block maxima) come without proof logs. Everything needed to rerun the computation is in this folder.

Author: Manan Gupta, 24 December 2026. Search and verification assisted with Claude (Anthropic).

**What is proved.** Take n points in the plane, no three on a line. A triangulation splits their convex hull into triangles with corners at the points. The number of triangulations depends on the points, but it is at most **(5879/210)^n**, for every n ≥ 1, where 5879/210 = 27.99523...

The previous best bound was 30^n, by Sharir and Sheffer (2011). The best known lower bound is about 9.08^n, so the true growth rate is still far from settled.

**How.** We keep Sharir and Sheffer's method:
- each point of each triangulation sends weight to triangulations in which that point has only three neighbours;
- if no such "degree-3" point ever receives more than c, there are at most c^n triangulations.

We make two changes:
1. **The weights.** A point with i neighbours sends 1 + b(6 - i), where Sharir and Sheffer used 7 - i (that is, b = 1). We take b = 10/11.
2. **The case analysis.** Sharir and Sheffer bounded the weight received by hand. We replace that with an exhaustive computer check:
   - every possible local picture is examined: a labelled tree of depth 3, about 126 million of them up to rotation;
   - each is bounded using exact tables of how many ways small polygons can be triangulated;
   - some small pictures ("blocks") are maximised exactly, as a whole.

**A side result.** With Sharir and Sheffer's own weights (b = 1), the largest weight any point can receive is exactly 801/28 = 28.607... This is the value of their example (their Figure 20). An explicit integer point set with this charge is in `appendixA/`. So 801/28 is the limit of their method with those weights.

**Consequences for other plane graphs.** Several published bounds are proved from tr(n) < 30^n. With 5879/210 in place of 30, the same theorems give, up to polynomial factors:

| crossing-free straight-line graphs on n points | published | now | theorem used |
|---|---|---|---|
| all plane graphs | 187.53^n | 176.62^n | arXiv 1209.0194, Thm 2.9 |
| connected plane graphs | 186.46^n | 175.60^n | arXiv 1209.0194, Cor 2.13 |
| spanning trees | 141.07^n | 131.64^n | arXiv 1012.0591, Thm 3.2 |
| pseudo-triangulations | 120^n | 111.99^n | arXiv 1210.7126, Thm 2.4 |
| pointed pseudo-triangulations | 89.1^n | 83.14^n | arXiv 1210.7126, Thm 5.3 |
| spanning cycles | 54.55^n | 50.90^n | arXiv 1109.5596, Thm 5.5 |

The first two are not a simple rescaling: a parameter c in the theorem is optimised again. `corollaries.py` reproduces the published values and computes the new ones. The published bound for cycle-free graphs (160.55^n) also uses 30^n, but we could not reproduce its constant exactly, so we do not state a new value. These bounds rest on the bound above, so they are not peer reviewed either.

**Limits.** At b = 10/11 the same explicit point set receives exactly 5879/210. So this value is the exact maximum at b = 10/11, and the method cannot go lower at that b. We have not certified other values of b. To get much lower, one must bound the *average* weight rather than the worst case, as Sharir and Sheffer already noted.

**Trust.**
- All final comparisons are done in exact rational arithmetic. Floating point is used only with a proved error margin.
- A separately written checker (`checker/`) repeats the whole pass and finds the same maximum: exactly 801/28 at b = 1, and exactly 5879/210 at b = 10/11.
- Every block value with at most 8 edges at b = 10/11, and every one at b = 1, was computed by at least two of the programs in this folder. The 11 blocks with 9 edges at b = 10/11 were computed by `blocks/j3fast.py`, and by a separately written program that is not in this folder, with equal results. All 11 are needed, but every tree that relies on one ends at least 1.4 below the bound.
- The explicit point set of Appendix A is checked in exact integer arithmetic.
- Not yet done: proof logs for the SAT-solver steps, and an interval-arithmetic rerun of the floating-point pass.

NOTE.md gives the full argument, the list of open checks and the literature check. METHOD.md describes each program and the lemma it relies on.

Reference: M. Sharir and A. Sheffer, *Counting triangulations of planar point sets*, Electron. J. Combin. 18(1) (2011), #P70, arXiv:0911.3352.

---

## Running it

Requirements:
- a C++17 compiler: g++ or clang++, including clang with libc++ on macOS;
- Python 3.8 or later;
- `pip install python-sat`, needed only by `recompute.py`.

One command:

```bash
sh run.sh
```

It checks every file against `SHA256SUMS`, compiles `bb.cpp` and `checker/mineblk.cpp`, runs both certificates, runs the separately written checker on both, and verifies the Appendix A configuration. It prints one CERTIFIED or VERIFIED line per check and stops at the first failure. It takes 1 to 4 minutes, depending on the machine (76 s in the log). The expected output is in `logs/run.txt`.

The steps can also be run by hand:

```bash
c++ -O3 -std=c++17 -o bb bb.cpp -pthread
```
```bash
python3 certify.py data/blocks_b1011_v2.tsv 5879 210 ./bb 10/11
```
```bash
python3 certify.py data/blocks_b1.tsv 801 28 ./bb 1
```

The first version of this result, 28.3^n (24 December 2026), used only the 662 blocks with at most 8 edges. It can still be checked:

```bash
python3 certify.py data/blocks_b1011.tsv 283 10 ./bb 10/11
```

`certify.py` works as follows:
1. It checks every block row: Phi_K is recomputed exactly, and the decimal M is checked against the exact rational M.
2. It runs bb over all of F_3 with every block.
3. It rechecks exactly, in rationals, every tree that bb does not clear by a margin of 1e-5.
4. It fails if any tree's bound exceeds c.

Each run works in its own temporary directory. bb writes b, the target and the row count at the end of the remainder file, and certify.py stops unless these match its own run, so runs can safely be done at the same time.

## Recomputing the inputs from scratch
A row passes only if the recomputed value equals the shipped one exactly.

Support tables, all 12,600 rows:
```bash
python3 recompute.py tables --all
```

Support tables, a random sample (the seed is printed; `--seed S` repeats a run):
```bash
python3 recompute.py tables --sample 200
```

Block maxima, a random sample:
```bash
python3 recompute.py blocks data/blocks_b1011.tsv 10 11 --sample 20
```

Block maxima, every row at b = 1:
```bash
python3 recompute.py blocks data/blocks_b1.tsv 1 1 --all
```

Block maxima, every row at b = 10/11:
```bash
python3 recompute.py blocks data/blocks_b1011.tsv 10 11 --all
```

The default solver is `blocks/j3fast.py`. Two options select another solver:
- `--ref`: `blocks/j3.py`, the first program;
- `--checker`: `checker/j3mine.py`, the separately written program. It uses its own encoding and enumerates every joint pattern.

`--procs P` sets the number of processes.

One key in `data/blocks_b1.tsv`, `R(N,N)|R(N,N)|R(-,R)`, is not in canonical form (the canonical form is `R(-,R)|R(N,N)|R(N,N)`). Neither bb, certify.py nor the checker matches it, so that block is unused. This is harmless: an unused block can only weaken the bound. The block data are left exactly as certified.

## Measured run times (Linux, 4 cores)
| step | time |
|---|---|
| `sh run.sh` (both main certificates, the checker and Appendix A) | 1 to 4 min |
| certify, b = 10/11, c = 5879/210 | about 30 s |
| certify, b = 10/11, c = 283/10 (first version) | 8 s |
| certify, b = 1 | 4 s |
| checker pass, each b | about 1 min |
| `recompute.py tables --all` (12,600 rows) | 3.6 min |
| `recompute.py blocks --all`, b = 1 (71 rows, j3fast) | 56 s |
| `recompute.py blocks --all`, b = 10/11 (662 rows, at most 8 edges, j3fast) | 20 min |
| `recompute.py blocks --sample 6`, b = 10/11, `--ref` | 3 to 4 min |
| `recompute.py blocks --sample 4`, b = 1, `--checker` (includes the 9-edge block) | about 7.5 min |

## Files
- `run.sh`: the one-command check.
- `bb.cpp`: exhaustive maximiser of the per-window bound over F_3, with block mode.
- `bbcheck.py`: exact rational evaluator of Phi(T) and Phi_K.
- `windows.py`: canonical keys under rotation and reflection.
- `certify.py`: the certificate driver.
- `recompute.py`: recomputes the tables and the block maxima.
- `data/tab4_canon.tsv`, `data/supp5_canon.tsv`, `data/supp6_canon.tsv`: support bounds for windows with at most 6 edges (key, min, max).
- `corollaries.py`: bounds for other plane graphs (see "Consequences" above).
- `data/blocks_b1011_v2.tsv` (673 rows; the 662 rows of `data/blocks_b1011.tsv` plus 11 blocks with 9 edges), `data/blocks_b1.tsv` (71 rows): block maxima (key, edges, Phi_K, M_exact, M_float).
- `blocks/`: the SAT programs.
  - `j3.py`, `j3fast.py`: block maxima.
  - `minsupp.py`, `q1.py`: tables.
  - `chiro.py`: chirotope axioms.
  - `rbits.py`: root reflex bits, used by j3fast.
- `checker/`: the separately written checker.
  - `mineblk.cpp`: whole-family pass.
  - `recheck.py`, `exact.py`: exact recheck.
  - `j3mine.py`, `check_q1_maxsupp.py`: block maxima.
- `appendixA/`: the explicit configuration (`appendixA.cfg`) and its exact verifier (`verify_cfg.py`).
- `logs/`: outputs of the runs listed above.
- `NOTE.md`: the argument. `METHOD.md`: program notes.
- `SHA256SUMS`: hashes of every file except itself.
