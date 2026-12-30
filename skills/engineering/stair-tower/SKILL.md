---
name: stair-tower
description: Use when designing or verifying a freestanding 3D braced steel stair tower combining EN 1991-1-1 landing live loads, EN 1991-1-4 wind, EN 1998-1 Rayleigh seismic forces, 3D spatial frame-truss FEM and EN 1993-1-1 column/brace buckling and H/200 drift checks.
---

# Freestanding Braced Steel Stair Tower (Typical Structure Skill)

## 1. Purpose and scope

Bounded 3D calculation workflow for a **freestanding 4-column braced steel stair
tower** (`2–8` storeys, `2.0–6.0 m` plan dimensions, `2.4–4.5 m` storey height,
`S235/S275/S355`), composing `structural-frame-analysis-3d`, `ec1-wind-actions`,
`ec8-seismic-actions-and-lateral-force` and `ec3-member-stability`.

Out of scope (must raise `ValueError`): towers `> 8` storeys, tension-only
cable/rod bracing, stair stringer/tread vibration serviceability and anchor-bolt
foundation design.

## 2. When to use and when not to use

Use for 3D global lateral stability, column/brace sizing, foundation uplift
envelopes and SLS drift checks of freestanding steel access or egress stair
towers.

## 3. Required inputs

`plan_x_m`, `plan_y_m`, `storey_height_m`, `n_storeys`, column and brace section
properties (`mm2`, `mm4`), `steel_grade`, landing dead/live loads, wind and
seismic site parameters.

## 4. Applicable standards and references

- `EN 1990:2002`, `EN 1991-1-1:2002`, `EN 1991-1-4:2005+A1:2010`,
  `EN 1993-1-1:2005`, `EN 1998-1:2004`.
- Generated reference data: `references/worked_example_stair_tower_4lvl.json`.

## 5. Workflow

1. Validate plan dimensions, storey height and `n_storeys` in `[2, 8]`.
2. Assemble the 3D 4-column frame with perimeter vertical bracing and landing
   plan diaphragm diagonals in `structural-frame-analysis-3d`.
3. Compute Rayleigh $T_1$ and `EN 1998-1` Lateral Force Method forces (`psi_E = 0.3`
   for access/stair live load; $\lambda = 0.85$ for `n > 2` and $T_1 \le 2 T_C$),
   plus `EN 1991-1-4` wind forces.
4. Solve `ULS_WIND`, `ULS_SEISMIC` and `SLS_WIND`, verify 3D equilibrium `< 1e-6`,
   check column & brace buckling (`EN 1993-1-1` §6.3.1), report minimum vertical
   base reaction (uplift check) and verify SLS top drift $\le H/200$.

## 6. Equations, units and assumptions

Delegates Eurocode and 3D FEM equations to the composed skills; uses $\psi_{0,Q} = 0.7$
for Category C stairs/access and $\psi_E = 0.3$ for seismic mass. Unit
boundaries: convert `A_mm2 * 1e-6` (`m2`), `I_mm4 * 1e-12` (`m4`), `kN/m2 * 1000`
(`Pa`) into `structural-frame-analysis-3d`, and `N / 1000` (`kN`), `m * 1000`
(`mm`) for reactions and `H/200` drift reporting.

## 7. Expected output structure

`total_height_m`, `T1_rayleigh_x_s`, `lambda_ec8`, `seismic_Fb_kN`,
`wind_base_shear_kN`, `column_buckling_util`, `brace_buckling_util`,
`min_base_reaction_z_kN`, `sls_top_drift_mm` vs `H/200` and equilibrium residual.

## 8. Failure modes and unsupported conditions

- Omitting landing plan diaphragm diagonals leaves the tower torsionally flexible.
- Ignoring negative (uplift) vertical reactions at windward/seismic base columns.

## 9. Tests, benchmarks and acceptance criteria

- `references/worked_example_stair_tower_4lvl.json` matches generator output;
  3D equilibrium `< 1e-6`; $\lambda = 0.85$ for 4 storeys vs `1.0` for 2 storeys;
  out-of-scope inputs raise `ValueError`.
- Independent 3D commercial FEM verification is recorded before status leaves `Draft`.

## 10. References and versioning

- Benchmark: `engineering-library/benchmarks/typical-structures/stair-tower/`.
- Skill version: 1.0.0, 2026-12-27.
