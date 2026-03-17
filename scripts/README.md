# scripts/

Companion scripts for the three-part Integer Chaos paper series.

| Script | Paper | Purpose |
|--------|-------|---------|
| `raa_step.py` | I, II, III | Core RAA primitives |
| `lychrel_survey.py` | I | Cross-base Lychrel survey |
| `kaprekar_classification.py` | I | Kaprekar routine complete classification |
| `kaprekar_fixedpoint_algebraic.py` | I | 6174 family algebraic verification |
| `ic_diagnosis.py` | II | IC classification of 66 systems |
| `dil_verification.py` | III | DIL theorem verification |
| `eta_measurement.py` | III | η contraction coefficient, three methods |
| `collatz_preimage.py` | III | Collatz preimage structure, H=1/(2q) |
| `counterfactual_test.py` | II | Causal counterfactual tests |
| `symmetrization_loss.py` | I, III | Symmetrization information loss |

---

## Dependencies

- Python 3.8+
- Standard library only, **except** `eta_measurement.py` which requires `numpy`

Install numpy if needed:
```
pip install numpy
```

---

## Quick start

```bash
# Core RAA operations
python scripts/raa_step.py

# Cross-base Lychrel survey (fast mode, bases 2-20)
python scripts/lychrel_survey.py --quick

# Kaprekar classification (d=4,5,6 digits)
python scripts/kaprekar_classification.py

# IC diagnosis (prints the 66-system table)
python scripts/ic_diagnosis.py
```

---

## Script descriptions

### raa_step.py

Core Reverse-Add-and-Add (RAA) building blocks.

```
RAA_b(n) = n + rev_b(n)
```

Functions:
- `reverse_digits(n, base)` — reverse base-b digits of n
- `raa_step(n, base)` — one RAA step (integer-level, no carry bug)
- `is_palindrome(n, base)` — palindrome test
- `raa_trajectory(n, base, max_steps)` — full orbit with palindrome detection
- `pair_sums(n, base)` — compute ps[k] = d[k] + d[L-1-k] sequence
- `classify_pairsum(ps_value, base)` — Generator / Preserver / Absorber label

**Note on the carry bug:** digit-level implementations that only propagate
carries in the right half of the digit array produce wrong carry-out values
for about 49.8% of inputs.  This implementation works on integers directly,
avoiding that bug entirely.

---

### lychrel_survey.py

Cross-base Lychrel candidate survey for bases 2 through 50.

**Key result:** every base b >= 2 has Lychrel candidates (paper1, Theorem 1).

The script searches for the smallest candidate (non-palindrome that does not
reach a palindrome within `max_steps=500` RAA iterations) for each base,
using an adaptive search range.

The parameter S_max(b) (maximum steps for any non-Generator residue to reach
the Generator class under doubling mod b) acts as a density predictor:
- larger S_max → candidates appear earlier and are more dense
- S_max=2, even b: parity-dependent dead zone (×2 mod b non-surjective)
- S_max=2, odd b: ×2 mod b bijective, fewer traps

Options:
```
python lychrel_survey.py --quick    # bases 2-20 only
```

---

### kaprekar_classification.py

Complete classification of the Kaprekar routine K(n) = desc(n) - asc(n)
for d-digit numbers (d = 4, 5, 6 by default).

Reports:
- Fixed points and their basin sizes
- Cycles (period > 1) and their basin sizes
- Maximum and average steps to reach an attractor
- Step distribution histogram

The Kaprekar routine is completely solvable (contrast with RAA) because it
satisfies IC-2 but NOT IC-1: competition ratio R << 0.5 (strong contraction),
so the orbit space is finite and every trajectory reaches an attractor quickly.

Options:
```
python kaprekar_classification.py --digits 4 5 6 7 8
```

---

### kaprekar_fixedpoint_algebraic.py

Algebraic search for Kaprekar fixed points and verification of the 6174
family (paper1, Section 6).

**Key result:** for even digit counts d >= 4, there is an infinite family of
fixed points with the pattern:
```
n_k = [6, 3^{k/2-1}, 1, 7, 6^{k/2-1}, 4]   (big-endian digits)
```
Examples:
- k=4: 6174
- k=6: 631764
- k=8: 63317664

The script:
1. Verifies K(n_k) = n_k computationally for k=4..20
2. Finds ALL d-digit fixed points via digit-multiset enumeration (no brute force)
3. Confirms no fixed points exist for odd d values

---

### ic_diagnosis.py

IC (Integer Chaos) classification of 66 integer dynamical systems.

**Definition (paper2):**
- IC-1 (balance): competition ratio R in [0.5, 2.0]
- IC-2 (irreversibility): H(x|F(x)) > 0

**Key result:** 35 of 66 systems are IC. All 35 IC systems have unsolved
reachability problems. Zero counterexamples.

The 66-system catalog is hardcoded from the paper and covers:
- RAA in bases 2-24 (even and odd)
- Collatz qx+1 family (q=3,5,7,9,11,13,15)
- Collatz variants (3x-1, 3x+3, Gaussian Collatz)
- FRACTRAN
- Non-IC solved systems (Kaprekar, Happy numbers, digit root, ...)
- Non-IC unsolved systems (Aliquot, Juggler, Matthews $100, ...)

The non-IC unsolved systems are explained by three alternative mechanisms:
1. Computational opacity (factorization-dependent, e.g. Aliquot)
2. Computational explosion (super-exponential growth, e.g. Juggler)
3. Expansion dominance (R > 2.0, e.g. Matthews $100)

---

### dil_verification.py

Dynamical Information Loss (DIL) theorem verification across three system groups.

**DIL theorem (paper3):**
```
I(x0; F^n(x0)) <= eta^n * H(x0)
```

Two-stage loss mechanism for even-base RAA:
- Stage 1: symmetrization (d[k]+d[L-1-k] -> ps[k]) — many-to-one for all bases
- Stage 2: carry map in even bases (v -> 2v mod b) — uniform 2-to-1

Group A (even RAA bases 6,8,10,12): 2-to-1 carry, H=1.0 bit per step.
Group B (odd RAA bases 9,11): bijective carry, symmetrization still provides H>0.
Group C (qx+1 family): H = 1/(2q) bits, verified for q=3..15.

---

### eta_measurement.py

Compute the contraction coefficient η by three complementary methods.

**Method A (SDPI / preimage):**
```
η_A = 1 - H(x|F(x)) / H(x)
```
1-step information retention rate, computed from random v-string samples.

**Method B (MI decay):**
```
η_B = (MI(lag=10) / MI(lag=1))^(1/9)
```
Temporal correlation decay of the v[0] time-series along a Lychrel orbit.

**Method C (log-correlation):**
```
η_C = (MI_log(lag=10) / MI_log(lag=1))^(1/9)
```
Gaussian MI from log2(orbit) correlations; applicable to Collatz orbits.

**Key result (paper3, Section 5):** Methods A, B, C measure different quantities
and are not directly comparable. The three methods are reported separately.

Candidate bases (6,8,9,10,11,12): η_B in [0.74, 0.81] ("strong DIL").
Non-candidate bases (2,3,4,5,7): η_B > 0.89 ("weak DIL").
Critical gap at η_c ≈ 0.849.

Requires: `numpy`

---

### collatz_preimage.py

Collatz preimage structure analysis for the qx+1 family.

**Universal formula (paper3, Theorem 5.2):**
```
H(x | F(x)) = 1/(2q)  bits
```

Proof: a two-preimage output m requires q | (m-1) [prob. 1/q] and (m-1)/q odd
[prob. 1/2], giving prob. 1/(2q) of having a second preimage.

Verified numerically for q = 3, 5, 7, 9, 11, 13, 15.

The script also analyzes:
- Backward tree structure from 1 (depth 5)
- n-step H(x|F^n(x)) growth confirming cumulative information loss
- Average branching factor per base

---

### counterfactual_test.py

Causal counterfactual tests for the IC theory (paper2, Section 7).

Four variants are compared:
- **A (Real RAA):** `n + rev(n)` with full carry — produces Lychrel candidates
- **B (No symmetrization):** `n + n` (doubling) — trivializes
- **C (No carry):** digit-wise `(d[k] + rev_d[k]) mod b` — trivializes
- **D (Neither):** `2*d[k] mod b` per digit — trivializes

**Key result:** BOTH symmetrization AND carry propagation are necessary.
Removing either component trivializes the reachability problem.
This is structural causal evidence for DIL as the mechanism behind IC-type
difficulty, not an artifact of n=196 specifically.

---

### symmetrization_loss.py

Symmetrization information loss analysis (paper1 Section 4; paper3 Section 3.1).

**Theorem (paper1, Theorem 4.1):**
For pair-sum value s = d[k] + d[L-1-k] with s >= 1:
```
h_pair(s, b) = log2(min(s, b-1) - max(0, s-b+1) + 1) >= 1 bit
```
This holds for ALL bases b >= 2.

The script measures:
1. Per-pair conditional entropy h_pair(s,b) for all s in base 10
2. Average symmetrization loss across bases 2-16
3. Image size of the symmetrization map (surjectivity failure)
4. Palindrome reaching rate comparison across bases

The surjectivity failure of the symmetrization map means some palindromes are
unreachable regardless of the initial value, creating the "dead zone" relevant
to Lychrel candidate persistence.

---

## Theoretical background

The three papers in this series develop Integer Chaos theory:

**Part I** (paper1): Cross-base Lychrel survey + Kaprekar fixed points.
- Proves all bases have Lychrel candidates (Theorem 1).
- Proves the 6174 family of Kaprekar fixed points (Section 6).
- Establishes symmetrization loss (Section 4).

**Part II** (paper2): IC classification of 66 systems.
- Defines IC-1 (balance) and IC-2 (irreversibility).
- Proves all 35 IC systems are unsolved (no counterexamples).
- Provides counterfactual causal tests (Section 7).

**Part III** (paper3): DIL theorem and η spectrum.
- Proves I(x0; F^n(x0)) <= η^n * H(x0) for IC systems.
- Verifies H = 1/(2q) for the qx+1 Collatz family.
- Measures the η spectrum across bases 2-12.
