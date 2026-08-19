#!/usr/bin/env python3
"""Self-contained verifier for the C(13) >= 36 chiral-witness bundle.

This file is deliberately standalone: it imports nothing from this repository
and nothing outside the Python standard library. A skeptical reader should be
able to read it end to end (it is short), convince themselves it tests the
right statement, and run it.

    python3 verification/verify_all.py

What it checks, for every certificate in certificates/:

  1. The file parses as a list of integer triples.
  2. All points are distinct and lie in {0,...,12}^3.
  3. EVERY 5-subset has a nonzero 5x5 lifted determinant, computed in exact
     integer arithmetic (Bareiss fraction-free elimination -- no floats, no
     fractions, no tolerances). This is the definition of the problem:
     5 points are forbidden iff they are coplanar or cospherical, which holds
     iff the determinant of the rows [x, y, z, x^2+y^2+z^2, 1] vanishes.
  4. The recorded SHA-256 in MANIFEST.json matches the file on disk.

It also runs MUTATION TESTS: a checker that never rejects anything proves
nothing, so we deliberately corrupt each 36-point witness in several ways and
require the checker to reject every corruption.

Exit code 0 means every check passed. Any failure exits nonzero.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

GRID_N = 13
ROOT = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------
# Exact arithmetic core
# --------------------------------------------------------------------------

def bareiss_det5(matrix: list[list[int]]) -> int:
    """Exact determinant of a 5x5 integer matrix (fraction-free Bareiss).

    Every intermediate division is exact by the Bareiss identity, so this is
    pure integer arithmetic: no floats, no rounding, no tolerance.
    """
    m = [row[:] for row in matrix]
    n = 5
    sign = 1
    prev = 1
    for k in range(n - 1):
        if m[k][k] == 0:
            swap = next((r for r in range(k + 1, n) if m[r][k] != 0), None)
            if swap is None:
                return 0
            m[k], m[swap] = m[swap], m[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return sign * m[n - 1][n - 1]


def lift(point: tuple[int, int, int]) -> list[int]:
    """Lift a grid point onto the paraboloid: [x, y, z, x^2+y^2+z^2, 1].

    Five points are coplanar or cospherical exactly when the 5x5 matrix of
    their lifts is singular. Planes are the degenerate ("infinite radius")
    case, so this single test covers both forbidden configurations.
    """
    x, y, z = point
    return [x, y, z, x * x + y * y + z * z, 1]


def audit(points: list[tuple[int, int, int]], grid_n: int = GRID_N) -> tuple[bool, str, int | None]:
    """Return (valid, reason, min_abs_det) after checking every 5-subset."""
    if len(set(points)) != len(points):
        return False, "duplicate points", None
    for p in points:
        if len(p) != 3 or any((not isinstance(c, int)) or c < 0 or c >= grid_n for c in p):
            return False, f"point outside {{0..{grid_n - 1}}}^3: {p!r}", None

    lifted = [lift(p) for p in points]
    min_abs = None
    for combo in itertools.combinations(range(len(points)), 5):
        det = bareiss_det5([lifted[i] for i in combo])
        if det == 0:
            bad = [points[i] for i in combo]
            return False, f"degenerate 5-subset (coplanar/cospherical): {bad}", None
        a = abs(det)
        if min_abs is None or a < min_abs:
            min_abs = a
    return True, "", min_abs


# --------------------------------------------------------------------------
# Cube-symmetry canonical form (48 isometries of the grid)
# --------------------------------------------------------------------------

def stabilizer(points: list[tuple[int, int, int]], grid_n: int = GRID_N) -> list[tuple]:
    """Return the elements of the 48-element grid symmetry group fixing the set.

    Each element is (axis_permutation, reflection_flags, determinant_sign).
    A determinant sign of -1 marks an orientation-reversing isometry.
    """
    target = set(points)
    found = []
    for perm in itertools.permutations(range(3)):
        inversions = sum(
            1 for i in range(3) for j in range(i + 1, 3) if perm[i] > perm[j]
        )
        perm_sign = (-1) ** inversions
        for flips in itertools.product((False, True), repeat=3):
            det_sign = perm_sign * ((-1) ** sum(flips))
            image = set()
            for p in points:
                q = [p[perm[0]], p[perm[1]], p[perm[2]]]
                q = [(grid_n - 1 - q[i]) if flips[i] else q[i] for i in range(3)]
                image.add(tuple(q))
            if image == target:
                found.append((perm, flips, det_sign))
    return found


def distance_signatures(points: list[tuple[int, int, int]]) -> list[tuple[int, ...]]:
    """Sorted squared distances from each point to all others."""
    out = []
    for p in points:
        out.append(tuple(sorted(
            (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2
            for q in points if q != p
        )))
    return out


def affine_dimension(points: list[tuple[int, int, int]]) -> int:
    """Dimension of the affine span, by exact integer elimination.

    The chirality argument needs this to be 3: "the isometry fixes every point,
    therefore it is the identity" only follows if the points affinely span R^3.
    """
    if not points:
        return -1
    origin = points[0]
    rows = [[q[i] - origin[i] for i in range(3)] for q in points[1:]]
    rank = 0
    for col in range(3):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col] != 0:
                a, b = rows[rank][col], rows[i][col]
                rows[i] = [a * x - b * y for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def pairwise_distance_multiset(points: list[tuple[int, int, int]]) -> tuple[int, ...]:
    """Sorted multiset of all C(n,2) squared distances.

    This is a complete invariant under *every* Euclidean isometry, not merely
    the 48 that map the grid to itself. Two sets with different multisets are
    therefore not congruent in R^3 at all — strictly stronger than showing they
    lie in different orbits of the grid symmetry group.
    """
    return tuple(sorted(
        (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
        for a, b in itertools.combinations(points, 2)
    ))


def canonical_hash(points: list[tuple[int, int, int]], grid_n: int = GRID_N) -> str:
    """SHA-256 of the lexicographically smallest image under the 48 isometries.

    The symmetry group of the cubic grid is the octahedral group O_h: 6
    permutations of the coordinate axes times 8 independent reflections
    c -> (n-1) - c. Two point sets related by any of these are the same
    configuration up to relabelling, so this hash is the right identity test.
    """
    best = None
    for perm in itertools.permutations(range(3)):
        for flips in itertools.product((False, True), repeat=3):
            image = []
            for p in points:
                q = [p[perm[0]], p[perm[1]], p[perm[2]]]
                q = [(grid_n - 1 - q[i]) if flips[i] else q[i] for i in range(3)]
                image.append(tuple(q))
            key = tuple(sorted(image))
            if best is None or key < best:
                best = key
    return hashlib.sha256(json.dumps(best, separators=(",", ":")).encode()).hexdigest()


# --------------------------------------------------------------------------
# Loading helpers
# --------------------------------------------------------------------------

def load_points(path: Path) -> list[tuple[int, int, int]]:
    raw = json.loads(path.read_text())
    if not isinstance(raw, list):
        raise ValueError(f"{path}: expected a JSON list of [x,y,z] triples")
    return [tuple(int(c) for c in p) for p in raw]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------------------
# Mutation tests: the checker must REJECT corrupted certificates
# --------------------------------------------------------------------------

def mutation_tests(points: list[tuple[int, int, int]]) -> list[tuple[str, bool]]:
    """Each mutation must be rejected. Returns (name, rejected_correctly)."""
    results = []

    dup = points[:-1] + [points[0]]
    ok, _, _ = audit(dup)
    results.append(("duplicate point appended", not ok))

    outside = points[:-1] + [(13, 0, 0)]
    ok, _, _ = audit(outside)
    results.append(("coordinate 13 (outside grid)", not ok))

    negative = points[:-1] + [(-1, 0, 0)]
    ok, _, _ = audit(negative)
    results.append(("negative coordinate", not ok))

    # Four points on a common axis-plane plus any fifth point are coplanar,
    # so forcing five points into the plane x=0 must always be rejected.
    coplanar = [(0, i, j) for i, j in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 3))]
    padded = coplanar + points[: max(0, len(points) - 5)]
    ok, _, _ = audit(padded[: len(points)])
    results.append(("five coplanar points injected", not ok))

    return results


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> int:
    manifest_path = ROOT / "certificates" / "MANIFEST.json"
    if not manifest_path.exists():
        print(f"FAIL: missing {manifest_path}")
        return 2
    manifest = json.loads(manifest_path.read_text())

    passes = 0
    failures = 0

    print("=" * 72)
    print("C(13) >= 36 -- exact verification of all bundled certificates")
    print("=" * 72)
    print()

    for entry in manifest["certificates"]:
        rel = entry["path"]
        path = ROOT / rel
        label = entry.get("label", rel)

        if not path.exists():
            print(f"FAIL  {label}: file missing ({rel})")
            failures += 1
            continue

        actual_sha = file_sha256(path)
        if actual_sha != entry["file_sha256"]:
            print(f"FAIL  {label}: file sha256 mismatch")
            print(f"        manifest: {entry['file_sha256']}")
            print(f"        on disk:  {actual_sha}")
            failures += 1
            continue

        points = load_points(path)
        if len(points) != entry["size"]:
            print(f"FAIL  {label}: expected {entry['size']} points, found {len(points)}")
            failures += 1
            continue

        valid, reason, min_abs = audit(points)
        if not valid:
            print(f"FAIL  {label}: {reason}")
            failures += 1
            continue

        chash = canonical_hash(points)
        if chash != entry["canonical_sha256"]:
            print(f"FAIL  {label}: canonical symmetry hash mismatch")
            print(f"        manifest: {entry['canonical_sha256']}")
            print(f"        computed: {chash}")
            failures += 1
            continue

        n_subsets = len(list(itertools.combinations(range(len(points)), 5)))
        print(f"PASS  {label}")
        print(f"        size={len(points)}  5-subsets checked={n_subsets}  "
              f"degenerate=0  min|det|={min_abs}")
        passes += 1

        # Symmetry claims, if the manifest records them.
        if "stabilizer_order" in entry:
            stab = stabilizer(points)
            if len(stab) != entry["stabilizer_order"]:
                print(f"FAIL  {label}: stabilizer order {len(stab)}, "
                      f"manifest says {entry['stabilizer_order']}")
                failures += 1
            else:
                reversing = sum(1 for _, _, d in stab if d == -1)
                sigs = distance_signatures(points)
                distinct = len(set(sigs))
                chiral = (reversing == 0)
                affdim = affine_dimension(points)
                print(f"        stabilizer order={len(stab)}  "
                      f"orientation-reversing={reversing}  "
                      f"distinct distance signatures={distinct}/{len(points)}  "
                      f"affine dim={affdim}  chiral={chiral}")
                if affdim != 3:
                    print(f"FAIL  {label}: affine dimension {affdim}, expected 3 "
                          f"(the chirality argument requires a full-dimensional span)")
                    failures += 1
                if entry.get("chiral") is not None and entry["chiral"] != chiral:
                    print(f"FAIL  {label}: manifest chirality mismatch")
                    failures += 1
                else:
                    passes += 1

    print()
    print("-" * 72)
    print("Pairwise Euclidean non-congruence of the 36-point witnesses")
    print("-" * 72)

    thirty_six = [
        (e.get("label", e["path"]), load_points(ROOT / e["path"]))
        for e in manifest["certificates"]
        if e["size"] == 36 and (ROOT / e["path"]).exists()
    ]
    for (la, pa), (lb, pb) in itertools.combinations(thirty_six, 2):
        ma, mb = pairwise_distance_multiset(pa), pairwise_distance_multiset(pb)
        if ma != mb:
            print(f"PASS  {la} vs {lb}: distinct squared-distance multisets")
            print(f"        not congruent under ANY Euclidean isometry "
                  f"(stronger than the 48 grid symmetries)")
            passes += 1
        else:
            print(f"FAIL  {la} vs {lb}: identical distance multisets")
            failures += 1

    print()
    print("-" * 72)
    print("Mutation tests (a checker that accepts everything proves nothing)")
    print("-" * 72)

    for entry in manifest["certificates"]:
        if entry["size"] != 36:
            continue
        path = ROOT / entry["path"]
        if not path.exists():
            continue
        points = load_points(path)
        for name, rejected in mutation_tests(points):
            if rejected:
                print(f"PASS  {entry.get('label', entry['path'])}: rejected {name}")
                passes += 1
            else:
                print(f"FAIL  {entry.get('label', entry['path'])}: ACCEPTED {name}")
                failures += 1

    print()
    print("=" * 72)
    print(f"TOTAL: {passes} PASS, {failures} FAIL")
    print("=" * 72)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
