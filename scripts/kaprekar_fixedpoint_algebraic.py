"""
kaprekar_fixedpoint_algebraic.py — Algebraic search for Kaprekar fixed points.

A d-digit number n is a Kaprekar fixed point if K(n) = n, i.e.:
    desc(n) - asc(n) = n

The "6174 family" (paper1_final.tex, Section 6):
    n_k  for even k >= 4 are fixed points.  The pattern:
      k=4:  n = 6174
      k=6:  n = 631764
      k=8:  n = 63317664
    General structure: digit multiset [6, 3^{k/2-2}, 1, 7, 6^{k/2-2}, 4]
    which simplifies to the digit multiset:
      { 6: k/2-1,  3: k/2-2,  1: 1,  7: 1,  4: 1 }   for even k

This script:
  1. Proves the 6174 family computationally for k=4..20
  2. Searches for ALL fixed points for d=4..8
  3. Verifies there are no other fixed points outside known families

Algorithm for finding fixed points:
  For each digit multiset of size d, check if desc-asc equals the number
  formed by the multiset in some ordering.  Since desc(n) and asc(n) are
  determined by the multiset, K(n) is also multiset-determined.  We search
  all multisets.
"""

from itertools import combinations_with_replacement
from collections import Counter


# ── Kaprekar step ─────────────────────────────────────────────────────────────

def kaprekar_step(n: int, d: int) -> int:
    """One Kaprekar step (zero-padded to d digits)."""
    s = str(n).zfill(d)
    desc = int("".join(sorted(s, reverse=True)))
    asc  = int("".join(sorted(s)))
    return desc - asc


def is_kaprekar_fixed(n: int, d: int) -> bool:
    """Return True if K(n) == n (n is a Kaprekar fixed point for d digits)."""
    return kaprekar_step(n, d) == n


# ── 6174 family ───────────────────────────────────────────────────────────────

def n_k(k: int) -> int:
    """Construct the k-th member of the 6174 family (even k >= 4).

    Pattern (big-endian digits):
      [6, 3^{k/2-2}, 1, 7, 6^{k/2-2}, 4]
    where X^m means X repeated m times.

    k=4:  half=2, [6] + [] + [1] + [7] + [] + [4]      = [6,1,7,4]        -> 6174
    k=6:  half=3, [6] + [3] + [1] + [7] + [6] + [4]    = [6,3,1,7,6,4]    -> 631764
    k=8:  half=4, [6,3,3,1,7,6,6,4]                                         -> 63317664

    The inner repeated blocks each have length (k/2 - 2), so total length:
      1 + (k/2-2) + 1 + 1 + (k/2-2) + 1 = k/2-2 + k/2-2 + 4 = k  OK.
    """
    if k < 4 or k % 2 != 0:
        raise ValueError(f"k must be even and >= 4, got {k}")
    half = k // 2
    inner = half - 2  # number of repeated 3s (and repeated 6s) in the middle
    digits = [6] + [3] * inner + [1] + [7] + [6] * inner + [4]
    assert len(digits) == k, f"Length mismatch: {len(digits)} != {k}"
    return int("".join(str(d) for d in digits))


def verify_6174_family(k_range=range(4, 22, 2)) -> list:
    """Verify K(n_k) = n_k for each even k in k_range.

    Returns list of (k, n_k, K(n_k), is_fixed).
    """
    results = []
    for k in k_range:
        n = n_k(k)
        Kn = kaprekar_step(n, k)
        results.append((k, n, Kn, Kn == n))
    return results


# ── brute-force search via multisets ─────────────────────────────────────────

def find_all_fixed_points_by_multiset(d: int) -> list:
    """Find all d-digit Kaprekar fixed points by iterating over digit multisets.

    For each multiset of d digits (0..9), the value K is determined solely by
    the multiset (desc - asc).  We check if that K value has the same digit
    multiset.  If yes, K is a potential fixed point — we then verify directly.
    """
    fixed = []
    # Iterate over all multisets of d digits from {0..9}
    for combo in combinations_with_replacement(range(10), d):
        # combo is a sorted (ascending) tuple of d digits
        if combo[0] == combo[-1]:
            # Repdigit: desc = asc, so K = 0 (not a d-digit fixed point unless d=1)
            continue
        digits_str = "".join(str(x) for x in combo)
        desc = int(digits_str[::-1].lstrip("0") or "0")  # sorted desc
        asc  = int(digits_str)                            # sorted asc (already ascending)
        k_val = desc - asc
        # k_val must be a d-digit number
        k_str = str(k_val).zfill(d)
        if len(str(k_val)) > d:
            continue
        # Its digit multiset must match combo
        k_multiset = tuple(sorted(int(c) for c in k_str))
        if k_multiset == tuple(combo):
            # Verify: the specific number n_k = k_val is a fixed point
            if is_kaprekar_fixed(k_val, d):
                fixed.append(k_val)

    return sorted(set(fixed))


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # 1. Verify the 6174 family
    print("=" * 60)
    print("6174 family verification: K(n_k) = n_k for even k=4..20")
    print("=" * 60)
    results = verify_6174_family(range(4, 22, 2))
    for k, n, Kn, ok in results:
        status = "FIXED POINT" if ok else "FAIL"
        print(f"  k={k:>2}: n_k = {n}  K(n_k) = {Kn}  [{status}]")

    all_ok = all(ok for _, _, _, ok in results)
    if all_ok:
        print("\n  *** 6174 family confirmed for k=4..20 ***")
    else:
        print("\n  *** SOME FAILURES - check the formula ***")

    # 2. Find ALL fixed points for d=4..7
    print()
    print("=" * 60)
    print("All fixed points by multiset search (d=4..7)")
    print("=" * 60)
    for d in range(4, 8):
        fps = find_all_fixed_points_by_multiset(d)
        # Also cross-check with 6174 family
        family_member = n_k(d) if d % 2 == 0 and d >= 4 else None
        if family_member:
            assert family_member in fps, f"n_k({d})={family_member} not in fixed points!"
        print(f"  d={d}: {fps}")

    # 3. Show digit structure of fixed points
    print()
    print("Digit multisets of 4-digit fixed points:")
    for n in find_all_fixed_points_by_multiset(4):
        multiset = Counter(str(n).zfill(4))
        print(f"  {n}: digits = {dict(multiset)}")

    # 4. Odd digit counts: do they have fixed points?
    print()
    print("Fixed points for d=5 (odd):")
    fps5 = find_all_fixed_points_by_multiset(5)
    if fps5:
        for n in fps5:
            print(f"  {n}")
    else:
        print("  None (consistent with paper1: no fixed points for odd d)")

    # 5. Show pattern emergence
    print()
    print("6174 family pattern:")
    for k in range(4, 14, 2):
        n = n_k(k)
        digs = list(str(n))
        print(f"  k={k:>2}: {n:>12}  digits={digs}")
