# VALIDATION — how to check this bundle assuming you trust nothing in it

You are assumed hostile. You are assumed to trust no AI system, no author, and
no file in this repository. Everything below is arranged so that the only
things you end up trusting are your own compiler, your own Python interpreter,
your own reading of two short programs, and your own comparison of the frozen
problem statement against its public source.

**Honest time budget: about 15 minutes.** Roughly one minute to run both
checkers (measured: 56 s for the Python one on a 2024 laptop), ten to read
them, a few more to compare the statement against the source. This bundle is
small on purpose.

---

## 1. The trust model

The claim here has the simplest possible shape: **two finite objects on disk,
plus short programs that check them against a mathematical condition.** There
is no proof to referee, no formalization to audit, no probabilistic argument.
Either the JSON files satisfy the condition or they do not.

That architecture leaves exactly three failure modes. Spend your time on them
in this order.

### 1.1 Statement faithfulness (the most likely failure)

The checkers might test a *different* statement than the published one — a
misremembered variant, a convention mismatch, an off-by-one in the grid.

**Mitigation here:** the statement is frozen verbatim in `RESULTS.md` with its
source (arXiv:2511.02864v3, Problem 6.60). The grid convention change
({0,…,12}³ instead of {1,…,13}³) is stated explicitly and is justified by
translation invariance.

**This step is irreducibly yours.** Open `RESULTS.md`, open the arXiv paper,
compare the quoted statement. Then read the `lift()` and `audit()` functions in
`verification/verify_all.py` — about 30 lines — and confirm they test that
statement and not something adjacent.

The specific thing to check: five points are forbidden iff the 5×5 determinant
of rows `[x, y, z, x²+y²+z², 1]` is zero. Convince yourself this captures both
"5 on a sphere" and "5 on a plane". (Sketch: a sphere
`x²+y²+z² + ax + by + cz + d = 0` becomes a linear condition on the lifted
coordinates; planes are the case where the coefficient of `x²+y²+z²` is zero.)

### 1.2 Checker soundness

A buggy checker can accept garbage.

**Mitigation 1 — two independent implementations.** `verify_all.py` (Python,
Bareiss fraction-free elimination) and `verify_independent.cpp` (C++17,
Leibniz expansion over all 120 permutations) share no code and use different
determinant algorithms. They agree on every certificate: 376,992 subsets
checked, 0 degenerate, min |det| = 2.

**Mitigation 2 — mutation testing.** A checker that never rejects anything
proves nothing. Both checkers are run against deliberately corrupted
certificates and must reject each one:

| Mutation | Expected |
|---|---|
| duplicate point appended | rejected |
| coordinate 13 (outside grid) | rejected |
| negative coordinate | rejected |
| five coplanar points injected | rejected |

`verify_all.py` runs these automatically. To exercise the C++ checker, corrupt
a copy of a certificate yourself and confirm a nonzero exit code.

**Mitigation 3 — write your own.** This is the strongest option and it is
genuinely cheap here. Twenty lines of Python with `fractions.Fraction`, or any
computer algebra system, suffices:

```python
import json, itertools
from fractions import Fraction

pts = [tuple(p) for p in json.load(open("certificates/36-point/witness-A.json"))]
assert len(set(pts)) == 36 and all(0 <= c <= 12 for p in pts for c in p)

def det(rows):                      # any exact method you like
    m = [[Fraction(v) for v in r] for r in rows]
    # ... your own elimination ...

lift = lambda p: (p[0], p[1], p[2], p[0]**2 + p[1]**2 + p[2]**2, 1)
L = [lift(p) for p in pts]
bad = sum(1 for c in itertools.combinations(range(36), 5)
          if det([L[i] for i in c]) == 0)
print("degenerate:", bad)           # must print 0
```

If your own checker disagrees with ours, ours is wrong. Please open an issue.

### 1.2b The chirality claim specifically

This is the claim most easily overstated, so check it separately.

"Not centrosymmetric" does **not** imply chiral: a set could fail to be
invariant under `p ↦ 12 − p` and still admit some mirror symmetry. The bundle
therefore does not rely on that inference. It asserts and checks the stronger
property directly:

1. The stabilizer of each witness under all 48 grid isometries is computed by
   brute-force enumeration, and equals the identity alone.
2. Every one of the 36 points has a distinct multiset of squared distances to
   the other 35.

From (2), any Euclidean isometry preserving the set must map each point to a
point with the same signature, hence to itself, hence is the identity. So the
full Euclidean automorphism group is trivial — no rotation, no reflection, no
inversion, nothing. Chirality follows as a corollary rather than being assumed.

Both facts are printed by `verify_all.py` and recorded in
`certificates/MANIFEST.json`, so you can check them without trusting the prose.
For contrast, the prior centrosymmetric witness has stabilizer order 2 and only
18 distinct signatures (its 18 antipodal pairs), and is therefore achiral.

### 1.3 Claim scope

The checkers can be perfectly correct and the *claim* still overstated.

**Mitigation here:** `RESULTS.md` contains an explicit "What this does NOT
show" section with six numbered limits. The two that matter most:

- This is **not** a new lower bound. C(13) ≥ 36 was already known.
- No 37-point set was found.

If you find any sentence in this bundle that claims more than the certificates
support, that is a defect and we want to hear about it.

---

## 2. Run it

Python checker (no dependencies, no network):

```bash
python3 verification/verify_all.py
```

Expect `TOTAL: 71 PASS, 0 FAIL` and exit code 0.

C++ checker:

```bash
c++ -O2 -std=c++17 -o verification/verify_independent verification/verify_independent.cpp
./verification/verify_independent certificates/36-point/*.json
```

Expect both certificates accepted and exit code 0.

Confirm the checkers actually reject bad input:

```bash
python3 -c "import json; p=json.load(open('certificates/36-point/witness-A.json')); p[0]=[0,0,0]; json.dump(p,open('/tmp/bad.json','w'))"
./verification/verify_independent /tmp/bad.json ; echo "exit=$?"   # expect exit=1
```

---

## 3. Arithmetic is exact — there is no tolerance to argue about

Both checkers use integer arithmetic end to end. No floating point appears
anywhere in either verification path. There is no epsilon, no "close to zero",
no conditioning concern.

Bound for the C++ checker: coordinates lie in [0,12], so lifted entries are at
most 12²·3 = 432. The Leibniz expansion sums 120 products of 5 entries, so
|det| < 120 · 432⁵ ≈ 1.9 × 10¹⁵, well inside int64. Python is unbounded.

The observed minimum |det| across all three witnesses is exactly 2, and this is
optimal, not a near-miss. **Proof that every such determinant is even:** over
`F_2`, `x² ≡ x`, so the lifted fourth entry satisfies
`x² + y² + z² ≡ x + y + z (mod 2)`. The fourth column is therefore congruent
mod 2 to the sum of the first three, the matrix is singular over `F_2`, and its
determinant is even. Hence 2 is the smallest attainable nonzero value.

**On the determinant criterion itself.** `det = 0` for five points means their
lifts are linearly dependent, i.e. they satisfy a common relation
`a(x²+y²+z²) + bx + cy + dz + e = 0`. If `a ≠ 0` this is a sphere
`(x - β)² + (y - γ)² + (z - δ)² = ρ`; if `a = 0` it is a plane. The degenerate
reading — a "sphere" with `ρ ≤ 0`, which has no real points or a single one —
cannot arise here, because the relation is satisfied by five *distinct real*
grid points, forcing `ρ > 0`. So a vanishing determinant always witnesses a
genuine sphere or plane through the five points, and a nonvanishing one always
rules both out.

---

## 4. What we did not do

- **No formal verification.** There is no Lean/Coq development here. The claim
  is finite and mechanically checkable, so certificate + checker is the
  appropriate standard, but it is a weaker standard than a kernel-checked
  proof and we do not claim otherwise.
- **No independent expert review.** No mathematician outside this project has
  audited these certificates at the time of writing.
- **No exhaustive novelty search.** We searched for public constructions and
  found none matching; we cannot rule out unpublished or concurrent work.

---

## 5. Reporting a problem

If any check fails on your machine, or if you find a statement here that the
artifacts do not support, please open an issue with the command you ran and
its full output. A reproducible counterexample to any claim in `RESULTS.md`
is the most useful thing you can send.
