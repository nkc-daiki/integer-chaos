"""
raa_step.py — Core Reverse-Add-and-Add (RAA) primitives.

The Reverse-and-Add operation is:
    RAA_b(n) = n + rev_b(n)
where rev_b(n) reverses the base-b digits of n.

This module works on integers directly, avoiding digit-level carry bugs.
It also provides pair-sum analysis used by the other scripts.
"""

import math


# ── basic integer operations ──────────────────────────────────────────────────

def reverse_digits(n: int, base: int = 10) -> int:
    """Return the integer whose base-b digits are the reverse of n's digits.

    Works on integers directly; no string conversion required.

    >>> reverse_digits(196, 10)
    691
    >>> reverse_digits(0b1101, 2)   # 13 -> 11 (binary reverse of 1101 is 1011)
    11
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    digits = []
    x = n
    while x > 0:
        digits.append(x % base)
        x //= base
    # digits is LSB-first; Horner evaluation gives the reversed number
    result = 0
    for d in digits:
        result = result * base + d
    return result


def raa_step(n: int, base: int = 10) -> int:
    """One Reverse-and-Add step: n -> n + rev_b(n).

    This integer-level implementation is the bug-free reference.
    Digit-level implementations that propagate carries only in the right half
    can produce wrong carry-out values (the co-calculation bug documented in
    the research notes).  Working on integers avoids that entirely.

    >>> raa_step(196)
    887
    >>> raa_step(887)
    1675
    """
    return n + reverse_digits(n, base)


def is_palindrome(n: int, base: int = 10) -> bool:
    """Return True if n is a palindrome in the given base.

    >>> is_palindrome(121)
    True
    >>> is_palindrome(196)
    False
    >>> is_palindrome(0)
    True
    """
    if n < 0:
        return False
    if n == 0:
        return True
    digits = []
    x = n
    while x > 0:
        digits.append(x % base)
        x //= base
    return digits == digits[::-1]


def raa_trajectory(n: int, base: int = 10, max_steps: int = 1000):
    """Iterate RAA from n, returning (trajectory, reached_palindrome).

    trajectory: list of values [n, RAA(n), RAA^2(n), ...]
    reached_palindrome: True if a palindrome was reached within max_steps.

    The trajectory includes the starting value n.  A palindrome is detected
    at each step *after* the RAA operation is applied.
    """
    traj = [n]
    current = n
    for _ in range(max_steps):
        current = raa_step(current, base)
        traj.append(current)
        if is_palindrome(current, base):
            return traj, True
    return traj, False


# ── pair-sum analysis ─────────────────────────────────────────────────────────

def to_digits_lsb(n: int, base: int = 10):
    """Return LSB-first digit list of n in the given base."""
    if n == 0:
        return [0]
    digits = []
    while n > 0:
        digits.append(n % base)
        n //= base
    return digits


def pair_sums(n: int, base: int = 10):
    """Compute the pair-sum sequence ps[k] = d[k] + d[L-1-k] (LSB-indexed).

    For an L-digit number, ps[k] = d[k] + d[L-1-k].
    n is a palindrome iff all ps[k] < base.

    Returns the full list of length L.
    """
    digits = to_digits_lsb(n, base)
    L = len(digits)
    return [digits[k] + digits[L - 1 - k] for k in range(L)]


def classify_pairsum(ps_value: int, base: int = 10) -> str:
    """Classify a pair-sum value as Generator / Preserver / Absorber.

    Generator threshold: g(b) = ceil(b/2).
      - ps >= b (h=1): carry propagation occurs.
      - v = ps % base:
          v >= g(b): Generator (v is large, tends to reproduce itself or grow)
          v == 0: Absorber (v will become 0)
          else: Preserver / mixed
    """
    g = math.ceil(base / 2)
    h = 1 if ps_value >= base else 0
    v = ps_value % base
    if v >= g:
        label = "Generator"
    elif v == 0:
        label = "Absorber"
    else:
        label = "Preserver"
    return f"h={h}, v={v}, {label}"


# ── demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("RAA step demo (base 10, n=196)")
    print("=" * 60)

    n = 196
    for step in range(1, 8):
        n = raa_step(n)
        ps = pair_sums(n)
        pal = is_palindrome(n)
        print(f"  step {step}: {n}  ps={ps}  palindrome={pal}")

    print()
    print("Trajectory to palindrome (n=89, base 10):")
    traj, reached = raa_trajectory(89, base=10, max_steps=100)
    print(f"  steps={len(traj)-1}, reached={reached}")
    print(f"  final: {traj[-1]}")

    print()
    print("Lychrel candidate (196, base 10, 20 steps):")
    traj, reached = raa_trajectory(196, base=10, max_steps=20)
    print(f"  reached palindrome in 20 steps: {reached}")
    print(f"  last value: {traj[-1]}")

    print()
    print("Base 2 example (n=3):")
    traj, reached = raa_trajectory(3, base=2, max_steps=30)
    print(f"  steps={len(traj)-1}, reached={reached}, final={traj[-1]}")

    print()
    print("Pair-sum classification for 196 after 1 step:")
    val = raa_step(196)  # 887
    for k, ps in enumerate(pair_sums(val)):
        print(f"  ps[{k}]={ps:2d}  -> {classify_pairsum(ps, base=10)}")
