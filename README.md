# Integer Chaos: A Classification Framework for Integer Dynamical Systems

## Overview

This repository contains data, code, and papers for a new classification
framework that explains why certain integer iteration problems (such as the
196 Lychrel problem and the Collatz 3x+1 conjecture) resist complete resolution.

**Key result:** 35 out of 35 Integer Chaos systems have unsolved reachability
problems, with zero exceptions across 66 tested systems.

## Three Papers

This work is presented in three companion papers:

1. **Part I: Lychrel Candidates in All Number Bases** (paper1)
   - First systematic cross-base Lychrel survey (bases 2–50)
   - All bases b ≥ 2 possess Lychrel candidates
   - Generalized Kaprekar fixed point theorem (6174 family, all even d ≥ 4)

2. **Part II: Integer Chaos Classification** (paper2)
   - IC-1 (expansion-contraction balance) + IC-2 (irreversibility) criteria
   - 66-system catalog with 35 IC systems, all unsolved
   - PD-3 dichotomy, circularity-free protocol, counterfactual tests

3. **Part III: Dynamical Information Loss** (paper3)
   - DIL theorem: mutual information decays as I ≤ η^n · H(x₀)
   - Two-stage loss: symmetrization + carry propagation
   - Universal formula H = 1/(2q) for qx+1 Collatz family
   - η spectrum with critical gap at ηc ≈ 0.849

## Quick Start

### Reproduce the main results

```bash
# Install requirements
pip install numpy

# Run cross-base Lychrel survey (bases 2-20)
python scripts/lychrel_survey.py

# Run Kaprekar classification (d=4-8, exhaustive)
python scripts/kaprekar_classification.py

# Run IC diagnosis on 66 systems
python scripts/ic_diagnosis.py

# Run DIL verification on 38 systems
python scripts/dil_verification.py

# Run counterfactual test
python scripts/counterfactual_test.py
```

### Key data files

| File | Description |
|------|-------------|
| `data/lychrel_candidates_base2-50.csv` | Lychrel candidates for all bases |
| `data/ic_classification_66systems.csv` | Full IC classification |
| `data/dil_verification_38systems.csv` | DIL verification results |
| `data/kaprekar_fixedpoints_d4-20.csv` | Kaprekar fixed points |

## Main Results

### 1. Universal Lychrel Existence
Every base b ≥ 2 has Lychrel candidates. Prior claims of candidate-free bases
were artifacts of insufficient search ranges.

### 2. Integer Chaos Classification (66 systems)
| Category | Count | Unsolved | Solved |
|----------|-------|----------|--------|
| IC (IC-1 ✓ + IC-2 ✓) | 35 | 35 | 0 |
| Non-IC | 31 | 10* | 21 |

*All 10 non-IC unsolved problems are explained by alternative mechanisms
(computational opacity, computational explosion, or expansion dominance).

### 3. Dynamical Information Loss
For even-base RAA: I(x₀; Fⁿ(x₀)) ≤ ηⁿ · H(x₀), with η < 1.
Verified across 38 systems. Zero counterexamples under IC-1 + DIL.

### 4. Kaprekar 6174 Family Theorem
For all even d ≥ 4, the number [6, 3^(k-2), 1, 7, 6^(k-2), 4] (d = 2k)
is a Kaprekar fixed point. Proven algebraically for all k ≥ 2.

## Citation

If you use this work, please cite:

```bibtex
@misc{ando2026lychrel,
  author = {Ando, Daiki},
  title = {Lychrel Candidates in All Number Bases: A Systematic Survey
           and Generalized Kaprekar Fixed Points},
  year = {2026},
  note = {Part I of three-part series on Integer Chaos},
  doi = {10.5281/zenodo.XXXXXXX}
}

@misc{ando2026ic,
  author = {Ando, Daiki},
  title = {Integer Chaos: A Classification Framework for Undecidability
           in Arithmetic Dynamical Systems},
  year = {2026},
  note = {Part II},
  doi = {10.5281/zenodo.XXXXXXX}
}

@misc{ando2026dil,
  author = {Ando, Daiki},
  title = {Dynamical Information Loss in Integer Chaos: Proof, Verification,
           and the η Spectrum},
  year = {2026},
  note = {Part III},
  doi = {10.5281/zenodo.XXXXXXX}
}
```

## Acknowledgments

Exploratory analysis, computational assistance, and manuscript
preparation were aided by Claude (Anthropic). All theoretical
contributions, research direction, and final decisions are solely
the author's.

## Author

Daiki Ando — Independent researcher, Nagoya, Japan

## License

CC BY 4.0
