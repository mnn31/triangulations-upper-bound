"""The 128 labelled root-to-depth-4 paths (first root slot; child slot L/R at depths 1-3; labels in {R,N}^4).
For each: my exact max alpha_+ (max share of the 4-edge path window over abstract order types, s2e_aot) and its
uniform counterpart 1/minsupp; compared with the shipped s2e/s2e_tab4.tsv (canonical key) and with a path-factor list (PATHBONUS).
usage: python3 -I paths.py TAB4.tsv PATHBONUS.out"""
import sys, os, itertools, importlib.util
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)) + '/'
sp = importlib.util.spec_from_file_location('s2e_aot', H + 's2e_aot.py'); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
def parse(s, i=0):
    if s[i] == '-': return None, i + 1
    lab = s[i]; i += 1
    if i < len(s) and s[i] == '(':
        l, i = parse(s, i + 1); r, i = parse(s, i + 1); return (lab, l, r), i + 1
    return (lab, None, None), i
def S(t):
    if t is None: return '-'
    l, r = S(t[1]), S(t[2]); return t[0] if l == '-' and r == '-' else t[0] + '(' + l + ',' + r + ')'
def mirror(t): return None if t is None else (t[0], mirror(t[2]), mirror(t[1]))
def canon(key):
    a, b, c = [parse(x)[0] for x in key.split('|')]
    s = [S(a), S(b), S(c)]; m = [S(mirror(a)), S(mirror(b)), S(mirror(c))]
    o = [s[r % 3] + '|' + s[(r + 1) % 3] + '|' + s[(r + 2) % 3] for r in range(3)]
    o += [m[(2 - r) % 3] + '|' + m[(1 - r) % 3] + '|' + m[(0 - r) % 3] for r in range(3)]
    return min(o)
tab = {}
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip(): continue
    f = l.rstrip('\n').split('\t'); tab[f[0]] = (F(f[3]), F(f[4]), int(f[8]))
pb = {}
for l in open(sys.argv[2]):
    if 'max_alpha+=' in l:
        k = l.split('\t')[0]; pb[k] = F(l.split('max_alpha+=')[1].split('=')[0])
def path(labs, dirs):
    t = (labs[3], None, None)
    for lab, d in zip(labs[2::-1], dirs[::-1]): t = (lab, t, None) if d == 'L' else (lab, None, t)
    return S(t) + '|-|-'
n = 0; bad_tab = bad_pb = 0; worst = (F(0), None); gainers = 0; tot = 0
for labs in itertools.product('RN', repeat=4):
    for dirs in itertools.product('LR', repeat=3):
        key = path(labs, dirs); r = A.window_ext(key); n += 1
        amax = r['shmax']; uni = F(1, r['smin'])
        w, tmax, minsupp = tab[canon(key)]
        if tmax != w * amax or minsupp != r['smin']: bad_tab += 1; print('TAB MISMATCH', key, amax, tmax / w)
        if key in pb and pb[key] != amax: bad_pb += 1; print('PATHBONUS MISMATCH', key, amax, pb[key])
        if amax > uni: gainers += 1
        if amax - uni > worst[0]: worst = (amax - uni, key)
print(f'paths {n}; in pathbonus.out {sum(1 for k in pb)}; mismatches vs tab4 {bad_tab}, vs pathbonus.out {bad_pb}; '
      f'paths with max alpha_+ > 1/minsupp: {gainers}; largest increase {worst[0]} = {float(worst[0]):.4f} at {worst[1]}; '
      f'per slot w(4) x that = {float(worst[0]) / 11:.4f}')
