---
name: ec8-seismic-actions-and-lateral-force
description: Use when implementing or reviewing EN 1998-1:2004 seismic response spectra, fundamental period estimation (empirical or Rayleigh), Lateral Force Method base shear and storey distribution, accidental torsion or non-structural element forces using CEN recommended values.
---

# EC8 Seismic Actions and Lateral Force Method

## 1. Purpose and scope

Specify implementation-ready seismic action and equivalent static analysis
methods to **EN 1998-1:2004** (first generation, CEN recommended values, no
National Annex):

- Ground types `A..E` (`3.1.2`, `Tables 3.2 and 3.3`) for Type 1 ($M_s > 5.5$)
  and Type 2 ($M_s \le 5.5$) seismic hazard spectra.
- Horizontal elastic acceleration spectrum $S_e(T)$ and elastic displacement
  spectrum $S_{De}(T)$ (`3.2.2.2`), plus vertical elastic spectrum $S_{ve}(T)$
  (`3.2.2.3`, `Table 3.4`).
- Horizontal design spectrum $S_d(T)$ (`3.2.2.5`) with behaviour factor $q$ and
  lower-bound factor $\beta = 0.20$.
- Fundamental period $T_1$ via empirical expression `eq. (4.6)` ($H \le 40\text{ m}$)
  or Rayleigh's quotient `eq. (4.9)` paired with `structural-frame-analysis-3d`.
- Lateral Force Method (`4.3.3.2`): applicability gate, $\lambda$ factor, base
  shear $F_b$, storey forces $F_i$, storey shears $V_k$, overturning moments
  $M_{\text{OTM},k}$ and accidental torsional eccentricity $e_{a,i} = \pm 0.05 L_i$
  (`4.3.2`).
- Non-structural elements and equipment appendages (`4.3.5.2`, `eqs. 4.24–4.25`).

Out of scope (must raise `ValueError`):
- Special ground types `S1` and `S2` (require site-specific geotechnical study).
- Elevation-irregular structures or structures with $T_1 > \min(4 T_C, 2.0\text{ s})$
  under the Lateral Force Method (require 3D Modal Response Spectrum Analysis).
- National Annex overrides, seismic base isolation, nonlinear pushover (`Annex B`),
  and capacity-design detailing rules (`Sections 5–9`).

## 2. When to use and when not to use

Use when:
- generating elastic or design spectra for steel frames, concrete frames,
  hangars, pipe racks, pipe bridges or stair towers;
- computing equivalent static lateral seismic forces for elevation-regular
  structures meeting `EN 1998-1` §4.3.3.2.1(2);
- computing seismic anchor/support forces on roof/rack equipment or appendages.

Do not use:
- when $T_1 > \min(4 T_C, 2.0\text{ s})$ or the structure is irregular in
  elevation — use 3D multi-mode response spectrum analysis instead;
- as a substitute for `EN 1998-1` ductility/capacity-design checks of joints and
  dissipative zones.

## 3. Required inputs

- Hazard and site: reference PGA $a_{gR}$ (`m/s2`), importance factor $\gamma_I$
  (`4.2.5`), `spectrum_type` (`"Type 1"` or `"Type 2"`), `ground_type`
  (`"A".."E"`), viscous damping $\xi$ (`%`, default `5.0`) or behaviour factor
  $q \ge 1.0$.
- Building / structure: strictly increasing `storey_heights_m`, positive
  `storey_masses_kg`, `regular_in_elevation` boolean, fundamental period $T_1$
  (from empirical `eq. 4.6`, Rayleigh `eq. 4.9`, or 3D FEM modal analysis), and
  optional `mode_displacements_m` and `plan_dimensions_L_m`.
- Appendages (`4.3.5.2`): $\alpha S = (a_g/g) S$, $z/H \in [0, 1]$, $T_a / T_1 \ge 0$,
  weight $W_a$ (`kN`), $\gamma_a$, $q_a$.

## 4. Applicable standards, references and data

- `EN 1998-1:2004`, clauses `3.1.2`, `3.2.1`, `3.2.2.2`, `3.2.2.3`, `3.2.2.5`,
  `4.2.5`, `4.3.2`, `4.3.3.2`, `4.3.5.2` (CEN recommended values).
- Generated reference data in `references/`:
  - `references/README.md`
  - `references/spectrum_parameters_cen.json`
  - `references/worked_examples.json`

## 5. Workflow

1. Read `references/spectrum_parameters_cen.json` before coding constants.
2. Implement ground-table lookup (rejecting `S1`/`S2`), $\eta(\xi)$ clamp,
   `horizontal_elastic_spectrum`, `vertical_elastic_spectrum` and
   `horizontal_design_spectrum`.
3. Implement `empirical_fundamental_period` ($H \le 40\text{ m}$) and
   `rayleigh_fundamental_period` (coupling to `structural-frame-analysis-3d`
   static deflections under $F_i = m_i g$).
4. Implement `lateral_force_method` with strict eligibility enforcement
   (`regular_in_elevation` and $T_1 \le \min(4 T_C, 2.0\text{ s})$), $\lambda$
   branching, storey force/shear/overturning recovery and accidental eccentricities.
5. Implement `non_structural_element_force` (`4.3.5.2`).
6. Verify every function against `references/worked_examples.json`, continuity
   at `TB`, `TC`, `TD`, and all out-of-scope rejections.

## 6. Equations, units and assumptions

### 6.1 Damping correction and elastic spectra (`3.2.2.2`, `3.2.2.3`)

- $a_g = \gamma_I a_{gR}$; $\eta = \max(\sqrt{10 / (5 + \xi)},\; 0.55)$ (`eq. 3.6`).
- Horizontal $S_e(T)$ (`eqs. 3.2–3.5`, $0 \le T \le 4.0\text{ s}$):
  - $0 \le T \le T_B$: $a_g S [1 + (T/T_B)(2.5\eta - 1)]$
  - $T_B \le T \le T_C$: $2.5 a_g S \eta$
  - $T_C \le T \le T_D$: $2.5 a_g S \eta (T_C / T)$
  - $T_D \le T \le 4\text{ s}$: $2.5 a_g S \eta (T_C T_D / T^2)$
- Displacement spectrum (`eq. 3.7`): $S_{De}(T) = S_e(T)(T / 2\pi)^2$.
- Vertical $S_{ve}(T)$ (`eqs. 3.8–3.11`): replaces $a_g S$ with $a_{vg}$ and `2.5` with `3.0`.

### 6.2 Horizontal design spectrum (`3.2.2.5`)

- $0 \le T \le T_B$: $S_d(T) = a_g S [\frac{2}{3} + (T/T_B)(2.5/q - \frac{2}{3})]$
- $T_B \le T \le T_C$: $S_d(T) = a_g S (2.5/q)$
- $T_C \le T \le T_D$: $S_d(T) = \max(a_g S (2.5/q)(T_C/T),\; \beta a_g)$
- $T \ge T_D$: $S_d(T) = \max(a_g S (2.5/q)(T_C T_D / T^2),\; \beta a_g)$ with $\beta = 0.20$.

### 6.3 Period, Lateral Force Method and appendages (`4.3.3.2`, `4.3.5.2`)

- Empirical period (`eq. 4.6`, $H \le 40\text{ m}$): $T_1 = C_t H^{3/4}$ (`0.085` steel MRF, `0.075` RC MRF / steel EBF, `0.050` other).
- Rayleigh period (`eq. 4.9`): $T_1 = 2\pi \sqrt{\sum m_i s_i^2 / (g \sum m_i s_i)}$.
- Base shear (`eq. 4.5`): $F_b = S_d(T_1) m_{\text{total}} \lambda$, where $\lambda = 0.85$ if $T_1 \le 2 T_C$ **and** $n_{\text{storeys}} > 2$, else $\lambda = 1.0$.
- Storey distribution: $F_i = F_b \frac{s_i m_i}{\sum s_j m_j}$ (`eq. 4.10`) or $F_i = F_b \frac{z_i m_i}{\sum z_j m_j}$ (`eq. 4.11`).
- Accidental eccentricity (`eq. 4.3`): $e_{a,i} = \pm 0.05 L_i$.
- Appendages (`eqs. 4.24–4.25`): $S_a = \max(\alpha S [3(1+z/H)/(1+(1-T_a/T_1)^2) - 0.5],\; \alpha S)$ and $F_a = S_a W_a \gamma_a / q_a$.

## 7. Route decisions

1. **Gravity constant `g = 9.81 m/s2`:** used explicitly when converting between
   weights (`kN`) and masses (`kg`) or between $a_g$ (`m/s2`) and $\alpha = a_g/g$.
2. **Storey distribution default:** uses `eq. (4.10)` whenever `mode_displacements_m`
   are supplied (for example from `structural-frame-analysis-3d`), and `eq. (4.11)`
   linear height distribution otherwise.
3. **CEN recommended parameters only:** no National Annex table is embedded.

## 8. Expected output structure

- Spectrum functions return dictionaries with `Se_m_s2` / `SDe_m` / `Sd_m_s2`,
  active `branch`, `floor_governed` and active `(S, TB, TC, TD)`.
- `lateral_force_method` returns `LateralForceResult` with `T1_s`, `T1_limit_s`,
  `Sd_T1_m_s2`, `lambda_factor`, `total_mass_kg`, `Fb_N`, `storey_forces_N`,
  `storey_shears_N`, `storey_overturning_Nm`, `base_overturning_Nm` and
  `accidental_eccentricities_m`.

## 9. Failure modes and unsupported conditions

- **Evaluating $S_d(0) = a_g S$ instead of $\frac{2}{3} a_g S$:** confuses the
  elastic spectrum `eq. (3.2)` with the design spectrum `eq. (3.13)`.
- **Omitting the $\beta a_g$ lower bound on $S_d(T)$:** underestimates base
  shear for flexible ductile frames (`q >= 3.0`, long $T_1$).
- **Applying $\lambda = 0.85$ to 1-storey or 2-storey structures:** `4.3.3.2.2(1)`
  strictly requires **more than two storeys** ($n > 2$) in addition to $T_1 \le 2 T_C$.
- **Silently running LFM for irregular or tall buildings:** violating
  `regular_in_elevation` or $T_1 \le \min(4 T_C, 2.0\text{ s})$ must raise
  `ValueError`.

## 10. Tests, benchmarks and acceptance criteria

- Generated reference files in `references/` match `build_skill_references.py`.
- Spectrum continuity across `TB`, `TC`, `TD`, `SDe(TD) == SDe(4.0)`, `eta = 0.55`
  clamp, `Sd(0) = (2/3) ag S` and `beta * ag` floor all pass.
- 4-storey RC frame LFM example and `lambda` boundary tests (`n = 2` vs `3`,
  `T1 = 2*TC` vs `> 2*TC`) pass.
- All 9 appendage limit combinations (`eurocodeapplied` Verification Manual p. 73)
  pass to `1e-12`.
- All out-of-scope inputs (`S1/S2`, `H > 40 m`, irregular elevation, `T1 > limit`,
  `q < 1.0`) raise `ValueError`.
- Direct clause confirmation against the licensed `EN 1998-1:2004` standard and
  3D multi-mode response spectrum FEM benchmarks are recorded before the status
  leaves `Draft`.

## 11. References and versioning

- `EN 1998-1:2004` (+AC:2009), CEN recommended values.
- JRC `EUR 25204 EN` (2012); `eurocodeapplied.com` Verification Manual p. 73 (2026).
- Benchmark and reference generator:
  `engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/`.
- Companion skill: `structural-frame-analysis-3d`.
- Skill version: 1.0.0, 2026-12-27.
