# Verification report: EN 1991-1-4 wind velocity pressure and building walls

**Benchmark:** SESK-EC1-WIND-WALLS-001  
**Status:** Draft - Wind Pressure Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Category II `qp(7.3 m)` and `qb` | JRC worked example `SX016a-EN-EU` (`vb = 26 m/s`) | `0.4225 kPa` exact; `0.9109` vs `0.911 kPa` (0.01 %) |
| Category III `qp(15 m)` intermediates | Existing SESK benchmark `EN1991-1-4-QP-TERRAIN-III-001` | Agreement to `1e-10` |
| Category III 11-height `qp(z)` profile | Published profile (`z = 0.01 m` to `50 m`, `vb = 30 m/s`) | 11 of 11 points match to `0.001 kPa` |
| Building wall Zones `D` & `E` (`we`, `wnet`) | JRC `SX016a-EN-EU` (`h = 7.3 m, d = 30 m, b = 12 m`) | `+0.6376` vs `+0.6375 kPa`; `-0.4555` vs `-0.4556 kPa` |
| Thresholds and boundaries | `z_min` clamping (all 5 terrains), `h/d` limits, `log10(A)` midpoint, `ze` strips, `e/d` zones, dominant face | All pass |
| Skill reference files | In-memory regeneration check against `skills/engineering/ec1-wind-actions/references/` | Exact match |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party packages. A passing
test run is software regression evidence, not engineering verification.

## 3. Published benchmark comparison — JRC `SX016a-EN-EU`

| Quantity | Published (`JRC SX016a`) | Reference | Deviation |
|---|---:|---:|---:|
| `qb` (kPa) | 0.4225 | 0.4225 | 0.00 % |
| `qp(7.3 m)` (kPa) | 0.911 | 0.9109 | -0.01 % |
| `cpe,10` Zone `D` / Zone `E` | +0.7 / -0.3 | +0.70 / -0.30 | 0.00 % |
| `we` Zone `D` (kPa) | 0.6375 (`4.59 / 7.20`) | 0.6376 | +0.02 % |
| `wnet` Zone `E` with `cpi = +0.2` (kPa) | -0.4556 (`-3.28 / 7.20`) | -0.4555 | -0.02 % |

## 4. Discrepancies and observations

- Published values in JRC `SX016a-EN-EU` round `qp(7.3 m)` to 3 decimal digits
  (`0.911 kPa`) and report frame line loads (`4.59 kN/m` and `-3.28 kN/m` at
  `7.20 m` frame spacing), accounting for the `0.02 %` rounding difference.

## 5. Engineering decision

No approval is granted. Equations and Table 4.1 / Table 7.1 parameters were
corroborated against secondary worked examples and await direct clause
confirmation against the licensed `EN 1991-1-4:2005+A1:2010` standard and
aerodynamic / CFD or wind-tunnel envelope benchmarks beyond `cs*cd = 1.0`.
Status remains **Draft - Wind Pressure Verification Pending**.
