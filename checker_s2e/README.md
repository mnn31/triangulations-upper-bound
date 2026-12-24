# checker_s2e: a separately written checker for the S2E certificate (b = 10/11, c = 300/11)

It shares no code with bb_s2e.cpp, phi_s2e.py, s2emine.py or any other S2E program of the
certificate. It builds on the published uniform checker's SAT model (`j3mine.py`,
`check_q1_maxsupp.py`, copied unchanged), which s2emine.py and s2ewin.py also use.

## Entry command

```
sh run.sh
```

It does three things:
1. Checks SHA256SUMS.
2. Builds `mineblk_s2e`, with `$CXX` or `c++` and `-std=c++17` (plain standard headers).
3. Runs the block-mode pass at 300/11 and then the exact recheck.

It takes about a minute.
- Set `PY` to choose the Python interpreter (default `python3`) and `CXX` to choose the compiler.
- The last line is `CERTIFIED (separately written S2E checker) c = 300/11 at b = 10/11`, and it is
  printed only if the exact recheck passes. The line before it ends with `bound > c: 0`.
- Otherwise the run prints NOT CERTIFIED and exits non-zero.
- The run writes `mineblk_s2e` and `out_300_11.tsv` (plus `.use`) into the folder. They are
  listed in `.gitignore`.

## What each part does

- **`mineblk_s2e.cpp`** maximises the S2E relaxed value over all labelled trees of depth at
  most 3. It loops over cyclic classes, one branch triple (i, j ≥ i, k ≥ i) each. The value is
  built from:
  - windows with at most 6 edges: `data_s2e/s2e_tab.tsv`, exact S2E maxima over abstract order
    types (12,600 keys), rounded up by 1e-12;
  - 7-edge windows listed in `data_s2e/s2e_tab7.tsv`: min(table, bound);
  - every other window with 7 or more edges: w if all-rigid, otherwise
    w 2^r / (2^r + (C_{s+1} − 1) 2^{s−1});
  - the depth-4 bonus: per depth-3 node and child slot, max(0, best S2E value of the 4-edge
    path over the leaf label).
- **Block mode:**
  - bound(T) = Phi(T) − max over embedded blocks K of (Phi_K − M(K)), with Phi_K recomputed
    from the same window values and M read from `blocks_s2e_mine.tsv`;
  - every tree with a floating-point bound above c − 0.05 goes to `out_300_11.tsv`.
- **`recheck_s2e.py`** recomputes the bound of every listed tree in exact rationals. It
  enumerates the embedded blocks from scratch, prints every tree that equals c (`EQUAL`) or
  exceeds it (`ABOVE`), and fails on a missing table key.

## Data (all recomputed by the programs in this folder)

- **`data_s2e/s2e_tab.tsv`**: S2E maxima of all 12,600 canonical windows with 0 to 6 edges,
  from `s2e_aot.py window KEY`. They equal s2e_tab4, 5 and 6 on every row (max, min, minsupp,
  maxsupp and the pattern count).
- **`data_s2e/s2e_tab7.tsv`**: the 928 decisive 7-edge windows (the 7-edge windows of the 245
  classes that fail at 300/11 without a table), from `s2e_aot.py window KEY`.
  - Every other tree passes on the bound alone.
  - The table can only lower values, so a partial table is sound.
- **`blocks_s2e_mine.tsv`**: exact S2E block maxima M for the 1,002 blocks, from
  `s2e_aot.py block KEY`. Column 3 is unused, since Phi_K is recomputed.

To recompute any value (needs python-sat):
```
python3 -I s2e_aot.py window KEY
python3 -I s2e_aot.py block KEY
```
- `check_tables.py` and `check_blocks.py` compare a whole table or block file.
- `paths.py` recomputes the 128 depth-4 path factors.

## Model

- **Abstract order types:** 3-term Grassmann-Pluecker relations plus 4-point acyclicity.
  Every planar point set satisfies both, so maxima over this model bound the real values from
  above.
- **Rigidity:** "diagonal xy of t is rigid" is encoded as "the apex pair of xy is not a valid
  diagonal of the hole". For real points this is exactly the non-convexity of the quadrilateral
  (the flip identity).
- **Exact enumeration:** every distinct validity pattern is enumerated, with no monotonicity
  assumed. Then e(t_v) is computed from the pattern and asserted to equal the number of R
  labels.

## Expected output (g++ 13, clang 18, clang 18 with libc++)

- 10 trees are rechecked.
- All 10 print `EQUAL`: the 5 classes R(R,R)|R|R, R(-,R)|R(R,R)|R, R(-,R)|R|R(R,R),
  R(-,N)|R(R,R)|R and R(-,N)|R|R(R,R).
- The recheck ends with `bound > c: 0`, followed by the CERTIFIED line.

The code uses only standard C++17 headers.
