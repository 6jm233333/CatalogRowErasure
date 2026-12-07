# Catalog

Code for *Certifying Catalog Records under Row Erasure: Sharp Coverage Bounds from Row Marginals*. It computes which targets a fixed question budget can certify and how row erasure affects coverage.

## Quick start

Use Python 3.10 or later. [requirements.txt](requirements.txt) lists no third-party dependencies.

```sh
python -B -m examples.coverage_demo
python -B -m unittest discover -s tests -v
```

The [demo](examples/coverage_demo.py) uses three synthetic rows and six displays. The [tests](tests/) check certificates and enumerate small display collections independently.

| Visibility information | Weighted coverage |
| --- | ---: |
| Row erasure rates | 28.33%–60.00% |
| Finite nonempty displays and row counts | 28.33%–46.67% |
| Add intact and singleton totals | 35.00%–43.33% |
| Add row-specific singleton counts | 43.33% |

## Paper-to-code map

Import all six functions from `catalog`.

| Source | Functions | Paper result |
| --- | --- | --- |
| [Certificates](catalog/certificates.py) | `feasible_rows`, `native_certificates` | Section 2. Transcript feasibility and fixed-set certificates |
| [Coverage](catalog/coverage.py) | `coverage_from_counts` | Eq. (2). Exact coverage on logged displays |
| [Coverage](catalog/coverage.py) | `marginal_bounds` | Theorem 1. Sharp bounds from row rates |
| [Coverage](catalog/coverage.py) | `finite_nonempty_bounds`, `size_log_bounds` | Finite nonempty-display bounds, with or without size counts |

Use zero-based indices and `None` for blank cells or unavailable replies. The candidate roster and replies are fixed, and targets share the display distribution within a block. Erasure hides a row's values while retaining its identity.

Use one weight per row, `prior[i] * native[i]`, including zero-weight rivals. Coverage functions return exact `Fraction` values. Divide by the total certificate weight, if positive, to report retention among intact-display certificates.
