# Verification report: 3D linear elastic frame/truss FEM solver and Rayleigh period

**Benchmark:** SESK-FEM-FRAME3D-001  
**Status:** Draft - FEM Analysis Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Overhanging 3D beam UDL deflection and bending stress | `SOFiSTiK BE3` / Timoshenko (1940) | `delta = 0.5291` vs `0.529 mm` (0.02 %); `sigma = 47.619` vs `47.619 MPa` (0.00 %) |
| Fixed-base portal frame linear thrust and moments | `SOFiSTiK BE40` Table 3 / Schneider (2010) | `H = 5.538` vs `5.54 kN`; `M1 = 9.231` vs `9.23 kNm`; `M3 = 18.462` vs `18.46 kNm` |
| 3D spatial L-bent frame (biaxial bending + St. Venant torsion) | Closed-form Castigliano energy integration | Agreement to `1e-12` relative (`-45.833333 mm`, `Tx = 15.0 kNm`) |
| 3D space truss deflection and axial forces | Independent virtual-work analytical check | Agreement to `1e-12` relative; equilibrium residual `< 1e-10` |
| Rotational end-releases (`ry`, `rz`) under UDL | Propped cantilever and simply supported closed-form solutions | Exact match (`M_fix = qL^2/8`, `M_pin = 0`, `w_mid = 5qL^4 / (384 EI)`) |
| 10-element consistent-mass beam eigenfrequencies (4 BCs) | `SOFiSTiK BE25` / Timoshenko (1937) | `0.457`, `2.004`, `1.283`, `2.907 Hz` — all 4 match within `0.04 %` |
| First-mode response spectrum analysis | `SOFiSTiK BE57` / Biggs (1964) | `f = 6.098` vs `6.10 Hz`; `Gamma = 1.2733` vs `4/pi`; `u_mid = 14.223` vs `14.22 mm` |
| Rayleigh fundamental period vs exact modal eigenperiod | SDOF cantilever, 10-element beam, and 2-storey portal frame | SDOF exact (`1e-12`); multi-DOF confirms `T_Rayleigh <= T_1` within `< 0.5 %` |
| Mechanism and invalid-input guards | Unstable supports, double torsion release, zero-length, collinear `z_ref` | All raise `ValueError` |
| Skill reference files | In-memory regeneration check against `skills/engineering/structural-frame-analysis-3d/references/` | Exact match |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party packages. A passing
test run is software regression evidence, not engineering verification.

## 3. Published benchmark comparisons

### 3.1 `SOFiSTiK BE25` — Bernoulli beam first eigenfrequencies (10 consistent-mass elements)

| End constraints | Analytical (`Timoshenko`) | `SOFiSTiK BE25` | SESK 3D FEM | Deviation vs analytical |
|---|---:|---:|---:|---:|
| Simple cantilever | `0.457 Hz` | `0.457 Hz` | `0.4569 Hz` | -0.02 % |
| Propped cantilever | `2.003 Hz` | `2.004 Hz` | `2.0036 Hz` | +0.03 % |
| Simply supported | `1.283 Hz` | `1.283 Hz` | `1.2826 Hz` | -0.03 % |
| Both ends fixed | `2.907 Hz` | `2.907 Hz` | `2.9075 Hz` | +0.02 % |

### 3.2 `SOFiSTiK BE57` — Simply supported beam response spectrum (first mode)

| Quantity | Analytical (`Biggs 1964`) | `SOFiSTiK BE57` | SESK 3D FEM | Deviation vs analytical |
|---|---:|---:|---:|---:|
| First eigenfrequency `f1` (Hz) | `6.10` | `6.12` | `6.098` | -0.03 % |
| Participation factor `Gamma` | `1.2732` (`4/pi`) | — | `1.2733` | +0.001 % |
| Effective mass ratio `Meff / M` | `0.8106` (`8/pi^2`) | — | `0.8106` | < 0.001 % |
| Midspan peak deflection `u_max` (mm) | `14.22` | `14.15` | `14.223` | +0.02 % |
| Midspan bending moment `My,max` (kNm) | `108.41` | `108.03` | `109.29` | +0.81 % |

## 4. Discrepancies and observations

1. **Swapped `EI_c` / `EI_b` in `SOFiSTiK BE40` Table 1 vs Table 3:**
   `BE40` Section 2 defines `k = I_b h / (I_c l)`. With Table 1 values (`EI_c = 6000`, `EI_b = 4000`, `l = 6`, `h = 5`), `k = 5/9` gives `H = 7.043 kN`, `M1 = 11.739 kNm`, `M3 = 23.478 kNm` (reproduced to 6 significant digits by SESK 3D FEM). Table 3 prints `H = 5.54 kN`, `M1 = 9.23 kNm`, `M3 = 18.46 kNm`, which corresponds to `k = 1.25` (`EI_c = 4000, EI_b = 6000`). Both parameter sets are verified in `test_reference.py`.
2. **Printed unit/rounding typos in `SOFiSTiK BE25` Table 2 and `BE57` Table 1:**
   In `BE25` Table 2, `I = b h^3 / 12 = 1/12 cm^4 = 0.08333 cm^4` is printed rounded to `0.1 cm^4`, and `mu = gamma A / g = 0.25 kg/m = 0.00025 t/m` is printed as `0.025 t/m`. In `BE57` Table 1, the Biggs (1964) section `14 in x 1.4577 in` (`35.56 cm x 3.7026 cm`) is printed with `mm` instead of `cm`. Using the dimensionally consistent underlying section reproduces every published frequency and response in Table 3 of both benchmarks.
3. **Element nodal moment in `BE57`:** recovering `My` at midspan from 10-element nodal end forces yields `109.29 kNm` (+0.81 % above the continuous sine-wave curvature value `108.41 kNm`); refining to 20 elements converges toward `108.41 kNm`.

## 5. Engineering decision

No approval is granted. The solver reproduces the listed analytical and SOFiSTiK
verification benchmarks for linear elastic Euler-Bernoulli frames and trusses,
and awaits independent 3D commercial FEM cross-checks on multi-storey spatial
asymmetric braced frames, torsionally irregular frames and Timoshenko shear
sensitivity bounds. Status remains **Draft - FEM Analysis Verification Pending**.
