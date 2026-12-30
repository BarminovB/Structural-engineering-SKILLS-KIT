---
name: pipe-bridge
description: Use when designing or verifying a simply supported 3D steel Pratt-truss pipe bridge combining operating pipe loads, EN 1991-1-4 lateral wind, EN 1998-1 Rayleigh seismic forces, 3D space-truss FEM and EN 1993-1-1 chord/web buckling and L/300 deflection checks.
---

# Steel Truss Pipe Bridge (Typical Structure Skill)

## 1. Purpose and scope

Bounded 3D calculation workflow for a **single-span simply supported 3D steel
Pratt-truss pipe bridge** (`10–40 m` span, `1.5–6.0 m` width, `1.2–4.0 m` depth,
`6/8/10/12` even panels, `S235/S275/S355`), composing `structural-frame-analysis-3d`,
`ec1-wind-actions`, `ec8-seismic-actions-and-lateral-force` and `ec3-member-stability`.

Out of scope (must raise `ValueError`): continuous multi-span bridges, curved
bridges, gusset-plate eccentricities, fatigue and vortex-shedding dynamics.

## 2. When to use and when not to use

Use for preliminary and full-chain 3D truss sizing of overhead pipe bridges. Do
not use where chord continuity bending or dynamic pipe-slug forces govern.

## 3. Required inputs

`span_m`, `width_m`, `depth_m`, `n_panels`, `elevation_m`, chord and web section
areas & second moments (`mm2`, `mm4`), `steel_grade`, `pipe_operating_kN_m`,
`wind_area_per_m_m2_m`, wind/seismic site parameters.

## 4. Applicable standards and references

- `EN 1990:2002`, `EN 1991-1-4:2005+A1:2010`, `EN 1993-1-1:2005`, `EN 1998-1:2004`.
- Generated reference data: `references/worked_example_pipe_bridge_24m.json`.

## 5. Workflow

1. Validate span, width, depth and even panel count.
2. Generate the 3D spatial Pratt truss (two vertical trusses + top/bottom plan
   bracing + end cross-bracing) in `structural-frame-analysis-3d`.
3. Compute `EN 1991-1-4` wind at bridge elevation and transverse Rayleigh $T_1$
   + `EN 1998-1` base shear.
4. Solve 3D ULS (`1.35 G + 1.50 W`) and SLS (`1.0 G`), verify equilibrium `< 1e-6`,
   cross-check midspan chord force against $0.5 w L^2 / (8 H)$, check `EN 1993-1-1`
   §6.3.1 buckling (`curve b`) and `L/300` midspan deflection.

## 6. Equations, units and assumptions

Delegates Eurocode and 3D truss equations to the composed skills; analytical
midspan chord benchmark $N_{\text{SLS}} \approx 0.5 w L^2 / (8 H)$. Unit
boundaries: convert chord/web `A_mm2 * 1e-6` to `m2` and `kN/m * 1000` to `N/m`
for `structural-frame-analysis-3d`, and convert nodal displacements `m * 1000`
to `mm` for `L/300` checks.

## 7. Expected output structure

`T1_lateral_rayleigh_s`, `seismic_Fb_kN`, chord/web ULS utilisations,
`sls_mid_chord_fem_kN` vs analytical, `sls_deflection_mm` vs `L/300`, and
equilibrium residual.

## 8. Failure modes and unsupported conditions

- Omitting end cross-bracing (`BL0-TR0`, `BLn-TRn`) creates a global torsional
  mechanism in the 3D truss (caught by Cholesky positive-definite guard).
- Restraining `ux` at both ends induces artificial thermal/arch thrust.

## 9. Tests, benchmarks and acceptance criteria

- `references/worked_example_pipe_bridge_24m.json` matches generator output;
  3D equilibrium `< 1e-6`; midspan chord force agrees with $0.5 w L^2 / (8 H)$;
  out-of-scope inputs raise `ValueError`.
- Independent 3D commercial FEM verification is recorded before status leaves `Draft`.

## 10. References and versioning

- Benchmark: `engineering-library/benchmarks/typical-structures/pipe-bridge/`.
- Skill version: 1.0.0, 2026-12-27.
