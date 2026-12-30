---
name: pipe-rack
description: Use when designing or verifying a two-tier transverse steel process pipe rack bent combining operating/hydrotest pipe loads, thermal sliding friction, EN 1991-1-4 pipe-bundle wind, EN 1998-1 Rayleigh seismic and appendage anchor forces, 3D FEM and EN 1993-1-1 member checks.
---

# Process Pipe Rack (Typical Structure Skill)

## 1. Purpose and scope

Bounded calculation workflow for a **two-tier transverse steel process pipe rack
portal bent** (`3–12 m` width, `2.5–14 m` tier heights, fixed column bases,
rolled `IPE`/`HEA`/`HEB` sections in `S235/S275/S355`), composing `ec1-wind-actions`,
`ec8-seismic-actions-and-lateral-force`, `structural-frame-analysis-3d` and
`ec3-member-stability`.

Out of scope (must raise `ValueError`): longitudinal multi-bay thermal anchor
bays, air-cooler deck equipment frames, concrete bents and `P-Delta` second-order
analysis.

## 2. When to use and when not to use

Use for transverse bent sizing under operating, hydrotest, thermal friction,
wind and seismic actions. Do not use without longitudinal bracing bay checks.

## 3. Required inputs

Geometry (`width_m`, `tier1_height_m`, `tier2_height_m`, `bay_spacing_m`),
profiles/grade, operating & hydrotest pipe line loads, sliding friction $\mu$,
pipe-bundle projected wind height & $c_f$, wind/seismic site parameters.

## 4. Applicable standards and references

- `EN 1990:2002`, `EN 1991-1-4:2005+A1:2010`, `EN 1993-1-1:2005`, `EN 1998-1:2004`.
- Generated reference data: `references/worked_example_pipe_rack_2tier.json`.

## 5. Workflow

1. Validate bent geometry, $\mu \in [0, 0.5]$ and profiles.
2. Compute operating & hydrotest line loads, sliding friction $F_{\text{fric}} = \mu W_{\text{pipe}}$, and tier wind forces from `ec1-wind-actions` $q_p(z)$.
3. Compute Rayleigh $T_1$ via `structural-frame-analysis-3d`, `EN 1998-1` base shear ($\lambda = 1.0$ for 2 tiers) and Tier-2 pipe-anchor appendage force (`§4.3.5.2`).
4. Solve `ULS_OPER_WIND`, `ULS_HYDROTEST`, `ULS_SEISMIC` and `SLS_WIND` ($\delta_{\text{top}} \le H/150$), verify equilibrium `< 1e-6`, and run `ec3-member-stability`.

## 6. Equations, units and assumptions

Delegates Eurocode equations to the composed skills; hydrotest uses $\gamma = 1.20$
without concurrent wind/seismic; operating wind uses $\gamma_G = 1.35$,
$\gamma_W = 1.50$, $\psi_{0,\text{fric}} = 0.6$. Unit boundaries: convert EC3
section properties (`mm2 -> m2` via `1e-6`, `mm4 -> m4` via `1e-12`) into
`structural-frame-analysis-3d` (`N, m, Pa, kg, s`), and divide FEM forces
(`N, Nm`) by `1000` before calling `ec3-member-stability` (`kN, kNm, mm`).

## 7. Expected output structure

`T1_rayleigh_s`, `lambda_ec8`, `seismic_Fb_kN`, `tier2_pipe_anchor_Fa_kN`,
`max_column_util`, `max_beam_util`, `sls_top_drift_mm` vs `H/150`, and per-combination equilibrium residuals.

## 8. Failure modes and unsupported conditions

- Combining full hydrotest water load with peak 50-year wind or design earthquake.
- Applying $\lambda = 0.85$ to a 2-tier rack (`EN 1998-1 §4.3.3.2.2(1)` requires `> 2` tiers).

## 9. Tests, benchmarks and acceptance criteria

- `references/worked_example_pipe_rack_2tier.json` matches generator output;
  equilibrium `< 1e-6`; out-of-scope inputs raise `ValueError`.
- Independent 3D multi-bay braced FEM verification is recorded before status leaves `Draft`.

## 10. References and versioning

- Benchmark: `engineering-library/benchmarks/typical-structures/pipe-rack/`.
- Skill version: 1.0.0, 2026-12-27.
