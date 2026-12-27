# Verification report: EN 1992-1-1 reinforced concrete rectangular section checks

**Benchmark:** SESK-EC2-RC-RECT-001  
**Status:** Draft - Reinforced Concrete Section Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Table 3.1 concrete properties (`C12/15..C90/105`) | Published Table 3.1 analytical reference table | 14 of 14 classes reproduced |
| ULS `M-N` resistance (`N = 600..10000 kN`) | European Concrete Platform Ex 6.1 (`C30/37`, `500x1000`) | Agreement within 0.02 % to 0.1 % of fibre integration (0.2–0.8 % vs constant-`beta` hand chart) |
| ULS doubly reinforced flexural design | `SOFiSTiK DCE-EN2` (`C20/25`, `250x400`, `M = 135 kNm`) | `As1 = 1077` vs `1073..1079 mm2`; `As2 = 247` vs `247 mm2` |
| ULS shear stirrups (`EN 1992-1-1` §6.2.3) | `SOFiSTiK DCE-EN6` (`C30/37`, `300x500, d = 450`, `V = 343.25 kN`) | `12.18 cm2/m` (`cot_theta = 1.60`) and `7.80 cm2/m` (`cot_theta = 2.50`) exact |
| SLS cracked stresses and crack width `wk` (§7.3.4) | Cracked beam-column benchmark (`C30/37`, `500x1000`, `Ec,eff = 10 GPa`) | `x = 480.5` vs `481 mm`; `hc,ef = 173.2` vs `173 mm`; `wk = 0.299` vs `0.300 mm` |
| Thresholds, caps and scope limits | Three-point boundary and out-of-scope rejection tests | All pass |
| Skill reference files | In-memory regeneration check against `skills/engineering/ec2-reinforced-concrete-beam-and-section/references/` | Exact match |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party packages. A passing
test run is software regression evidence, not engineering verification.

## 3. Published benchmark comparisons

### 3.1 ULS `M-N` resistance — European Concrete Platform Worked Example 6.1 (`C30/37`, `500x1000`, `As1 = As2 = 5000 mm2`, `fyk = 450 MPa`)

| `N_Ed` (kN) | ECP hand chart (`beta1=0.80, beta2=0.40`) | Exact parabola-rectangle (`eurocodeapplied`) | SESK Reference | Deviation vs exact |
|---:|---:|---:|---:|---:|
| 600 | `2031 kNm` (`x = 105 mm`) | `2035 kNm` (`105 mm`) | `2035.4 kNm` (`105.0 mm`) | +0.02 % |
| 2000 | `2524 kNm` (`x = 294 mm`) | `2519 kNm` (`291 mm`) | `2519.1 kNm` (`290.7 mm`) | < 0.01 % |
| 5000 | `2606 kNm` (`x = 666 mm`) | `2586 kNm` (`663 mm`) | `2586.0 kNm` (`662.8 mm`) | < 0.01 % |
| 10000 | `1000 kNm` | `992 kNm` | `991.8 kNm` (`1151.0 mm`) | -0.02 % |

### 3.2 ULS shear — `SOFiSTiK DCE-EN6` (`EN 1992-1-1:2004`, `b = 300 mm, d = 450 mm, C30/37, B500A, V_Ed = 343.25 kN`)

| Quantity | Published (`DCE-EN6`) | Reference | Deviation |
|---|---:|---:|---:|
| Inner lever arm `z` (mm) | 405 | 405.0 | 0.00 % |
| `Asw / s` at `cot(theta) = 1.60` (`cm2/m`) | 12.18 | 12.18 | 0.00 % |
| `Asw / s` at `cot(theta) = 2.50` (`cm2/m`) | 7.80 | 7.80 | 0.00 % |

## 4. Discrepancies and observations

1. **Prose typo in `eurocodeapplied` verification manual page 20 (SLS crack-control benchmark):**
   The prose description states `N = -1000 kN, M = 500 kNm`, whereas static
   moment equilibrium of the tabulated stresses (`x = 480.8 mm`,
   `sigma_c = -12.96 MPa`, `sigma_s2 = -218.7 MPa`, `sigma_s1 = +239.44 MPa`,
   `As1 = 34.70 cm2`) yields `M = 529.2 + 116.8 + 355.9 = 1001.9 kNm` (`1000 kNm`
   applied moment!). Evaluating at `N_SLS = 1000 kN, M_SLS = 1000 kNm` reproduces
   every tabulated number (`x = 480.5 mm`, `sigma_c = 12.97 MPa`,
   `sigma_s1 = 239.9 MPa`, `hc,ef = 173.2 mm`, `sr,max = 318.6 mm`,
   `wk = 0.299 mm`).
2. **`hc,ef` `(h - x) / 3` cap (`7.3.2(3)`):** as noted in that source, omitting
   `(h - x) / 3` wrongly gives `hc,ef = 2.5 * 75 = 187.5 mm` instead of `173 mm`.
3. **Inclined vs horizontal steel branch in `SOFiSTiK DCE-EN2`:** `DCE-EN2` uses
   an inclined steel hardening branch (`sigma_s1 = 436.8 MPa -> As1 = 10.73 cm2`),
   while the `3.2.7(2)b` horizontal branch (`fyd = 434.78 MPa`, matching the
   `omega`-table in `DCE-EN2` p. 6) gives `As1 = 10.77 cm2` and `As2 = 2.47 cm2`.

## 5. Engineering decision

No approval is granted. Equations and parameters were corroborated from
secondary worked examples and SOFiSTiK benchmarks (`DCE-EN2`, `DCE-EN6`), and
await direct clause confirmation against the licensed `EN 1992-1-1:2004`
standard and independent nonlinear fibre / FEM analysis cross-checks across the
full `M-N` and cracked SLS domain. Status remains
**Draft - Reinforced Concrete Section Verification Pending**.
