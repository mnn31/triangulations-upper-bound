# Method

Claim. For every n, every set of n points in general position in the plane has at most c^n triangulations, with
- c = 5879/210 = 27.99523..., using the charging scheme below at b = 10/11 (main claim), and
- c = 801/28 = 28.6072 (decimal, rounded up), using b = 1 (second claim).
  This value is attained by an explicit integer point set (`appendixA/`, a configuration of the type of Sharir and Sheffer's Figure 20), so it is the exact maximum charge of the scheme with the weights 7 - i.

This is a computer-assisted proof that has not been peer reviewed. The SAT answers come without proof logs. NOTE.md gives the argument in full; this file describes what each program does and which lemma it relies on.

The scheme is that of M. Sharir and A. Sheffer, *Counting triangulations of planar point sets*, Electron. J. Combin. 18(1) (2011), arXiv:0911.3352, cited below as [SS], which gives 30^n. Their scheme is b = 1. What is new here is how the maximum charge is bounded: exhaustively over a finite family of trees, with exact maxima over abstract order types for blocks of the tree.

## Part 1. Reduction to one charge bound

S is a set of n >= 1 points in general position. S+ is S plus the 3 corners of a triangle containing S, with S+ in general position. tr+(S) is the number of triangulations of S+, and tr+(m) is the sup of tr+(S) over all m-point sets and all enclosing triangles. A vint is a pair (p, T) with p in S and T a triangulation of S+. It is an i-vint if p has degree i in T.

1. Degrees. Every inner point has degree >= 3. T has 3n + 3 edges, and each corner has degree >= 3. So the sum of inner degrees is <= 6n - 3, and with w_i = 1 + b(6 - i) we get sum_i w_i v_i(T) = n + b * sum_i (6 - i) v_i(T) >= n + 3b >= n, for every b >= 0.
2. Charging. For a vint u, Supp(u) is the set of 3-vints reachable from u by flips decreasing the degree of p. Its size supp(u) is the number of triangulations of u's hole, a simple polygon ([SS], before Lemma 3.1), so supp(u) >= 1. An i-vint sends w_i / supp(u) to each member of Supp(u).
   - Total sent: at least n * tr+(S), by step 1.
   - Total received: at most C * (number of 3-vints), where C is the largest charge any 3-vint receives.
   - By [SS] Lemma 2.1(i), sum_T v_3(T) = sum_q tr+(S \ q). Hence tr+(S) <= C * tr+(n - 1), so tr+(n) <= C^n.
3. Every triangulation of S extends to a different triangulation of S+, so tr(S) <= tr+(S) <= C^n.

C must bound the charge of every 3-vint, for every set of every size and every enclosing triangle. Negative weights are allowed.

## Part 2. The charge of one 3-vint as a tree sum

By [SS] Lemma 4.1, the vints that flip down to a 3-vint v are exactly the rooted subtrees U ("windows") of v's flip-tree tau(v).
- tau(v) is a plane tree. The root has 3 cyclically ordered slots, the sides of v's triangle abc. Every other node, an edge e = (x, y) with apex q, has 2 ordered slots: (x, q) first, then (q, y).
- Each edge is labelled R (rigid: it cannot be flipped inside its two triangles) or N.
- A window with s edges is an (s + 3)-vint with weight w(s) = 1 + b(3 - s). So

  ch(v) = sum over windows U of tau(v) of w(|U|) / supp(U).

J is the largest s with w(s) > 0: J = 3 at b = 1 (w(3) = 1, w(4) = 0), and J = 4 at b = 10/11.

To bound ch(v) from above, each term must be over-estimated:
- w > 0 needs a proved LOWER bound on supp;
- w < 0 needs a proved UPPER bound on supp, and only for a window known to exist (or drop the term, which is <= 0).

### S1. Order and mirror images
Keys record the plane order (`windows.py`: branches `A|B|C` for the root slots in counterclockwise order, and `X(l,r)` for a node with children (x, q) and (q, y)). Keys are taken modulo rotation and reflection. A reflection of the plane negates the chirotope and preserves every support. The search spaces below (uniform acyclic rank-3 chirotopes satisfying the 3-term Grassmann-Pluecker relations, plus the window tests) are closed under negation with the matching relabelling, so mirror keys have equal values.

### S2. Locality
A window U with s edges has exactly s + 4 distinct points: p_v, the 3 root vertices, and one new apex per edge. Its hole is a simple polygon, star-shaped from p_v. supp(U), every label in U and every existence condition of U are functions of the chirotope of those s + 4 points alone.

Proof. Each child triangle xqy lies in the wedge from p_v spanned by its parent edge, and sibling wedges are disjoint, so the apexes are distinct. The labels (convexity of a quadrilateral), the existence conditions (convexity of x q y p_v) and the triangulation count of the hole (diagonal validity: InCone at both ends, no proper crossing of the boundary) are all orientation predicates of those points.

### S3. Window tests (what a chirotope must satisfy)
chi is the orientation sign (+ = counterclockwise). w(e) is the third vertex of the triangle on v's side of e: for a root edge, the third root vertex; for (x, q), it is y; for (q, y), it is x.
- v inside abc: chi(a,b,c) = chi(v,a,b) = chi(v,b,c) = chi(v,c,a) = +. True, because the triangles at a degree-3 point surround it.
- An edge e = (x, y) with apex q in the flip-tree: chi(x,y,q) = - (triangle xqy lies beyond xy), and chi(v,x,q) = chi(v,q,y) = + (x q y v is convex, so the child exists). True by the definition of a flip down to v.
- Rigid: chi(w,q,x) = chi(w,q,y). Non-rigid: they differ. True, because xy is flippable inside xyw and xqy iff x w y q is convex.
- Plus the 3-term Grassmann-Pluecker relations and acyclicity, which every point set satisfies.

No test mentions anything outside the window. Every real window satisfies all of them, so maxima over the search space are upper bounds on the true values, and minima are lower bounds. Omitting further true conditions, such as empty triangles, only enlarges the search space, which is the safe direction.

### S4. Tables and fallbacks (`data/`, recomputable with `recompute.py tables`)
- `tab4_canon.tsv`: every window with <= 4 edges (296 classes; 8 points). minsupp and maxsupp come from enumerating every valid-diagonal pattern (`blocks/minsupp.py`). Positive windows only need s <= J <= 4.
- `supp5_canon.tsv`, `supp6_canon.tsv`: windows with 5 and 6 edges (1604 and 10700 classes; 9 and 10 points). Column 3 is maxsupp_ub, the maximum over all inclusion-maximal valid-diagonal patterns (`blocks/q1.py`); support is monotone in the set of valid diagonals. Column 2 is not used: these windows have w < 0 for b >= 1/2.
- Windows with s >= 7 (all negative): supp = 1 if all edges are R ([SS] Lemma 4.2), else supp <= C_{s+1} ([SS] Lemma 3.1).

The relaxed value of a window is
- phi(U) = w / max(m(U), minsupp(U)) if w > 0, where m(U) is the number of matchings among U's N edges, a proved lower bound (disjoint flips commute and give distinct edge sets);
- phi(U) = w / maxsupp_ub(U) if w < 0 and s <= 6;
- phi(U) = w if w < 0, s >= 7 and U is all-rigid;
- phi(U) = w / C_{s+1} otherwise.

Phi(T) is the sum of phi(U) over the windows U of T.

## Part 3. Finite family and per-window bound (`bb.cpp`, `bbcheck.py`)

F_3 is the set of trees of depth <= 3. A branch is one of 723 ordered labelled depth-3 types, and a tree is an ordered triple of branches. bb visits every triple up to rotation, about 1.26e8 of them.

**BB1 (depth J suffices).** For D >= J and any tree T, Phi(T) <= Phi(T|D), where T|D is the truncation to depth D. Every window of T|D is a window of T with the same phi (S2). Every other window contains a node of depth > D, so it has s > J edges and phi <= 0.

**BB2 (chain bonus, J = 4, used at b = 10/11).** A window with <= 4 edges that contains a depth-4 node is the root-to-depth-4 path, so
  Phi(T) <= Phi(T|3) + sum over depth-3 nodes u of T and their two slots of max(0, max over l in {R, N} of w(4) / minsupp(path(u) + l)).
Every other window using a depth-4 node has s >= 5 and w < 0.

**BB4 (rounding).** For 1/2 <= b <= 1, a depth-3 tree has <= 21 edges, so |w| <= 17. Each term has relative error < 6e-16, so absolute error < 1.1e-14. Over <= 17600 terms and 2e4 additions of partial sums < 3e5, the total error is < 1e-6 per tree value. bb flags every tree with value > target - 1e-5. `bbcheck.py`, written separately in exact rationals, re-evaluates flagged trees and agrees with bb to 1e-12 on every tree tested.

## Part 4. Blocks

**BB5 (block lemma).** Let K be a rooted labelled tree, and let M(K) be a proved upper bound on the TOTAL true charge of K's windows, sum over U subset K of w(|U|)/supp(U), over all realisations of K. Let Phi_K be the sum of phi(U) over the windows of K, with no chain bonus. For every T in F_3 that contains K as a rooted labelled subtree (in any rotation, or its mirror image):
  charge(T) <= Phi(T) - Phi_K + M(K).
The windows of T inside K are exactly the windows of K. In a realisation of T, K's points realise K with the same labels and supports (S2), so their total is <= M(K). Every other window keeps its own bound phi. One block is used per tree. The bonus terms of BB2 are not windows of K and stay in Phi(T).

**M(K) (`blocks/j3.py`, `blocks/j3fast.py`).** M(K) is the maximum, over chirotopes on K's points that satisfy the S3 tests for all of K, of sum over U subset K of w(|U|)/supp(U), with every support read from the same chirotope. This is a superset of the real configurations, so M(K) is a valid upper bound.

supp(U) is monotone in U's set of valid diagonals, so the objective is monotone in the literal set L = {d false : d a diagonal of a positive window} plus {d true : d a diagonal of a negative window}. The maximum is attained at an inclusion-maximal set of true L-literals.
- j3.py visits every such maximal set: take a model, grow it one literal at a time by assumption calls, evaluate exactly in rationals, then block it with the clause "some L-literal outside this set is true", until UNSAT.
- j3fast.py computes the same maximum with three changes:
  1. Growth takes one guarded call per step.
  2. The search splits into cubes by the root reflex bits. Lemma A: for a rigid root edge e = (x, y) with apex q and opposite root vertex w, exactly one of x, y lies inside the triangle of the other three. The cover is checked by SAT in every run, and the run stops otherwise.
  3. One cube is run per orbit of the tree's automorphisms (rotations and reflections mapping the key to itself; a reflection also negates the chirotope). `--all` runs every cube.
  - The two programs agree on every block where both were run, including all 71 blocks at b = 1 and 69 at b = 10/11.
- `checker/j3mine.py`, written separately, uses its own encoding and enumerates every joint diagonal pattern, without the monotonicity argument. It agrees on all 733 block values where it was run (all at b = 1, and all with at most 8 edges at b = 10/11).

**BB7 (certificate rounding, `certify.py`).** bb reads M rounded up by 1e-9 and computes bc(T) = Phi(T) - max over embedded blocks of (Phi_K - M_up(K)) for every tree with Phi(T) > c - 1e-5. bb's fast pass uses blocks with <= 8 edges. A tree is cleared if bc(T) < c - 1e-5: the true bound is <= bc(T) + 2e-6 by BB4. Every other tree is listed and rechecked exactly: bbcheck.py for Phi(T) and every Phi_K, the exact rational M(K) of every embedded block (any size), and comparison with c in rationals. The claim is charge <= c, so equality passes. Each certify.py run uses its own temporary directory. bb ends the remainder file with b, the target, the block file and the row count, and certify.py stops (NOT CERTIFIED) unless these match its own run.

## Part 5. What the two runs show
- b = 10/11, c = 5879/210: 673 blocks. bb (blocks with at most 8 edges) leaves 636 ordered trees, and the exact recheck clears all of them with every block. The largest exact bound is 5879/210, on the Figure 20 trees, via their own blocks. The family maximum of the per-window bound alone is 32.449.
- First version, b = 10/11, c = 283/10: the 662 blocks with at most 8 edges (`data/blocks_b1011.tsv`). No exact recheck is needed there.
- b = 1, c = 801/28: 71 blocks. Four ordered trees remain after bb, the orientations of Sharir and Sheffer's Figure 20 configuration. Their exact bound is 801/28 via their own block, with M = 801/28 attained by a real point set.
- The separately written checker (`checker/mineblk.cpp`, `checker/recheck.py`) repeats both passes with its own code: maximum bound exactly 801/28 at b = 1, and exactly 5879/210 at b = 10/11, with no tree above c.
- One key in `data/blocks_b1.tsv`, R(N,N)|R(N,N)|R(-,R), is not canonical (canonical: R(-,R)|R(N,N)|R(N,N)), so no program matches it and the block is unused. This is harmless.
- Lower bounds on any method of this kind: at b = 1, 801/28 (realised by `appendixA/`). At b = 10/11, 5879/210 (realised by `appendixA/`), so the bound above is the exact maximum there.
