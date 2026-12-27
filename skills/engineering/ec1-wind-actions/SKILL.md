---
name: ec1-wind-actions
description: Use when implementing or reviewing wind velocity, peak velocity pressure qp(z) and wind pressures on vertical walls of rectangular buildings to EN 1991-1-4:2005+A1:2010 using CEN recommended values. Covers terrain categories 0 to IV, reference height strips, Table 7.1 external pressure coefficients, area interpolation and internal pressure envelopes.
---

# EC1 Wind Actions

## 1. Purpose and scope

Implement or review wind action calculations to `EN 1991-1-4:2005+A1:2010`
(first-generation Eurocode 1, Part 1-4), using CEN recommended values and no
country-specific National Annex overrides.

In scope:

- basic wind velocity `vb` (`4.2`) and basic velocity pressure `qb` (`4.5`);
- terrain roughness (`4.3.2`, Table 4.1 categories `0, I, II, III, IV`), mean
  wind velocity `vm(z)` (`4.3.1`), turbulence intensity `Iv(z)` (`4.4`),
  exposure factor `ce(z)` and peak velocity pressure `qp(z)` (`4.5`) for
  heights `0 < z <= 200 m` with flat-terrain default `co(z) = 1.0` (or an
  explicitly supplied `co(z) >= 1.0`);
- reference height `ze` elevation strips (`7.2.2(1)`, Figure 7.4) and side-wall
  plan zones `A, B, C, D, E` (`7.2.2(2)`, Figure 7.5 and Table 7.1) for
  vertical walls of rectangular-plan buildings with `h / d <= 5.0`;
- logarithmic loaded-area interpolation between `cpe,1` (`A <= 1 m2`) and
  `cpe,10` (`A >= 10 m2`) (`7.2.1`, Figure 7.2);
- internal pressure coefficient `cpi` envelope (`-0.3` and `+0.2` when
  openings/permeability `mu` are not evaluated, or dominant-face `cpi` to
  `7.2.9`) and surface pressures `we`, `wi` and net pressure `wnet = we - wi`
  (`5.2`) for quasi-static structures where `cs * cd = 1.0` (`6.2(1)`).

Out of scope:

- national wind maps for `vb,0`, altitude corrections and country-specific
  National Annex procedures or `cpe` tables;
- heights `z > 200 m`, complex terrain transitions (`Annex A.2`), analytical
  hill/escarpment orography calculation (`Annex A.3`, unless `co(z)` is
  supplied directly), and closely spaced building interference (`4.3.4`);
- dynamic structural factor calculation `cs * cd != 1.0` (`Section 6` and
  `Annex B/C`), vortex shedding, aeroelastic instabilities (`Annex E`), roof
  pressure tables (`7.2.3–7.2.7`), canopies, free-standing walls, lattice
  towers, bridges and circular cylinders;
- second-generation EN 1991-1-4 drafts.

## 2. When to use and when not to use

Use when calculating `qp(z)` velocity-pressure profiles across terrain
categories `0..IV` or wind pressures on vertical walls/cladding/frames of
rectangular buildings (`h / d <= 5`, `h <= 200 m`, `cs * cd = 1.0`).

Do not use:

- for flexible, slender or tall buildings (`h >= 15 m` without a verified
  `cs * cd` value, or structures susceptible to dynamic response);
- for `h / d > 5` (force coefficients of `7.6–7.10` govern instead of
  `Table 7.1`);
- for a specific country's National Annex without first recording the National
  Annex parameters and re-verifying.

## 3. Required inputs

- Fundamental basic wind velocity `vb,0` in `m/s` (or direct `vb` in `m/s`),
  directional factor `c_dir` (default `1.0`) and season factor `c_season`
  (default `1.0`).
- Terrain category: `"0"`, `"I"`, `"II"`, `"III"` or `"IV"` (`Table 4.1`).
- Height `z` above ground in `m` (`0 < z <= 200 m`), and optional orography
  factor `co` (`>= 1.0`, default `1.0`).
- For rectangular building walls (`7.2.2`):
  - building height `h` in `m` (`0 < h <= 200 m`);
  - along-wind plan depth `d` in `m` (`> 0`, with `h / d <= 5.0`);
  - cross-wind plan width `b` in `m` (`> 0`);
  - loaded area `A_ref` in `m2` (`> 0`; default `10.0 m2` for primary structural
    framing, `1.0 m2` for local cladding/fixings);
  - internal pressure mode: `"envelope"` (`cpi` checked at both `-0.3` and
    `+0.2`), `"custom"` (supplied `(cpi_min, cpi_max)`), or `"dominant_face"`
    (opening ratio `Ao_dom / Ao_rest >= 2.0` and `cpe_dom`).

## 4. Applicable standards and sources

- `EN 1991-1-4:2005+A1:2010`, clauses `4.2`, `4.3.1`, `4.3.2` (Table 4.1),
  `4.4`, `4.5`, `5.2`, `6.2(1)`, `7.2.1` (Figure 7.2), `7.2.2` (Figures 7.4,
  7.5 and Table 7.1) and `7.2.9`. The licensed standard is the normative
  authority and must be consulted before any result leaves `Draft`.
- Secondary sources used for corroboration and independent benchmark comparison
  (link-and-cite, recorded with rights status, no protected text or figures
  reproduced):
  - European Commission Joint Research Centre (JRC) Eurocodes workshop worked
    example `SX016a-EN-EU` (*Determination of loads on a building envelope*);
  - `eurocodeapplied.com` EN 1991-1-4 NDP reference and verification manual
    (2026, pp. 2–7), including the 11-height `qp(z)` profile comparison.

## 5. Workflow

1. **Validate inputs and scope.** Reject `vb,0 <= 0`, `c_dir <= 0`,
   `c_season <= 0`, unknown terrain category, `z <= 0` or `z > 200 m`,
   `co < 1.0`, `A_ref <= 0`, and for building walls `h / d > 5.0` or
   non-positive `h, b, d` with `ValueError`.
2. **Compute basic velocity and peak velocity pressure `qp(z)`.** Implement
   Section 6.1 and check all five terrain categories against
   `references/terrain_and_wall_tables.json` and `references/worked_examples.json`.
3. **Partition windward wall reference heights `ze` (`7.2.2(1)`).** Split
   building height `h` against cross-wind width `b` into one, two or multiple
   reference-height strips (Section 6.2).
4. **Determine side-wall plan zone widths (`A, B, C`) and `Table 7.1`
   coefficients.** Compute `e = min(b, 2 * h)`, assign active side-wall zones,
   interpolate `cpe,10` and `cpe,1` linearly in `h / d` over `[0.25, 1.0, 5.0]`
   (clamping `h / d < 0.25` to the `0.25` row), then interpolate in `log10(A_ref)`
   for `1.0 < A_ref < 10.0 m2`.
5. **Compute internal and net surface pressures (`5.2`, `7.2.9`).** Evaluate
   `we = qp(ze) * cpe`, `wi = qp(zi) * cpi`, and `wnet = cs_cd * we - wi` for
   both `cpi` bounds so both maximum inward pressure and maximum outward
   suction are reported per zone.
6. **Report and verify.** Output all intermediate factors (`kr, cr, vm, Iv, qb,
   qp`), active zone geometries, `cpe`, `cpi`, `we`, `wnet`, active route
   decisions and limitations, with `Draft - Engineering Verification Pending` at
   the top.

## 6. Equations, units and assumptions

Units: lengths and heights in `m`, areas in `m2`, velocities in `m/s`, air
density `rho` in `kg/m3`, pressures in `Pa` (`N/m2`) and `kPa` (`kN/m2`,
`1 kPa = 1000 Pa`). Sign convention for pressures and coefficients: **positive**
acts *towards* the surface (pressure), **negative** acts *away from* the
surface (suction). Net pressure on an envelope element: `wnet = we - wi`
(positive = net inward push into the building; negative = net outward suction).

CEN recommended constants: `rho = 1.25 kg/m3`, `kI = 1.0`, `z0,II = 0.05 m`,
`z_max = 200.0 m`, `c_dir = 1.0`, `c_season = 1.0`, `co = 1.0`, `cs_cd = 1.0`.

### 6.1 Wind velocity and peak velocity pressure (`4.2 – 4.5`)

Terrain parameters (`Table 4.1`):

| Terrain category | `z0` (`m`) | `z_min` (`m`) |
|---|---:|---:|
| `0` (open sea / coastal) | `0.003` | `1.0` |
| `I` (lakes / flat country without obstacles) | `0.01` | `1.0` |
| `II` (low vegetation, isolated obstacles) | `0.05` | `2.0` |
| `III` (regular vegetation or buildings / suburban) | `0.3` | `5.0` |
| `IV` (>= 15 % surface covered with buildings > 15 m) | `1.0` | `10.0` |

Equations (`0 < z <= 200 m`, `z_eff = max(z, z_min)`):

| Quantity | Expression | Clause / Eq. |
|---|---|---|
| `vb` | `c_dir * c_season * vb_0` | `4.2(2)`, `(4.1)` |
| `qb` | `0.5 * rho * vb^2` | `4.5(1)`, `(4.10)` |
| `kr` | `0.19 * (z0 / z0_II)^0.07` | `4.3.2(1)`, `(4.5)` |
| `cr(z)` | `kr * ln(z_eff / z0)` | `4.3.2(1)`, `(4.4)` |
| `vm(z)` | `cr(z) * co(z) * vb` | `4.3.1(1)`, `(4.3)` |
| `Iv(z)` | `kI / (co(z) * ln(z_eff / z0))` | `4.4(1)`, `(4.7)` |
| `qp(z)` | `(1 + 7 * Iv(z)) * 0.5 * rho * vm(z)^2` | `4.5(1)`, `(4.8)` |
| `ce(z)` | `qp(z) / qb` | `4.5(2)`, `(4.9)` |

### 6.2 Reference heights `ze` and wall plan zones (`7.2.2`)

**Reference height `ze` on windward wall `D` (`Figure 7.4`):**

- If `h <= b`: one strip `[0, h]` with `ze = h`.
- If `b < h <= 2 * b`: lower strip `[0, b]` with `ze = b`; upper strip `[b, h]`
  with `ze = h`.
- If `h > 2 * b`: lower strip `[0, b]` with `ze = b`; upper strip `[h - b, h]`
  with `ze = h`; intermediate region `[b, h - b]` divided into horizontal strips
  (for example of height `<= b`) each evaluated at its own top height `ze = z_top`.
- Leeward wall (`E`) and side walls (`A, B, C`): see Route Decision 1 (default
  conservative route: `ze = h`).

**Side-wall zone widths along depth `d` (`Figure 7.5`, `e = min(b, 2 * h)`):**

- If `e < d`: Zone `A` length `e / 5`, Zone `B` length `4 * e / 5`, Zone `C`
  length `d - e`.
- If `d <= e < 5 * d`: Zone `A` length `e / 5`, Zone `B` length `d - e / 5`
  (no Zone `C`).
- If `e >= 5 * d`: Zone `A` length `d` (entire side wall is Zone `A`).

### 6.3 External pressure coefficients (`Table 7.1` & `Figure 7.2`)

Recommended values of `cpe,10` and `cpe,1` for vertical walls of rectangular
plan buildings (`Table 7.1`):

| `h / d` | Zone `A` (`cpe,10` / `cpe,1`) | Zone `B` (`cpe,10` / `cpe,1`) | Zone `C` (`cpe,10` / `cpe,1`) | Zone `D` (`cpe,10` / `cpe,1`) | Zone `E` (`cpe,10` / `cpe,1`) |
|---:|---:|---:|---:|---:|---:|
| `5.0` | `-1.2` / `-1.4` | `-0.8` / `-1.1` | `-0.5` / `-0.5` | `+0.8` / `+1.0` | `-0.7` / `-0.7` |
| `1.0` | `-1.2` / `-1.4` | `-0.8` / `-1.1` | `-0.5` / `-0.5` | `+0.8` / `+1.0` | `-0.5` / `-0.5` |
| `<= 0.25` | `-1.2` / `-1.4` | `-0.8` / `-1.1` | `-0.5` / `-0.5` | `+0.7` / `+1.0` | `-0.3` / `-0.3` |

- **Interpolation in `h / d`:** linear interpolation for `0.25 < h / d < 1.0`
  and for `1.0 < h / d < 5.0`. For `h / d <= 0.25`, use the `0.25` row. For
  `h / d > 5.0`, reject as out of scope (`Table 7.1` does not apply).
- **Interpolation in loaded area `A_ref` (`Figure 7.2`):**
  - `A_ref <= 1.0 m2`: `cpe = cpe,1`
  - `A_ref >= 10.0 m2`: `cpe = cpe,10`
  - `1.0 < A_ref < 10.0 m2`: `cpe = cpe,1 - (cpe,1 - cpe,10) * log10(A_ref)`

### 6.4 Internal and net wind pressures (`7.2.9` & `5.2`)

- **Internal pressure coefficient `cpi` (`7.2.9(6)` Note 2):** where there is
  no dominant face and opening distribution `mu` is not evaluated, consider the
  more onerous of `cpi = +0.2` and `cpi = -0.3`.
- **Dominant face (`7.2.9(4)–(5)`):** when one face has opening area `Ao_dom`
  at least twice the openings in the remaining faces (`r_open = Ao_dom / Ao_rest >= 2.0`):
  - `r_open == 2.0`: `cpi = 0.75 * cpe_dom`
  - `r_open >= 3.0`: `cpi = 0.90 * cpe_dom`
  - `2.0 < r_open < 3.0`: linear interpolation `cpi = (0.75 + 0.15 * (r_open - 2.0)) * cpe_dom`.
- **Surface pressures (`5.2`, with `cs * cd = 1.0` and `zi = ze`):**
  - `we = qp(ze) * cpe`
  - `wi = qp(zi) * cpi`
  - `wnet = we - wi`

*(Note Table 7.1 lack-of-correlation footnote: for the overall horizontal force
on the whole building from windward wall `D` + leeward wall `E` simultaneously,
EN 1991-1-4 `7.2.2(3)` allows multiplying the combined `D + E` force by a
factor between `0.85` (at `h/d >= 5`) and `1.0` (at `h/d <= 1`). Do not apply
that reduction to individual wall or cladding pressures; state Route Decision 3.)*

## 7. Route decisions to state

1. **Reference height `ze` for leeward (`E`) and side (`A, B, C`) walls and
   `zi` for internal pressure:** `EN 1991-1-4 7.2.2(1)` leaves leeward/side
   reference height rules open to the National Annex; taking `ze = h` (building
   top) and `zi = ze` is standard and conservative. State this choice.
2. **Internal pressure `cpi` when `mu` is not known (`7.2.9(6)`):** evaluate
   both `cpi = +0.2` and `cpi = -0.3` and report the governing positive and
   negative `wnet` envelope for each zone (note that some worked examples, such
   as JRC `SX016a-EN-EU`, evaluate `+0.2` and `0.0` for specific opening cases —
   support explicit `(cpi_min, cpi_max)` input when comparing with such cases).
3. **Lack-of-correlation factor (`7.2.2(3)`):** report full local/zone pressures
   unreduced (`1.0`); report the `0.85..1.0` correlation factor separately only
   when computing total global building base shear.

## 8. Reference data and worked example

The folder `references/` next to this file holds generated data (built and
tested by
`engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py`):

- `terrain_and_wall_tables.json`: Table 4.1 terrain parameters, computed `kr`
  factors, and Table 7.1 wall `cpe,10` / `cpe,1` tables and interpolation rules.
- `qp_profiles.json`: computed `qp(z)` profiles (`z = 1..200 m`) across all five
  terrain categories for `vb = 26.0 m/s` and `30.0 m/s`.
- `worked_examples.json`: published verification cases (JRC `SX016a-EN-EU` at
  `z = 7.3 m` including Zones `D` and `E`, SESK `z = 15 m` Category `III`
  benchmark, and the 11-point height profile `0.01..50 m`).

**Worked example (JRC `SX016a-EN-EU` industrial hall envelope):**
`vb,0 = 26.0 m/s` (`c_dir = c_season = 1.0`), Terrain Category `II`
(`z0 = 0.05 m`, `z_min = 2.0 m`), building height `h = 7.3 m`, depth `d = 30.0 m`,
width `b = 12.0 m` (`h / d = 0.243 <= 0.25`, `h <= b -> ze = 7.3 m`), `A_ref >= 10 m2`.

| Step | Quantity | Computed value | Published (`JRC SX016a`) |
|---|---|---:|---:|
| 1 | `vb`, `qb` | `26.0 m/s`, `0.4225 kPa` | `26 m/s`, `0.4225 kPa` |
| 2 | `kr`, `cr(7.3)`, `vm(7.3)` | `0.1900`, `0.9467`, `24.61 m/s` | `0.19`, `0.947`, `24.6 m/s` |
| 2 | `Iv(7.3)`, `qp(7.3)` | `0.2007`, `0.9109 kPa` (`910.9 Pa`) | `0.201`, `0.911 kPa` |
| 3 | `e = min(12.0, 14.6)` | `12.0 m < d = 30.0 m` -> Zones `A (2.4 m)`, `B (9.6 m)`, `C (18.0 m)` | Zones `A, B, C` |
| 4 | `cpe,10` (`h/d <= 0.25`) | `D: +0.70`, `E: -0.30`, `A: -1.20`, `B: -0.80`, `C: -0.50` | `D: +0.7`, `E: -0.3` |
| 5 | `we` (`D` / `E`) | `+0.6376 kPa` / `-0.2733 kPa` | `+0.6375 kPa` (`4.59/7.20`) |
| 6 | `wnet` on `E` with `cpi = +0.2` | `-0.4555 kPa` (`(-0.3 - 0.2) * 0.9109`) | `-0.4556 kPa` (`-3.28/7.20`) |

## 9. Expected output structure

```text
src/<package>/
  terrain.py        Table 4.1 terrain categories, kr, cr, vm, Iv, qb, qp
  walls.py          ze strips, side-wall plan zones, Table 7.1 & area interpolation, cpi, wnet
  check.py          scope validation and structured WindCheckResult
  report.py         status constants and Markdown report
  cli.py            CLI (--json, --report, exit codes 0 / 2)
verification/       independent reference, metadata.json, methodology.md, report
```

## 10. Failure modes and unsupported conditions

- **Not clamping `z < z_min` to `z_min`:** evaluating `ln(z / z0)` at `z = 0.5 m`
  produces negative velocities or `ZeroDivisionError` at `z = z0` instead of the
  constant plateau `qp(z_min)`.
- **Using `log10` instead of natural `ln` in `cr(z)` and `Iv(z)`** (or natural
  `ln` instead of `log10` in the Figure 7.2 `1..10 m2` area interpolation!).
- **Extrapolating `Table 7.1` below `h / d = 0.25` or above `h / d = 5.0`:**
  `h / d < 0.25` must clamp to the `0.25` row, and `h / d > 5.0` must raise
  `ValueError`.
- **Sign error in `wnet = we - wi`:** positive internal pressure `wi > 0` pushes
  *outward* on the interior face and therefore **adds** to external suction
  (`we = -0.3, wi = +0.2 -> wnet = -0.5`, stronger outward suction, NOT `-0.1`!).
- **Silently assuming `cs * cd = 1.0` for tall flexible structures** without
  stating the `6.2(1)` applicability limit in the report limitations.

## 11. Tests, benchmarks and acceptance criteria

- `kr, cr, vm, Iv, qb, qp` match `references/qp_profiles.json` within `1e-5`
  across all five terrain categories (`0, I, II, III, IV`).
- Three-point boundary tests verify:
  - `z = z_min` clamping for every terrain category (`z < z_min`, `z == z_min`,
    `z > z_min`) and rejection at `z > 200 m`;
  - `ze` strip splits at `h = b` and `h = 2 * b`;
  - side-wall zone transitions at `e = d` and `e = 5 * d`;
  - `Table 7.1` `h / d` breakpoints (`0.25`, `1.0`, `5.0`, and rejection above
    `5.0`);
  - `A_ref` interpolation endpoints at `1.0 m2`, `3.1623 m2` (`10^0.5`, exact
    midpoint!) and `10.0 m2`.
- All benchmark cases in `references/worked_examples.json` (JRC `SX016a-EN-EU`,
  SESK `z = 15 m` Category `III`, and the 11-height profile) are reproduced
  within stated tolerances.
- Engineering verification against the licensed `EN 1991-1-4:2005+A1:2010` text
  is recorded before the status leaves `Draft`.

## 12. References and versioning

- `EN 1991-1-4:2005+A1:2010`; JRC worked example `SX016a-EN-EU`;
  `eurocodeapplied.com` EN 1991-1-4 verification record (2026).
- Benchmark packages:
  - `engineering-library/benchmarks/en1991-1-4/peak-velocity-pressure-terrain-iii/`
  - `engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/`
    (generates and tests `references/`).
- Skill version: 1.0.0, 2026-12-27.
