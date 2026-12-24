"""Upper bounds for other plane graphs on n points that follow from tr(n) <= tau^n.
Standard library only. Formulas and input constants are those of the cited papers.
First reproduces the published bases at tau = 30, then prints them at tau = 5879/210 (version 2) and tau = 300/11
(version 3).
usage: python3 corollaries.py"""
import math

def up2(x): return math.ceil(x * 100 - 1e-9) / 100

def B(c):
    """arXiv 1209.0194, Theorem 2.6: O*(B(c)^n) tr(S) bounds the plane graphs on S with at least c n edges, c >= 19/12."""
    t = (math.sqrt(3.5 ** 2 + 3 * c + c * c) - 2.5 - c) / 2
    p = lambda x: x ** x
    return 5 ** 2.5 / (8 * p(c + t - 0.5) * p(3 - c - t) * (2 * t) ** t * p(0.5 - t))

def balance(mu, tau):
    """arXiv 1209.0194, Theorems 2.9 and 2.12: min over c of max(2 mu / (9 - 4c), tau B(c))."""
    lo, hi = 19 / 12, 2.2
    for _ in range(200):
        c = (lo + hi) / 2
        if 2 * mu / (9 - 4 * c) < tau * B(c): lo = c
        else: hi = c
    return c, max(2 * mu / (9 - 4 * c), tau * B(c))

ST = 4.7022                       # arXiv 1012.0591, Theorem 3.2: st(S) = O*(4.7022^n) tr(S)
SC = 10.9247 ** 0.25              # arXiv 1109.5596, Theorem 5.5: sc(S) = O*(10.9247^(n/4)) tr(S)
PT = 4                            # arXiv 1210.7126, Theorem 2.4: pt(S) < 4^n tr(S)
PPT = (5/6)**(5/6) * (8/3)**(8/3) * 3**(5/6) / (5/2)**(5/2)   # arXiv 1210.7126, Theorem 5.3

if __name__ == "__main__":
    assert abs(B(19 / 12) - 4 * math.sqrt(3)) < 1e-9      # value stated in the literature: 6.9283
    for name, tau in (("30", 30.0), ("5879/210", 5879 / 210), ("300/11", 300 / 11)):
        print(f"tau = {name}")
        for lab, r in (("spanning trees", ST), ("spanning cycles", SC), ("pseudo-triangulations", PT), ("pointed pseudo-triangulations", PPT)):
            print(f"  {lab:32s} {r * tau:.5f}  rounded up {up2(r * tau):.2f}")
        for lab, mu in (("all plane graphs", 105.561), ("connected plane graphs", 101.061)):
            c, v = balance(mu, tau)
            print(f"  {lab:32s} {v:.5f}  rounded up {up2(v):.2f}   (c = {c:.6f})")
