# Verification report: EN 1993-1-1 member stability benchmark and skill reference data

**Benchmark:** SESK-EC3-MEMBER-STABILITY-001  
**Status:** Draft - Member Stability Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Torsional constant `It` (18 IPE profiles) | Published FE stock profile table (`eurocodeapplied.com` / Kraus & Kindmann) | Largest deviation 1.72 % (`IPE400`) |
| Warping constant `Iw` (`IPE450`, `IPE500`) | Values used in `SBE_MS8` Worked Examples 1, 2 and 4 | Agreement within 0.41 % |
| LTB with moment gradient (`psi = 0`) | `SBE_MS8` Worked Example 1 (`IPE 500`, `S355`, `L = 3.8 m`) | `Mb,Rd` within 0.21 % (`728.5` vs `730 kNm`) |
| Combined `N + My` (`psi = 1.0`, `h/b > 2`) | `SBE_MS8` Worked Example 2 (`IPE 450`, `S355`, `L = 1.7 m`) | Eq. (6.61) `0.648` vs `0.647`; Eq. (6.62) `0.653` vs `0.653` |
| Pure compression + torsional buckling | `SBE_MS8` Worked Example 4 (`IPE 500`, `S235`, `L = 3.8 m`, Class 3) | `Nb,y,Rd`, `Nb,z,Rd`, `Nb,T,Rd` reproduced |
| Double-curvature beam-column (`psi = -0.43`, `h/b <= 1.2`) | `HEB 320` `S355` (`L = 4.335 m`, Coimbra / Brussels 2014 workshop) | Eq. (6.61) `0.338` vs `0.338`; Eq. (6.62) `0.455` vs `0.456` |
| Normative thresholds and scope limits | Three-point boundary tests and out-of-scope rejection tests | All pass |
| Skill reference files | In-memory regeneration check against `skills/engineering/ec3-member-stability/references/` | Exact match |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party engineering packages.
A passing test run is evidence that the software tests pass; it is not
engineering verification.

## 3. Published benchmark comparisons

### 3.1 Primary case — `SBE_MS8` Worked Example 2 (`IPE 450`, `S355`, `N = 127 kN`, `My = 356 kNm`, `L = 1.7 m`)

| Quantity | Published (`SBE_MS8`) | Reference (nominal geometry) | Deviation |
|---|---:|---:|---:|
| `Nb,y,Rd` (kN) | 3507 | 3508.1 | +0.03 % |
| `Nb,z,Rd` (kN) | 3034 | 3037.7 | +0.12 % |
| `Mcr` (kNm) | 2733 | 2736.8 | +0.14 % |
| `lambda_bar_LT` | 0.470 | 0.470 | 0.00 % |
| `chi_LT` | 0.961 | 0.961 | 0.00 % |
| `Mb,Rd` (kNm) | 581 | 580.6 | -0.07 % |
| `kyy` | 0.997 | 0.997 | 0.00 % |
| `kzy` | 0.997 | 0.997 | 0.00 % |
| Utilisation eq. `(6.61)` | 0.647 | 0.648 | +0.15 % |
| Utilisation eq. `(6.62)` | 0.653 | 0.653 | 0.00 % |

### 3.2 Double-curvature wide-flange case — `HEB 320`, `S355`, `N = 1704 kN`, `My = 24.8 kNm`, `L = 4.335 m`, `psi = -0.43`

| Quantity | Published | Reference | Deviation |
|---|---:|---:|---:|
| `lambda_bar_y` / `chi_y` | 0.410 / 0.922 | 0.410 / 0.922 | 0.0 % |
| `lambda_bar_z` / `chi_z` | 0.750 / 0.694 | 0.750 / 0.694 | 0.0 % |
| `Cmy = CmLT` | 0.428 | 0.428 | 0.0 % |
| `kyy` / `kzy` | 0.457 / 0.819 | 0.457 / 0.819 | 0.0 % |
| Utilisation eq. `(6.61)` | 0.338 | 0.338 | 0.0 % |
| Utilisation eq. `(6.62)` | 0.456 | 0.455 | -0.2 % |

## 4. Discrepancies and observations

1. **Intermediate rounding in `SBE_MS8` Worked Example 4 (`IPE 500` minor-axis compression):**
   `SBE_MS8` rounds `lambda_bar_z` to two decimals (`0.94` instead of `0.9383`)
   and `Phi_z` to `1.07` (instead of `1.0657`), obtaining `chi_z = 0.632` and
   `Nb,z,Rd = 1723 kN`, whereas unrounded arithmetic gives `chi_z = 0.6361` and
   `Nb,z,Rd = 1734.3 kN` (+0.66 %). Substituting the rounded `0.94` and `1.07`
   reproduces `0.632` identically.
2. **Catalogue vs nominal-dimension `A, It, Iw` in `SBE_MS8`:** as noted in the
   cross-section pilot, `SBE_MS8` uses `A = 11600 mm2` for `IPE 500` (nominal
   fillet geometry gives `11552.2 mm2`). Examples 1 and 4 are checked against
   the published section inputs in `worked_examples.json` to isolate the member
   stability equations, while Example 2 and the `HEB 320` case pass directly
   from nominal dimensions within `0.3 %`.
3. **`kc` at `psi = 0` in `SBE_MS8` Example 1:** `1 / 1.33 = 0.7519`, which
   `SBE_MS8` prints rounded to `0.75` (`f = 0.877` vs `0.878`, `Mb,Rd = 730` vs
   `728.5 kNm`, difference `0.21 %`).

## 5. Engineering decision

No approval is granted. Equations, buckling curve selections and interaction
factors were transcribed and cross-checked from secondary sources, and await
direct clause confirmation against the licensed `EN 1993-1-1:2005` text and
independent 3D eigenvalue / geometrically and materially nonlinear imperfect FEM
analysis (`LBA` / `GMNIA` for `Mcr`, `It`, `Iw` and beam-column interaction).
Status remains **Draft - Member Stability Verification Pending**.
