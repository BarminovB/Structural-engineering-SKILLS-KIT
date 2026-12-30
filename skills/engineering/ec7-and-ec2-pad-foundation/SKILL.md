---
name: ec7-and-ec2-pad-foundation
description: Use when designing or verifying a reinforced concrete rectangular pad foundation to EN 1997-1:2004 (Annex D drained/undrained bearing capacity, sliding, eccentricity) and EN 1992-1-1:2004 (cantilever flexure and §6.4.4(2) punching shear perimeter search).
---

# EC7 + EC2 Pad Foundation Design

## 1. Purpose and scope

Specify geotechnical and structural ULS checks for a **rectangular cast-in-situ
reinforced concrete pad foundation** ($B \le L$, thickness $h$, embedment $D$)
supporting column reactions $(V_{Ed}, H_{Ed}, M_{B,Ed}, M_{L,Ed})$ from portal
frames, pipe racks or stair towers.

In scope: Meyerhof effective area (`EN 1997-1 §6.5.4`), drained (`Annex D.4`)
and undrained (`Annex D.3`) bearing capacity, base sliding (`§6.5.3`), cantilever
bending at the column face (`EN 1992-1-1 §6.1`) and iterative punching shear
search (`EN 1992-1-1 §6.4.4(2)`, eq. `6.50`).

Out of scope (must raise `ValueError`): eccentricity $e \ge B/3$ or $L/3$,
sloped bases, layered/submerged soils, piles, tension uplift foundations and
SLS settlement.

## 2. When to use and when not to use

Use to close the load path from `hangar-portal-frame`, `pipe-rack` or
`stair-tower` base reactions into ground bearing and reinforced concrete footing
sizing. Do not use where net uplift or groundwater buoyancy governs.

## 3. Required inputs

`B_m`, `L_m` (`B <= L`), `h_m`, `embedment_D_m`, column `cx_m`, `cy_m`, ULS
actions `V_col_Ed_kN`, `H_Ed_kN`, `M_B_Ed_kNm`, `M_L_Ed_kNm`, `soil_mode`
(`"drained"` or `"undrained"`), `gamma_soil_kN_m3`, `phi_k_deg` / `c_k_kPa` or
`cu_k_kPa`, DA2/DA1 partial factors, concrete `fck_MPa`, steel `fyk_MPa`,
`cover_mm`, `bar_dia_mm`, `rho_l_provided`.

## 4. Applicable standards and references

- `EN 1997-1:2004` (§6.5.3, §6.5.4, Annex D.3/D.4); `EN 1992-1-1:2004` (§6.1, §6.4.4).
- Generated reference data: `references/bearing_factors_annex_d.json`, `references/worked_examples.json`.

## 5. Workflow

1. Add factored footing self-weight ($1.35 \gamma_c B L h$) to $V_{\text{col},Ed}$
   for geotechnical checks; compute $e_B, e_L$, reject if $e \ge B/3$ or $L/3$,
   and compute Meyerhof $B', L', A'$.
2. Evaluate `Annex D.4` (drained) or `Annex D.3` (undrained) bearing resistance
   $R_{v,d}$ and `§6.5.3` sliding resistance $R_{h,d}$.
3. Using net column contact pressure $q_{\text{net}} = V_{\text{col},Ed}/A'$,
   check cantilever flexure at the column face and sweep `§6.4.4(2)` control
   perimeters $a \in [0.25d, 2.0d]$ for governing punching shear utilisation.

## 6. Equations, units and assumptions

- Drained factors: $N_q = e^{\pi\tan\varphi'_d}\tan^2(\pi/4 + \varphi'_d/2)$,
  $N_c = (N_q - 1)\cot\varphi'_d$, $N_\gamma = 2(N_q - 1)\tan\varphi'_d$.
- Punching (`eq. 6.50`): $v_{Rd,c}(a) = \max(C_{Rd,c} k (100\rho_l f_{ck})^{1/3}, v_{\min}) \cdot (2d/a)$
  against $V_{\text{Ed,red}}(a) = V_{\text{col},Ed} - q_{\text{net}} A_{\text{inside}}(a)$.

## 7. Expected output structure

`V_geo_kN`, `eB_m`, `eL_m`, `B_eff_m`, `L_eff_m`, `q_Ed_kPa`, `R_v_d_kN`,
`R_h_d_kN`, `util_bearing`, `util_sliding`, `M_cant_kNm`, `As_req_mm2`,
`util_flexure`, `util_punching`, `governing_punch_a_over_d`.

## 8. Failure modes and unsupported conditions

- Checking punching only at $a = 2d$ misses the governing critical perimeter
  inside $[0.5d, 1.5d]$ where $q_{\text{net}} A_{\text{inside}}$ is smaller.
- Including footing self-weight in net bending/punching pressure unconservatively
  distorts structural forces (self-weight acts directly on soil and causes zero
  footing flexure/punching).

## 9. Tests, benchmarks and acceptance criteria

- `references/*.json` match generator output; $\varphi' = 30^\circ$ reproduces
  `Nq = 18.401`, `Nc = 30.140`, `Ngamma = 20.093`; out-of-scope inputs raise
  `ValueError`.
- Direct clause confirmation and 3D continuum FEM verification are recorded
  before the status leaves `Draft`.

## 10. References and versioning

- Benchmark: `engineering-library/benchmarks/en1997-1/pad-foundation-ec7-ec2/`.
- Skill version: 1.0.0, 2026-12-27.
