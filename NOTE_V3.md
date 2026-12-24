# Triangulations of planar point sets: the bound $(300/11)^n$

24 Dec 2026. This is a computer-assisted proof. It has not been peer reviewed. Gaps are listed in Section 9.

We assume the reader knows Sharir and Sheffer, *Counting triangulations of planar point sets*, arXiv:0911.3352v2
(Electron. J. Combin. 18 (2011), #P70), cited as [SS]. Page numbers refer to the arXiv v2 text. The previous version,
`NOTE.md` in this folder (*the bound $(5879/210)^n$*, with the uniform split), is cited as [V2]. All files named below
are in this folder, and all numbers in Section 6 come from `logs/certify_s2e_300_11.txt`.

---

## 1. The result

For a finite point set $S$ in general position, $\mathrm{tr}(S)$ is its number of triangulations. Let $\Delta = ABC$ be a
triangle containing $S$ in its interior with $S^+ = S \cup \{A,B,C\}$ in general position. Let $\mathrm{tr}^+(S,\Delta)$
be the number of triangulations of $S^+$.

**Theorem 1.** For every $n \ge 1$, every set $S$ of $n$ points in general position and every such triangle $\Delta$,
$$\mathrm{tr}(S) \;\le\; \mathrm{tr}^+(S,\Delta) \;\le\; \Big(\frac{300}{11}\Big)^{n}, \qquad \frac{300}{11} = 27.2727\ldots$$

For comparison, [SS] proves $30^n$ and [V2] proves $(5879/210)^n$. With the uniform split, $5879/210$ cannot be
improved at $b = 10/11$ ([V2], Appendix A). The gain here comes from a non-uniform split.

**Theorem 2 (the floor; 300/11 is optimal for this class).** Consider any scheme with these three properties:
- (i) it gives an inner point of degree $i$ the weight $1 + b(6-i)$, for some $b \ge 0$;
- (ii) each vint $u$ distributes exactly its own weight among the 3-vints of its own support $\mathrm{Supp}(u)$, with
  shares summing to 1;
- (iii) it concludes from a cap $\mathrm{ch}(v) \le c$ on every 3-vint.

Then some 3-vint of some real point set receives at least $\max(20+8b,\ 30-3b) \ge 300/11$, with equality only at
$b = 10/11$. So no such scheme proves a bound $c^n$ with $c < 300/11$. (The computation in Section 7 holds for every
real $b$; $b \ge 0$ is needed only for (2.1).)

*Scope.* Theorem 2 covers every share rule allowed by (ii), including non-local rules, shares of either sign, and
shares that depend on the whole configuration. Weights other than $1 + b(6-i)$ are the subject of Theorem 3. Neither
theorem covers weight sent to 3-vints outside $\mathrm{Supp}(u)$, or arguments that do not bound each 3-vint separately
(for example averaging).

**Theorem 3 (any degree weights).** Replace (i) in Theorem 2 by
- (i') it gives an inner point of degree $i$ the weight $w_i$, where $w = (w_i)_{i \ge 3}$ is any sequence of reals
  such that, for some constant $C$, every triangulation of every $S^+$ satisfies
  $\sum_{p\in S} w_{\deg p} \ge n - C$,

and keep (ii) and (iii). Then some 3-vint of some real point set receives at least $300/11$. So no such scheme proves a
bound $c^n$ with $c < 300/11$.

The linear weights satisfy (i') with $C = 0$, by (2.1). With $C > 0$ the proof of Proposition 2.3 gives
$\mathrm{tr}^+(n) \le c\,\frac{n}{n-C}\,\mathrm{tr}^+(n-1)$ for $n > C$, so $c^n$ up to a polynomial factor; this is
why (i') allows a constant.

*Scope.* Theorem 3 covers every weighting that depends only on the degree of the point, with any split allowed by (ii).
It does not cover weights that depend on more than the degree, weight moved between different points of one
triangulation, or the exclusions listed for Theorem 2. It is a statement about this class of schemes, not about every
possible charging argument.

The split used for Theorem 1 (S2E, Section 3) is in this class at $b = 10/11$. So its charges have maximum exactly
$300/11$: the certificate gives $\le$, and the two point sets of Appendix B give $=$.

**Structure of the proof.**
- **Section 2 (pen and paper):** for any split that conserves weight, if every 3-vint receives at most $c$, then
  $\mathrm{tr}^+ \le c^n$.
- **Sections 3 to 5 (pen and paper):** the S2E split, the flip identity, locality, the per-window bounds (including the
  7-edge table), truncation, the depth-4 bonus, the decomposition and blocks. This reduces the cap to a finite
  statement about labelled trees.
- **Section 6 (computer):** check that statement exhaustively at $c = 300/11$.
- **Section 7 (pen and paper, plus two explicit point sets):** Theorem 2.
- **Section 7.1 (pen and paper, plus one triangulation of the torus checked by `weights/run.sh`):** Theorem 3.

---

## 2. Charging with an arbitrary split, and the counting argument

The following are exactly as in [V2, §2]:
- $\mathrm{tr}^+(m)$, the maximum of $\mathrm{tr}^+(S,\Delta)$ over $m$-point sets, with $\mathrm{tr}^+(0) = 1$;
- Lemma 2.1, $\mathrm{tr}(S) \le \mathrm{tr}^+(S,\Delta)$;
- the degree count, and the weights $w_i = 1 + b(6-i)$ with $b \ge 0$, for which every triangulation of $S^+$
  satisfies
$$\sum_{p\in S} w_{\deg p} \;\ge\; n + 3b \;\ge\; n; \tag{2.1}$$
- vints, the relation $u \to^* v$, and $\mathrm{Supp}(u)$, the set of 3-vints $v$ with $u \to^* v$.

By [SS, pp. 6-7], $\mathrm{Supp}(u)$ corresponds one-to-one to the triangulations of the hole of $u$ (the polygon left
by deleting $p$). In particular $\mathrm{Supp}(u) \ne \emptyset$.

**Split.** A split assigns to each vint $u$ and each $v \in \mathrm{Supp}(u)$ a real share $\alpha(u,v)$ with
$\sum_{v \in \mathrm{Supp}(u)} \alpha(u,v) = 1$. Then $u$ sends $w(u)\,\alpha(u,v)$ to $v$, and the charge
$\mathrm{ch}(v)$ of a 3-vint is the total it receives. The uniform split of [SS] and [V2] is
$\alpha = 1/|\mathrm{Supp}(u)|$.

**Lemma 2.2 (conservation).** Under any split, each vint $u$ sends exactly $w(u)$ in total, and all of it is received
by 3-vints. Hence, summed over all triangulations of a fixed $S^+$, the total received equals the total sent.

*Proof.* $u$ sends $\sum_{v \in \mathrm{Supp}(u)} w(u)\,\alpha(u,v) = w(u)$, since the shares sum to 1. Each amount goes
to a 3-vint $v \in \mathrm{Supp}(u)$, which exists. Summing over all vints gives the second sentence. $\square$

**Proposition 2.3.** For any split, suppose that for some $c$ every 3-vint of every $S^+$ (any number of inner points,
any admissible triangle) has $\mathrm{ch}(v) \le c$. Then $\mathrm{tr}^+(n) \le c^n$ for all $n \ge 0$.

*Proof.* Fix $S$ with $n \ge 1$ points and a triangle $\Delta$. Sum over all triangulations $T$ of $S^+$ and all
$p \in S$.
- *Sent.* By (2.1), the vints send at least $n\,\mathrm{tr}^+(S,\Delta)$ in total.
- *Received.* By Lemma 2.2 this equals the total received, which is at most $c\,N_3$. Here $N_3$ is the number of
  3-vints.
- *Counting 3-vints.* Deleting a degree-3 point $q$ is inverse to inserting $q$ into the triangle that contains it in a
  triangulation of $S^+ \setminus q$ ([SS, Lemma 2.1(i)], eq. (3)). So $N_3 = \sum_{q\in S}\mathrm{tr}^+(S\setminus q,\Delta)
  \le n\,\mathrm{tr}^+(n-1)$.

Hence $n\,\mathrm{tr}^+(S,\Delta) \le c\,n\,\mathrm{tr}^+(n-1)$. The left side is positive, so $c > 0$. Maximise over
$(S,\Delta)$ to get $\mathrm{tr}^+(n) \le c\,\mathrm{tr}^+(n-1)$, then induct from $\mathrm{tr}^+(0) = 1$. $\square$

No step uses the form of the split, or the sign of a share or a weight.

---

## 3. The S2E split, the flip identity and locality

Throughout, $b = 10/11$ and $w(s) = 1 + b(3-s) = (41-10s)/11$ is the weight of a vint whose hole has $s$ diagonals
(an $(s+3)$-vint). So $w(s) > 0$ for $s \le 4$, and $w(s) < 0$ for $s \ge 5$.

**Flips in a polygon.** Let $H$ be a simple polygon and $t$ a triangulation of $H$. A diagonal $d = xy$ of $t$ is a
side of exactly two triangles of $t$, say $xyw$ and $xyq$. We call $\{w,q\}$ the *apex pair* of $d$ in $t$. The diagonal
$d$ is *flippable in $t$* if $xwyq$ is a convex quadrilateral. Otherwise it is *rigid in $t$*. Let $e(t)$ be the number
of rigid diagonals of $t$. This is a property of $H$ and $t$ alone: when $H$ is the hole of a vint $(p,T)$, the point
$p$ plays no part in $e(t)$.

**The S2E split.** For a vint $u$ with hole $H$ and weight $w \ne 0$, put $x = 1/2$ if $w > 0$ and $x = 2$ if $w < 0$.
For the 3-vint $v \in \mathrm{Supp}(u)$ belonging to the triangulation $t_v$ of $H$, let
$$\alpha(u, v) = \frac{x^{e(t_v)}}{\sum_{t \in \mathrm{Tri}(H)} x^{e(t)}}.$$
The shares are positive and sum to 1, so this is a split in the sense of Section 2. Lemma 2.2 and Proposition 2.3
apply. In words: positive weight goes mostly to flexible triangulations, and negative weight mostly to rigid ones.
(Vints with $w = 0$ send nothing; at $b = 10/11$ none occur.)

**Valid diagonals.** A *valid diagonal* of $H$ is a segment joining two non-adjacent vertices of $H$ whose relative
interior lies in the interior of $H$. Let $V(H)$ be the set of valid diagonals.

**Lemma 3.1 (flip identity).** Let $t$ be a triangulation of a simple polygon $H$, and let $d = xy$ be a diagonal of
$t$ with apex pair $\{w,q\}$. Then $d$ is flippable in $t$ if and only if $wq \in V(H)$.

*Proof.* First, $w$ and $q$ are not neighbours on the boundary of $H$, so $wq$ is not an edge of $H$ and the statement
"$wq \in V(H)$" makes sense. Indeed, the diagonal $xy$ cuts $H$ into two simple polygons $H_1 \supset xyw$ and
$H_2 \supset xyq$, whose boundaries are the two boundary arcs of $H$ from $x$ to $y$, each closed by $xy$. So $w$ lies
on one arc and $q$ on the other, and both differ from $x$ and $y$. Two vertices adjacent on $H$ and different from
$x, y$ lie on the same arc. So $x$ and $y$ separate $w$ from $q$ on the boundary.

($\Rightarrow$) If $xwyq$ is convex, the open segment $wq$ lies in the interior of the quadrilateral. That interior is
the union of the interiors of the two triangles and the open segment $xy$, all inside the interior of $H$. So
$wq \in V(H)$.

($\Leftarrow$) Let $wq \in V(H)$. The interior of $H$ is the disjoint union of the interiors of $H_1$ and $H_2$ and
the open segment $xy$. Near $w$, the interior of $H$ meets only the interior of $H_1$: take a small disc around $w$
that misses the segment $xy$. Likewise near $q$ it meets only the interior of $H_2$. The open segment $wq$ is connected,
lies in the interior of $H$, and meets both. So it meets the open segment $xy$. Then $xy$ and $wq$ cross at an interior
point of both, and the four points are in convex position with $xy$ and $wq$ as the diagonals of $xwyq$. $\square$

**Corollary 3.2.** $e(t) = e_V(t) := \#\{d \in t : \text{the apex pair of } d \text{ in } t \text{ is not in } V(H)\}$.
So each share, and each term below, is a function of $V(H)$ and the cyclic order of $H$.

To see this, note that the triangulations of $H$ are exactly the sets of triangles produced by the interval recursion:
fix a boundary edge, choose its third vertex $k$, and recurse on the two sub-polygons, where every side used must be
a boundary edge or in $V(H)$. Two diagonals with four distinct endpoints cross iff their endpoints interleave in the
cyclic order. If they interleave, they cross by the argument in the proof above. If not, both endpoints of $wq$ lie on
one closed arc of $xy$, say that of $H_1$. Near its endpoints $wq$ is in the interior of $H_1$. If it met the open
segment $xy$, it would pass into $H_2$ there. It could not come back, since it meets the line $xy$ only once and
cannot cross the boundary of $H$. The apex pairs are read from the triangles of $t$.

**Flip-trees and windows** are as in [V2, §3] ([SS, §4, Lemma 4.1]). Take a 3-vint $v$ and a window $U$ (a rooted
subtree of $\tau(v)$) with $s$ edges, $r = n_R(U)$ of them labelled R. The window is the vint $u$ whose hole $H(U)$ is the
union of $U$'s triangles. The triangulation $t_v$ of $H(U)$ consists of those triangles. Its diagonals are the edges of
$U$, and the two triangles beside the diagonal of a tree edge are the parent and child node triangles. For an edge at
the root, the parent triangle is the root triangle $abc$: in $T_v$ the point $p$ lies inside $abc$, and removing $p$
leaves $abc$ as a triangle of $t_v$. In [V2, §3] the third vertex $w$ of a root edge is the remaining root vertex, so
its label also tests flippability inside $abc \cup xqy$. So in every case, by the
definition of the labels ([SS, p. 10]; [V2, §3]) a diagonal is rigid in $t_v$ iff its edge is labelled R, and
$e(t_v) = r$. Therefore
$$\mathrm{ch}(v) = \sum_{U} \tau(U), \qquad \tau(U) = w(s)\,\frac{x^{\,r}}{W_U}, \qquad W_U = \sum_{t \in \mathrm{Tri}(H(U))} x^{e(t)}, \tag{3.1}$$
with $x = x(s)$ as above. An all-rigid window has support 1 [SS, Lemma 4.2], so its term is exactly $w(s)$.

**Lemma 3.3 (locality).** $\tau(U)$ is a function of the orientations of the $s+4$ points $P(U)$.

*Proof.* The cyclic order of $H(U)$ is fixed by the tree. $V(H(U))$ is a function of the orientations of $P(U)$
(proof of [V2, Lemma 3.1(b)]), and $r$ is fixed by the labels. Then Corollary 3.2 applies. $\square$

**Abstract order types.** As in [V2, §3]: sign functions on triples that are alternating, satisfy the 3-term
Grassmann-Plücker relations, and are acyclic. For an abstract order type $\chi$ satisfying $U$'s tests, *define*
$\tau_\chi(U)$ by the formula of Corollary 3.2. That is, $V$ is given by [V2, Lemma 3.1(b)], $\mathrm{Tri}$ by the
interval recursion, and $e$ by $e_V$. On real configurations this is the true term, by Lemma 3.1. So:

> **(AOT)** a maximum of $\tau_\chi(U)$, or of a sum of such terms over the windows of a tree, taken over all abstract
> order types satisfying the tests, is an upper bound for the real value.

The programs compute flippability by orientations ($PQ$ with apexes $x, y$ is flippable iff
$\chi(x,y,P) \ne \chi(x,y,Q)$). At every evaluation they assert that this agrees with $e_V$, and the assertion never
failed. So the values they compute are the maxima of $\tau_\chi$ as defined here.

---

## 4. Per-window bounds, truncation and the depth-4 bonus

### 4.1 Monotonicity facts used

**Lemma 4.1.**
- (a) Every S2E share is positive. So $\tau(U) > 0$ if $w > 0$ and $\tau(U) < 0$ if $w < 0$.
- (b) If $w < 0$, then $\tau(U) = w\,2^r / W_U$ is increasing in $W_U$. So an upper bound on $W_U$ gives an upper bound
  on $\tau(U)$.
- (c) The negative term is not increasing in $V$, even with $r$ fixed. So the maximal-set loop of [V2, §5], which
  needs the objective to increase with the set of valid diagonals of negative windows, is not exact for S2E on its own.

*Proof.*
- (a) $x^{e} > 0$, so each share is positive.
- (b) $w\,2^r < 0$ is fixed and $W_U > 0$.
- (c) An explicit pair, as formal sets of diagonals of a heptagon with vertices $0, \ldots, 6$ in cyclic order. Let
  $$V = \{03, 04, 05, 13, 14, 16, 24, 25, 26\}, \qquad V' = V \cup \{02\},$$
  and let $t_v = \{04, 05, 13, 14\}$, which is a triangulation in both.
  - In $V$ there are 4 triangulations, with $(t, e_V(t))$ equal to $(\{16,24,25,26\},4)$, $(\{04,05,14,24\},3)$,
    $(t_v,2)$ and $(\{03,04,05,13\},3)$. So $W(V) = 16 + 8 + 4 + 8 = 36$.
  - In $V'$ there are 8, with $e_{V'}$ values 3, 2, 2, 2, 2, 1, 2, 2 for $\{16,24,25,26\}$, $\{02,24,25,26\}$,
    $\{02,05,24,25\}$, $\{04,05,14,24\}$, $t_v$, $\{02,04,05,24\}$, $\{03,04,05,13\}$ and $\{02,03,04,05\}$. So
    $W(V') = 8+4+4+4+4+2+4+4 = 34$.
  - $e(t_v) = 2$ in both, so $r = 2$ is unchanged. The term falls from $4w/36$ to $4w/34$ although $V \subset V'$.

  Each entry can be checked by hand from the definitions in Section 3, using $V$ for both listing and flips. $\square$

**Where these are used.** (a) is used for truncation (Lemma 4.5) and (b) for the bound of Lemma 4.4. Because of (c),
the programs that produced the certificate's tables and block values enumerate every validity pattern and assume no
monotonicity.

### 4.2 The bounds $\varphi(U)$

For a window $U$ with $s$ edges and $r$ R edges, define $\varphi(U)$:
- (i) $s \le 6$: the exact maximum of $\tau_\chi(U)$ over abstract order types satisfying $U$'s tests. These are tables
  `s2e_tab4/5/6.tsv`, with 296, 1,604 and 10,700 canonical windows (12,600 in all). For $w < 0$ the stored value is the
  least negative one.
- (ii) $s = 7$: $\min\big(\varphi_7(U),\ g(7,r)\big)$ if $U$'s canonical key is in `s2e_tab7.tsv`, and $g(7,r)$
  otherwise (Section 4.3).
- (iii) $s \ge 8$: $g(s,r)$, where
$$g(s,r) = w(s) \ \text{ if } r = s, \qquad g(s,r) = \frac{w(s)\,2^{r}}{2^{r} + (C_{s+1} - 1)\,2^{s-1}} \ \text{ if } r < s,$$
  and $C_k$ is the $k$-th Catalan number.

By (AOT), (i) bounds the real term. Lemma 4.4 shows that $g$ does, and Section 4.3 treats (ii).

### 4.3 The 7-edge table

**Definition.** For a canonical 7-edge window key $U$ ($w(7) = -29/11$), the row value $\varphi_7(U)$ is
$$\varphi_7(U) = \max_{\chi} \ w(7)\,\frac{2^{\,n_R(U)}}{\sum_{t \in \mathrm{Tri}(H)} 2^{e_V(t)}},$$
over all abstract order types $\chi$ on $P(U)$ satisfying $U$'s tests. This is the least negative value of the single
window's term. It is the same definition as for the tables in (i).

**Lemma 4.2 (a partial table is sound).** For every real 7-edge window $U$, $\tau(U) \le \varphi(U)$ as defined in
4.2(ii). This holds whichever keys the table lists.

*Proof.* If $U$'s key is listed, both $\varphi_7(U)$ (by (AOT)) and $g(7,r)$ (by Lemma 4.4) are upper bounds for
$\tau(U)$, so their minimum is one too. If it is not listed, $g(7,r)$ is an upper bound by Lemma 4.4. $\square$

So the choice of listed keys cannot affect soundness. Only the correctness of the listed values matters. The table
has 3,185 rows: every distinct canonical 7-edge window inside the 35,941 tree classes above 27.28 at the stage when
the table was built. On every row, $\varphi_7 \le g(7,r)$, with gaps from 0.0018 to 0.5606.

**How each row was computed** (`blocks/s2ewin.py`, one process per window).
1. *CNF.* The tree, the hole polygon and the diagonal-validity variables come from the published checker
   (`checker/j3mine.py`, loaded unchanged). On top of its order-type axioms (alternating, 3-term Grassmann-Plücker,
   acyclic), the CNF adds the tests of $U$:
   - the root orientations;
   - for each node: $\chi(x,y,q) = -$ and $\chi(p,x,q) = \chi(p,q,y) = +$;
   - R iff $\chi(w,q,x) = \chi(w,q,y)$.

   It also defines one flippability variable $f_{PQ|xy} \leftrightarrow [\chi(x,y,P) \ne \chi(x,y,Q)]$ for every pair
   of point pairs of the hole.
2. *Enumeration.* The program loops: solve, read the model, evaluate it, then add a blocking clause. The clause
   negates the full assignment to the validity variables together with every $f$ variable the evaluation read. Any
   model that agrees on those literals has the same value. So the maximum over the visited models is the exact
   maximum, with no monotonicity assumed. The loop ends when the solver reports UNSAT.
3. *Evaluation.* An interval recursion over the sub-polygons of the hole sums over every triangulation $t$ built from
   valid diagonals, with factor 2 for each rigid diagonal and 1 for each flippable one. This gives
   $\sum_t 2^{e(t)}$, and the term is computed in exact rationals.
4. *Assertions at every evaluation* (none failed):
   - $f_{PQ|xy}$ holds iff $xy$ is valid (Lemma 3.1);
   - the support is at least 1, and the sum is at least $2^{n_R}$;
   - all-rigid windows have support 1 and term $w$.
5. *Self-checks.*
   - The same program's minimum and maximum supports equal the published uniform tables on all 12,600 rows of (i).
   - The number of models visited equals the number of distinct validity patterns on every row, as Lemma 3.1
     predicts.
   - The largest row needed 23,901 patterns. The total was 11,864 CPU-seconds.

**Which rows matter.** The certificate needs only the 928 rows that are 7-edge windows of the 245 classes that fail at
$300/11$ without the table. To list them, run the pass of Section 6 with `bb_s2e` built with `-DSM=6`, and take the
7-edge windows of the classes it leaves. With the table cut down to those 928 rows, the
certification still succeeds with the same 10 equality trees. Every other tree passes on $g(7,r)$ alone, and the
table can only lower values.

### 4.4 The bound for large windows

**Lemma 4.4.** For every real window $U$ with $s \ge 5$ edges and $r$ R edges, $\tau(U) \le g(s,r)$.

*Proof.* If $r = s$, $U$ is all-rigid, and $\tau(U) = w(s) = g(s,s)$ by [SS, Lemma 4.2].

Let $r < s$, let $u$ be the vint of $U$ and $H = H(U)$, and let $N = |\mathrm{Supp}(u)| = |\mathrm{Tri}(H)|$.
- *Every triangulation of $H$ has a flippable diagonal.* Let $t \in \mathrm{Tri}(H)$. By [SS, pp. 6-7] there is a
  3-vint $v' \in \mathrm{Supp}(u)$ with $t = t_{v'}$, and $u$ is a window $U'$ of $\tau(v')$. As shown before (3.1),
  the labels of $U'$ record rigidity in $t$. If every diagonal of $t$ were rigid, $U'$ would be all-rigid, and
  [SS, Lemma 4.2] would give $N = 1$. But $U$ has an N edge, whose diagonal is flippable in $t_v$. Flipping it gives a
  second triangulation, so $N \ge 2$. Hence $e(t) \le s-1$ for every $t$.
- *Bounding $W_U$.* $t_v$ contributes $2^{r}$, and each of the other $N-1$ triangulations at most $2^{s-1}$. So
  $W_U \le 2^r + (N-1)\,2^{s-1}$.
- *Bounding $N$.* $N \le C_{s+1}$ [SS, Lemma 3.1(i)].

By Lemma 4.1(b), $\tau(U) \le w\,2^r/(2^r + (N-1)2^{s-1}) \le w\,2^r/(2^r + (C_{s+1}-1)2^{s-1}) = g(s,r)$. The second
step holds because the middle expression is increasing in $N$ (its denominator grows, and $w\,2^r < 0$). $\square$

### 4.5 Truncation and the depth-4 bonus

$F_3$ is the family of ordered labelled trees of depth $\le 3$, as in [V2, §4]. For $T \in F_3$ define
$$\Phi(T) = \sum_{U \subseteq T} \varphi(U) + \beta(T), \qquad \beta(T) = \sum_{u} \sum_{\sigma} \max\Big(0,\ \max_{\ell \in \{R,N\}} \varphi(\pi_u + \ell)\Big).$$
Here $u$ runs over the depth-3 nodes of $T$ and $\sigma$ over the two slots of $u$. The path $\pi_u + \ell$ is the
labelled root-to-$u$ path extended by an edge labelled $\ell$ in slot $\sigma$. It is a 4-edge window, and its
$\varphi$ comes from table (i).

**Lemma 4.5.** For every 3-vint $v$, $\mathrm{ch}(v) \le \Phi(\tau(v)|_3)$.

*Proof.* Write $T = \tau(v)|_3$ and split the windows $U$ of $\tau(v)$ in (3.1) into three kinds.
1. *$U \subseteq T$.* Then $\tau(U) \le \varphi(U)$, by (AOT), Lemma 4.2 or Lemma 4.4.
2. *$U \not\subseteq T$ with $|U| \ge 5$.* Then $w(|U|) < 0$, so $\tau(U) < 0$ by Lemma 4.1(a). Dropping these terms
   only increases the sum.
3. *$U \not\subseteq T$ with $|U| \le 4$.* Then $U$ contains a node $u'$ of depth $\ge 4$, and with it the whole path
   from the root to $u'$, which has at least 4 edges. So $|U| = 4$ and $U$ is exactly that path. In particular $u'$
   has depth exactly 4, and it is the child of a depth-3 node $u$ of $T$ in some slot $\sigma$. Each slot holds at most
   one child, so each pair $(u,\sigma)$ gives at most one such window, of shape $\pi_u + \ell$ for its label $\ell$.
   Its term is at most $\varphi(\pi_u+\ell) \le \max(0, \max_\ell \varphi(\pi_u+\ell))$. An empty slot contributes 0,
   which the $\max(0,\cdot)$ also covers.

Adding up the three kinds gives $\mathrm{ch}(v) \le \sum_{U \subseteq T}\varphi(U) + \beta(T) = \Phi(T)$. $\square$

**Size of the bonus.** Under S2E the 4-edge path factor $\max \alpha_+$ can exceed the uniform $1/\mathrm{minsupp}$. It
does so for 50 of the 128 labelled paths. The largest excess is $0.1827$ (`N(N(-,N(N,-)),-)`), which is at most
$w(4) \times 0.1827 = 0.0166$ per slot. A tree has at most 24 slots at depth 3, so the excess is at most $0.40$ per
tree. Two separately written programs computed all 128 factors and agree. The certificate uses the exact values from
table (i) in any case.

### 4.6 Decomposition

Write $T = (B_1, B_2, B_3)$ for the three root branches. A window of $T$ is the same as a triple $(x_1,x_2,x_3)$, where
each $x_j$ is either empty or a rooted subtree of $B_j$ containing its top edge. Then $|U| = \sum_j |x_j|$ and
$n_R(U) = \sum_j n_R(x_j)$.

**Lemma 4.6.** Let $A_j[m][\rho]$ be the number of choices of $x_j$ with $m$ edges and $\rho$ R edges (with
$A_j[0][0] = 1$ for the empty choice). Then
$$\Phi(T) = \sum_{|U| \le 7} \varphi(U) \;+\; \sum_{s \ge 8}\ \sum_{r \le s} g(s,r)\, N_T(s,r) \;+\; \beta(T),$$
$$N_T(s,r) = \sum_{\substack{m_1+m_2+m_3 = s\\ \rho_1+\rho_2+\rho_3 = r}} A_1[m_1][\rho_1]\,A_2[m_2][\rho_2]\,A_3[m_3][\rho_3].$$

*Proof.* Each window is exactly one triple, and the triples with $|U| = s$ and $n_R(U) = r$ number $N_T(s,r)$. For
$s \ge 8$, $\varphi(U) = g(s,r)$ depends only on $(s,r)$, so those windows can be grouped by $(s,r)$. The windows with
at most 7 edges keep their own key-dependent values. $\square$

The program `bb_s2e.cpp` (built with `-DSM=7`) computes the first sum from the tables (i) and (ii), and the second sum
by this convolution, splitting it per third branch. A separately written exact evaluator (`phi_s2e.py`) enumerates the
windows of a tree one by one, with no decomposition, and rechecks $\Phi$ in rationals.

---

## 5. Blocks under S2E

The **S2E block value** of a labelled tree $K$ of depth $\le 3$ is
$$M(K) = \max_\chi \sum_{U \subseteq K} \tau_\chi(U),$$
the maximum over abstract order types $\chi$ on $P(K)$ satisfying the tests of all of $K$'s edges, with every term read
from the same $\chi$. Let $\Phi_K = \sum_{U \subseteq K} \varphi(U)$, with the same $\varphi$ as in $\Phi$ (including
$g$ for windows with 8 or more edges) and no bonus.

**Lemma 5.1 (blocks).** Let $T \in F_3$ contain $K$ as a rooted labelled subtree, up to the 6 symmetries of [V2, §3].
Then every 3-vint $v$ with $\tau(v)|_3 = T$ satisfies
$$\mathrm{ch}(v) \le \Phi(T) - \Phi_K + M(K).$$

*Proof.* By the proof of Lemma 4.5,
$\mathrm{ch}(v) \le \sum_{U \subseteq T} \tau(U) + \beta(T)$ with every $\tau(U)$ the real term. The embedding maps the
windows of $K$ one-to-one onto the windows of $T$ inside its image. The real orientations on $P(K)$ satisfy $K$'s tests
[V2, Lemma 3.1(a)], and each of these windows' terms is the formula $\tau_\chi$ at the real $\chi$ (Lemma 3.3). So
their sum is at most $M(K)$. Every other window $U \subseteq T$ keeps $\tau(U) \le \varphi(U)$. The bonus windows have a
depth-4 node, so they are not windows of $K$. Hence
$\mathrm{ch}(v) \le M(K) + \big(\Phi(T) - \beta(T) - \Phi_K\big) + \beta(T)$. $\square$

**Bound of a tree.** $\mathrm{bound}(T) = \min\big(\Phi(T),\ \min_K [\Phi(T) - \Phi_K + M(K)]\big)$, over the
certified blocks $K$ embedded in $T$. Then $\mathrm{ch}(v) \le \max_{T \in F_3} \mathrm{bound}(T)$ for every 3-vint.

**Computing $M(K)$.** By Lemma 4.1(c), [V2]'s maximal-set loop cannot be used as it stands. All 1,002 certified
values were computed by `blocks/s2emine.py`. It builds on the published checker's CNF (unchanged). It enumerates
every joint validity pattern of $K$'s windows, blocking each pattern together with the flippability variables read,
exactly as in Section 4.3, step 2. It assumes no monotonicity. A separately written program recomputed all 1,002
values (Section 6).

---

## 6. The exhaustive pass

The steps are those of [V2, §6], with the S2E tables, $g$ and the S2E block values in place of the uniform ones.

**Rounding.** Every term satisfies $|\tau| \le |w(s)| \le 17$, since all shares lie in $(0,1]$. Table values are read
as double plus $10^{-12}$, which errs upward. A tree has at most $17{,}576$ windows. So, as in [V2, §6], every computed
$\Phi(T)$ is within $10^{-6}$ of its true value.

**Certification steps** (`certify_s2e.py`, target $c = 300/11$, equality allowed):
1. Check the sha256 of every input, and each block's $\Phi_K$ against an exact recomputation.
2. Every tree with computed $\Phi(T) \le c - 10^{-5}$ is cleared.
3. For every other tree, compute $\Phi(T) - \max_K(\Phi_K - M^\uparrow(K))$, with $M^\uparrow$ the value of $M$ rounded
   up by $10^{-9}$. If this is $< c - 10^{-5}$, the tree is cleared, since the error is below $2 \cdot 10^{-6}$.
4. Recheck every remaining tree in exact rational arithmetic with the separately written evaluator, over every
   embedded block. Require $\mathrm{bound}(T) \le c$.

**Results** (`logs/certify_s2e_300_11.txt`):

| | S2E, $b = 10/11$, $c = 300/11$ |
|---|---|
| per-window tables | 12,600 rows ($\le 6$ edges) + 3,185 rows (7 edges), all exact |
| $\max_{F_3} \Phi$, no blocks | 29.191903078 |
| ordered trees within $10^{-5}$ of $c$ or above, no blocks | 1,502 |
| certified blocks (5 / 6 / 7 / 8 edges) | 1,002 (229 / 282 / 396 / 95) |
| ordered trees left for the exact recheck | 10 |
| exact maximum of the bound | exactly $300/11$, and no tree above it |
| classes attaining $300/11$ | 5 (below) |
| outcome | `CERTIFIED c = 300/11 at b = 10/11` |

The 5 classes at equality are:
- the all-rigid trees `R(R,R)|R|R`, `R(-,R)|R(R,R)|R` and `R(-,R)|R|R(R,R)`, the cores of Section 7 (the last two are
  the two orientations of `R(R,R)|R(R,-)|R`);
- the Figure 20 trees `R(-,N)|R(R,R)|R` and `R(-,N)|R|R(R,R)`.

Each is its own certified block with $M = 300/11$. Since Proposition 2.3 needs only $\mathrm{ch}(v) \le c$, equality is
allowed. Theorem 1 follows from Proposition 2.3, Lemma 5.1 and this table.

**Reproduction.** The folder is self-contained. `sh run.sh` checks `SHA256SUMS`, builds `bb_s2e` and runs the
certifier. It was rerun from a fresh copy on a second machine, with identical output apart from timings.

**Cross-checks.**
- All 1,002 block values were recomputed by a separately written program, with its own SAT model including the
  acyclicity axiom: 1,002 of 1,002 equal.
- All 12,600 rows of tables (i) were recomputed by `checker_s2e/`, with equal results. The 4,088 of them that occur in
  the search (depth $\le 3$, or at most 4 edges) were also recomputed by the program that is not in this folder, equal.
- $\varphi_7 \le g(7,r)$ holds on all 3,185 rows (Section 4.3).
- The 928 decisive rows of `s2e/s2e_tab7.tsv` were recomputed by two separately written programs: `checker_s2e/` (its own `checker_s2e/data_s2e/s2e_tab7.tsv`) and a
  program that is not in this folder. Both: 928 of 928 equal.
- The whole pass at $300/11$ was repeated by the same two programs, each from its own window tables, block values,
  $\Phi_K$ and depth-4 bonus, with an exact recheck: `checker_s2e/run.sh` in this folder, and the program that is not
  in this folder. Both: CERTIFIED, no tree above $300/11$, and the same 10 ordered trees in the same 5 classes at
  equality.
- What is shared: `checker_s2e/` has its own enumeration, evaluation and search code, but takes its description of
  order types from `checker/j3mine.py`, as `blocks/s2emine.py` and `blocks/s2ewin.py` do. The program that is not in
  this folder has its own SAT model of order types.

**Table of computed inputs** (sha256; the same values are in `SHA256SUMS`):

| file | content | sha256 |
|---|---|---|
| `s2e/s2e_tab4.tsv` | 296 windows, 4 edges | `e47ed9d6396f6a17d433e9c30d1711c10f335c2005455bf330a4073b3973b837` |
| `s2e/s2e_tab5.tsv` | 1,604 windows, 5 edges | `4a5089a9494f3efc624d8bffb18dfc9f4cac2810555c80c34dae58cf8daae7f8` |
| `s2e/s2e_tab6.tsv` | 10,700 windows, 6 edges | `e57bec02724e63200c9bc8fb76a569b75457ef2c529351d073573a68c2120851` |
| `s2e/s2e_tab7.tsv` | 3,185 windows, 7 edges | `d02a73114855677b54601c3f3130315a9c0d2a868ecbff098057490c5cdf65fb` |
| `data/blocks_s2e_b1011.tsv` | 1,002 exact block values | `417e1f6d59235781d93336a7dbce876d2cdd990d512e2cbaa18dc592de717e2d` |
| `bb_s2e.cpp` | exhaustive pass, block mode | `b8528cddaf86e4eb437735a4e4aa07ce06d8295e4157e1f9d9cfaec9f1bf784b` |
| `phi_s2e.py` | exact evaluator | `1beb86c3deccad857bcca4099bb4d4839303cbdae0f9df49d27fdef34a72d6b7` |
| `bbcheck.py` | window enumeration, embeddings | `37b0d1c6a4bec8c221c6f9e3226ecad55b443aa88bb5e9411257213ff3d2010e` |
| `windows.py` | canonical keys | `119b1ca70b1f5ab56c58731c45657e7df3b76c1b43836e2f6ce9f5f1a78cdf48` |
| `certify_s2e.py` | steps 1 to 4 | `94a1986f3e79b637096e6c552615b64a67ad127c4a8f83f721b34241e3549c23` |
| `blocks/s2emine.py` | block values | `982b9e81c13fd80001e5becf218d8e95ae1f3c2552775453dfb38d35344e4090` |
| `blocks/s2ewin.py` | window tables | `5d45a766f546887a70135944a177a847474b9d04fd3adbdcc9bab500aeecb0ae` |
| `data/tab4_canon.tsv` | uniform supports, $\le 4$ edges | `4a0f694e97bc489c2382f2ed53d7111a98b55272b7bb50944d815db48fb648c4` |
| `data/supp5_canon.tsv` | uniform max supports, 5 edges | `84908630f62255d9467df982b033f054b304392b81d15063a6c15f36d522a228` |
| `data/supp6_canon.tsv` | uniform max supports, 6 edges | `294d3f17f8b10691e9b935f1682ed16562e07e5c673b61d81336d763bea1c645` |

---

## 7. The floor 300/11 (proof of Theorem 2)

*Proof.*
1. *All-rigid windows.* If a window $U$ is all-rigid, its vint has support 1 [SS, Lemma 4.2]. Under every split its
   single share is 1, so it sends exactly $w(|U|)$ to $v$.
2. *All-rigid flip-trees.* If the whole flip-tree $K = \tau(v)$ is all-rigid, so is each of its windows. So under every
   split, $\mathrm{ch}(v) = \sum_s n_s(K)\,(1 + b(3-s))$, where $n_s(K)$ counts the windows with $s$ edges.
3. *The two cores.* A branch contributes the generating function $1 + x\prod(\text{its two sub-branches})$, and a tree
   the product over its three branches.
   - $K_5 = $ `R(R,R)|R|R`: $(1+x+2x^2+x^3)(1+x)^2 = 1+3x+5x^2+6x^3+4x^4+x^5$. So $\sum n_s = 20$,
     $\sum s\,n_s = 52$, and $\mathrm{ch} = 20 + b(60-52) = 20 + 8b$.
   - $K_6 = $ `R(R,R)|R(R,-)|R`: $(1+x+2x^2+x^3)(1+x+x^2)(1+x) = 1+3x+6x^2+8x^3+7x^4+4x^5+x^6$. So $\sum n_s = 30$,
     $\sum s\,n_s = 93$, and $\mathrm{ch} = 30 + b(90-93) = 30 - 3b$.
4. *Realisation.* Both occur as the flip-trees of real 3-vints in integer point sets (Appendix B), checked exactly.
5. *The crossing.* $20 + 8b$ increases and $30 - 3b$ decreases in $b$. They meet at $b = 10/11$, where both equal
   $300/11$. So $\max(20+8b, 30-3b) \ge 300/11$ for every real $b$, with equality only at $b = 10/11$. $\square$

The two cores may lie in different point sets. The theorem needs only that each occurs in some point set.

### 7.1 Any degree weights (proof of Theorem 3)

*Proof.*
1. *The cores under $w$.* Steps 1, 2 and 4 above do not use the form of the weights. An all-rigid window $U$ sends
   exactly $w_{3+|U|}$, so under every split $\mathrm{ch}(v) = \sum_s n_s(K)\,w_{3+s}$ for both cores.
2. *The mix.* With the counts of step 3,
   $$\tfrac{3}{11}\,\mathrm{ch}(K_5) + \tfrac{8}{11}\,\mathrm{ch}(K_6)
   = \tfrac{1}{11}\sum_s \big(3\,n_s(K_5) + 8\,n_s(K_6)\big)\,w_{3+s} = \tfrac{300}{11}\sum_{i=3}^{9} \mu_i\,w_i,$$
   where $300\,\mu_i = 11, 33, 63, 82, 68, 35, 8$ for $i = 3, \ldots, 9$. So $\mu$ is a probability distribution on the
   degrees, and its mean degree is exactly $6$.
3. *A torus triangulation with degree distribution $\mu$.* `weights/torus_mu300.json` is a triangulation of the torus
   with 300 vertices whose degree counts are exactly $300\,\mu$. `weights/verify_torus.py` checks, in exact integer
   arithmetic:
   - it is a closed surface of Euler characteristic 0;
   - it has a periodic straight-line embedding in which all 600 triangles are positively oriented and their areas add
     up to the area of the period cell. A degree one branched cover of the torus is a homeomorphism, so the lift is a
     periodic triangulation of the plane;
   - it contains two edge cycles that meet in one vertex.

   `weights/block_disk.py` cuts the torus open along the two cycles. This gives a triangulated disk with one lift of each
   triangle. The block of $k \times k$ translates is a disk with $300k^2 + 35k + 1$ vertices, $70k$ of them on its
   boundary: the script checks this for $k \le 3$, and it holds for every $k$ because the translates are glued along
   the lifts of the two cycles like the squares of a grid.
4. *Point sets.* Place the boundary vertices of the $k \times k$ block in order on a circle, and every other vertex at the
   average of its neighbours. By Tutte's theorem in Floater's form [Fl], this is a straight-line triangulation of a
   strictly convex polygon $Q$. Put $Q$ inside a large triangle $\Delta$. Join each edge of $Q$ to the corner of
   $\Delta$ whose direction is closest to the edge's outward normal, and close the gap at each of the three vertices
   where this corner changes with one triangle on two corners. Each vertex of $Q$ gains at most two edges. A small
   generic perturbation gives general position and changes no orientation. `weights/block_disk.py` does all of this
   exactly for $k = 3$. The result is a set $S_k$ of $n_k = 300k^2 + O(k)$ points with a triangulation of $S_k^+$ in
   which every point not on $Q$ has its torus degree. So for each $i$ the number of points of degree $i$ is
   $300k^2\mu_i + O(k)$, and the $O(k)$ points on $Q$ have degree at most 11.
5. *Conclusion.* By (i'), $\sum_{p\in S_k} w_{\deg p} \ge n_k - C$. The left side is
   $300k^2 \sum_i \mu_i w_i + O(k)$, where the $O(k)$ depends only on $w_3, \ldots, w_{11}$. Divide by $300k^2$ and let
   $k \to \infty$ to get $\sum_i \mu_i w_i \ge 1$. By step 2, one of the two cores receives at least $300/11$. $\square$

For the linear weights, $\sum_i \mu_i w_i = 1$ exactly, because $\mu$ has mean degree 6; this is why Theorems 2 and 3
give the same number. Only $w_3, \ldots, w_{11}$ enter the proof.

---

## 8. What is new, what is from [SS], and the limits

**From [SS]:** as in [V2, §7].

**From [V2]:** the weights $1 + b(6-i)$ with $b = 10/11$, locality and (AOT) for supports, truncation, the block lemma,
the published checker, and the exhaustive pass.

**New here, as far as we have checked:**
- an arbitrary weight-conserving split inside the [SS] counting argument (Proposition 2.3);
- the S2E split and the flip identity (Lemma 3.1);
- the bound for large windows (Lemma 4.4) and the exact S2E tables, including the partial 7-edge table (Lemma 4.2);
- exact S2E block values;
- the floor theorem (Theorem 2), and the fact that S2E reaches it;
- the floor for any degree weights (Theorem 3).

**Literature check.** As in [V2, §7] (23 Dec 2026).

**Limits.**
- No scheme in the class of Theorem 2 can go below $300/11$, for any $b$, and by Theorem 3 neither can any scheme whose
  weights depend only on the degree.
- Going lower needs weights that depend on more than the degree (for example weight moved between points of one
  triangulation), transfers outside $\mathrm{Supp}(u)$, or an argument that does not bound each 3-vint separately.
- The proof is computer-assisted.

---

## 9. Gaps and open checks

1. **Not peer reviewed.** This is a computer-assisted proof that has not been peer reviewed.
2. **Proof logs.** Every solver answer the certificate needs has a checked proof log (`prooflogs/`). This covers
   all 12,600 rows of tables 4 to 6, the 928 decisive 7-edge rows and the 62 decisive blocks; these alone give
   300/11 (`prooflogs/decisive/run_minimal.sh`). Two separately written pipelines were used, one with LRAT proofs
   checked by `lrat-check` and one with DRUP proofs checked by its own RUP checker. In each, every value is
   recomputed from the recorded assignment by a short evaluator. 0 failures. The SAT solvers and the enumerating
   programs are then no longer trusted. Still trusted: the CNF generators (the definition of the model of order
   types and of the diagonal and flip variables), the two short evaluators, the proof checkers with their check
   drivers, the pass that combines the values (`certify_s2e.py`, `bb_s2e.cpp`), and the pen-and-paper lemmas. The
   other 2,257 7-edge rows and 940 blocks have no proof logs and are not needed.
3. **The 7-edge table.** Only the 928 decisive rows matter (Section 4.3). They were recomputed by two separately
   written programs, with equal results (Section 6). The other 2,257 rows were computed by `blocks/s2ewin.py` only;
   none of them is needed.
4. **The pass itself.** It was repeated by two separately written programs, with the same result (Section 6). Both
   share with the certificate the definitions of Sections 3 and 4, and the bound of Lemma 4.4 for windows with 7 or
   more edges. The pass has no proof log.
5. **Rounding** is a hand bound, as in [V2, §8 item 4].
6. **Cited results.** Lemma 4.4 and the floor use [SS, Lemma 4.2] (an all-rigid window has support 1) and
   [SS, Lemma 3.1(i)]. Theorem 3 also uses the convex embedding theorem of Tutte and Floater [Fl]. They are not
   reproved here.
7. **Theorem 3** rests on one triangulation of the torus, checked by `weights/run.sh` in exact arithmetic.

[Fl] M. S. Floater, One-to-one piecewise linear mappings over triangulations, Math. Comp. 72 (2003), 685-696; see also
W. T. Tutte, How to draw a graph, Proc. London Math. Soc. 13 (1963), 743-767.

---

## Appendix B. The two all-rigid cores (integer coordinates)

In both files (`cores/core5.cfg`, `cores/core6.cfg`), points 0 to 2 are the corners $(-10^7,-10^7)$, $(10^7,-10^7)$,
$(0,10^7)$. The listed points follow, and the last point, $(0,0)$, is the degree-3 point $p$. Each file gives a
triangulation of the other points (33 and 37 triangles), and $p$ is inserted into the triangle that contains it.

**core5** (20 points; flip-tree `R(R,R)|R|R`, charge $20+8b$), points 3 to 18:
(-171,-404) (495,161) (-933,452) (1224,246) (751,378) (-515,-1215) (2973,509) (1527,363) (1053,577) (-1167,529)
(-1189,-3117) (46,-1572) (5145,932) (4907,1498) (1726,436) (987,327).

**core6** (22 points; flip-tree `R(R,R)|R(R,-)|R`, charge $30-3b$), points 3 to 20:
(451,-820) (671,294) (-572,983) (1155,355) (770,447) (-1668,2050) (2867,881) (1301,537) (946,526) (-1150,1750)
(-2132,2599) (1369,-2278) (4179,1789) (2562,2101) (1376,630) (1256,617) (1173,713) (635,785).

Checks, done in exact integer arithmetic by `cores/verify_s2e.py`:
- general position on all triples;
- the triangulation is valid;
- the flip-trees are as stated, and at $b = 0, 1/2, 10/11, 1, 3/2$ the charges are $20, 24, 300/11, 28, 32$ (core5)
  and $30, 57/2, 300/11, 27, 51/2$ (core6), under both the uniform and the S2E split.

---
