# Changelog

The two 36-point certificates (`witness-A.json`, `witness-B.json`) are
byte-identical in every release. Nothing below changes them.

## v1.2 — 2026-08-19

Fixes reported against v1.1.

- **Citation DOI corrected.** v1.1 gave `10.5281/zenodo.21988176` as the
  concept DOI in the README badge, the citation block and `CITATION.cff`. That
  is the *version* DOI of v1.0.1, so anyone following the citation landed on
  the superseded release. The concept DOI is **`10.5281/zenodo.21988175`**;
  verified by resolving it and confirming it lands on the latest version.
- **Proposition restated and its proof repaired.** Three defects:
  - The statement ("no valid set of odd size is invariant") was false as
    written — `{(6,6,6)}` is a counterexample. The bound the proof actually
    establishes is *at most 3 points*, which is now what it claims.
  - The proof asserted the five points "lie in the plane spanned by `p−z` and
    `q−z`", which does not exist when those vectors are parallel. That case is
    real on the grid (`z = (6,6,6)`, `p = (0,0,0)`, `q = (1,1,1)` gives five
    collinear points) and is now handled explicitly.
  - It is now stated for inversion through **any** centre in `(½ℤ)³`, not only
    the grid centre. The argument never used that restriction.
- **Overclaim removed.** v1.1 said the proposition explained why all 2,212
  configurations are asymmetric. It does not: it rules out inversion symmetry,
  not mirrors or 180° rotations. Trivial stabilizer across all 2,212 is an
  empirical finding and is now labelled as one.
- `provenance/SEARCH.md` still carried pre-v1.1 counts ("1,636 classes",
  "approximately 665"). Updated, with the 1,636 figure kept where it is
  historically correct (the state at the time of the GPU-lane incident).
- Runtime figure corrected to 56 s (29 certificates, up from 44 s at 19).
- `date-released` set to the actual Zenodo publication date.
- Author name fixed to **Giovanni Vicenzo Arangio** everywhere, matching the
  ORCID record. v1.0.1 used a shorter form; a single name is used from here on
  so aggregators do not split the attribution.
- Added this changelog.

## v1.1 — 2026-08-18

Fixes reported against v1.0.1. The count of distinct valid 35-point classes
rose from 1,685 to **2,212** — a 31% jump that deserves an explanation, since
no new search was run for it:

> v1.0.1's index was assembled incrementally: each time a search lane finished,
> only the files that lane had written since the previous merge were folded in.
> Several lanes' output was therefore never merged at all. Recomputing from
> scratch over **every** certificate file the campaign produced (2,855 files)
> instead of patching recovers them. Attributed by first appearance, the 527
> classes missing from v1.0.1 come from `laneD2-chiral-wide` (184),
> `phase2-lane-1-elite-repair` (189) and `laneA2-unbiased-fast` (153) — 526 of
> the 527, with a single class from a partially merged lane.
>
> The same incremental process is why two histograms in v1.0.1 summed to 1,618
> while two others summed to 1,685: they had been refreshed at different points.
> No new search was run for v1.1, and no configuration was added that the
> campaign had not already produced and written to disk.

- All six invariant histograms now agree with the total.
- The stated selection rule was not applied to every non-empty cell:
  `boundary = 14` had 34 members and no representative. All **29** non-empty
  cells are now covered, up from 19.
- All 2,212 configurations published in full (`all-35pt.jsonl.gz`, 263 KB),
  not just their hashes. The index had been the only artifact nobody could
  check.
- Added machine-checked Euclidean non-congruence of the three 36-point
  witnesses (their pairwise squared-distance multisets differ, so they are not
  congruent under any isometry of ℝ³ — stronger than lying in different orbits
  of the 48-element grid group).
- Added affine-dimension verification; the chirality argument silently
  required a full-dimensional span.
- Parity of the lifted determinant proved rather than cited, establishing
  `min|det| = 2` as optimal.
- Degenerate radius² ≤ 0 reading of the determinant criterion closed.
- README reframed to lead with the actionable claim (central symmetry is not
  necessary) and to state that chirality is the generic outcome of
  unrestricted search here.

## v1.0.1 — 2026-08-18

- Fixed `CITATION.cff` schema errors that made Zenodo's automatic archival of
  v1.0.0 fail: `license` was a two-element list where a single SPDX identifier
  is expected, and a reference used `type: data` with a `repository-code`
  field, neither valid in CFF.

## v1.0.0 — 2026-08-18

- Initial release: two chiral 36-point witnesses, 19 representative 35-point
  configurations, a canonical-hash index, and two independent exact verifiers.
