# checker2_s2e: a second separately written check of the S2E certificate (b = 10/11, c = 300/11)

This folder repeats the whole version 3 computation with its own code **and its own model of order types**. It
does not use `checker/j3mine.py`, `blocks/`, `checker_s2e/`, `bb_s2e.cpp` or `phi_s2e.py`, and none of their
tables or block values.

## Entry command

```bash
sh run.sh
```

It does four things:
1. checks `SHA256SUMS`;
2. compiles `fams2e.cpp`;
3. builds the flat window table that `fams2e` reads;
4. runs the pass at 300/11 with every block, then the exact recheck.

It ends with `CERTIFIED (second separately written S2E checker) c = 300/11 at b = 10/11`. It also fails unless the
exact maximum is exactly 300/11 and the equality cases are the expected 10 ordered trees in 5 classes. The two
all-rigid point sets of `../cores/` attain 300/11, so a smaller maximum would mean a broken input. Measured time: about
4 minutes on one core.

Needs a C++17 compiler (g++ or clang++, standard headers only) and Python 3 with `pip install python-sat`. Tested with
g++ 13 and clang 18 (libstdc++ and libc++) on Linux; it also passes on macOS
(Apple clang, Python 3.11).

## Recomputing any value from scratch

```bash
python3 recompute2.py windows --sample 50
```
```bash
python3 recompute2.py tab7 --sample 10
```
```bash
python3 recompute2.py blocks --sample 10
```

`--all` takes every row, `--key KEY` one row (the key as written in the table), `--seed S` repeats a sample, and
`--procs P` sets the number of processes. A row passes only if the recomputed value equals the shipped one as an exact
rational.

To recompute a single value by hand: `python3 mks2e.py KEY 10/11 single` (one window) or `python3 mks2e.py KEY 10/11`
(a block). `s2e_tables.py` regenerates `tables/s2e_b1011.tsv`: it only adds missing rows, so move the file away first.

## Data

All values were computed by the programs in this folder.

| file | rows | content |
|---|---|---|
| `tables/s2e_b1011.tsv` | 4,088 | exact single-window S2E maxima: every canonical window with at most 6 edges and depth at most 3, plus every 4-edge window of depth 4 (for the chain bonus). These are the windows the pass uses. Column 5 is the maximum. |
| `tables/s2e_tab7.tsv` | 928 | exact single-window S2E maxima for the decisive 7-edge windows, used as min(value, g(7,r)) |
| `tables/blocks_s2e.tsv` | 1,002 | exact block maxima M_S2E(K): key, M |

All three agree with the main certificate's files, row by row, as exact rationals. That comparison was made after
computing and is not used by the check.

## What each program does

- **`mk.py`: the model.** For a labelled tree K with s edges there are s + 4 points: p, the root triangle a, b, c, and
  one apex per edge. A sign function chi on triples is admitted if:
  - it is alternating and uniform, and satisfies every 3-term Grassmann-Pluecker relation;
  - it satisfies 4-point acyclicity: for a < b < c < d, the signs chi(bcd), -chi(acd), chi(abd), -chi(abc) are not
    all equal. This holds for real points, because their affine dependence has coefficients summing to 0. It is on by
    default; `ACYC=0` gives a looser model whose maxima are still upper bounds;
  - (a, b, c) is counterclockwise and p is inside it;
  - for an edge (x, y) with apex q, (x, q, y) is counterclockwise and chi(p, x, q) = chi(p, q, y) = +;
  - an edge is labelled N if and only if chi(w, q, x) differs from chi(w, q, y), where w is the third vertex on p's
    side.

  **Diagonals.** Let u, v be two vertices of K that are not joined by an edge of K, and take the dual path from the fan
  of u to the fan of v. Then uv is an internal diagonal of K's polygon if and only if, for every shared edge (a, b) on
  that path, chi(u, v, a) differs from chi(u, v, b) and chi(a, b, u) differs from chi(a, b, v).
  - If uv is internal, it leaves u through the side of a fan triangle opposite u. The next triangle does not contain
    u, so the triangles the segment meets form a simple dual path starting outside the fan of u. That is the minimal
    path, and the segment crosses each shared edge properly.
  - Conversely, if the segment crosses each shared edge, then by convexity each piece lies in one triangle.

  uv is a diagonal of window U's hole if, in addition, the path lies in U. Two internal diagonals of a simple polygon
  cross exactly when their endpoints interleave, so the triangulations of the hole are counted by an interval DP.
- **`mks2e.py`: S2E maxima.** A SAT solver (CaDiCaL through python-sat) enumerates every feasible pattern of the
  diagonal variables, with blocking clauses. For each pattern the S2E terms are computed exactly:
  - for a window U with s edges and weight w = 1 + b(3 - s), the term is w x^{e(t_v)} / sum over t of x^{e(t)};
  - here x = 1/2 if w > 0 and x = 2 if w < 0;
  - e(t) is the number of rigid diagonals of the triangulation t: a diagonal xy with triangles xyw and xyq is rigid when
    wq is not a valid diagonal of the hole.

  The maximum over all patterns is taken, with no monotonicity assumed. Mode `single` gives one window's term; the
  default mode gives the sum over all windows of a block.
- **`relax_eval.py`**: tree format, windows (rooted subtrees), and the 6 symmetries (rotation and reflection).
- **`phis2e.py`**: the exact value Phi(T). It is built from:
  - the tables;
  - for 7 or more edges, the bound g(s, r) = w if the window is all-rigid, otherwise
    w 2^r / (2^r + (C_{s+1} - 1) 2^{s-1}) (NOTE_V3.md, Lemma 4.4);
  - the depth-4 chain bonus: per depth-3 node and child slot, the larger of 0 and the best value of the 4-edge path
    over the leaf label.
- **`fams2e.cpp`: the pass.** It runs over every tree of depth at most 3, in long double arithmetic, with the bound
  Phi(T) - max over embedded blocks K of (Phi_K - M(K)). It uses g(7, r) for every 7-edge window, so it gives an upper
  bound on the exact value below.
- **`cert_s2e_own.py`: the exact recheck.**
  - Every tree whose fast bound is above c - 1e-9 is recomputed in exact rationals, with the 7-edge table, as the
    minimum over all embedded images of all blocks. Equality with c is allowed.
  - Trees cleared by the fast pass are at least 1e-9 below c. The rounding errors of the fast pass are
    many orders of magnitude smaller (about 1e-15 with 80-bit long doubles, about 1e-14 with 64-bit ones).
- **`s2e_flat.py`**: writes the table in the form `fams2e` reads.

## What this check shares with the main certificate

- **The definitions:** the S2E split, the tree family F_3, windows, blocks and the chain bonus (NOTE_V3.md, Sections
  3 to 5). They were implemented from the text.
- **The bound g(s, r)** for windows with 7 or more edges, implemented from its statement. Its proof (NOTE_V3.md,
  Lemma 4.4) is not checked by any program.
- **The lists of what to compute:** the 1,002 block keys and the 928 decisive 7-edge windows. They only choose what is
  computed; every value is computed here. A wrong or short list can only make the check fail.
- **The SAT solver.** CaDiCaL is used through python-sat, as in the main certificate. No proof logs are produced, so
  each value rests on the solver's UNSAT answers.

Nothing else is shared: no code, tables or block values from the rest of this repository go into the computation.

## Expected output

```
fast: S2E block mode C=27.272727: max bound 27.767808742487 at R(N(-,N),N(N,-))|R(N(-,N),N(N,-))|N(N(-,N),N(N,-)); trees with bound > C: 543; trees above C with no block: 6
trees for the exact recheck: 543   TAB7 rows: 928
exact: max 300/11 = 27.272727272727
ordered trees above c: 0 (classes 0); at equality: 10 (classes 5)
CERTIFIED c = 300/11
CERTIFIED (second separately written S2E checker) c = 300/11 at b = 10/11
```

On Apple silicon the first line reads 537 and 0 instead of 543 and 6, and may name a mirror image of the same tree.
Six trees have a fast value of exactly 300/11, and `long double` has 64 bits there, so they round to the other side of
the comparison. They are within the 1e-9 margin, so the same 543 trees go to the exact recheck on both systems, and every
other line is the same.

The 5 classes at equality are the same as in the main certificate:

```
R(R,R)|R|R    R(-,R)|R(R,R)|R    R(-,R)|R|R(R,R)    R(-,N)|R(R,R)|R    R(-,N)|R|R(R,R)
```

The next largest value is 26.597508050151. `run_300_11.log` holds the full output of a run (`sh run.sh` writes it again to `logs/cert_300_11.txt`).
