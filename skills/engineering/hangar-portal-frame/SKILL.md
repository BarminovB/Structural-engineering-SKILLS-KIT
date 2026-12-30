---
name: hangar-portal-frame
description: Use when designing, implementing or verifying a single-span symmetric rolled-steel portal frame industrial hangar combining EN 1990 load combinations, EN 1991-1-3 snow, EN 1991-1-4 wind, EN 1998-1 Rayleigh seismic forces, 3D linear frame FEM and EN 1993-1-1 member stability and SLS deflection checks.
---

# Hangar Portal Frame (Typical Structure Skill)

## 1. Purpose and scope

Compose SESK's base and Phase 7 engineering skills into a bounded, traceable
calculation workflow for a **single-span symmetric duopitch steel portal frame
hangar** (`6–40 m` span, `3–15 m` eaves height, `5°–30°` roof pitch, pinned or
fixed column bases, uniform rolled `IPE`/`HEA`/`HEB` sections in `S235/S275/S355`).

Out of scope (must raise `ValueError`):
- Multi-span frames, crane-runway brackets, eaves haunches and tapered webs.
- Pitches outside `[5°, 30°]` (flat roofs `< 5°` or steep roofs `> 30°` with
  snow drift/sliding variations).
- Second-order (`P-Delta`) plastic-hinge frame analysis and connection/baseplate
  design.

## 2. When to use and when not to use

Use for preliminary and schematic sizing or full-chain verification of regular
single-span industrial steel portal frames. Do not use without a second-order
sway sensitivity check ($\alpha_{cr} \ge 10$) for slender unbraced frames.

## 3. Required inputs

- Geometry: `span_m`, `eaves_height_m`, `roof_pitch_deg`, `frame_spacing_m`,
  `building_length_m`, `base_type` (`"pinned"` or `"fixed"`).
- Members: `column_profile`, `rafter_profile`, `steel_grade`, out-of-plane
  restraint spacings (`rafter_restraint_spacing_m`, `column_restraint_spacing_m`).
- Actions: `roof_dead_kN_m2`, `snow_sk_kN_m2`, `vb_0_m_s`, `terrain_category`,
  `agR_m_s2`, `ground_type`, `seismic_q`.

## 4. Applicable standards, companion skills and data

- Standards (CEN recommended values): `EN 1990:2002`, `EN 1991-1-3:2003`,
  `EN 1991-1-4:2005+A1:2010`, `EN 1993-1-1:2005`, `EN 1998-1:2004`.
- Composes: `ec1-wind-actions`, `ec8-seismic-actions-and-lateral-force`,
  `structural-frame-analysis-3d`, `ec3-cross-section-resistance`,
  `ec3-member-stability`.
- Generated reference data: `references/worked_example_hangar_18m.json`.

## 5. Workflow

1. Validate geometry, profile and material bounds; compute apex height
   $h_a = h_e + (L/2)\tan\alpha$ and rafter length $L_r$.
2. Compute characteristic permanent, snow (`EN 1991-1-3` $\mu_1 = 0.8$), and
   wind (`ec1-wind-actions` at $z_e = h_a$) line loads on columns and rafters.
3. Assemble the 5-node portal frame (`BL`, `EL`, `A`, `ER`, `BR`) in
   `structural-frame-analysis-3d`, compute the Rayleigh fundamental period $T_1$
   and evaluate `EN 1998-1` base shear $F_b$ ($\lambda = 1.0$ for 1 storey).
4. Solve all 7 `EN 1990` combinations (`ULS_GRAV`, `ULS_GRAV_WIND`,
   `ULS_WIND_DOM`, `ULS_UPLIFT`, `ULS_SEISMIC`, `SLS_GRAV`, `SLS_WIND`) and
   verify global equilibrium residuals `< 1e-6`.
5. Run `ec3-member-stability` (`6.3.1–6.3.3` + `Annex B`) on peak column and
   rafter forces for every ULS combination and compare SLS apex deflection
   against $L/200$ and eaves sway against $h_e/150$.
6. Report governing ULS utilisations, SLS ratios, reactions for foundation
   design, and draw the portal elevation with deformed shape / moment envelope.

## 6. Equations, units and assumptions

- All equations are delegated directly to the five composed engineering skills;
  this skill defines the load-combination factors ($\gamma_G = 1.35 / 1.00$,
  $\gamma_Q = 1.50$, $\psi_{0,s} = 0.5$, $\psi_{0,w} = 0.6$), snow projection
  ($q_s = 0.8 s_k s \cos\alpha$ per sloped metre) and SLS limits ($L/200$, $h_e/150$).

### Unit-conversion boundary table (mandatory when composing modules)

| Boundary | From skill | To skill | Exact conversion |
|---|---|---|---|
| Section properties | `ec3-member-stability` (`mm2, mm4`) | `structural-frame-analysis-3d` (`m2, m4`) | `A * 1e-6`, `Iy * 1e-12`, `Iz * 1e-12`, `It * 1e-12` |
| Wind pressure | `ec1-wind-actions` (`kPa`) | `structural-frame-analysis-3d` (`N/m`) | `qp_kPa * 1000 * c_net * spacing_m` |
| Member forces | `structural-frame-analysis-3d` (`N, Nm`) | `ec3-member-stability` (`kN, kNm`) | `N / 1000`, `M / 1000` |
| Displacements | `structural-frame-analysis-3d` (`m`) | SLS report (`mm`) | `u * 1000` |

## 7. Expected output structure

- Geometry & actions summary (`ha`, `qp`, `T1_rayleigh_s`, `Fb_kN`), governing
  column/rafter ULS utilisations and combinations, SLS deflection/sway ratios,
  and support reaction envelope for foundation sizing.

## 8. Failure modes and unsupported conditions

- Omitting favorable dead load ($\gamma_{G,\inf} = 1.00$) in `ULS_UPLIFT` masks
  wind-suction reversal on light roofs.
- Applying $\lambda = 0.85$ to a 1-storey portal frame violates `EN 1998-1`
  §4.3.3.2.2(1).
- Forgetting $\cos\alpha$ when applying horizontal-projection snow load along a
  sloped rafter member double-counts roof length.

## 9. Tests, benchmarks and acceptance criteria

- `references/worked_example_hangar_18m.json` matches the generator output.
- All 7 combinations satisfy 6-component global equilibrium `< 1e-6`.
- Fixed bases produce strictly lower $T_1$, eaves sway and apex deflection than
  pinned bases.
- Independent 2nd-order (`P-Delta` / `GMNIA`) FEM verification is recorded before
  the status leaves `Draft`.

## 10. References and versioning

- Benchmark and generator:
  `engineering-library/benchmarks/typical-structures/hangar-portal-frame/`.
- Skill version: 1.0.0, 2026-12-27.
