"""
lychrel_survey.py — Cross-base Lychrel candidate survey (bases 2-50).

A Lychrel candidate in base b is a number that does not reach a palindrome
under the Reverse-and-Add iteration within max_steps steps.

Key result (from paper1_final.tex, Theorem 1):
  Every base b >= 2 has Lychrel candidates.

The parameter S_max(b) = max steps for any non-Generator residue to reach
the Generator class under doubling mod b.  It acts as a density predictor:
  - larger S_max  ->  candidates appear earlier and are denser
  - S_max=2 with even b: parity-dependent "dead zone" trap exists
  - S_max=2 with odd b:  x2 is bijective, fewer traps
  - S_max<=1:            all non-Generators reach Generator in 1 step

The cross-base survey reported in paper1 found candidates for all b=2..50.
"""

import math
from math import gcd


# ── RAA arithmetic in arbitrary base ─────────────────────────────────────────

def to_digits(n: int, base: int):
    """Return LSB-first digit list of n in the given base."""
    if n == 0:
        return [0]
    digits = []
    while n > 0:
        digits.append(n % base)
        n //= base
    return digits


def is_palindrome_digits(digits) -> bool:
    return digits == digits[::-1]


def raa_step_digits(digits, base: int):
    """One RAA step on LSB-first digit list; returns new digit list."""
    rev = digits[::-1]
    carry = 0
    result = []
    for i in range(len(digits)):
        s = digits[i] + rev[i] + carry
        result.append(s % base)
        carry = s // base
    while carry > 0:
        result.append(carry % base)
        carry //= base
    return result


def steps_to_palindrome(n: int, base: int, max_steps: int) -> int:
    """Return the number of RAA steps to reach a palindrome, or -1 if not found."""
    digits = to_digits(n, base)
    if is_palindrome_digits(digits):
        return 0
    for step in range(1, max_steps + 1):
        digits = raa_step_digits(digits, base)
        if is_palindrome_digits(digits):
            return step
    return -1


# ── S_max computation ─────────────────────────────────────────────────────────

def compute_smax(base: int) -> int:
    """Compute S_max(b): max steps for any non-Generator to reach Generator.

    Generator threshold g = ceil(b/2).
    A residue v is a Generator if v >= g.
    Starting from v < g (non-Generator), apply v -> (2v) mod b repeatedly.
    S_max is the worst-case number of steps to reach some v' >= g.
    """
    g = math.ceil(base / 2)
    s_max = 0
    for v in range(0, g):        # non-Generator residues
        cur = v
        for s in range(1, base + 2):
            cur = (2 * cur) % base
            if cur >= g:
                s_max = max(s_max, s)
                break
    return s_max


# ── survey ────────────────────────────────────────────────────────────────────

def find_smallest_candidate(base: int, search_limit: int, max_steps: int) -> int | None:
    """Find the smallest Lychrel candidate in [1, search_limit] for the given base."""
    for n in range(1, search_limit + 1):
        digits = to_digits(n, base)
        if is_palindrome_digits(digits):
            continue                    # palindromes are trivially "done"
        if steps_to_palindrome(n, base, max_steps) == -1:
            return n
    return None


def survey_base(base: int, max_steps: int = 500) -> dict:
    """Full survey for one base."""
    s_max = compute_smax(base)
    is_even = (base % 2 == 0)
    img_size = len(set((2 * v) % base for v in range(base)))
    is_surjective = (img_size == base)

    # Adaptive search: start at b^3, extend if needed
    for exp in [3, 3.5, 4]:
        limit = min(int(base ** exp), 50_000)
        candidate = find_smallest_candidate(base, limit, max_steps)
        if candidate is not None:
            return {
                "base": base,
                "s_max": s_max,
                "even": is_even,
                "surjective": is_surjective,
                "image_size": img_size,
                "search_limit": limit,
                "smallest_candidate": candidate,
                "has_candidate": True,
            }

    return {
        "base": base,
        "s_max": s_max,
        "even": is_even,
        "surjective": is_surjective,
        "image_size": img_size,
        "search_limit": min(int(base ** 4), 50_000),
        "smallest_candidate": None,
        "has_candidate": False,
    }


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    # Allow quick mode with fewer bases for testing
    quick = "--quick" in sys.argv
    bases = range(2, 21) if quick else range(2, 51)

    print("=" * 75)
    print("Cross-base Lychrel candidate survey")
    print("Key result: ALL bases have candidates.")
    print("=" * 75)
    print(f"{'base':>4} | {'S_max':>5} | {'even':>4} | {'surj':>4} | "
          f"{'img':>3} | {'smallest cand':>14} | {'search':>7}")
    print("-" * 75)

    results = []
    for b in bases:
        r = survey_base(b)
        results.append(r)
        surj_s = "Y" if r["surjective"] else "N"
        even_s = "Y" if r["even"] else "N"
        cand_s = str(r["smallest_candidate"]) if r["has_candidate"] else "NOT FOUND"
        print(f"  {b:>3} | {r['s_max']:>5} | {even_s:>4} | {surj_s:>4} | "
              f"{r['image_size']:>3} | {cand_s:>14} | {r['search_limit']:>7}")

    found = sum(1 for r in results if r["has_candidate"])
    print(f"\nBases with candidates found: {found}/{len(results)}")

    if found == len(results):
        print("*** Result confirmed: every base has Lychrel candidates. ***")
    else:
        missing = [r["base"] for r in results if not r["has_candidate"]]
        print(f"WARNING: no candidate found in search range for bases: {missing}")
        print("(Extend search_limit or max_steps to find them.)")

    print()
    print("S_max as density predictor:")
    by_smax = {}
    for r in results:
        sm = r["s_max"]
        by_smax.setdefault(sm, []).append(r["base"])
    for sm in sorted(by_smax):
        bases_in_group = by_smax[sm]
        cands = [r["smallest_candidate"] for r in results
                 if r["base"] in bases_in_group and r["has_candidate"]]
        avg = sum(c for c in cands if c) / len(cands) if cands else float("nan")
        print(f"  S_max={sm}: bases {bases_in_group[:8]}... "
              f"avg smallest cand = {avg:.0f}")
