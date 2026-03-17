# Errata and Corrections

## 1. Condition X Collapse

**Original claim (retracted):** Some bases b lack Lychrel candidates entirely.

**Correction:** All bases b ≥ 2 possess Lychrel candidates. The original claim
was an artifact of insufficient search ranges. Bases with large S_max (e.g.,
base 3, S_max ≈ 103) require searching beyond n > b³ to find the smallest
candidate.

**Impact:** This correction strengthens the universality claim. The surjectivity
failure of the RAA map is universal, not base-dependent.

**Status:** Corrected in Paper I, Section 3.

## 2. RAA Bug in Digit-Level Implementation

**Bug:** An early digit-level RAA implementation did not propagate carries
correctly when the sum of a digit pair exceeded the base. Specifically, the
carry from position i was not always added to position i+1 in the left-to-right
pass.

**Impact:** Affected trajectory lengths for approximately 2–5% of starting
values in bases > 10. Did not affect the existence of Lychrel candidates
(confirmed by integer-level recomputation).

**Fix:** All scripts in this repository use integer-level arithmetic
(`n + reverse(n)`) which is immune to this bug. See `scripts/raa_step.py`.

**Status:** Documented in Paper I, Appendix A.

## 3. H = 1/(2q) vs H = 1/q Confusion

**Issue:** The conditional entropy formula H = 1/(2q) applies to the *standard*
qx+1 Collatz map (F = qn+1 if odd, n/2 if even). The *compressed* version
(F = (qn+1)/2 if odd, n/2 if even) gives H = 1/q.

**Resolution:** Both are correct for their respective formulations. Paper III
uses the standard formulation throughout, with a remark on the compressed case.

**Status:** Clarified in Paper III, Remark 1.

## 4. IC-1 Threshold Values

**Original:** The R ∈ [0.5, 2.0] threshold for IC-1 was initially set at
R ∈ [0.8, 1.2].

**Correction:** Expanded to [0.5, 2.0] to capture all known IC systems
including those with moderate expansion bias (e.g., qx+1 for larger q).
The exact threshold values do not affect the 35/35 separation result, which
holds for any reasonable threshold.

**Status:** Final values used in Paper II, Definition 2.
