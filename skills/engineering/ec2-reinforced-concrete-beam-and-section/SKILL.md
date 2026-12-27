---
name: ec2-reinforced-concrete-beam-and-section
description: Use when implementing or reviewing reinforced concrete rectangular section and beam checks to EN 1992-1-1:2004 using CEN recommended values. Covers Table 3.1 concrete properties, ULS flexure and axial compression (6.1), ULS shear resistance and stirrup design (6.2.2 and 6.2.3), minimum reinforcement (9.2) and SLS cracked stresses and crack width wk (7.2 and 7.3.4).
---

# EC2 Reinforced Concrete Beam and Section Design

## 1. Purpose and scope

Implement or review Ultimate Limit State (ULS), Serviceability Limit State
(SLS) and detailing checks for reinforced concrete rectangular sections and
beams to `EN 1992-1-1:2004` (+AC2:2010), first generation, using CEN
recommended values and no country-specific National Annex overrides.

In scope:

- concrete strength and deformation properties (`C12/15` to `C90/105`,
  `Table 3.1`, `gamma_c = 1.5`, CEN recommended `alpha_cc = 1.0`, with explicit
  parameter support when comparing against `alpha_cc = 0.85` worked examples)
  and reinforcing steel properties (`gamma_s = 1.15`, `Es = 200000 MPa`);
- ULS uniaxial bending and axial compression (`M_Ed`, `N_Ed >= 0`, clause `6.1`):
  - moment resistance `M_Rd(N_Ed)` by strain-compatibility integration of the
    parabola-rectangle diagram (`3.1.7(1)`) or equivalent rectangular stress
    block (`3.1.7(3)`);
  - required longitudinal tension and compression reinforcement (`As1,req`,
    `As2,req`) under pure bending with ductility limit `x_lim / d`;
- ULS shear resistance without shear reinforcement (`V_Rd,c`, `6.2.2`) and
  variable-angle truss design with vertical stirrups (`alpha = 90 deg`,
  `1.0 <= cot(theta) <= 2.5`, `V_Rd,s`, `V_Rd,max`, `Asw / s`, `6.2.3`);
- minimum and maximum longitudinal and shear reinforcement (`9.2.1.1`,
  `9.2.2(5)`);
- SLS cracked-elastic stress analysis (`sigma_c`, `sigma_s`, `7.2`) and direct
  crack-width calculation `wk = sr,max * (eps_sm - eps_cm)` (`7.3.2(3)`,
  `7.3.4`, CEN recommended `k3 = 3.4, k4 = 0.425`).

Out of scope:

- prestressed concrete tendons, lightweight aggregate concrete (`Section 11`),
  fire design (`EN 1992-1-2`), fatigue and seismic detailing (`EN 1998-1`);
- biaxial bending (`6.1(5)`), slender column second-order (`P-Delta` / nominal
  stiffness or curvature) buckling (`5.8`), torsion (`6.3`), punching shear of
  slabs (`6.4`) and strut-and-tie regions (`6.5`);
- direct numerical integration of long-term curvatures for deflection (`7.4.3`)
  and time-dependent creep/shrinkage development (`Annex B`, except through a
  supplied effective concrete modulus `Ec,eff = Ecm / (1 + phi_eff)`).

## 2. When to use and when not to use

Use when checking a reinforced concrete rectangular beam, slab strip or short
beam-column cross-section for ULS bending/axial resistance, ULS shear stirrups,
SLS stresses and SLS crack width `wk`.

Do not use:

- for slender columns where second-order geometric effects (`5.8.2`) exceed 10 %
  of first-order moments without an external second-order analysis;
- for deep beams (`l / h < 3`), corbels, pile caps or D-regions where plane
  sections do not remain plane (`6.1(2)P`);
- for a country-specific National Annex (for example the German National Annex
  uses `alpha_cc = 0.85`, a different `VRd,cc` equation and a modified `sr,max`
  formula) without first recording a National Annex basis decision.

## 3. Required inputs

- Section dimensions in `mm`: width `b` (`bw = b` for rectangular sections),
  total height `h`, effective depth `d` to bottom tension steel centroid,
  depth `d2` from top face to compression steel centroid, concrete clear cover
  `c` to longitudinal bars, tensile bar diameter `phi_s`.
- Material properties:
  - concrete cylinder strength `fck` in `MPa` (`12 <= fck <= 90` matching
    `Table 3.1` classes `C12/15..C90/105`);
  - reinforcing steel yield strength `fyk` in `MPa` (`400 <= fyk <= 600`,
    typically `500 MPa`), `Es = 200000 MPa`;
  - CEN recommended factors: `gamma_c = 1.5`, `gamma_s = 1.15`, `alpha_cc = 1.0`,
    `alpha_ct = 1.0`.
- Reinforcement (for verification checks): `As1` (bottom/tension layer, `mm2`),
  `As2` (top/compression layer, `mm2`), stirrup area `Asw` (`mm2`), spacing
  `s` (`mm`), and strut inclination `cot_theta` in `[1.0, 2.5]`.
- Actions:
  - ULS: `N_Ed` in `kN` (compression positive; axial tension `N_Ed < 0` rejected
    unless explicitly handled), `M_Ed` in `kNm` (`>= 0`, about mid-height `h/2`),
    `V_Ed` in `kN` (`>= 0`);
  - SLS: `N_SLS` in `kN` (compression positive), `M_SLS` in `kNm` (`>= 0`),
    effective concrete modulus `Ec,eff` in `MPa` (defaults to `Ecm / (1 + phi_eff)`
    or `Ecm`), load-duration factor `kt` (`0.4` long-term, `0.6` short-term),
    and crack width limit `w_max` in `mm` (default `0.3 mm`).

## 4. Applicable standards and sources

- `EN 1992-1-1:2004` (+AC2:2010), clauses `2.4.2.4`, `3.1.2–3.1.7` (`Table 3.1`),
  `3.2.7`, `6.1`, `6.2.2`, `6.2.3`, `7.2`, `7.3.2`, `7.3.4`, `9.2.1.1`, `9.2.2`.
  The licensed standard is the normative authority and must be consulted before
  any result leaves `Draft`.
- Secondary sources used to cross-check equations, CEN recommended parameters
  and published benchmark targets (link-and-cite, recorded with rights status,
  no protected text/tables/figures reproduced):
  - European Concrete Platform ASBL, *Eurocode 2 Worked Examples* (May 2008),
    Worked Example 6.1 (rectangular `M-N` resistance);
  - SOFiSTiK *Verification Manual* (2023), `DCE-EN6` (Section 4 pure
    `EN 1992-1-1:2004` shear stirrup benchmark) and `DCE-EN2` (doubly reinforced
    flexural design);
  - `eurocodeapplied.com` EN 1992-1-1 NDP reference and verification manual
    (2026, pp. 18–28), including SLS crack-width verification (`7.3.4`).

## 5. Workflow

1. **Validate inputs and scope.** Reject `fck` outside `[12, 90] MPa`, `fyk`
   outside `[400, 600] MPa`, `d <= d2`, `d >= h`, non-positive `b, h, c, phi_s`,
   `cot_theta` outside `[1.0, 2.5]` or negative `M_Ed` / `V_Ed` with `ValueError`.
2. **Compute Table 3.1 material properties.** Evaluate `fcm, fctm, fctk_0_05,
   Ecm`, strain parameters `eps_c2, eps_cu2, n_exp` (and rectangular-block
   `lambda_sb, eta_sb, eps_c3, eps_cu3`), `fcd = alpha_cc * fck / gamma_c` and
   `fyd = fyk / gamma_s`. Check against `references/concrete_classes_table_3_1.json`.
3. **ULS bending and axial compression (`6.1`).**
   - For capacity `M_Rd(N_Ed)`: enforce plane-section strain compatibility using
     the EN 1992-1-1 Figure 3.5 strain pivots (`Pivot B` top fibre at `eps_cu2`
     when `x <= h`, `Pivot C` at depth `(1 - eps_c2 / eps_cu2) * h` at strain
     `eps_c2` when `x > h`), solve axial equilibrium `F_c(x) + F_s2(x) + F_s1(x) = N_Ed`
     for neutral axis depth `x`, and compute `M_Rd` about mid-height `h / 2`.
   - For flexural reinforcement design (`N_Ed = 0`): use the rectangular stress
     block (`3.1.7(3)`) with `x_lim / d = 0.45` (`fck <= 50`) or `0.35`
     (`fck > 50`) to compute `As1,req` and (if `M_Ed > M_Rd,lim`) `As2,req`.
4. **ULS shear (`6.2.2`, `6.2.3`).**
   - Compute `V_Rd,c` (`6.2.2(1)`). If `V_Ed <= V_Rd,c`, no calculated shear
     reinforcement is required (provide minimum stirrups `rho_w,min` in beams
     per `9.2.2(5)`).
   - Otherwise check web crushing `V_Ed <= V_Rd,max(cot_theta)` (`6.2.3(3)`),
     and compute required stirrups `Asw / s = V_Ed / (fywd * z * cot_theta)`
     with `z = 0.9 * d` (`fywd = fyd`).
5. **Detailing limits (`9.2.1.1`, `9.2.2`).** Check `As1 >= As,min`,
   `As1 + As2 <= As,max = 0.04 * b * h`, and `(Asw / s) >= rho_w,min * bw`.
6. **SLS cracked stresses and crack width `wk` (`7.2`, `7.3.4`).**
   - Test whether the uncracked extreme tension stress exceeds `fctm`; if
     uncracked (`sigma_ct <= fctm`) and `M_SLS == 0`, `wk = 0.0`.
   - In the cracked elastic state (concrete in tension ignored, linear concrete
     compression with `Ec,eff` and modular ratio `alpha_e = Es / Ec,eff`), find
     neutral axis `x_sls`, concrete peak compression `sigma_c` (check `<= 0.6 fck`
     or `0.45 fck`), and tension steel stress `sigma_s1` (check `<= 0.8 fyk`).
   - Compute effective tension height `hc,ef = min(2.5 * (h - d), (h - x_sls) / 3, h / 2)`
     (`7.3.2(3)`), `rho_p,eff = As1 / (b * hc,ef)`, maximum crack spacing
     `sr,max` (`7.3.4(3)` eq. `(7.11)`), mean strain difference `eps_sm - eps_cm`
     (`eq. (7.9)`), and `wk = sr,max * (eps_sm - eps_cm) <= w_max`.
7. **Report and verify.** Print the status `Draft - Engineering Verification Pending`
   at the top, list every clause, route decision and limitation, and verify
   against `references/worked_examples.json`.

## 6. Equations, units and assumptions

Units: dimensions `b, h, d, d2, c, phi_s, x, sr,max, wk` in `mm`; areas in `mm2`
(`Asw / s` in `mm2/mm`, multiply by `10` for `cm2/m`); stresses and moduli in
`MPa` (`N/mm2`); forces in `kN` (`10^3 N`) and moments in `kNm` (`10^6 Nmm`).

### 6.1 Material properties (`Table 3.1`, `2.4.2.4`, `3.1.6`, `3.2.7`)

CEN recommended partial factors: `gamma_c = 1.5`, `gamma_s = 1.15`,
`alpha_cc = 1.0`, `alpha_ct = 1.0`; `fcd = alpha_cc * fck / gamma_c`,
`fyd = fyk / gamma_s`, `Es = 200000 MPa` (elastic-perfectly plastic horizontal
top branch per `3.2.7(2)b`).

Analytical expressions of `Table 3.1` (`fck` in `MPa`):

| Quantity | Expression | Domain |
|---|---|---|
| `fcm` | `fck + 8` | all `12 <= fck <= 90` |
| `fctm` | `0.30 * fck^(2/3)` (`fck <= 50`); `2.12 * ln(1 + (fcm / 10))` (`fck > 50`) | `MPa` |
| `fctk,0.05` | `0.7 * fctm` | `MPa` |
| `Ecm` | `22000 * (fcm / 10)^0.3` | `MPa` |
| `eps_c2` | `0.0020` (`fck <= 50`); `(2.0 + 0.085 * (fck - 50)^0.53) / 1000` (`fck > 50`) | `-` |
| `eps_cu2` | `0.0035` (`fck <= 50`); `(2.6 + 35 * ((90 - fck) / 100)^4) / 1000` (`fck > 50`) | `-` |
| `n_exp` | `2.0` (`fck <= 50`); `1.4 + 23.4 * ((90 - fck) / 100)^4` (`fck > 50`) | `-` |
| `lambda_sb` | `0.80` (`fck <= 50`); `0.80 - (fck - 50) / 400` (`fck > 50`) (`3.1.7(3)`) | `-` |
| `eta_sb` | `1.00` (`fck <= 50`); `1.00 - (fck - 50) / 200` (`fck > 50`) (`3.1.7(3)`) | `-` |
| `eps_c3`, `eps_cu3` | `0.00175`, `0.0035` (`fck <= 50`); `(1.75 + 0.55*(fck-50)/40)/1000`, `eps_cu2` (`fck > 50`) | `-` |

### 6.2 ULS flexure and axial compression (`6.1`, `3.1.7`)

- **Parabola-rectangle concrete stress (`3.1.7(1)`, compression `eps > 0`):**
  `sigma_c(eps) = fcd * (1 - (1 - eps / eps_c2)^n_exp)` for `0 < eps < eps_c2`,
  and `fcd` for `eps_c2 <= eps <= eps_cu2` (`0` for `eps <= 0`).
- **Pure-bending reinforcement design with rectangular stress block (`3.1.7(3)`):**
  - `fcd_eff = eta_sb * fcd`, `x_lim = xi_lim * d` (`xi_lim = 0.45` for
    `fck <= 50`, `0.35` for `fck > 50`).
  - `M_Rd,lim = fcd_eff * b * (lambda_sb * x_lim) * (d - 0.5 * lambda_sb * x_lim)`.
  - If `M_Ed <= M_Rd,lim` (singly reinforced):
    `mu = M_Ed / (b * d^2 * fcd_eff)`, lever arm
    `z = d * (0.5 + sqrt(0.25 - 0.5 * mu))`, `As1,req = M_Ed / (fyd * z)`,
    `As2,req = 0`.
  - If `M_Ed > M_Rd,lim` (doubly reinforced at `x = x_lim`):
    `eps_s2 = eps_cu3 * (1 - d2 / x_lim)`, `sigma_s2 = min(fyd, Es * eps_s2)`,
    `Delta_M = M_Ed - M_Rd,lim`, `As2,req = Delta_M / (sigma_s2 * (d - d2))`,
    `As1,req = M_Rd,lim / (fyd * (d - 0.5 * lambda_sb * x_lim)) + Delta_M / (fyd * (d - d2))`.

### 6.3 ULS shear resistance (`6.2.2` and `6.2.3`)

- **Without shear reinforcement (`6.2.2(1)`, eq. `(6.2a)/(6.2b)`):**
  - `C_Rd,c = 0.18 / gamma_c = 0.12`
  - `k = min(2.0, 1.0 + sqrt(200.0 / d))` (`d` in `mm`)
  - `rho_l = min(0.02, As1 / (bw * d))` (only anchored tension steel!)
  - `sigma_cp = min(0.2 * fcd, N_Ed / (b * h))` (`MPa`, compression positive)
  - `v_min = 0.035 * k^1.5 * sqrt(fck)`
  - `V_Rd,c = max((C_Rd,c * k * (100 * rho_l * fck)^(1/3) + k1 * sigma_cp) * bw * d, (v_min + k1 * sigma_cp) * bw * d)` (`k1 = 0.15`, divide `N` by `1000` for `kN`).
- **With vertical shear reinforcement (`alpha = 90 deg`, `6.2.3`, `1.0 <= cot_theta <= 2.5`):**
  - `z = 0.9 * d`, `fywd = fyk / gamma_s`, `alpha_cw = 1.0` (non-prestressed CEN default),
    `nu_1 = 0.6 * (1 - fck / 250)` (`eq. (6.6N)`).
  - `V_Rd,max = alpha_cw * bw * z * nu_1 * fcd / (cot_theta + 1 / cot_theta)` (`eq. (6.9)`).
  - `V_Rd,s = (Asw / s) * z * fywd * cot_theta` (`eq. (6.8)`), or required
    `Asw_over_s_req = V_Ed / (z * fywd * cot_theta)`.

### 6.4 Detailing and SLS direct crack width `wk` (`9.2`, `7.2`, `7.3.4`)

- **Minimum / maximum reinforcement:**
  - `As,min = max(0.26 * (fctm / fyk) * b * d, 0.0013 * b * d)` (`9.2.1.1(1)`);
  - `As,max = 0.04 * b * h` (`9.2.1.1(3)`);
  - `rho_w,min = 0.08 * sqrt(fck) / fyk`, `(Asw / s)_min = rho_w,min * bw` (`9.2.2(5)`).
- **Direct crack width `wk` (`7.3.4`, bonded ribbed bars):**
  - Cracked linear-elastic equilibrium (`alpha_e = Es / Ec,eff`, compression
    concrete zone `0 <= y <= x_sls`, tension concrete ignored) gives `x_sls`,
    `sigma_c` and tension steel stress `sigma_s1`.
  - Effective tension area (`7.3.2(3)`):
    `hc,ef = min(2.5 * (h - d), (h - x_sls) / 3, h / 2)`, `Ac,eff = b * hc,ef`,
    `rho_p,eff = As1 / Ac,eff`.
  - Mean strain difference (`eq. (7.9)`, `fct,eff = fctm`):
    `eps_sm - eps_cm = max(0.6 * sigma_s1 / Es, (sigma_s1 - kt * (fct,eff / rho_p,eff) * (1 + alpha_e * rho_p,eff)) / Es)`
    (`kt = 0.4` long-term, `0.6` short-term).
  - Maximum crack spacing (`eq. (7.11)`, CEN recommended `k3 = 3.4, k4 = 0.425`,
    high-bond `k1 = 0.8`, flexure/eccentric tension `k2 = 0.5`):
    `sr,max = 3.4 * c + 0.8 * k2 * 0.425 * phi_s / rho_p,eff`
    *(when bar spacing `<= 5 * (c + phi_s / 2)`; else `sr,max = 1.3 * (h - x_sls)` per `eq. (7.14)`)*.
  - `wk = sr,max * (eps_sm - eps_cm)`.

## 7. Route decisions to state

1. **`alpha_cc` value (`3.1.6(1)P`):** CEN recommends `alpha_cc = 1.0`, whereas
   several National Annexes and textbook/ECP examples use `0.85`. Default to
   `1.0`, accept `alpha_cc` explicitly for benchmark comparison, and print its
   value in every report.
2. **Concrete ULS diagram (`3.1.7(1)` parabola-rectangle vs `3.1.7(3)` rectangular
   block):** EN 1992-1-1 permits both. They agree closely for flexure-dominated
   sections (`N_Ed` low) and diverge slightly at very high axial compression
   (`x >= h`). State which model was used.
3. **Strut angle `cot(theta)` (`6.2.3(2)`):** CEN permits `1.0 <= cot(theta) <= 2.5`.
   Require `cot_theta` as an explicit input (or default to `2.5` capped by
   `V_Rd,max`, stating the chosen angle).
4. **Strength reduction `nu_1` in `V_Rd,max` (`6.2.3(3)`):** use `eq. (6.6N)`
   `nu_1 = 0.6 * (1 - fck / 250)` (noting the alternative `nu = 0.6` for `fck <= 60`
   when stirrup stress is reduced to `0.8 fyk`).

## 8. Reference data and worked example

Generated reference data in `references/` (built and tested by
`engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py`):

- `concrete_classes_table_3_1.json`: computed properties for all 14 concrete
  classes `C12/15` to `C90/105`.
- `design_parameters_cen.json`: CEN recommended partial factors, shear and
  crack-control constants, and scope limits.
- `worked_examples.json`: published ULS `M-N`, ULS flexural design, ULS shear
  (`SOFiSTiK DCE-EN6`) and SLS crack-width (`7.3.4`) comparison cases.

**Worked example (ULS + SLS beam-column check):**
1. *ULS `M-N` (European Concrete Platform Ex 6.1):* `b = 500 mm, h = 1000 mm,
   d = 950 mm, d2 = 50 mm, C30/37, fyk = 450 MPa, As1 = As2 = 5000 mm2`,
   `alpha_cc = 0.85`:
   - `N_Ed = 600 kN` -> `x = 105.0 mm`, `M_Rd = 2035.4 kNm` (published `2031 kNm`);
   - `N_Ed = 2000 kN` -> `x = 290.7 mm`, `M_Rd = 2519.1 kNm` (published `2524 kNm`);
   - `N_Ed = 5000 kN` -> `x = 662.8 mm`, `M_Rd = 2586.0 kNm` (published `2606 kNm`).
2. *ULS Shear (`SOFiSTiK DCE-EN6`, EN 1992-1-1 p. 6):* `b = 300 mm, d = 450 mm,
   C30/37, fyk = 500 MPa, V_Ed = 343.25 kN`: `z = 405 mm`,
   `Asw / s = 1.218 mm2/mm = 12.18 cm2/m` at `cot(theta) = 1.60` (`7.80 cm2/m`
   at `cot(theta) = 2.50`).
3. *SLS Crack Width (`7.3.4`, `C30/37`, `b = 500 mm, h = 1000 mm, d = 925 mm,
   d2 = 75 mm, c = 62.5 mm, phi = 25 mm, As1 = 3470 mm2, As2 = 1256.6 mm2,
   Ec,eff = 10000 MPa, N_SLS = 1000 kN, M_SLS = 1000 kNm`):*
   `x_sls = 480.5 mm`, `sigma_c = 12.97 MPa`, `sigma_s1 = 239.9 MPa`,
   `hc,ef = 173.2 mm`, `rho_p,eff = 0.0401`, `sr,max = 318.6 mm`,
   `eps_sm - eps_cm = 0.939e-3`, `wk = 0.299 mm <= 0.30 mm` (**PASS**).

## 9. Expected output structure

```text
src/<package>/
  materials.py      Table 3.1 concrete properties and steel properties
  flexure_mn.py     ULS M_Rd(N_Ed) strain-compatibility solver and As1/As2 design
  shear.py          6.2.2 VRd,c and 6.2.3 VRd,s / VRd,max / Asw_over_s
  sls_cracking.py   7.2 cracked elastic stresses, 7.3.4 wk, 9.2 detailing limits
  check.py          scope validation and RCBeamCheckResult
  report.py         status constants and Markdown report
  cli.py            CLI (--json, --report, exit codes 0 / 1 / 2)
verification/       independent reference, metadata.json, methodology.md, report
```

## 10. Failure modes and unsupported conditions

- **Omitting `(h - x) / 3` in `hc,ef = min(2.5(h - d), (h - x)/3, h/2)` (`7.3.2(3)`):**
  under compression + bending where `x` is deep, `2.5(h - d)` exceeds `(h - x)/3`,
  underpredicting `rho_p,eff` and miscomputing `sr,max` (a documented defect in
  commercial FE software!).
- **Forgetting the `k <= 2.0` cap or `rho_l <= 0.02` cap in `V_Rd,c` (`6.2.2(1)`):**
  for shallow slabs (`d < 200 mm`) or heavily reinforced beams, uncapped `k` or
  `rho_l` unconservatively inflates `V_Rd,c`.
- **Using `d` in metres instead of millimetres in `k = 1 + sqrt(200 / d)`:**
  `200` has units of `mm`! Passing `d = 0.45` gives `k = 22.1` instead of `1.67`.
- **Applying low-strength `lambda = 0.8, eta = 1.0, eps_cu2 = 0.0035` to
  high-strength concrete (`C55/67..C90/105`):** high-strength classes require
  reduced `lambda`, `eta` and `eps_cu2` from `Table 3.1`.
- **Mixing `alpha_cc = 0.85` and `1.0` silently** without stating which value
  is active.

## 11. Tests, benchmarks and acceptance criteria

- All 14 concrete classes in `references/concrete_classes_table_3_1.json` match
  within `1e-5`.
- Three-point boundary tests verify:
  - `Table 3.1` transition at `fck = 50 MPa` (`C50/60` vs `C55/67` for `lambda`,
    `eta`, `eps_cu2`);
  - `k = 1 + sqrt(200 / d) <= 2.0` cap at `d = 200 mm`;
  - `rho_l <= 0.02` and `sigma_cp <= 0.2 fcd` caps in `V_Rd,c`;
  - `cot(theta)` bounds `[1.0, 2.5]` and `V_Ed > V_Rd,max` web-crushing failure;
  - `hc,ef` governing branch switch between `2.5(h - d)` and `(h - x)/3`, and
    the `0.6 * sigma_s / Es` floor in `eq. (7.9)`.
- All published benchmarks in `references/worked_examples.json` are reproduced
  within stated tolerances.
- Engineering verification against the licensed `EN 1992-1-1:2004` standard is
  recorded before the status leaves `Draft`.

## 12. References and versioning

- `EN 1992-1-1:2004` (+AC2:2010); European Concrete Platform *Eurocode 2 Worked
  Examples* (2008); SOFiSTiK *Verification Manual* `DCE-EN2` & `DCE-EN6` (2023);
  `eurocodeapplied.com` EN 1992-1-1 verification record (2026).
- Benchmark and reference generator:
  `engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/`.
- Skill version: 1.0.0, 2026-12-27.
