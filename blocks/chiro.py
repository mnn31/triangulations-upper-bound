"""Abstract order types as SAT: uniform rank-3 acyclic chirotopes on labelled points 0..n-1.

Variable X(p,q,r) for p<q<r is true iff chi(p,q,r) = +1 (counterclockwise). chi is alternating.
Axioms (complete for uniform rank-3 chirotopes, Bjorner et al., Oriented Matroids, Thm 3.6.2 with
uniform underlying matroid; the 3-term Grassmann-Pluecker relations suffice):
  GP(x; y1,y2,y3,y4): the three signs chi(x,y1,y2)chi(x,y3,y4), -chi(x,y1,y3)chi(x,y2,y4),
  chi(x,y1,y4)chi(x,y2,y3) are not all equal. (Permuting the y's only negates the set.)
Acyclic (a point configuration, not a pseudo-vector configuration): no 4-set {a<b<c<d} has the
signed circuit (chi(bcd), -chi(acd), chi(abd), -chi(abc)) all equal.
For n <= 8 every acyclic uniform rank-3 chirotope is realisable by points in general position
(Goodman and Pollack 1980: every simple arrangement of at most 8 pseudolines is stretchable).
"""
from itertools import combinations, permutations, product


class Chiro:
    def __init__(self, n):
        self.n = n
        self.vid = {}
        for t in combinations(range(n), 3):
            self.vid[t] = len(self.vid) + 1
        self.top = len(self.vid)
        self.clauses = []

    def lit(self, p, q, r):
        """literal that is true iff chi(p,q,r) = +1."""
        t = [p, q, r]
        s = 1
        # bubble sort parity
        for i in range(3):
            for j in range(2 - i):
                if t[j] > t[j + 1]:
                    t[j], t[j + 1] = t[j + 1], t[j]; s = -s
        v = self.vid[tuple(t)]
        return v if s > 0 else -v

    def new(self):
        self.top += 1
        return self.top

    def forbid(self, lits_vals):
        """forbid the joint assignment: list of (lit, bool)."""
        self.clauses.append([(-l if val else l) for l, val in lits_vals])

    def axioms(self):
        n = self.n
        for x in range(n):
            others = [y for y in range(n) if y != x]
            for y1, y2, y3, y4 in combinations(others, 4):
                L = [self.lit(x, y1, y2), self.lit(x, y3, y4), self.lit(x, y1, y3), self.lit(x, y2, y4),
                     self.lit(x, y1, y4), self.lit(x, y2, y3)]
                for vals in product([False, True], repeat=6):
                    sg = [1 if v else -1 for v in vals]
                    s1 = sg[0] * sg[1]; s2 = -sg[2] * sg[3]; s3 = sg[4] * sg[5]
                    if s1 == s2 == s3:
                        self.forbid(list(zip(L, vals)))
        for a, b, c, d in combinations(range(n), 4):
            L = [self.lit(b, c, d), self.lit(a, c, d), self.lit(a, b, d), self.lit(a, b, c)]
            for vals in product([False, True], repeat=4):
                sg = [1 if v else -1 for v in vals]
                circ = [sg[0], -sg[1], sg[2], -sg[3]]
                if all(z == circ[0] for z in circ):
                    self.forbid(list(zip(L, vals)))

    def fn(self, f, args):
        """new variable z with z <-> f(values of literals args) (truth table encoding)."""
        z = self.new()
        for vals in product([False, True], repeat=len(args)):
            out = f(*vals)
            self.clauses.append([(-l if v else l) for l, v in zip(args, vals)] + [z if out else -z])
        return z

    def sign_vector(self, model):
        pos = set(l for l in model if l > 0)
        return tuple(1 if self.vid[t] in pos else -1 for t in combinations(range(self.n), 3))


def canon_orbit(n, sv):
    """all images of a sign vector under relabelling and reflection (global negation)."""
    trip = list(combinations(range(n), 3))
    idx = {t: i for i, t in enumerate(trip)}
    out = set()
    for pi in permutations(range(n)):
        img = [0] * len(trip)
        for i, (p, q, r) in enumerate(trip):
            a, b, c = pi[p], pi[q], pi[r]
            t = sorted((a, b, c)); s = sv[i]
            # parity of the permutation taking (a,b,c) to sorted
            inv = (a > b) + (a > c) + (b > c)
            img[idx[tuple(t)]] = s if inv % 2 == 0 else -s
        out.add(tuple(img)); out.add(tuple(-x for x in img))
    return out


if __name__ == '__main__':
    import sys, time
    from pysat.solvers import Cadical153
    for n in map(int, sys.argv[1].split(',')):
        t0 = time.time()
        C = Chiro(n); C.axioms()
        S = Cadical153(bootstrap_with=C.clauses)
        seen = set(); types = 0; models = 0
        while S.solve():
            m = S.get_model(); models += 1
            sv = C.sign_vector(m)
            if sv not in seen:
                types += 1; seen |= canon_orbit(n, sv)
            S.add_clause([-l for l in m if abs(l) <= len(C.vid)])
        print(f'n={n}: labelled acyclic uniform chirotopes {models}, order types (up to relabelling and reflection) {types}, {time.time()-t0:.0f}s', flush=True)
