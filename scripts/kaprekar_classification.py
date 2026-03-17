"""
kaprekar_classification.py — Complete classification of the Kaprekar routine.

The Kaprekar routine for d-digit numbers:
    K(n) = desc(n) - asc(n)

where desc(n) is n's digits rearranged in descending order and asc(n) in
ascending order, both zero-padded to exactly d digits.

Examples:
  K(3524) = 5432 - 2345 = 3087
  K(6174) = 7641 - 1467 = 6174  <-- fixed point (Kaprekar constant for d=4)

This script classifies all d-digit numbers and reports:
  - Fixed points (attractors with period 1)
  - Cycles (attractors with period > 1)
  - Maximum steps to reach an attractor
  - Average steps
  - Step distribution

Key result: the Kaprekar routine is completely solvable, in contrast to RAA
(Lychrel problem).  The contrast illustrates IC-1 failure: Kaprekar has
R << 0.5 (strong contraction), so the orbit space is finite and classifiable.
"""

import time
from collections import Counter


# ── Kaprekar step ─────────────────────────────────────────────────────────────

def kaprekar_step(n: int, d: int) -> int:
    """One Kaprekar step for a d-digit number (zero-padded).

    Repdigits (all digits equal) map to 0 by definition; 0 is a fixed point.
    """
    s = str(n).zfill(d)
    desc = int("".join(sorted(s, reverse=True)))
    asc  = int("".join(sorted(s)))
    return desc - asc


# ── complete classification ───────────────────────────────────────────────────

def classify_all(d: int) -> dict:
    """Classify every d-digit number under the Kaprekar routine.

    Returns a dict with keys:
      digits, fixed_points, cycles, max_steps, avg_steps, step_dist,
      zero_count, total, elapsed
    """
    lo = 10 ** (d - 1)
    hi = 10 ** d

    # attractor[n] = (type, id)  where type in {'fixed','cycle'}
    attractor = {}
    step_count = {}  # n -> steps to reach the attractor
    fixed_points = set()
    cycles = {}      # frozenset(members) -> list (ordered cycle)

    t0 = time.time()

    for n in range(lo, hi):
        if n in attractor:
            continue

        path = []
        visited = {}
        current = n

        # Follow the orbit until we hit a known state or a repeat
        while current not in visited and current not in attractor:
            visited[current] = len(path)
            path.append(current)
            current = kaprekar_step(current, d)

        if current in attractor:
            # Tail connects to an already-classified attractor
            att_type, att_id = attractor[current]
            base_steps = step_count[current]
            for i, p in enumerate(path):
                attractor[p] = (att_type, att_id)
                step_count[p] = len(path) - i + base_steps
        else:
            # A new cycle (or fixed point) was discovered
            cycle_start = visited[current]
            cycle = path[cycle_start:]

            if len(cycle) == 1:
                fp = cycle[0]
                fixed_points.add(fp)
                attractor[fp] = ("fixed", fp)
                step_count[fp] = 0
                for i in range(cycle_start):
                    attractor[path[i]] = ("fixed", fp)
                    step_count[path[i]] = cycle_start - i
            else:
                ck = frozenset(cycle)
                cycles[ck] = cycle
                for c in cycle:
                    attractor[c] = ("cycle", ck)
                    step_count[c] = 0
                for i in range(cycle_start):
                    attractor[path[i]] = ("cycle", ck)
                    step_count[path[i]] = cycle_start - i

    elapsed = time.time() - t0

    # Numbers that reach 0 (repdigits)
    zero_count = sum(
        1 for nn in range(lo, hi)
        if attractor.get(nn) == ("fixed", 0)
    )

    steps_list = [step_count.get(nn, 0) for nn in range(lo, hi)]
    total = hi - lo
    step_dist = dict(Counter(steps_list))

    return {
        "digits": d,
        "total": total,
        "fixed_points": sorted(fixed_points),
        "cycles": {tuple(v): len(v) for v in cycles.values()},
        "max_steps": max(steps_list),
        "avg_steps": sum(steps_list) / len(steps_list),
        "step_dist": step_dist,
        "zero_count": zero_count,
        "elapsed": elapsed,
        "attractor": attractor,
        "step_count": step_count,
    }


# ── reporting ─────────────────────────────────────────────────────────────────

def print_result(r: dict):
    d = r["digits"]
    lo = 10 ** (d - 1)
    hi = 10 ** d
    attractor = r["attractor"]

    print(f"\n{'='*60}")
    print(f"Kaprekar routine: {d}-digit numbers  ({r['total']:,} total, {r['elapsed']:.1f}s)")
    print(f"{'='*60}")

    print(f"\nFixed points ({len(r['fixed_points'])}):")
    for fp in r["fixed_points"]:
        count = sum(
            1 for nn in range(lo, hi)
            if attractor.get(nn) == ("fixed", fp)
        )
        print(f"  {fp}  (basin size: {count:,})")

    if r["cycles"]:
        print(f"\nCycles ({len(r['cycles'])}):")
        for members, length in r["cycles"].items():
            count = sum(
                1 for nn in range(lo, hi)
                if attractor.get(nn, (None, None))[1] == frozenset(members)
            )
            print(f"  length {length}: {' -> '.join(str(x) for x in members)} "
                  f"(basin: {count:,})")
    else:
        print("\nNo cycles (all d-digit numbers converge to a fixed point).")

    if r["zero_count"] > 0:
        print(f"\nRepdigits reaching 0: {r['zero_count']}")

    print(f"\nStep statistics:")
    print(f"  max steps: {r['max_steps']}")
    print(f"  avg steps: {r['avg_steps']:.2f}")
    print(f"  distribution (steps: count):")
    for s in sorted(r["step_dist"]):
        print(f"    {s}: {r['step_dist'][s]:,}")


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    # Default: classify d=4,5,6.  Pass --digits 4 5 6 7 to override.
    digit_counts = [4, 5, 6]
    if "--digits" in sys.argv:
        idx = sys.argv.index("--digits")
        digit_counts = [int(x) for x in sys.argv[idx + 1:]]

    print("Kaprekar routine complete classification")
    print(f"Running for d = {digit_counts}")

    all_results = {}
    for d in digit_counts:
        r = classify_all(d)
        all_results[d] = r
        print_result(r)

    # Summary comparison table
    print("\n" + "=" * 60)
    print("Summary table")
    print("=" * 60)
    print(f"{'d':>3} | {'fixed pts':>9} | {'cycles':>6} | "
          f"{'max steps':>9} | {'avg steps':>9} | {'time':>6}")
    print("-" * 60)
    for d in digit_counts:
        r = all_results[d]
        print(f"  {d:>1} | {len(r['fixed_points']):>9} | "
              f"{len(r['cycles']):>6} | "
              f"{r['max_steps']:>9} | "
              f"{r['avg_steps']:>9.2f} | "
              f"{r['elapsed']:>5.1f}s")
