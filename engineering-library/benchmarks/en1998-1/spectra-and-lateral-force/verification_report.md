# Verification report: EN 1998-1 response spectra, Lateral Force Method and appendages

**Benchmark:** SESK-EC8-SPECTRA-LFM-001  
**Status:** Draft - Seismic Analysis Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Elastic spectra `Se(T)`, `SDe(T)`, `Sve(T)` continuity and limits | Analytical branch continuity at `0`, `TB`, `TC`, `TD`, `4.0 s` and `eta = 0.55` clamp | Exact to `1e-12` |
| Design spectrum `Sd(T)` start value `(2/3) ag S` and `beta * ag` floor | Analytical checks across all 4 branches and floor crossover | Exact to `1e-12` |
| 4-storey RC frame Lateral Force Method (`Ground B`, `ag = 0.20 g`, `q = 3.0`, `H = 14 m`) | Independent analytical hand calculation (`T1 = 0.5428 s > TC`, `lambda = 0.85`, `Fb = 1248.49 kN`) | Exact equilibrium (`sum(Fi) == Fb`) and closed-form match |
| `lambda = 0.85` vs `1.0` boundary (`n = 2` vs `n = 3`, `T1` vs `2*TC`) | Three-point boundary tests around `2*TC` and storey count `2` vs `3` | All pass |
| Coupled 3D FEM + Rayleigh + EC8 LFM check | Two-storey frame solved with `structural-frame-analysis-3d` Rayleigh displacements | `T1 = 0.7436 s`, `lambda = 1.0`, equilibrium exact |
| Non-structural appendage coefficient `Sa / (alpha * S)` (`§4.3.5.2`) | `eurocodeapplied` Verification Manual p. 73 (9 limit combinations) | 9 of 9 exact (`5.5` at `z/H=1, Ta/T1=1`; `1.0` floor at large `Ta/T1`) |
| Out-of-scope rejections | `S1/S2` ground, `H > 40 m`, `T1 > min(4*TC, 2.0 s)`, irregular elevation, `q < 1.0` | All raise `ValueError` |
| Skill reference files | In-memory regeneration check against `skills/engineering/ec8-seismic-actions-and-lateral-force/references/` | Exact match |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party packages. A passing
test run is software regression evidence, not engineering verification.

## 3. Published benchmark comparison — Non-structural elements (`eurocodeapplied` p. 73)

| `z / H` | `Ta / T1` | Published `Sa / (alpha * S)` | Reference | Deviation |
|---:|---:|---:|---:|---:|
| `0.0` | `0.0` | `1.000` (`3/2 - 0.5`) | `1.000` | `0.00 %` |
| `0.0` | `1.0` | `2.500` (`3/1 - 0.5`) | `2.500` | `0.00 %` |
| `0.5` | `1.0` | `4.000` (`4.5/1 - 0.5`) | `4.000` | `0.00 %` |
| `1.0` | `1.0` | `5.500` (`6/1 - 0.5`) | `5.500` | `0.00 %` |
| `0.0 / 0.5 / 1.0` | `100.0` | `1.000` (lower limit) | `1.000` | `0.00 %` |

## 4. Discrepancies and observations

- Standard `g = 9.81 m/s2` yields `ag = 0.20 * 9.81 = 1.962 m/s2` (`T1 = 0.075 * 14^0.75 = 0.54283 s`, `Sd(T1) = 1.80722 m/s2`, `Fb = 1248.49 kN` for `W = 7973 kN`). Full-precision `9.81` is retained internally with `g_m_s2` configurable.

## 5. Engineering decision

No approval is granted. Equations and CEN recommended parameters were
corroborated against secondary sources and await direct clause confirmation
against the licensed `EN 1998-1:2004` standard and 3D multi-mode response
spectrum FEM analysis (`CQC` / `SRSS` directional combinations and `P-Delta`
drift checks) across multi-storey building benchmarks. Status remains
**Draft - Seismic Analysis Verification Pending**.
