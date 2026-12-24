"""Corruption tests for the checker plcert.check.  Each corrupted certificate must be REJECTED; the untouched one passes."""
import os, gzip, random, tempfile, shutil
from fractions import Fraction as F
import plcert
key = '-|N(N(-,R),-)|N(-,N(R,-))'; d = tempfile.mkdtemp(); c = plcert.cert(key, 'single', d); b = c['base']; M = c['M']
S, Mo, P = b + '.sets.gz', b + '.model.gz', b + '.drup'
head = [l for l in gzip.open(S, 'rt') if l.startswith('c')]; L = [l for l in gzip.open(S, 'rt') if not l.startswith('c')]
proof = open(P).read().split('\n')
def wsets(lines):
    f = os.path.join(d, 'x.sets.gz')
    with gzip.open(f, 'wt') as o: o.write(''.join(head + lines))
    return f
def wproof(lines):
    f = os.path.join(d, 'x.drup'); open(f, 'w').write('\n'.join(lines)); return f
R = random.Random(7); res = []
def t(name, args, expect_ok=False):
    ok, msg = plcert.check(key, 'single', *args); res.append((name, 'PASS' if ok else 'REJECTED', msg[:110]))
    print(f"{name:55s} {'PASS' if ok else 'REJECTED':9s} {msg[:110]}")
t('0. untouched certificate', (S, Mo, P, M))
t('1. claimed M lowered by 1/10^9', (S, Mo, P, M - F(1, 10**9)))
i = R.randrange(len(L)); x = L[i].split(); x[0] = str(F(x[0]) + F(1, 1000)); L2 = L[:]; L2[i] = ' '.join(x) + '\n'
t(f'2. recorded value of model {i} changed by +1/1000', (wsets(L2), Mo, P, M))
i = R.randrange(len(L)); t(f'3. model {i} and its blocking clause dropped', (wsets(L[:i] + L[i+1:]), Mo, P, M))
adds = [j for j, l in enumerate(proof) if l.strip() and not l.startswith('d')]
t('4a. false unit lemma -chi(0,1,2) inserted at the start', (S, Mo, wproof(['-1 0'] + proof), M))
dvset = set(plcert.plgen.gen(key)[2]['proj']); v = max(dvset); t(f'4a2. unit lemma dv var {v} inserted at the start', (S, Mo, wproof([f'{v} 0'] + proof), M))
t('4b. proof cut short (last 10% of lines dropped)', (S, Mo, wproof(proof[:int(len(proof) * 0.9)]), M))
j = adds[R.randrange(len(adds) // 2)]; x = proof[j].split(); x[0] = str(-int(x[0])); p2 = proof[:]; p2[j] = ' '.join(x)
t(f'4c. first literal of lemma line {j} negated', (S, Mo, wproof(p2), M))
i = R.randrange(len(L)); x = L[i].split(); A = x[1:-1]; dvset = set(plcert.plgen.gen(key)[2]['proj'])
k = next(q for q in range(len(A)) if abs(int(A[q])) in dvset); x2 = [x[0]] + A[:k] + A[k+1:] + ['0']; L3 = L[:]; L3[i] = ' '.join(x2) + '\n'
t(f'5. one dv literal dropped from the alpha of model {i}', (wsets(L3), Mo, P, M))
mdl = gzip.open(Mo, 'rt').read().split(); mdl[0] = str(-int(mdl[0])); fm = os.path.join(d, 'x.model.gz')
with gzip.open(fm, 'wt') as o: o.write(' '.join(mdl))
t('6. argmax model with one chirotope literal flipped', (S, fm, P, M))
# informational: deleting single lemmas (a DRUP proof may stay valid without a redundant lemma)
rej = 0
for _ in range(10):
    j = R.choice(adds); rej += not plcert.check(key, 'single', S, Mo, wproof(proof[:j] + proof[j+1:]), M)[0]
print(f"info: deleting one random lemma: rejected in {rej} of 10 trials (not required: such lemmas can be redundant)")
shutil.rmtree(d)
open('corruption_tests.txt', 'w').write(f"key {key}, {c['models']} models, M = {M}\n" + ''.join(f"{a}\t{b_}\t{m}\n" for a, b_, m in res) + f"info: deleting one random lemma rejected in {rej} of 10 trials\n")
