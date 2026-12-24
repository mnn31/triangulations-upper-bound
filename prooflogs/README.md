# Proof logs for the SAT-solver steps of version 3

The certificate for 300/11 uses exact S2E maxima that come from SAT enumerations. This folder removes the need to trust the SAT solvers and the enumerating programs. For every input the certificate needs, the claimed maximum M is checked by a proof checker.

## What is checked

The certificate needs three kinds of input. Together they are enough for `CERTIFIED c = 300/11`, which `decisive/run_minimal.sh` shows (log: `decisive/certify_62_928.txt`).

- All 12,600 rows of tables 4 to 6 (`s2e/s2e_tab4.tsv` to `s2e_tab6.tsv`, windows with at most 6 edges). These are checked in `tables456/`.
- The 928 decisive rows of the 7-edge table (`decisive/rows_928.tsv`). These are checked in `decisive/`.
- The 62 decisive blocks (`decisive/blocks_62.tsv`). These are also checked in `decisive/`.

The 7-edge rows that are not decisive are replaced by the proved bound for large windows, and the other 940 blocks are simply not used.

**What one item claims.** Take a key K and its CNF F(K). Every model of F(K) has S2E value at most M, and some model has value exactly M. Every M equals the published value: the table, or `data/blocks_s2e_b1011.tsv`.

**How an item is checked.** An untrusted enumerator lists models of F(K). For each model i it records a value v_i and a partial assignment alpha_i, which fixes every literal the value depends on, and it blocks NOT alpha_i. The checker then does four things:
1. It regenerates F(K) itself.
2. It recomputes every v_i from alpha_i alone, with its own evaluator, and checks v_i <= M. The evaluator stops if a literal it needs is missing from alpha_i.
3. It checks with a proof checker that F(K) together with all the blocking clauses is unsatisfiable. So every model of F(K) agrees with some alpha_i, and its value is v_i <= M.
4. It checks that a stored model satisfies F(K) and has value M.

Flips are read from the flip variables of the CNF, so no lemma about flips is used.

**Results.**
- `tables456/results.tsv`: 12,600 of 12,600 rows pass, every M is equal to the published table, and there are 0 failures.
- `decisive/results.tsv`: 990 of 990 items pass (62 blocks and 928 rows), every M is equal to the published value, and there are 0 failures.

## The two pipelines

The two pipelines were written separately. Each has its own CNF, its own evaluator and its own proof checker.

| | `decisive/` (62 blocks, 928 rows) | `tables456/` (12,600 rows) |
|---|---|---|
| CNF generator (trusted) | `s2ecnf.py`, built on `../checker/j3mine.py` and `../checker/check_q1_maxsupp.py` | `plgen.py`, built on `../checker2_s2e/mk.py` and `relax_eval.py` |
| evaluator (trusted) | `value()` in `s2echeck.py` (dynamic programming over the polygon) | `pleval.py` (lists every triangulation explicitly) |
| proof format and checker (trusted) | LRAT, `lrat-check` from drat-trim | DRUP, `rupcheck.cpp` (forward RUP checker, about 100 lines) |
| check driver (trusted) | `s2echeck.py` | `check()` in `plcert.py` |
| enumerator, SAT solver (not trusted) | `s2ecert.py`, CaDiCaL with `--lrat` | `cert()` in `plcert.py`, CaDiCaL 1.5.3 from python-sat |

**Cross-check.** `tables456/crosscheck.py` runs the `tables456` evaluator and RUP checker on the stored certificates of the other pipeline, in `decisive/samples/`. All 8 pass.

**Corruption tests.** `tables456/pltests.py` checks that the checker rejects each of these corruptions: a lowered M, a changed value, a dropped model, a corrupted proof, a dropped literal, and a wrong stored model. Output: `tables456/corruption_tests.txt`.

## What is still trusted

The proof logs move trust away from the SAT solvers and the enumerators. These are still trusted:

1. **The CNF generators, which is to say the definition of the model.** That F(K) has a model for every point configuration that realizes K, and that its diagonal and flip variables mean what they are defined to mean. These are `decisive/s2ecnf.py` with `checker/j3mine.py` and `checker/check_q1_maxsupp.py`, and `tables456/plgen.py` with `checker2_s2e/mk.py`.
2. **The short evaluators** of the S2E value: `value()` in `decisive/s2echeck.py` and `tables456/pleval.py`.
3. **The proof checkers and check drivers.** These are `lrat-check`, `tables456/rupcheck.cpp`, `decisive/s2echeck.py` and `check()` in `tables456/plcert.py`, plus the comparison with the published values at the end of each `run_all.sh`.
4. **The pass that combines the values:** `certify_s2e.py`, `bb_s2e.cpp`, `phi_s2e.py`, `windows.py` and `bbcheck.py`. It runs in floating point with a hand-proved rounding margin, and every tree it does not clear is rechecked exactly. It has no proof log.
5. **The pen-and-paper lemmas** of `NOTE_V3.md`: the counting argument with an arbitrary split, the flip identity, locality, truncation, the block lemma, the bound for large windows, and the cited results of Sharir and Sheffer.

Nothing else is claimed. The 7-edge rows that are not decisive, and the 940 blocks that are not decisive, have no proof logs, and the certificate does not need them.

## Running

You need python3 with python-sat, and a C++ compiler (`CXX`, default `g++`). The `decisive/` pipeline also needs CaDiCaL with `--lrat` and `lrat-check` from drat-trim, set through `CADICAL` and `LRAT_CHECK`. The full run used CaDiCaL 3.1.1; the sample also passes with CaDiCaL 1.7.3.

**Sample (about a minute on 4 cores).**
```
CADICAL=/path/to/cadical LRAT_CHECK=/path/to/lrat-check sh prooflogs/sample.sh
```
The sample does three things:
1. It runs the first 40 rows of table 4 through `tables456/`.
2. It cross-checks 5 of the stored samples.
3. It runs 3 blocks and 3 rows through `decisive/`.

Part 3 is skipped if `CADICAL` or `LRAT_CHECK` is not set. The last line is `SAMPLE PASSED`.

**Everything.** Each command prints `ALL CHECKED` as its last line when every item passes.
```
sh prooflogs/tables456/run_all.sh OUT1 4
CADICAL=/path/to/cadical LRAT_CHECK=/path/to/lrat-check sh prooflogs/decisive/run_all.sh OUT2 4
sh prooflogs/decisive/run_minimal.sh
```
- `tables456` takes about 4.6 CPU-hours, so about 1.2 hours on 4 cores. No row takes more than 10 seconds.
- `decisive` takes about 3.9 CPU-hours, so about 1 hour on 4 cores. The largest block takes about 8 minutes and writes a 6 GB proof, which is deleted after it is checked.
- `run_minimal.sh` takes under a minute.

Proofs and CNF files are regenerated, not stored. The OUT folders keep the gzipped model lists: about 210 MB for `decisive`, and less for `tables456`.

## Files

- `sample.sh`: the one-minute sample.
- `decisive/`:
  - `run_all.sh`, `runlogs.py`, `s2ecnf.py`, `s2ecert.py`, `s2echeck.py`;
  - `blocks_62.tsv` and `rows_928.tsv`, the minimal set, and `run_minimal.sh` with its log `certify_62_928.txt`;
  - `results.tsv`, the full run: name, key, mode, status, M, models, clauses, sizes, seconds;
  - `samples/`: 8 stored certificates (5 table rows and 3 blocks) and their format, in `samples/README.md`.
- `tables456/`:
  - `run_all.sh`, `plrun.py`, `plgen.py`, `pleval.py`, `plcert.py`, `rupcheck.cpp`, `summary.py`;
  - `results.tsv`, the full run: key, M, models, check, detail, seconds;
  - `crosscheck.py`, `pltests.py` and `corruption_tests.txt`.
