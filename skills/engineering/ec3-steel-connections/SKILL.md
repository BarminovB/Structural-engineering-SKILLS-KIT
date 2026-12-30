---
name: ec3-steel-connections
description: Use when implementing or verifying EN 1993-1-8:2005 steel connection checks for non-preloaded bolts (Table 3.4 shear, bearing, tension and interaction), fillet welds (§4.5.3 directional and simplified) and concentric column baseplates (§6.2.5) using CEN recommended partial factors.
---

# EC3 Steel Connections (Bolts, Welds and Baseplates)

## 1. Purpose and scope

Specify `EN 1993-1-8:2005` (CEN recommended $\gamma_{M0} = 1.00, \gamma_{M2} = 1.25$)
checks for:
- Non-preloaded metric bolts (`M12–M30`, grades `4.6, 5.6, 8.8, 10.9`) in shear,
  bearing, tension and combined shear + tension (`Table 3.3` & `Table 3.4`).
- Fillet welds (`a >= 3.0 mm`, `S235/S275/S355`) using the directional method
  (`§4.5.3.2`) and simplified shear strength (`§4.5.3.3`).
- Concentric column baseplates in compression (`§6.2.5` equivalent rigid-plate
  width `c` on concrete `fjd`).

Out of scope (must raise `ValueError`): Table `3.3` edge/pitch violations,
preloaded slip-resistant bolts, block tearing (`§3.10.2`), T-stub prying and
moment-resisting baseplates.

## 2. When to use and when not to use

Use for bolt groups, fillet-welded gussets/stiffeners and pinned column base
plates linking `hangar-portal-frame`, `pipe-rack`, `pipe-bridge` and `stair-tower`
to `ec7-and-ec2-pad-foundation`.

## 3. Required inputs

Bolt size/grade, plate grade/thickness, `e1, e2, p1, p2`, `Fv_Ed_kN`, `Ft_Ed_kN`;
weld throat `a >= 3 mm`, length and stress components; column/plate dimensions,
`tp_mm`, `fck_MPa`, `N_Ed_kN`.

## 4. Applicable standards and references

- `EN 1993-1-8:2005`, Tables `3.1, 3.3, 3.4, 4.1`, clauses `4.5.2, 4.5.3, 6.2.5`.
- Generated reference data: `references/bolt_and_weld_tables_cen.json`,
  `references/worked_examples.json`.

## 5. Workflow

1. Read `references/bolt_and_weld_tables_cen.json` for `As`, `d0`, `alpha_v`, `beta_w`.
2. Enforce Table `3.3` minimum edge/pitch limits (`e1, e2 >= 1.2 d0`, `p1 >= 2.2 d0`, `p2 >= 2.4 d0`).
3. Compute `Fv,Rd`, `Fb,Rd`, `Ft,Rd` and `Fv/Fv,Rd + Ft/(1.4 Ft,Rd) <= 1.0`.
4. Compute fillet weld `fvw,d` and directional check, and baseplate `c`, `A_eff`, `Nj,Rd`.

## 6. Equations, units and assumptions

- `Fv,Rd = alpha_v * fub * A / gamma_M2`; `Ft,Rd = 0.9 * fub * As / gamma_M2`;
  `Fb,Rd = k1 * alpha_b * fu * d * t / gamma_M2`.
- `fvw,d = (fu / sqrt(3)) / (beta_w * gamma_M2)`; directional
  `sqrt(sigma_perp^2 + 3*(tau_perp^2 + tau_par^2)) <= fu / (beta_w * gamma_M2)` and `|sigma_perp| <= 0.9 fu / gamma_M2`.
- Baseplate `c = tp * sqrt(fy / (3 * fjd * gamma_M0))`, `fjd = beta_j * alpha_cc * fck / gamma_c`.

## 7. Expected output structure

Per-check resistances (`kN`, `MPa`), intermediate factors (`alpha_b, k1, c_eff_mm, A_eff_mm2`),
individual utilisations and `governing_util`.

## 8. Failure modes and unsupported conditions

- Using `alpha_v = 0.6` for grade `10.9` bolts when the shear plane passes
  through the threaded portion (`Table 3.4` mandates `alpha_v = 0.5`).
- Omitting the `0.9 fu / gamma_M2` normal-stress cap in directional fillet welds.

## 9. Tests, benchmarks and acceptance criteria

- `references/*.json` match generator output; `M20 8.8` gives `Fv,Rd = 94.08 kN`
  and `Ft,Rd = 141.12 kN`; `S355` weld gives `fvw,d = 261.733 MPa`; Table `3.3`
  and `a < 3 mm` violations raise `ValueError`.
- Independent 3D nonlinear contact FEM verification is recorded before status
  leaves `Draft`.

## 10. References and versioning

- Benchmark: `engineering-library/benchmarks/en1993-1-8/bolts-welds-and-baseplates/`.
- Skill version: 1.0.0, 2026-12-27.
