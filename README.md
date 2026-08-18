# Lazarus — chiral witnesses for C(13) ≥ 36

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21988176.svg)](https://doi.org/10.5281/zenodo.21988176)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Data & text: CC BY 4.0](https://img.shields.io/badge/data%20%26%20text-CC%20BY%204.0-lightgrey.svg)](LICENSE-CC-BY-4.0.md)

**"No 5 points on a sphere" grid problem** · AlphaEvolve problem #60

Two explicit 36-point subsets of {0,…,12}³ containing no 5 points on a common
sphere or plane. Both have **trivial symmetry**: the only isometry of the grid
mapping either set to itself is the identity. Neither shares a single point
with the previously known 36-point construction, which is centrosymmetric.

This does **not** improve the lower bound. C(13) ≥ 36 was already established.
What these certificates show is that 36 points are reachable by configurations
structurally unrelated to the known one — in particular, that central symmetry
is not necessary at this size.

## Verify in one command

No dependencies beyond the Python standard library. No network access.

```bash
python3 verification/verify_all.py
```

Expected output ends with `TOTAL: 50 PASS, 0 FAIL` and exit code 0.
It takes a few minutes: the bundle contains 21 certificates and every
five-point subset of each is checked exhaustively.

The verifier checks every one of the C(36,5) = 376,992 five-point subsets of
each certificate in exact integer arithmetic (Bareiss fraction-free
elimination — no floating point, no tolerances), confirms the recorded
SHA-256 hashes, computes the full stabilizer under the 48 grid isometries and
the pointwise distance signatures used for the chirality argument, and then
runs mutation tests: each certificate is deliberately corrupted in four ways
and the checker is required to reject every corruption.

## The problem

From the AlphaEvolve repository of problems, #60 (arXiv:2511.02864v3,
Problem 6.60):

> For n a natural number, let C(n) denote the size of the largest subset of
> [n]³ = {1,…,n}³ such that no 5 points lie on a sphere or a plane. Obtain
> upper and lower bounds for C(n) that are as strong as possible.

We use the coordinate range {0,…,12}³, which is equivalent to {1,…,13}³ by
translation (the forbidden condition is translation-invariant).

Five points p₁,…,p₅ are forbidden exactly when the 5×5 integer determinant of
the rows `[xᵢ, yᵢ, zᵢ, xᵢ²+yᵢ²+zᵢ², 1]` vanishes. This single condition covers
both cospherical and coplanar configurations (a plane is a sphere of infinite
radius).

## Contents

| Path | What it is |
|---|---|
| `certificates/36-point/witness-A.json` | 36 points, trivial symmetry group, valid |
| `certificates/36-point/witness-B.json` | 36 points, trivial symmetry group, valid |
| `certificates/35-point/w35-01…19.json` | 19 valid 35-point sets spanning the observed structural range |
| `certificates/35-point/canonical-hashes.json` | index of **all 1,685** distinct valid 35-point classes found |
| `certificates/MANIFEST.json` | sizes, file hashes, canonical symmetry hashes, invariants |
| `verification/verify_all.py` | standalone exact checker + mutation tests |
| `verification/verify_independent.cpp` | second, independent checker (C++, different algorithm) |
| `RESULTS.md` | exact claim, comparison table, and what this does **not** show |
| `VALIDATION.md` | how to verify this bundle assuming you trust nothing here |
| `provenance/SEARCH.md` | how the certificates were found, and what that does not prove |

### The 35-point material

The campaign found **1,685 distinct valid 35-point configurations** (distinct
under the 48 grid isometries). Publishing all of them as separate files would
be noise, so:

- **19 representatives** are published in full, chosen deterministically:
  stratified across the two invariants that actually vary — number of
  collinear triples (0–3) and number of boundary points (13–21) — taking the
  lexicographically smallest canonical hash in each cell.
- **All 1,685 canonical hashes** are published in
  `certificates/35-point/canonical-hashes.json`, so anyone can test whether a
  35-point set they find is new to this campaign without us shipping 1,685
  files.

Every one of the 1,685 has trivial stabilizer, all-distinct distance
signatures, at most 4 points per axis-plane, and min |det| = 2.

## The three known 36-point witnesses

| | Witness H (prior work) | Witness A | Witness B |
|---|---|---|---|
| Central inversion symmetry | yes | **no** | **no** |
| Stabilizer in the 48-element grid symmetry group | order 2 | **order 1 (trivial)** | **order 1 (trivial)** |
| Distinct pointwise distance signatures | 18 of 36 | **36 of 36** | **36 of 36** |
| Chirality | achiral (admits an orientation-reversing symmetry) | **chiral** | **chiral** |
| Points shared with H | — | **0** | **0** |
| Points shared with A | 0 | — | **0** |
| Degenerate 5-subsets | 0 | 0 | 0 |
| min \|det\| | 2 | 2 | 2 |

**On chirality.** "Not centrosymmetric" alone would not establish chirality — a
set could lack central inversion yet still admit a mirror symmetry. We verify
the stronger statement directly: the stabilizer of A (and of B) under all 48
isometries of the cubic grid is trivial, and every one of the 36 points has a
distinct multiset of squared distances to the other 35. Any Euclidean isometry
preserving the set must preserve those signatures, hence fix every point, hence
be the identity. So the full Euclidean automorphism group of each witness is
trivial; in particular no orientation-reversing isometry preserves it, and both
are chiral. Witness H, by contrast, is preserved by the central inversion,
whose linear part has determinant −1, so H is achiral.

Witness H is **not redistributed here**. It is prior work by John Erlbacher
(Demonstrandum), published at
<https://github.com/demonstrandum-research/artifacts>, DOI
[10.5281/zenodo.20673864](https://doi.org/10.5281/zenodo.20673864). The
comparison figures above were computed against that published certificate.

## What this does not show

- It does **not** establish C(13) ≥ 37. No valid 37-point set was found.
- It does **not** improve any published bound. C(13) ≥ 36 already held;
  the best known upper bound remains the trivial C(13) ≤ 4·13 = 52.
- It does **not** claim C(13) = 36, nor that 36 is maximal.
- It does **not** prove that chiral 36-point sets are numerous, only that at
  least two exist.
- Priority is claimed as "no public construction of a chiral 36-point set for
  n = 13 was found at the time of writing", not as a guarantee against
  unpublished or concurrent work.

## How these were found

Stochastic exact-arithmetic local search (ruin-and-recreate with
integer-exact incremental validity checking), seeded from algebraic
constructions unrelated to the known centrosymmetric record. Search
provenance is in `provenance/`.

The search is heuristic; the certificates are not. Whatever produced them,
the two JSON files either satisfy the stated condition or they do not, and
`verification/verify_all.py` settles that question independently in about a
minute.

## About the name

*Lazarus* is the search project that produced these certificates. The name is
literal rather than decorative: the lane that found both witnesses was created
specifically to revive algebraic seed constructions that earlier phases of the
campaign had abandoned, after a diagnostic pass showed every other lane was
circling a single exhausted basin around the known record.

## License

- Code (`verification/`): MIT — see `LICENSE`
- Certificates, text and data: CC BY 4.0 — see `LICENSE-CC-BY-4.0.md`

## Citing

```
Arangio, G. V. (2026). Lazarus — chiral 36-point witnesses for C(13) ≥ 36
(no 5 on a sphere grid problem). Zenodo. https://doi.org/10.5281/zenodo.21988176
```

Concept DOI [10.5281/zenodo.21988176](https://doi.org/10.5281/zenodo.21988176)
always resolves to the latest version. Machine-readable metadata is in
`CITATION.cff`.
