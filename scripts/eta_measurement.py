"""
eta_measurement.py — Compute the contraction coefficient η via three methods.

Based on paper3_final.tex (Part III), Section 5 (The η Spectrum).

Three measurement methods:

  Method A (SDPI / preimage-based):
      η_A = 1 - H(x|F(x)) / H(x)
      Measures the fraction of information preserved in one step.
      Computed from the preimage distribution on random v-strings of length L.

  Method B (MI decay):
      η_B = (MI(lag=10) / MI(lag=1))^(1/9)
      where MI(lag) is the mutual information of the v[0] time-series at
      the given lag, measured along a Lychrel candidate orbit.
      Measures the speed of temporal decorrelation.

  Method C (log-correlation / Gaussian MI):
      η_C = (MI_log(lag=10) / MI_log(lag=1))^(1/9)
      Uses the Gaussian MI approximation on log2(orbit).
      Applicable to Collatz-type bounded orbits.

Key result (paper3 Table 5.2):
  - Candidate bases (6,8,9,10,11,12): η_B in [0.74, 0.81]  <- "strong DIL"
  - Non-candidate bases (2,3,4,5,7):  η_B > 0.89           <- "weak DIL"
  - Critical gap at η_c ≈ 0.849

Dependencies: numpy (for Method C correlation computation)
"""

import math
import random
from collections import Counter, defaultdict

import numpy as np

random.seed(42)


# ── RAA utilities ─────────────────────────────────────────────────────────────

def to_digits_lsb(n: int, base: int):
    if n == 0:
        return [0]
    d = []
    while n > 0:
        d.append(n % base)
        n //= base
    return d


def raa_step_digits(digits, base: int):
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


def is_palindrome(digits) -> bool:
    return digits == digits[::-1]


def apply_co0_vstring(v_tuple, base: int):
    carry = 0
    result = []
    for v in v_tuple:
        total = 2 * v + carry
        result.append(total % base)
        carry = 1 if total >= base else 0
    return tuple(result)


# ── Method A: SDPI preimage ───────────────────────────────────────────────────

def method_a_eta(base: int, L: int = 4, n_sample: int = 80_000) -> float:
    """Estimate η_A = 1 - H(x|F(x)) / H(x) via random sampling of v-strings.

    We sample n_sample random L-tuples, apply the co=0 map, and estimate the
    conditional entropy from the resulting preimage distribution.
    """
    preimage = defaultdict(list)
    n_co0 = 0

    for _ in range(n_sample):
        v = tuple(random.randint(0, base - 1) for _ in range(L))
        fv = apply_co0_vstring(v, base)
        # Only count co=0 events (output same length as input)
        # For the v-string map, co is embedded in fv; all outputs here are co=0.
        preimage[fv].append(v)
        n_co0 += 1

    if n_co0 == 0:
        return 1.0

    H_cond = sum(
        len(xs) / n_co0 * math.log2(len(xs))
        for xs in preimage.values()
        if len(xs) > 1
    )
    H_x = L * math.log2(base)
    return max(0.0, min(1.0, 1.0 - H_cond / H_x))


# ── Method B: MI decay ────────────────────────────────────────────────────────

def _compute_mi(sx, sy) -> float:
    n = len(sx)
    joint = Counter(zip(sx, sy))
    mx = Counter(sx)
    my = Counter(sy)
    mi = 0.0
    for (x, y), c in joint.items():
        pxy = c / n
        px = mx[x] / n
        py = my[y] / n
        if pxy > 0 and px > 0 and py > 0:
            mi += pxy * math.log2(pxy / (px * py))
    return max(0.0, mi)


def method_b_eta(n_init: int, base: int, max_steps: int = 2000) -> tuple:
    """Estimate η_B = (MI(10)/MI(1))^(1/9) from the v[0] time-series.

    Returns (eta, mi_values_list, flag).
    """
    digits = to_digits_lsb(n_init, base)
    v0_series = []

    for step in range(max_steps):
        L = len(digits)
        ps0 = (digits[0] + digits[L - 1]) if L >= 2 else digits[0] * 2
        v0_series.append(ps0 % base)
        if step > 0 and is_palindrome(digits):
            break
        digits = raa_step_digits(digits, base)

    N = len(v0_series)
    if N < 60:
        return None, [], "too_short"

    burn = min(50, N // 4)
    v0s = v0_series[burn:]
    Lv = len(v0s)

    mi_vals = []
    for lag in [1, 2, 5, 10, 20, 50, 100]:
        if lag >= Lv - 10:
            continue
        mi = _compute_mi(v0s[:Lv - lag], v0s[lag:])
        mi_vals.append((lag, mi))

    mi1  = next((v for l, v in mi_vals if l == 1),  None)
    mi10 = next((v for l, v in mi_vals if l == 10), None)
    if mi1 and mi10 and mi1 > 1e-4 and mi10 > 1e-4:
        eta = (mi10 / mi1) ** (1.0 / 9.0)
        return max(0.0, min(1.0, eta)), mi_vals, "ok"
    return None, mi_vals, "insufficient"


# ── Method C: log-correlation (Collatz) ──────────────────────────────────────

def collatz_orbit(n: int, max_steps: int = 5000):
    orbit = [n]
    x = n
    for _ in range(max_steps):
        if x == 1:
            break
        x = x // 2 if x % 2 == 0 else 3 * x + 1
        orbit.append(x)
    return orbit


def method_c_eta(orbit) -> tuple:
    """Estimate η_C from log2(x) Gaussian MI, applicable to Collatz orbits."""
    log_s = np.array([math.log2(max(x, 1)) for x in orbit])
    L = len(log_s)
    if L < 60:
        return None, [], "too_short"

    mi_vals = []
    for lag in [1, 2, 5, 10, 20, 50, 100]:
        if lag >= L // 2:
            break
        xe = log_s[:L - lag]
        xl = log_s[lag:]
        if np.std(xe) > 0 and np.std(xl) > 0:
            r = float(np.corrcoef(xe, xl)[0, 1])
            r2 = min(r * r, 0.9999)
            if r2 > 1e-4:
                mi = -0.5 * math.log2(1.0 - r2)
                mi_vals.append((lag, mi))

    mi1  = next((v for l, v in mi_vals if l == 1),  None)
    mi10 = next((v for l, v in mi_vals if l == 10), None)
    if mi1 and mi10 and mi1 > 1e-4 and mi10 > 1e-4:
        eta = (mi10 / mi1) ** (1.0 / 9.0)
        return max(0.0, min(1.0, eta)), mi_vals, "ok"
    return None, mi_vals, "insufficient"


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # RAA candidate numbers per base (smallest known Lychrel candidates)
    candidates = {
        6: 1079, 8: 1021, 9: 593, 10: 196, 11: 1011, 12: 237,
    }
    # For non-candidate bases, use numbers that produce long orbits
    non_candidates = {
        2: 89, 3: 103, 4: 318, 5: 281, 7: 305,
    }

    print("=" * 70)
    print("η Spectrum: three methods for RAA bases 2-12")
    print("=" * 70)

    results = {}

    # Method A
    print("\nMethod A: SDPI  η_A = 1 - H(x|F(x))/H(x)  (random sampling)")
    print(f"{'base':>4} {'η_A (L=4)':>10} {'η_A (L=6)':>10}")
    print("-" * 30)
    for base in range(2, 13):
        a4 = method_a_eta(base, L=4)
        a6 = method_a_eta(base, L=6)
        print(f"  {base:>2}   {a4:>10.4f}   {a6:>10.4f}")
        results.setdefault(base, {})["eta_A"] = a4

    # Method B
    print("\nMethod B: MI decay  η_B = (MI(10)/MI(1))^(1/9)")
    print(f"{'base':>4} {'n_init':>7} {'eta_B':>7} {'steps':>6} {'flag':>12}")
    print("-" * 45)
    for base in range(2, 13):
        n_init = candidates.get(base, non_candidates.get(base, 89))
        eta_b, mi_vals, flag = method_b_eta(n_init, base)
        eta_s = f"{eta_b:.4f}" if eta_b is not None else "  N/A"
        mi1  = next((v for l, v in mi_vals if l == 1),  None)
        steps = len(mi_vals)
        print(f"  {base:>2}  {n_init:>7}  {eta_s:>7}  {'?':>6}  {flag:>12}")
        results.setdefault(base, {})["eta_B"] = eta_b

    # Method C: Collatz
    print("\nMethod C: log-correlation  (Collatz orbits)")
    print(f"{'n_init':>8} {'eta_C':>7} {'steps':>6} {'flag':>12}")
    print("-" * 40)
    for n_init in [27, 871, 6171, 837_799]:
        orbit = collatz_orbit(n_init)
        eta_c, mi_vals, flag = method_c_eta(orbit)
        eta_s = f"{eta_c:.4f}" if eta_c is not None else "  N/A"
        print(f"  {n_init:>8}  {eta_s:>7}  {len(orbit):>6}  {flag:>12}")

    # Summary: η spectrum across bases
    print()
    print("=" * 70)
    print("η spectrum summary (η_B, candidate status)")
    print("=" * 70)
    print(f"{'base':>4} {'has_cand':>8} {'η_A':>7} {'η_B':>7}")
    print("-" * 35)
    cand_etas   = []
    nocand_etas = []
    for base in range(2, 13):
        has_cand = base in candidates
        eta_a = results.get(base, {}).get("eta_A")
        eta_b = results.get(base, {}).get("eta_B")
        eta_a_s = f"{eta_a:.4f}" if eta_a is not None else "  N/A"
        eta_b_s = f"{eta_b:.4f}" if eta_b is not None else "  N/A"
        cand_s = "Y" if has_cand else "N"
        print(f"  {base:>2}     {cand_s:>4}    {eta_a_s:>7}  {eta_b_s:>7}")
        if eta_b is not None:
            if has_cand:
                cand_etas.append(eta_b)
            else:
                nocand_etas.append(eta_b)

    if cand_etas and nocand_etas:
        max_cand   = max(cand_etas)
        min_nocand = min(nocand_etas)
        print()
        print(f"Candidate bases max η_B:     {max_cand:.4f}")
        print(f"Non-candidate bases min η_B: {min_nocand:.4f}")
        if max_cand < min_nocand:
            eta_c = (max_cand + min_nocand) / 2
            print(f"*** GAP EXISTS: η_c ≈ {eta_c:.4f} ***")
            print("Strong-DIL (candidate) vs weak-DIL (non-candidate) are separated.")
        else:
            print("No clean gap (overlap exists in this sample).")

    print()
    print("Interpretation:")
    print("  Method A measures 1-step information retention rate.")
    print("  Method B measures temporal correlation decay speed.")
    print("  Method C measures Collatz orbit size decorrelation.")
    print("  The three methods are NOT directly comparable.")
    print("  Method A is recommended as the standard η for RAA systems.")
