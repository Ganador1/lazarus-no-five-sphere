# RESULTS — exact claim, evidence, and limits

Archived at Zenodo: [10.5281/zenodo.21988175](https://doi.org/10.5281/zenodo.21988175)
· Source: <https://github.com/Ganador1/lazarus-no-five-sphere>

## The claim, stated precisely

> There exist at least three pairwise structurally distinct 36-point subsets of
> {0,…,12}³ containing no 5 points on a common sphere or plane. Two of them have
> **trivial Euclidean symmetry group** — in particular they are chiral — while
> the third is centrosymmetric and therefore achiral. The two chiral witnesses
> are published here; the centrosymmetric one is prior work and is cited, not
> redistributed.

"Structurally distinct" means: pairwise disjoint as point sets, and pairwise
non-equivalent under the full 48-element symmetry group of the cubic grid
(6 axis permutations × 8 axis reflections).

## Frozen problem statement

Verbatim from the AlphaEvolve repository of problems, #60
(arXiv:2511.02864v3, Problem 6.60):

> For n a natural number, let C(n) denote the size of the largest subset of
> [n]³ = {1,…,n}³ such that no 5 points lie on a sphere or a plane. Obtain
> upper and lower bounds for C(n) that are as strong as possible.

**Convention.** We work in {0,…,12}³ rather than {1,…,13}³. The forbidden
condition is translation-invariant, so the two are equivalent; add 1 to every
coordinate to convert. This matches the convention of the official notebook.

**Formal criterion.** Five distinct points pᵢ = (xᵢ,yᵢ,zᵢ) are forbidden iff

```
det [ xᵢ  yᵢ  zᵢ  xᵢ²+yᵢ²+zᵢ²  1 ]  =  0        (5×5, rows i = 1..5)
```

This single determinant condition covers both cospherical and coplanar
configurations, since a plane is a sphere of infinite radius. It is the
criterion used by the prior art on this problem.

## Prior status

| n | published lower bound | source |
|---|---|---|
| 7–10 | 21, 23, 26, 28 | AlphaEvolve (arXiv:2511.02864v3, §6.60) |
| 11, 12 | 31, 33 | AlphaEvolve |
| 13 | (none published in the original paper; inherits C(13) ≥ C(12) ≥ 33) | — |
| 13 | **36** | Erlbacher / Demonstrandum, DOI [10.5281/zenodo.20673864](https://doi.org/10.5281/zenodo.20673864) |

Best known upper bound for n = 13 remains the trivial **C(13) ≤ 4n = 52**
(at most 4 points per axis-plane, 13 planes). No sub-trivial upper bound is
published for d = 3.

## The three witnesses

| | Witness H | Witness A | Witness B |
|---|---|---|---|
| Source | prior work (cited) | this bundle | this bundle |
| Points | 36 | 36 | 36 |
| 5-subsets checked | 376,992 | 376,992 | 376,992 |
| Degenerate 5-subsets | 0 | 0 | 0 |
| min \|det\| | 2 | 2 | 2 |
| Central inversion symmetry | **yes** | **no** | **no** |
| Stabilizer order in the 48-element grid group | 2 | **1** | **1** |
| Distinct pointwise distance signatures | 18 / 36 | **36 / 36** | **36 / 36** |
| Chirality | achiral | **chiral** | **chiral** |
| Shared points with H | — | 0 | 0 |
| Shared points with A | 0 | — | 0 |

### Symmetry, stated carefully

The symmetry group of the grid {0,…,12}³ has 48 elements: 6 permutations of the
coordinate axes composed with 8 independent reflections `c ↦ 12 − c`. For each
witness we computed the full stabilizer — the subgroup mapping the set to
itself — by direct enumeration of all 48 elements:

- **Stab(H) has order 2**: the identity and the central inversion
  `p ↦ (12,12,12) − p`. The linear part of that inversion is `−I₃`, with
  determinant `−1`, so it reverses orientation and H is **achiral**.
- **Stab(A) = Stab(B) = {identity}**, order 1.

Trivial stabilizer within the grid group does not by itself rule out some other
Euclidean isometry preserving the set, so we check that separately. For each
point we form the multiset of its 35 squared distances to the remaining points.
In A and in B, all 36 signatures are pairwise distinct. Any isometry preserving
the configuration permutes the points while preserving these signatures, so it
must fix each point individually, so it is the identity. Hence the **full
Euclidean automorphism group of A and of B is trivial**, and in particular
neither admits an orientation-reversing symmetry: both are chiral.

For contrast, H has only 18 distinct signatures among its 36 points, each
occurring exactly twice — precisely the 18 antipodal pairs of its
centrosymmetric structure.

Canonical hashes under the 48 grid isometries (SHA-256 of the
lexicographically minimal image):

```
H  f2f0b02c5df67822759f82e560bf00afdb775ba43d44ef8f31b524b7546e20d6
A  4167d6adbaa06343786981873803b646063760c4956f91873d52c8381d634286
B  717ebbc2d54641d3c878b638f942001eca50fe2f0db21bc023964aa52d30af9b
```

All three differ, so no two are related by any rotation or reflection of the
cube.

## Why the chirality matters

Every previously known record-grade construction for this problem family
(n = 13 through n = 17) is centrosymmetric, and the supporting analysis in the
prior art treats central symmetry as the practical route to these sizes: it
halves the search dimension and pre-saturates the 4-points-per-plane budget
that record sets exhaust.

Witnesses A and B show that this is a property of the search strategies used,
not a necessary feature of 36-point solutions at n = 13. Any future search at
n = 14, 15, … that restricts itself to the centrosymmetric subspace is
therefore knowingly discarding part of the solution space.

That is the entire content of this bundle. It is a structural observation,
not a new bound.

## The 35-point material

Alongside the two 36-point witnesses, the campaign produced **2,212 distinct
valid 35-point configurations**, counted up to the 48 isometries of the grid.
These are not a bound (35 < 36) but they map the structure of the dense regime
at n = 13, and no comparable set is published elsewhere.

Measured invariants across all 2,212:

| Invariant | Distribution |
|---|---|
| Stabilizer order (48-element grid group) | 1 for all 2,212 |
| Distinct distance signatures | 35 / 35 for all 2,212 |
| Max points per axis-plane | 4 for all 2,212 (the trivial maximum) |
| min \|det\| | 2 for all 2,212 |
| Collinear triples | 0: 1,692 · 1: 471 · 2: 47 · 3: 2 |
| Boundary points | 13: 8 · 14: 34 · 15: 169 · 16: 381 · 17: 593 · 18: 625 · 19: 286 · 20: 99 · 21: 17 |

Two observations worth recording:

1. **Every valid 35-point set found is chiral with trivial symmetry**, exactly
   like the two 36-point witnesses. Not one centrosymmetric 35-point set
   appeared — and for odd sizes this is forced, not luck:

   > **Proposition.** Let `σ` be the inversion `p ↦ 2z − p` through any centre
   > `z ∈ (½ℤ)³`. A valid set invariant under `σ` has **odd size at most 3**.
   > (Even-sized invariant sets are unconstrained by this argument; the
   > 36-point record is one.)
   >
   > *Proof.* `σ` is an involution, so it partitions an invariant set `S` into
   > 2-element orbits `{p, σ(p)}` and fixed points. Its only fixed point is `z`
   > itself. If `|S|` is odd, the orbits cover an even number of elements, so
   > `S` must contain `z` — in particular `z` is then a grid point.
   >
   > Suppose `|S| ≥ 5` and odd. Then besides `z` it contains at least two full
   > orbits `{p, σ(p)}` and `{q, σ(q)}` with `q ∉ {p, σ(p)}`. Each of `z, p,
   > σ(p)` is collinear (with `z` the midpoint of `p` and `σ(p)`), and likewise
   > for `q`. All five points lie in the affine span of `z`, `p − z` and
   > `q − z`, which has dimension at most 2 — a plane when `p − z` and `q − z`
   > are independent, and a line when they are parallel (which does occur on the
   > grid: `z = (6,6,6)`, `p = (0,0,0)`, `q = (1,1,1)`). Either way the five
   > points are coplanar, hence forbidden. So `|S| ≤ 3`. ∎

   For n = 13 this rules out inversion-symmetric sets of size 35 for **any**
   centre, not just the grid centre. It does not, however, rule out other
   symmetries: a 35-point set could in principle admit a mirror or a 180°
   rotation without being inversion-symmetric. That none of the 2,212 admits
   any non-trivial symmetry at all is an **empirical** finding, not a corollary
   of this proposition.
2. **Collinear triples are rare but not forbidden.** 1,692 of 2,212 (76%) have
   none at all; only two have three. Three points on a line are legal — four are
   not — so this measures how close the configurations sit to the line
   constraint.

All 2,212 configurations are published in full in
`certificates/35-point/all-35pt.jsonl.gz` (263 KB), so every figure in the
table above can be recomputed independently rather than taken on trust. In
addition, 29 of them are published as individual certificate files, selected
deterministically: for each non-empty (collinear triples, boundary points)
cell, the set with the lexicographically smallest canonical hash. All 29
non-empty cells are covered.

**Provenance caveat.** 18 further 35-point sets produced by an early GPU search
lane were found to be **invalid** on exact re-checking (they contained five
points in a common axis-plane) and are excluded. They are mentioned here
because the same bug briefly caused invalid 36-point sets to be reported as
discoveries; the fix and the incident are described in `provenance/SEARCH.md`.

## Verification

Two independent checkers, written separately, in different languages, using
different determinant algorithms:

| Checker | Language | Determinant method | Command |
|---|---|---|---|
| `verification/verify_all.py` | Python 3 (stdlib only) | Bareiss fraction-free elimination | `python3 verification/verify_all.py` |
| `verification/verify_independent.cpp` | C++17 | Leibniz expansion over 120 permutations | `c++ -O2 -std=c++17 -o verification/verify_independent verification/verify_independent.cpp && ./verification/verify_independent certificates/36-point/*.json` |

Both report, for each witness: 376,992 five-subsets checked, 0 degenerate,
min \|det\| = 2.

Both are exercised against deliberately corrupted inputs (duplicate point,
out-of-range coordinate, injected coplanar quintuple) and reject all of them.
A checker that accepts everything proves nothing; these do not.

## What this does NOT show

1. **No new lower bound.** C(13) ≥ 36 was already established. Nothing here
   improves it.
2. **No 37-point set was found.** An extensive search (documented in
   `provenance/`) did not produce one.
3. **C(13) = 36 is not claimed**, nor is 36 claimed maximal, empirically or
   otherwise. The gap 36 ≤ C(13) ≤ 52 remains wide open.
4. **No claim that chiral solutions are common** — only that at least two
   exist.
5. **No claim about other n.** Whether chiral witnesses exist at n = 14, 15, …
   is untested here.
6. **Priority is stated as a search result, not a guarantee.** We found no
   public construction of a chiral 36-point set for n = 13. That is a
   statement about our search of the literature, not proof that none exists
   in unpublished or concurrent work.

## Attribution

The centrosymmetric 36-point record (Witness H) is the work of John Erlbacher
(Demonstrandum), <https://github.com/demonstrandum-research/artifacts>,
DOI [10.5281/zenodo.20673864](https://doi.org/10.5281/zenodo.20673864). It is
referenced for comparison and **is not redistributed in this repository**;
figures involving it were computed against that published certificate.
