# Version 3: program notes for the S2E certificate (c = 300/11 at b = 10/11)

This file describes the programs and data added in version 3. METHOD.md still describes everything from versions 1
and 2 (bb.cpp, bbcheck.py, windows.py, certify.py, the support tables and the block programs), and all of it is
reused unchanged. NOTE_V3.md gives the mathematical argument.

## 1. What changes: the split

Sharir and Sheffer's charging sends the weight w(u) = 1 + b(6 - deg u) of each vint u to the 3-vints in its support.
Versions 1 and 2 split it evenly. Any split whose shares sum to 1 keeps the counting argument (NOTE_V3.md,
Proposition 2.3). Version 3 uses the split S2E:

- for a vint u with hole H and a triangulation t of H, let e(t) be the number of diagonals of t that cannot be
  flipped inside their two triangles (rigid diagonals);
- put x = 1/2 if w(u) > 0 and x = 2 if w(u) < 0;
- u sends w(u) x^{e(t)} / sum over t' of x^{e(t')} to the 3-vint belonging to t.

So positive weight goes mostly to flexible triangulations and negative weight mostly to rigid ones.

For a window U of the flip tree with s edges, r of them labelled R, the triangulation belonging to the 3-vint v has
exactly r rigid diagonals, so the window's term in ch(v) is

    w(s) 2^{±r} / sum over t of 2^{±e(t)},   w(s) = 1 + b(3 - s),

with the sign chosen as above. At b = 10/11, w(s) = (41 - 10s)/11 is positive for s <= 4 and negative for s >= 5.

**Flip lemma.** A diagonal xy of t, with triangles xyw and xyq, can be flipped if and only if wq is a valid diagonal
of H. So e(t), and each window term, depend only on the set of valid diagonals of the hole, that is, on the order
type of the window's points. Exact maxima over abstract order types therefore bound the real values from above, as
for the support tables in version 2.

## 2. Window values

| windows | value used | file |
|---|---|---|
| s <= 6 edges | exact maximum of the single-window S2E term over abstract order types | `s2e/s2e_tab4.tsv`, `s2e_tab5.tsv`, `s2e_tab6.tsv` (296 + 1,604 + 10,700 rows, all canonical windows) |
| s = 7, listed key | the exact maximum (every listed row is exact and at most the bound below) | `s2e/s2e_tab7.tsv` (3,185 rows) |
| s >= 7, all rigid | w(s) exactly (support 1) | |
| s >= 7, otherwise | w(s) 2^r / (2^r + (C_{s+1} - 1) 2^{s-1}) | |

The last line is Lemma 4.4 of NOTE_V3.md (the header of `s2e_tab7.tsv` calls it "part 2"). Proof in short: the
window has an N edge, so its support N is at least 2; if some triangulation of the hole had only rigid diagonals, the
support would be 1 (Sharir and Sheffer, Lemma 4.2), so every triangulation has at most s - 1 rigid diagonals; hence the denominator is at most
2^r + (N - 1) 2^{s-1}; the negative term increases with N, and N <= C_{s+1}, the Catalan number.

Each table row lists, for one canonical window: key, edges, e_v (the number of R labels), w, the exact maximum (and
its decimal), the maximum share, the exact minimum, the minimum and maximum support over the same patterns (these
equal the uniform tables of version 2, a self-check), the number of patterns enumerated, and the time.

`blocks/s2ewin.py` computes the rows. It builds the CNF of `checker/j3mine.py` (3-term Grassmann-Pluecker relations
plus 4-point acyclicity), adds one variable per possible flip, and enumerates every validity pattern of the window's
hole diagonals, blocking each pattern together with every flip literal it read. No monotonicity is assumed. The flip
lemma is asserted at every evaluation.

Only 928 of the 3,185 rows of `s2e_tab7.tsv` are decisive: with every other 7-edge key replaced by the bound, the
certificate still passes, with the same equality cases.

## 3. Block maxima

`data/blocks_s2e_b1011.tsv` has 1,002 blocks (229 with 5 edges, 282 with 6, 396 with 7, 95 with 8). Columns as in
version 2: key, edges, Phi_K (the S2E relaxed value of the block, without the chain bonus), M_exact, M_float.

M(K) is the exact maximum of the block's total S2E charge over abstract order types. `blocks/s2emine.py` computes it
on the CNF of `checker/j3mine.py`, enumerating every joint validity pattern of all windows of K, so again no
monotonicity is assumed. Every block value used is below its Phi_K.

## 4. The certificate

The bound for a tree T in F_3 is, as in version 2,

    bound(T) = Phi(T) - max over blocks K embedded in T of (Phi_K - M(K)),

where Phi now uses the S2E window values above, including the depth-4 chain bonus (for each depth-3 node and child
slot, the larger of 0 and the maximum over the leaf label of the 4-edge path's S2E value).

- `bb_s2e.cpp` is bb.cpp with the S2E window values. Compile with `-DSM=7` so that it reads `s2e_tab7.tsv`. In
  block mode, Phi_K uses the same window values as Phi(T).
- `phi_s2e.py` is bbcheck.phi with only the window term replaced. It is the exact rational evaluator.
- `certify_s2e.py` is certify.py with bb replaced by bb_s2e and bbcheck.phi by phi_s2e. It also hashes the S2E
  files. Equality with c is allowed, and the classes that attain c are printed.

Result: before blocks, 1,502 ordered trees are at or above 300/11 (the maximum is 29.1919); after blocks, 10 ordered
trees remain, all of value exactly 300/11, in 5 classes:

    R(-,N)|R(R,R)|R    R(-,N)|R|R(R,R)    R(-,R)|R(R,R)|R    R(-,R)|R|R(R,R)    R(R,R)|R|R

## 5. The floor and the two point sets

For any b and any split whose shares sum to 1, some 3-vint receives at least max(20 + 8b, 30 - 3b), which is at least
300/11, with equality only at b = 10/11 (NOTE_V3.md, Section 7). The two cores are the flip trees R(R,R)|R|R and
R(R,R)|R(R,-)|R, with charges 20 + 8b and 30 - 3b. Every edge is labelled R, so every window is all-rigid and has
support 1. Their charge therefore does not depend on the split.

`cores/core5.cfg` (20 points) and `cores/core6.cfg` (22 points) realise them with integer coordinates. The format is
that of `appendixA/appendixA.cfg`. `cores/verify_s2e.py` checks a configuration exactly:

- general position and a valid triangulation, using the code of `appendixA/verify_cfg.py`;
- the flip tree of the inserted degree-3 point;
- for every window, the uniform term and the S2E term, computed from exact orientation tests on the real points (a
  diagonal is rigid when its two triangles form a non-convex quadrilateral).

At b = 10/11 both charges are exactly 300/11 under both splits. So under every split some 3-vint receives at least
300/11, and S2E attains this: its largest charge at b = 10/11 is exactly 300/11.

## 6. Separately written checker for version 3

`checker_s2e/` is a separately written program. It recomputes the S2E window tables, the block values and the whole
pass at 300/11 with its own code, and rechecks the remaining trees exactly. It takes its description of order types
from `checker/j3mine.py`, as the programs in `blocks/` do. `checker_s2e/run.sh`
runs it; see `checker_s2e/README.md`.

## 7. Recomputing

`recompute.py s2e-tables` and `recompute.py s2e-blocks` recompute any sample of the S2E tables or blocks (see
README.md). `--checker` uses the separately written program instead of `blocks/`.
