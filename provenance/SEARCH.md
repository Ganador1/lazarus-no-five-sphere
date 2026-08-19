# Provenance — how witnesses A and B were found

This file records the search that produced the two chiral certificates. It is
provided for reproducibility and honesty about method. **None of it is
evidence for the claim** — the certificates are verified independently of how
they were found, and a reader who distrusts every word here can still run
`verification/verify_all.py` and reach the same conclusion.

## Summary

| | |
|---|---|
| Search program | `repair run` (Rust, exact integer incremental validity) |
| Lane | `lane-4-unrelated-algebraic-seed` |
| Wall-clock budget | 43,200 s (12 h), run to completion |
| Threads | 1 |
| RNG seed | 202608170401 |
| Seed files supplied | 4 (algebraic constructions, see below) |
| Seeded restarts | 4 (seed queue exhausted early) |
| Unseeded restarts | 1,078 |
| Distinct sets recorded | 31:115, 32:1428, 33:11904, 34:27269, 35:176, **36:2** |
| Constraint violations | 0 |
| Witness A found | 2026-08-16 04:54 local |
| Witness B found | 2026-08-16 11:55 local |

## Why this lane existed

Every prior lane in this campaign was anchored, directly or transitively, to
the known centrosymmetric 36-point record: either seeded from it, or seeded
from cores derived from MILP candidates that were themselves constrained to
overlap it in 24–29 points.

A diagnostic pass established that the known record is a strong local optimum
— zero addable cells, and no escape under exhaustive r-out/(r+1)-in exchange
for r ≤ 5, confirmed across 15 independent 35/36-point seeds. The hypothesis
was that the campaign was exploring a single basin.

This lane was created to test that hypothesis by seeding from constructions
with **no structural relationship** to the record.

## Seeds used

Four algebraic constructions from an earlier, unrelated line of work
(congruence/cone-pool and Veronese-union families), none of which had been
used by any other lane in the campaign:

```
mining/construct-algebraic/det_full_desc_norm_n13_m28.json          (28 points)
mining/construct-algebraic/det_union_ver_hyp11_desc_norm_n13_m26.json (26 points)
mining/construct-algebraic/det_union_ver_hyp7_corner_first_n13_m24.json (24 points)
mining/construct-algebraic/CC_best_n13_m26.json                      (26 points)
```

The best of these (28 points) was verified valid before use.

## Honest note on attribution of the result to the seeds

The seed queue was exhausted after 4 restarts; the remaining 1,078 restarts
began from an empty state (random greedy fill). Both 36-point witnesses were
found well after the seeds were consumed. **The algebraic seeds therefore
cannot be credited with producing the witnesses directly.** What the lane
demonstrates is that unconstrained search in this problem, run without any
anchor to the known record, reaches 36 points independently — twice.

## Search method

`repair run` performs ruin-and-recreate local search with exact integer
arithmetic throughout:

1. Maintain a `SearchState` with an incrementally updated blocked-cell count:
   for each cell, how many 4-subsets of the current set have a zero cofactor
   dot product with it. A cell is addable iff its blocked count is zero.
2. Greedily fill from the current state.
3. Apply exact escape moves (r-out/(r+1)-in exchanges) computed via
   hitting-set and pairwise-compatibility analysis, not random perturbation.
4. On stalling, apply a kick (remove k points, k ∈ [3,6]) and re-ascend.
5. Every candidate that ties or improves the running best is re-verified and
   deduplicated by canonical hash under the 48 grid isometries before being
   written to disk.

Validity is never approximated at any stage: the incremental structure is
exact, and the final certificates were additionally re-checked by full
brute-force enumeration of all C(36,5) subsets in two independent
implementations.

## Reproducibility

The search is stochastic and the lane is single-threaded with a fixed RNG
seed, so the same binary with the same seed and seed-file order should follow
the same trajectory. However:

- We have **not** re-run the full 12-hour lane from scratch to confirm
  bit-identical reproduction.
- Rediscovering these specific witnesses by an independent search is not
  expected to be cheap; the campaign recorded 27,269 distinct 34-point sets
  and 176 distinct 35-point sets before reaching 36 twice.

This is why the certificates, not the search, are the artifact. The search is
reported for context; the mathematics does not depend on it.

## Incident: an invalid-output bug in a GPU search lane

One search lane ran on the GPU and, for a period, wrote configurations to disk
without applying the full validity check. When a multi-point exchange inserted
two or more cells at once, each was checked for compatibility with the base set
but not against the other newly inserted cells. The lane therefore reported
36-point and 35-point sets that were **not valid**.

How it was caught and what was done:

- Random sampling of that lane's 36-point outputs under exact verification
  found 0 of 10 valid; the lane was stopped and rewritten to require a
  certified zero-conflict state before writing.
- Exhaustive re-checking of every distinct 35-point class produced up to that
  point (1,636 classes at the time) found **18 invalid**, all from that lane. They are excluded
  from this bundle and from the published hash index.
- Separately, the same lane's output had a 76% duplicate rate, which is why
  canonical hashing under the 48 isometries — not file hashing — is used
  throughout.

This is recorded because it is the reason the bundle publishes canonical
hashes and runs two independent verifiers rather than trusting the search
program's own accounting. Every certificate published here was re-verified by
exhaustive enumeration in two separate implementations after the incident.

A related and recurring failure: four times during the campaign a lane
reported a "new" 36-point set that was in fact the already-known
centrosymmetric record in a different point ordering. Only canonical hashing
under the full symmetry group distinguished them.

## What else the campaign found

- 2,212 distinct valid 35-point classes across all lanes, counted up to the
  48 grid isometries. All of them are published in
  `certificates/35-point/all-35pt.jsonl.gz`.
- Multiple 37-point candidates with 21–25 degenerate 5-subsets (none valid).
- Four independent rediscoveries of the known centrosymmetric record, each
  initially misreported as a new witness until canonical-hash comparison
  under the 48 isometries identified them. This is why the bundle's manifest
  records canonical hashes, not just file hashes.
