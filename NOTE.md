# Triangulations of planar point sets: the bound $(5879/210)^n$

24 Dec 2026. This is a computer-assisted proof. It has not been peer reviewed. Gaps are listed in Section 8.

We assume the reader knows Sharir and Sheffer, *Counting triangulations of planar point sets*, arXiv:0911.3352v2
(Electron. J. Combin. 18 (2011), #P70), cited as [SS]. Page numbers refer to the arXiv v2 text.

---

## 1. The result

For a finite point set $S$ in general position, $\mathrm{tr}(S)$ is its number of triangulations. Let $\Delta = ABC$ be a
triangle containing $S$ in its interior with $S^+ = S \cup \{A,B,C\}$ in general position. Let $\mathrm{tr}^+(S,\Delta)$
be the number of triangulations of $S^+$.

**Theorem 1.** Let $c = 5879/210 = 27.99523\ldots$ For every $n \ge 1$, every set $S$ of $n$ points in general position and every such
triangle $\Delta$,
$$\mathrm{tr}(S) \;\le\; \mathrm{tr}^+(S,\Delta) \;\le\; c^{\,n}.$$
The same holds with $c = 801/28 = 28.607\ldots$

The constant is $c^n$, not $c^{n+3}$. The three corners are added around the $n$ points, and only the $n$ inner points
are counted. The previous best upper bound is $30^n$ [SS, Abstract and §1].

**Theorem 2.** In the charging scheme of [SS] (weights $7-i$, the case $b=1$ below), every 3-vint receives charge at most
$801/28 = 28\tfrac{17}{28}$. The 3-vint of [SS, Figure 20] receives exactly this, and so does the explicit configuration of Appendix A, so
$801/28$ is the maximum. [SS, p. 13] showed this value cannot be beaten with their weights and believed Figure 20 to be
extremal. [SS, §8, p. 63] asked for the best base the approach can give, "which might well be the 'lower bound'
$28\tfrac{17}{28}$". Theorem 2 confirms this.

**Theorem 3.** With the weights $1 + b(6-i)$ at $b = 10/11$, every 3-vint receives charge at most $5879/210$. The 3-vint of
Appendix A receives exactly this, so $5879/210$ is the maximum.

**Structure of the proof.**
- **Section 2 (pen and paper):** if every 3-vint receives at most $c$, then $\mathrm{tr}^+ \le c^n$.
- **Sections 3 to 5 (pen and paper):** reduce "every 3-vint receives at most $c$" to a finite statement about a family of
  labelled trees, using bounds computed for small trees.
- **Section 6 (computer):** check that finite statement exhaustively.

Theorem 1 with $5879/210$, and Theorem 3, use the weight parameter $b = 10/11$. Theorem 1 with $801/28$, and Theorem 2, use $b = 1$.

---

## 2. The charging scheme and the counting argument

**Triangle maximum.** For $m \ge 0$ let $\mathrm{tr}^+(m) = \max \mathrm{tr}^+(S,\Delta)$, over all $m$-point sets $S$
and all admissible triangles $\Delta$. The number depends only on the order type of $S^+$, and there are finitely many
order types, so the maximum exists. Also $\mathrm{tr}^+(0) = 1$.

**Lemma 2.1** ([SS, p. 4]). $\mathrm{tr}(S) \le \mathrm{tr}^+(S,\Delta)$.

*Proof.* Take a triangulation $T$ of $S$. Add the edges $AB$, $BC$, $CA$ and extend to a maximal plane straight-line
graph on $S^+$, which is a triangulation $T^+$. A segment between two points of $S$ lies in $\mathrm{conv}(S)$, where $T$
is already maximal. So $T^+$ adds no edge between two points of $S$, and $T$ is recovered from $T^+$. The map
$T \mapsto T^+$ is therefore injective. $\square$

**Degrees** ([SS, eqs. (1)-(2), p. 4]). In a triangulation $T$ of $S^+$, with $n = |S| \ge 1$:
- $T$ has $3(n+3) - 6$ edges.
- Each inner point has degree at least 3.
- Each corner has degree at least 3: the triangle inside each hull edge has its apex in $S$.

Hence $\sum_{p \in S} \deg_T p \le 2(3n+3) - 9 = 6n - 3$.

**Weights.** Fix $b \ge 0$ and give an inner point of degree $i$ the weight $w_i = 1 + b(6 - i)$. Then for every $T$,
$$\sum_{p\in S} w_{\deg p} \;=\; n + b\Big(6n - \sum_p \deg p\Big) \;\ge\; n + 3b \;\ge\; n. \tag{2.1}$$
At $b = 1$, $w_i = 7 - i$, the weights of [SS, p. 7].

**Vints and supports** ([SS, §3]). A vint is a pair $(p,T)$ with $p \in S$; it is an $i$-vint if $\deg_T p = i$. The
relation $u \to^* v$ means $v$ is a 3-vint reached from $u$ by flips that lower the degree of $p$. The support
$\mathrm{supp}(u)$ is the number of such 3-vints. [SS, pp. 6-7, the paragraph before Lemma 3.1] shows that it equals the
number of triangulations of the hole of $u$, the star-shaped polygon left by deleting $p$. By [SS, Lemma 3.1(i)],
$1 \le \mathrm{supp}(u) \le C_{i-2}$, where $C_k$ is the $k$-th Catalan number.

**Charging.** Each $i$-vint $u$ sends $w_i/\mathrm{supp}(u)$ to each 3-vint $v$ with $u \to^* v$, so it sends $w_i$ in
total. The charge $\mathrm{ch}(v)$ of a 3-vint is the total it receives.

**Proposition 2.2.** Suppose that for some $c$, every 3-vint of every $S^+$ (any number of inner points, any admissible
triangle) has $\mathrm{ch}(v) \le c$. Then $\mathrm{tr}^+(n) \le c^n$ for all $n \ge 0$.

*Proof.* Fix $S$ with $n \ge 1$ points and a triangle $\Delta$.
- *What is sent.* By (2.1), the vints of $T(S^+)$ send at least $n\,\mathrm{tr}^+(S,\Delta)$ in total.
- *What is received.* Everything sent is received, since supports are $\ge 1$. So the total received equals the total
  sent, and it is at most $c\,N_3$, where $N_3 = \sum_T v_3(T)$ is the number of 3-vints.
- *Counting 3-vints.* By the identity in the proof of [SS, Lemma 2.1(i)], eq. (3),
  $N_3 = \sum_{q\in S} \mathrm{tr}^+(S\setminus q, \Delta)$: deleting a degree-3 point $q$ is inverse to inserting $q$
  into the face of a triangulation of $S^+\setminus q$ that contains it, with the same triangle. Hence
  $N_3 \le n\,\mathrm{tr}^+(n-1)$.

Together, $n\,\mathrm{tr}^+(S,\Delta) \le c\,n\,\mathrm{tr}^+(n-1)$. Since $n\,\mathrm{tr}^+(S,\Delta) > 0$, we have
$N_3 > 0$ and $c > 0$. Taking the maximum over $(S,\Delta)$ gives $\mathrm{tr}^+(n) \le c\,\mathrm{tr}^+(n-1)$, and
induction from $\mathrm{tr}^+(0) = 1$ finishes the proof. $\square$

With Lemma 2.1 this gives Theorem 1, once $\mathrm{ch}(v) \le c$ is shown. Nothing here needs $w_i \ge 0$.

---

## 3. Flip-trees, windows, labels and locality

**Flip-trees** ([SS, §4, pp. 8-9]). For a 3-vint $v = (p,T_v)$ with neighbours $a,b,c$ in counterclockwise order:
- The root of the flip-tree $\tau(v)$ is the triangle $abc$.
- A side $e = xy$ of the root, or the edge $e = xy$ through which a non-root node's triangle has an apex $q$, gets a child
  when the triangle $xq'y$ beyond $e$ forms, with $p$, a convex quadrilateral $p\,x\,q'\,y$.
- The root has at most 3 children, other nodes at most 2.
- We keep the order. The root slots are $ab, bc, ca$. A node created through $xy$ (with $x$ before $y$ counterclockwise
  around $p$) and apex $q$ has slots $(x,q)$, then $(q,y)$.

By [SS, Lemma 4.1], rooted subtrees $U$ of $\tau(v)$ correspond bijectively to the vints that flip down to $v$. A subtree
with $s$ edges is an $(s+3)$-vint whose hole is the union of $U$'s triangles [SS, p. 9]. Writing
$w(s) := w_{s+3} = 1 + b(3 - s)$,
$$\mathrm{ch}(v) \;=\; \sum_{U} \frac{w(|U|)}{\mathrm{supp}(U)}, \tag{3.1}$$
summed over the rooted subtrees $U$ of $\tau(v)$. We call such a $U$ a **window**.

**Labels** ([SS, p. 10]). A tree edge $e$, dual to the edge $xy$ shared by the triangles $xyw$ (on $p$'s side) and $xqy$,
is **rigid (R)** if $xy$ cannot be flipped inside $xyw \cup xqy$, and **non-rigid (N)** otherwise. If every edge of $U$
is rigid, then $U$ lies in the rigid core and $\mathrm{supp}(U) = 1$ [SS, Lemma 4.2].

**Tests.** Write $\chi(i,j,k) \in \{+,-\}$ for the orientation of three points, with $+$ meaning counterclockwise. A
window $U$ with $s$ edges involves the $s+4$ points $P(U) = \{p,a,b,c\} \cup \{q_e : e \in U\}$. These are distinct,
because the hole is a simple polygon with $s+3$ vertices. For $e = (x,y)$ with apex $q$ and third vertex $w$ (the
remaining root vertex for root edges, $y$ for $(x,q)$, $x$ for $(q,y)$), the window satisfies:
- $p$ inside $abc$: $\chi(a,b,c) = \chi(p,a,b) = \chi(p,b,c) = \chi(p,c,a) = +$;
- $e$ exists: $\chi(x,y,q) = -$ and $\chi(p,x,q) = \chi(p,q,y) = +$ ($q$ is beyond $xy$, and $p\,x\,q\,y$ is convex);
- $e$ rigid $\iff \chi(w,q,x) = \chi(w,q,y)$ ($w\,x\,q\,y$ is non-convex).

**Lemma 3.1 (locality).** For a window $U$ of a real flip-tree:
- (a) the orientations of $P(U)$ satisfy the tests of $U$'s edges;
- (b) $\mathrm{supp}(U)$ is a function of these orientations alone.

*Proof.* (a) is the list above: each test is a convexity condition from the definitions.

(b) The hole $H(U)$ has the vertex sequence $a, [\text{apexes in the } ab\text{-branch}], b, \ldots, c, \ldots$ in angular
order around $p$, fixed by the tree. Its number of triangulations is computed by the interval recursion over its
diagonals. A pair of vertices is a diagonal iff it is in the cone at both ends and properly crosses no boundary edge.
Both conditions are Boolean functions of orientations of $P(U)$. $\square$

No test mentions a point outside $P(U)$, and none says that a slot is empty.

**Abstract order types.** For a set of labelled points, these are the sign functions $\chi$ on triples that are
alternating, satisfy the 3-term Grassmann-Plücker relations, and are acyclic. Every real configuration in general
position gives one. The tests and the support formula of Lemma 3.1(b) are formal functions of $\chi$. Hence:

> **(AOT)** a maximum or minimum of a support, or of a sum of $w/\mathrm{supp}$ terms, taken over all abstract order types
> satisfying the tests, bounds the corresponding real quantity in the safe direction.

We never use the converse (realisability).

**Symmetry.** Rotating the root slots relabels $a,b,c$. Reflection maps a configuration to its mirror image: it keeps
labels and supports, reverses the slot order, and swaps $(x,q) \leftrightarrow (q,y)$. Tables are keyed by a canonical
representative under these 6 maps.

**Notation.** A branch is `-` (absent) or `L(X,Y)` with $L \in \{R,N\}$, where $X, Y$ are its two sub-branches. A leaf
`L(-,-)` is written `L`. A tree is `A|B|C` for the root slots $ab, bc, ca$. The Figure 20 tree of [SS] (three rigid level-1
edges, two rigid level-2 edges under one of them, and one non-rigid level-2 edge under another) is one of the two
classes `R(-,N)|R(R,R)|R` or `R(-,N)|R|R(R,R)`. Which one depends on the orientation in the figure. The two classes
have identical block values (Section 6, Appendix A).

---

## 4. Per-window bounds, truncation and the depth-4 bonus

**Directions.** Let $J$ be the largest $s$ with $w(s) > 0$. At $b = 1$: $w(3) = 1$, $w(4) = 0$, so $J = 3$. At
$b = 10/11$: $w(4) = 1/11$, $w(5) = -9/11$, so $J = 4$. Each term of (3.1) is bounded above as follows:

| sign of $w(s)$ | bound on $w/\mathrm{supp}(U)$ | what is needed |
|---|---|---|
| $w > 0$ ($s \le J$) | $w / L(U)$ | a proved **lower** bound $L(U) \le \mathrm{supp}(U)$ |
| $w < 0$ | $w / \bar U(U)$ | a proved **upper** bound $\bar U(U) \ge \mathrm{supp}(U)$, and $U$ known to exist |
| $w = 0$ | $0$ | nothing |

For $L(U)$ we use $\max\{m(U), \mathrm{minsupp}(U)\}$, where:
- $\mathrm{minsupp}(U)$ is the minimum support over abstract order types satisfying $U$'s tests (Table 1, $s \le 4$),
  valid by (AOT);
- $m(U)$ is the number of matchings among $U$'s N-edges in the tree. Each N-edge flips inside its own two triangles,
  flips in disjoint pairs of triangles can be done together, and different sets of flips leave different sets of
  original diagonals.

For $\bar U(U)$ we use:
- $1$ if $U$ is all-rigid [SS, Lemma 4.2];
- else the maximum support over abstract order types with $U$'s tests, for $s \le 6$ (Tables 2 and 3), valid by (AOT);
- else $C_{s+1}$ [SS, Lemma 3.1(i)].

Write $\varphi(U)$ for the resulting bound on $U$'s term. It depends only on $U$'s labelled shape.

**The family $F_3$.** These are the ordered labelled trees of depth $\le 3$: root with 3 slots, other nodes with 2 slots,
each slot absent, R or N. A root slot carries one of $f(3) = 723$ branch types, where $f(0) = 1$ and
$f(k) = 1 + 2f(k-1)^2$. For $T \in F_3$, let $\Phi(T)$ be the sum of $\varphi(U)$ over the windows $U$ of $T$, plus the
bonus $\beta(T)$ when $J = 4$ (defined below). The depth-3 truncation $\tau(v)|_3$ of every flip-tree lies in $F_3$.

**Lemma 4.1 (truncation, $b = 1$).** $\mathrm{ch}(v) \le \Phi(\tau(v)|_3)$.

*Proof.* A window not contained in $\tau(v)|_3$ contains a node of depth $\ge 4$, so it has $\ge 4$ edges and $w \le 0$.
Dropping its term can only increase the sum. Every remaining term is bounded by $\varphi$. $\square$

**Lemma 4.2 (depth-4 bonus, $b = 10/11$).** For a depth-3 node $u$ of $T$ and a slot $\sigma$ of $u$, let
$\beta_{u,\sigma} = \max\big(0,\ \max_{\ell \in \{R,N\}} w(4)/\mathrm{minsupp}(\pi_u + \ell)\big)$. Here
$\pi_u + \ell$ is the root-to-$u$ path extended by an $\ell$-edge in slot $\sigma$. Let $\beta(T)$ be the sum of
$\beta_{u,\sigma}$ over all depth-3 nodes and both slots. Then $\mathrm{ch}(v) \le \Phi(\tau(v)|_3)$.

*Proof.* Drop every window with $\ge 5$ edges outside the truncation; all have $w < 0$. A window with $\le 4$ edges that
contains a depth-4 node contains the 4 edges of its root path, so it *is* that path. There is at most one per slot, and
its term is $\le \beta_{u,\sigma}$ (the term is 0 if the slot is empty). The windows inside $\tau(v)|_3$ are bounded by
$\varphi$. $\square$

---

## 5. Blocks: exact maxima of small trees

Per-window bounds treat windows as independent, but windows sharing points cannot all be extreme at once. This is
captured by exact maxima for small trees. The **block value** of a labelled tree $K$ of depth $\le 3$ is
$$M(K) = \max_{\chi} \sum_{U \subseteq K} \frac{w(|U|)}{\mathrm{supp}_\chi(U)},$$
the maximum over abstract order types $\chi$ on $P(K)$ satisfying the tests of all of $K$'s edges. Every support is read
from the same $\chi$, and all-rigid windows count $w$ exactly. Let $\Phi_K = \sum_{U \subseteq K} \varphi(U)$, with no
bonus.

**Lemma 5.1 (blocks).** Let $T \in F_3$ contain $K$ as a rooted labelled subtree ($K$'s root at $T$'s root, slot order
respected up to the 6 symmetries). Then for every 3-vint $v$ with $\tau(v)|_3 = T$,
$$\mathrm{ch}(v) \;\le\; \Phi(T) - \Phi_K + M(K).$$

*Proof.* Start from Lemma 4.1 or 4.2. The windows of $T$ contained in $K$ are exactly the windows of $K$. In the real
configuration, $K$'s points satisfy $K$'s tests (Lemma 3.1(a)), and their supports are those of a $\chi$ in $M(K)$'s
search space (Lemma 3.1(b)). So their true total is $\le M(K)$ by (AOT). Every other window keeps its bound $\varphi$,
and the bonus terms are not windows of $K$. $\square$

We use one block at a time. Different blocks all contain the root, so they overlap.

**Computing $M(K)$.** One SAT instance encodes, for all of $K$:
- the order-type axioms and $K$'s tests;
- for every window $U$ with $w \ne 0$ that is not all-rigid, one variable per vertex pair of $H(U)$, equivalent to "is a
  diagonal".

The support of $U$ is increasing in its set of true diagonal variables. So the objective is increasing in the set of true
literals of $\mathcal L = \{\neg d : d \text{ in a positive window}\} \cup \{d : d \text{ in a negative window}\}$, and
the maximum is attained at a model whose true $\mathcal L$-set is inclusion-maximal.

The program loops as follows until UNSAT:
1. take a model;
2. grow its $\mathcal L$-set to a maximal one by assumption calls;
3. evaluate the objective exactly in rational arithmetic;
4. add the clause "some $\mathcal L$-literal outside this set is true", which excludes only dominated models.

The maximum of the evaluated values is $M(K)$. Tables 2 and 3 (maximum supports at 5 and 6 edges) are computed the same way,
one window at a time.

**Bound of a tree.**
$$\mathrm{bound}(T) = \min\Big(\Phi(T),\ \min_{K} \big[\Phi(T) - \Phi_K + M(K)\big]\Big),$$
taken over the certified blocks $K$ embedded in $T$. Then $\mathrm{ch}(v) \le \max_{T \in F_3} \mathrm{bound}(T)$ for
every 3-vint $v$.

---

## 6. The exhaustive pass

**Enumeration.** A tree in $F_3$ is an ordered triple $(i,j,k)$ of branch indices in $\{1, \ldots, 723\}$. Every cyclic
class has a representative with $i \le j$ and $i \le k$: rotate a least index to the front. The program visits all
$\sum_{m=1}^{723} m^2 = 126{,}239{,}174$ such triples, with no pruning.

$\Phi$ is summed in double precision via a decomposition over sub-branch triples. The small part ($\le 6$ edges) uses
the tables; the large part ($\ge 7$ edges) depends only on size and all-rigidity.

**Rounding.** For $1/2 \le b \le 1$, every $|w| \le 17$. A depth-3 tree has at most 21 edges and at most
$26^3 = 17{,}576$ windows ($26$ rooted subtrees per branch). Per-term relative error is $< 6\cdot10^{-16}$, and
summation error is $< 7.2 \cdot 10^{-7}$. So every computed $\Phi(T)$ is within $10^{-6}$ of the true value.

**Certification steps.**
1. Every tree with computed $\Phi(T) \le c - 10^{-5}$ has true $\Phi(T) < c$.
2. For every other tree, the program computes $\Phi(T) - \max_K(\Phi_K - M^\uparrow(K))$ in doubles, with $M^\uparrow$
   the decimal of $M$ rounded up by $10^{-9}$. If this is $< c - 10^{-5}$, the tree is cleared, since the error is
   $< 2\cdot 10^{-6}$.
3. The remaining trees are rechecked in exact rational arithmetic by a separately written evaluator. It recomputes
   $\Phi(T)$, $\Phi_K$ and every embedding, and compares $\mathrm{bound}(T)$ with $c$ exactly.
4. Before the pass, each block's $\Phi_K$ in the block file is recomputed exactly and compared.

**Results.**

| | $b = 1$, $c = 801/28$ | $b = 10/11$, $c = 5879/210$ |
|---|---|---|
| $\max_{F_3} \Phi$ (no blocks) | 31.830171014, on `R(R,R)\|R(N,N)\|R(N,N)` | 32.449222190, same tree |
| ordered trees with $\Phi > c - 10^{-5}$ | 168,215 | 1,488,106 |
| certified blocks (5 / 6 / 7 / 8 / 9 edges) | 71 (6 / 12 / 39 / 13 / 1) | 673 (6 / 16 / 97 / 543 / 11) |
| trees left for the exact recheck | 4 | 636 |
| exact maximum of the bound | $801/28$, on `R(-,N)\|R(R,R)\|R` | $5879/210$, on `R(-,N)\|R(R,R)\|R` |
| outcome | certified | certified |

At $b = 1$ the maximum $801/28$ is attained on `R(-,N)|R(R,R)|R`, whose own block value is $801/28$. Appendix A gives a
real 3-vint, of the sibling class `R(-,N)|R|R(R,R)`, with exactly this charge. This gives Theorem 2. Theorem 3 follows in the same way at $b = 10/11$, where the same two
trees have block value $5879/210$.

The program `bb` uses only blocks with at most 8 edges. At $b = 10/11$ it leaves 636 ordered trees, which `certify.py`
rechecks exactly with every block, including the 11 with 9 edges. All 11 are needed: without them, some
trees stay above $c$. With them, every tree whose best block has 9 edges ends at $26.5836$ or less, which is $1.41$ below $c$.

The first version of this note had $c = 283/10$ at $b = 10/11$, from the 662 blocks with at most 8 edges
(`data/blocks_b1011.tsv`). There the maximum bound was $28.298808\ldots$

**Reproduction.** Both passes were rerun on a second machine from the same inputs. The outputs agreed line by line with the
recorded logs, apart from timings.

One key in the $b = 1$ block file, `R(N,N)|R(N,N)|R(-,R)`, is not in canonical form (the canonical form is
`R(-,R)|R(N,N)|R(N,N)`). Neither program matches it, so that block is unused. This can only weaken the bound, never make
it wrong. The block data are left exactly as certified.

**Further cross-checks** (in this folder unless stated).
- A separately written checker (`checker/`) repeats the whole pass with its own branch codes, matchings, canonical keys
  and chain bonus in long double, and rechecks every tree within $0.05$ of $c$ exactly. Its maximum bound is exactly
  $801/28$ at $b = 1$ (4 trees in the band) and exactly $5879/210$ at $b = 10/11$ (35 trees in the band), with no tree
  above $c$.
- Every block value at $b = 1$, and every one with at most 8 edges at $b = 10/11$, was computed by at least two programs: all 733 by `blocks/j3fast.py`, and all 733 by the separately
  written `checker/j3mine.py`, which uses its own encoding and enumerates every joint diagonal pattern, without the
  monotonicity argument. The first program `blocks/j3.py` also gives the same values on all 71 blocks at $b = 1$ and on
  69 blocks at $b = 10/11$. There were no mismatches.
- The 11 blocks with 9 edges at $b = 10/11$ were computed by `blocks/j3fast.py`. `checker/j3mine.py` has not yet been run to
  the end on them, and this folder has no log for them. A separately written branch-and-bound program with its own encoding,
  which is not in this folder, gives equal values for all 673 blocks, and its own pass over the family gives a
  maximum of exactly $5879/210$.
- All 12,600 table rows were recomputed from scratch (`recompute.py tables --all`), with no mismatch.
- A separately written evaluator matches the program's $\Phi$ (bonus included) on 200 sampled trees at $b = 10/11$ to the
  printed precision.

**Table of computed inputs and programs** (file names as in this folder; `SHA256SUMS` lists every file):

| file | content | size | sha256 |
|---|---|---|---|
| `data/tab4_canon.tsv` | Table 1: min and max support, all 296 canonical windows with $\le 4$ edges ($\le 8$ points) | 6,039 B | `4a0f694e97bc489c2382f2ed53d7111a98b55272b7bb50944d815db48fb648c4` |
| `data/supp5_canon.tsv` | Table 2: max-support bounds, 1,604 windows with 5 edges (9 points) | 40,736 B | `84908630f62255d9467df982b033f054b304392b81d15063a6c15f36d522a228` |
| `data/supp6_canon.tsv` | Table 3: max-support bounds, 10,700 windows with 6 edges (10 points) | 315,257 B | `294d3f17f8b10691e9b935f1682ed16562e07e5c673b61d81336d763bea1c645` |
| `data/blocks_b1.tsv` | 71 block values $M(K)$ at $b = 1$, exact rationals | 4,709 B | `6964f119fde80d4b7c2ee63ca60bf853f8398cc397bca28f0e288780a28d2ba7` |
| `data/blocks_b1011_v2.tsv` | 673 block values $M(K)$ at $b = 10/11$, exact rationals | 52,359 B | `5c1052bc7792dc2a273a364a32fc41bc3d3bb2e39ca78abafbf9ead8ddf8be88` |
| `data/blocks_b1011.tsv` | the 662 of these with at most 8 edges (first version, $c = 283/10$) | 51,213 B | `2063dc395db383c5023c657d259be4ff7218afa90a69d2eada7b8c585e2f156b` |
| `bb.cpp` | exhaustive pass over $F_3$, block mode | 14,790 B | `ada4845791c60ac9df5cebecc01ba5b394b5ddbee2a9483f8e10f116c24e1ea5` |
| `bbcheck.py` | exact rational evaluator | 5,292 B | `37b0d1c6a4bec8c221c6f9e3226ecad55b443aa88bb5e9411257213ff3d2010e` |
| `windows.py` | canonical keys (rotation and reflection) | 1,759 B | `119b1ca70b1f5ab56c58731c45657e7df3b76c1b43836e2f6ce9f5f1a78cdf48` |
| `certify.py` | driver, steps 1 to 4 above | 4,312 B | `1665f4a97bf5528bcc10d57e8e2c26e2be2b14586c501d615936b433e6b9a627` |
| `blocks/j3.py` | $M(K)$, first program | 5,936 B | `d790537088b796448ccd0b823365de72e0837bf9c6ac2f65c1489c193935e6c7` |
| `blocks/j3fast.py` | $M(K)$, second program | 6,728 B | `afcddc81892f398d9d2ef557f82bcd459deceb823bcf1363196f6ab3cc3dd5cd` |
| `blocks/chiro.py` | chirotope axioms | 4,749 B | `b540cefa87301916419201181f3df8f41587f52b5ce2937f738c9c8c86fda0d8` |
| `blocks/minsupp.py` | hole geometry and supports (Table 1) | 6,959 B | `ed53a51ab97e3209578d7c6f833726baf9b963977ec24968061881e9ac1d810e` |
| `blocks/q1.py` | max-pattern search (Tables 2 and 3) | 5,773 B | `a35d57ed74329f245a81301949dda24c849554c48f3e47e7ba2860a9c4c547ad` |
| `blocks/rbits.py` | root reflex bits (used by j3fast.py) | 5,193 B | `7e894f9a381fff5ce1bcb9a2bfa8a905d271bf22278186bab79d1577a6816a4e` |
| `checker/mineblk.cpp` | separately written checker: family pass | 12,139 B | `53576cce9c1dda5fc7fa3d50885c972f7ee7e4ce920028e45690d8ffe79dac7d` |
| `checker/recheck.py` | separately written checker: exact recheck | 1,574 B | `124424412ac67b83713925fac1499c25cf78c693aced91e4f8d881f1da096e43` |
| `checker/exact.py` | separately written checker: exact evaluator | 5,294 B | `06e0f94f598f91977bc01344e33db15ba1ba4a8d36ef52f683621083db280d91` |
| `checker/j3mine.py` | separately written checker: $M(K)$ by full pattern enumeration | 5,091 B | `783aa6abb9af4af6ffc182cf13b7b3aaca1b240769341bece1400c34b750f4a8` |
| `checker/check_q1_maxsupp.py` | separately written checker: encoding | 7,808 B | `80bd19e5cf85d25c5bcc8bafe54b6eaa6118114616085f27f27bbed00f365b9c` |
| `appendixA/appendixA.cfg` | the Appendix A configuration | 435 B | `5f95e44d6317e7dc569f2e5b1dacef1d30066d9f5d02888b66045ce9e7fa7d94` |
| `appendixA/verify_cfg.py` | exact verifier for Appendix A | 4,522 B | `4c7f0f46c58b028c8a59435a422c4e8c55b25f686bd4b366f51efd1e3a3a50e8` |

Run times on 4 cores: the pass takes about 30 s at $b = 10/11$ and 4 s at $b = 1$. With the second program, `blocks/j3fast.py`, recomputing the block values takes 20 minutes for the 662 blocks with at most 8 edges at $b = 10/11$, about 26 more minutes for the 11 with 9 edges, and 1 minute at $b = 1$. The first program, `blocks/j3.py`, needs up to 40 minutes for the 9-edge block at $b = 1$, and was not run on the other 11. README.md lists measured times for every step.

---

## 7. What is new, what is from [SS], and the limits

**From [SS]:**
- the reduction to 3-vints (Lemma 2.1 and its identity (3));
- vints, supports as hole triangulations, and Lemma 3.1;
- flip-trees, rooted subtrees as vints (Lemma 4.1);
- rigid edges and support 1 on the rigid core (Lemma 4.2);
- the weights $7-i$;
- the Figure 20 example with charge $28\tfrac{17}{28}$;
- the suggestion to find the best base of the approach by an exhaustive computer search [SS, §8, p. 63].

[SS] proves $\mathrm{ch}(v) < 30$ by a hand case analysis ([SS, §§5-7]). We do not use that analysis.

**New, as far as we have checked:**
- the one-parameter weights $1 + b(6-i)$ and the choice $b = 10/11$;
- locality (Lemma 3.1) and computing support bounds over abstract order types;
- the truncation and depth-4 bonus (Lemmas 4.1 and 4.2);
- the block lemma with exact block maxima (Lemma 5.1);
- the exhaustive pass;
- the resulting bound $(5879/210)^n$, and Theorems 2 and 3.

**Literature check** (23 Dec 2026). Sources searched:
- the works citing [SS] (EJC DOI 10.37236/557) and the 2022 lower-bound paper, 81 records;
- arXiv cs.CG and math.CO from 2024 to Dec 2026;
- Zenodo, GitHub code and repositories, MathOverflow and Math.SE, the Palomar registry, and the "Numbers of plane graphs"
  page of A. Sheffer;
- web searches.

No upper bound below $30^n$ was found, apart from the first version of this note. The record stands at $\Omega(9.083095^n) \le \max_{|S|=n} \mathrm{tr}(S) < 30^n$:
the lower bound is Rutschmann and Wettstein (arXiv:2203.07584, J. ACM 2023), the upper bound [SS]. Not reached: two
theses, and Semantic Scholar (rate-limited). Not finding a result is not proof that none exists.

**Limits.**
- With the weights $7 - i$ ($b = 1$), nothing better is possible for this scheme: $801/28$ is the true maximum charge (Theorem 2).
- At $b = 10/11$, the real 3-vint of Appendix A has charge exactly $5879/210 = 27.995\ldots$. So no analysis of this
  scheme at $b = 10/11$ can go below $5879/210$, and Theorem 3 reaches this floor.
- [SS, p. 13] remark that their method bounds the worst 3-vint, while the argument only needs the average charge. Our
  method has the same limitation.
- Other values of $b$ were not certified.
- The proof is computer-assisted. Its correctness rests on the programs and tables listed above.

---

## 8. Gaps and open checks (not smoothed over)

1. **Not peer reviewed.** This is a computer-assisted proof that has not been peer reviewed. Every program, table and
   log is in this folder, and `run.sh` reruns the certificates, the separately written checker and the Appendix A
   check with one command.
2. **Realisations of the floors.** CLOSED. Appendix A gives an explicit integer configuration with charge $801/28$ at
   $b = 1$ and $5879/210$ at $b = 10/11$. We checked it exactly with our own program, and it fixes the 4-edge supports
   at 5, 5, 6.
3. **SAT answers.** Tables 2 and 3 and all block values rely on the SAT solver's UNSAT answers being correct. No proof logs
   (e.g. DRAT) were produced or checked. Mitigations:
   - for the 733 blocks at $b = 1$ and with at most 8 edges at $b = 10/11$, at least two programs in this folder agree, one of
     them written separately with its own encoding and full pattern enumeration. For the 11 blocks with 9 edges at
     $b = 10/11$, the second program is not in this folder (Section 6);
   - Table 2 agrees with a second method on all 1,604 windows;
   - random real point sets never exceeded a table bound (1 million configurations for Table 2).

   An independent check with proof logs would close this gap.
4. **Rounding argument.** It is a hand bound for the implemented summation order, not an interval-arithmetic run. The
   margin is $10\times$ ($10^{-5}$ threshold against $< 10^{-6}$ error). An interval-arithmetic rerun of the pass would
   remove this dependence.
5. **Not needed, but stated for clarity.** No step uses realisability of abstract order types, flip-trees beyond depth
   3, or any sampled value.

---

## Appendix A. A real 3-vint with charge $801/28$ at $b = 1$ and $5879/210$ at $b = 10/11$

Points (integer coordinates; $0, 1, 2$ are the enclosing triangle):

| index | role | x | y |
|---|---|---|---|
| 0 | corner A | 0 | 0 |
| 1 | corner B | 1073741824 | 0 |
| 2 | corner C | 0 | 1073741824 |
| 3 |  | 145107259 | 140084762 |
| 4 |  | 714230298 | 12381195 |
| 5 |  | 346122697 | 465968224 |
| 6 |  | 415973767 | 271669988 |
| 7 |  | 570234008 | 331278136 |
| 8 |  | 155078952 | 453318952 |
| 9 |  | 733054563 | 70617249 |
| 10 |  | 367985250 | 330917134 |
| 11 |  | 309631300 | 509708830 |
| 12 |  | 430889447 | 358943151 |
| 13 |  | 336940881 | 425289279 |
| 14 | **p** | 325526797 | 338621467 |

Triangulation of the points $0, \ldots, 13$ (23 triangles):
7 12 9; 13 5 8; 13 0 3; 7 13 12; 4 3 0; 13 8 0; 4 9 6; 12 10 9; 9 10 6; 2 7 1; 4 1 9; 6 10 3; 13 3 10; 12 13 10; 7 5 13; 7 11 5; 8 2 0; 11 2 8; 4 6 3; 7 9 1; 1 4 0; 7 2 11; 5 11 8.

The point $p$ (index 14) lies in the face $(13, 3, 10)$ and is inserted there as a degree-3 point.

**Exact check, by our own program** (`appendixA/verify_cfg.py` on `appendixA/appendixA.cfg`: integer orientations, Fractions; written independently of the
programs of Section 6). It checks:
- all 15 points are in general position;
- the 23 triangles form a triangulation: positive orientation, each inner edge used once in each direction, area sum equal
  to the outer triangle, no point inside a face;
- $p$ has degree 3.

It then builds the flip-tree from the definitions of [SS, §4], enumerates all rooted subtrees, and counts each hole's
triangulations by the interval recursion with exact diagonal tests. Result:
- flip-tree `R(N,-)|R(R,R)|R` (6 edges; canonical form `R(-,N)|R|R(R,R)`);
- supports of the windows containing the N-edge: 3 (2 edges); 4, 4 (3 edges); **5, 5, 6 (4 edges)**; 7, 8, 8 (5 edges);
  12 (6 edges). All-rigid windows have support 1, as checked;
- charge $801/28$ at $b = 1$ and $5879/210$ at $b = 10/11$, exactly.

The same configuration was also checked exactly by other programs of ours that are not in this folder. The trees `R(-,N)|R|R(R,R)` and
`R(-,N)|R(R,R)|R` are not related by a symmetry, but they have the same certified block values: $801/28$ at $b = 1$ and
$5879/210$ at $b = 10/11$.
