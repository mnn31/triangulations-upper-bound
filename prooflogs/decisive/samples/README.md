# Sample S2E certificates (b = 10/11)

There are 8 items, each gzipped. Each item has 3 files: KEY.cnf, KEY.sets and KEY.model. INDEX.tsv lists
name, key and mode.

| name | key | mode | M | models |
|---|---|---|---|---|
| c0 | -\|N(-,N)\|R(-,N) | single (tab4) | 1/44 | 22 |
| c1 | N(-,R)\|R\|N(R,-) | single (tab5) | -72/1111 | 156 |
| c2 | -\|N(N,-)\|R(N(-,R),-) | single (tab5) | -3/121 | 158 |
| c3 | -\|N(R(N(R,-),-),-)\|N(-,R) | single (tab6) | -152/4411 | 2036 |
| c4 | -\|N(-,R)\|N(-,N(N(-,R),-)) | single (tab6) | -76/4719 | 1746 |
| c5 | R(-,N)\|R\|R(R,R) | block (at exactly 300/11) | 300/11 | 11 |
| c6 | R(-,N)\|R(-,N)\|R(N,N) | block (decisive) | 2789/110 | 1128 |
| c7 | R(-,N)\|R(-,N)\|R(-,R) | block (decisive) | 1125/44 | 45 |

Every M equals the published table value or block value. Every certificate passes
s2echeck.py, using lrat-check on a fresh CaDiCaL 3.1.1 LRAT proof.

## KEY.cnf
This is DIMACS for F(K): j3mine's Model (axioms, forces and node tests) plus Tseitin definitions of the
f variables. The comment header comes first:
- `c s2e-cert key= b= mode= windows=N`
- `c W t s= w= er= m=`: window t has s internal nodes, weight w = 1 + b(3 - s), and er R labels. Its
  hole is a convex-position polygon with vertices 0..m-1 in boundary order, where m = s + 3 and
  (0, m-1) is the root edge. Windows with w = 0 are omitted.
- `c D t i,j:v`: v is true iff the chord (i, j) of window t's hole is a valid diagonal. All pairs that
  are not boundary edges are listed.
- `c F t i,k,a,o:v`: for a chord (i, k), an inner apex a with i < a < k, and an outer apex o outside
  [i, k]. v is defined as chi(a,o,poly_i) xor chi(a,o,poly_k): poly_i and poly_k lie strictly on
  opposite sides of the line through poly_a and poly_o. In other words, the diagonal ik of the
  quadrilateral (i, a, k, o) is flippable.

## KEY.sets
- The first line is `# key= b= mode= M= models=`.
- Each other line is `value<TAB>alpha`. The value is an exact rational. alpha is a list of literals:
  the sign of every D variable of every window, plus the sign of every F variable that the evaluation
  reads.
- The blocking clause is the negation of alpha.
- Claim: every value is at most M, the maximum equals M, and F(K) plus all the blocking clauses is
  UNSAT.

## How a value is computed from alpha alone
For each window, a triangulation t of the hole uses only valid diagonals. Each internal diagonal ik
has inner apex a and outer apex o, and gets a factor of 1 if F(i,k,a,o) is true. Otherwise it gets
rig = 2 if w < 0, and 1/2 if w > 0.

Let top be the sum over t of the product of these factors. The window's term is w * rig^er / top, and
the value is the sum of the terms over the windows. So the term is
w 2^(sg e(v)) / sum_t 2^(sg e(t)), with sg = +1 for w < 0 and -1 for w > 0. No lemma is used: flips
are read from the F literals.

## KEY.model
This is a full model of F(K), one literal per variable, whose value is M.
