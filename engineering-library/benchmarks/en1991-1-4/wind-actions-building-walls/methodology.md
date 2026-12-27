# Methodology — EN 1991-1-4:2005+A1:2010 wind velocity pressure and rectangular building walls

## 1. Design basis

- Standard: `EN 1991-1-4:2005+A1:2010` (first generation), CEN recommended values:
  `rho = 1.25 kg/m3`, `kI = 1.0`, `z0,II = 0.05 m`, `co = 1.0` (flat terrain
  default), `cs * cd = 1.0` (`6.2(1)`).
- Terrain categories `0, I, II, III, IV` (`Table 4.1`), height range
  `0 < z <= 200 m` with lower plateau `z_eff = max(z, z_min)`.

## 2. Equations

1. **Velocity and peak velocity pressure (`4.2–4.5`):**
   - `vb = c_dir * c_season * vb,0`, `qb = 0.5 * rho * vb^2`
   - `kr = 0.19 * (z0 / z0,II)^0.07`
   - `cr(z) = kr * ln(z_eff / z0)`, `vm(z) = cr(z) * co * vb`
   - `Iv(z) = kI / (co * ln(z_eff / z0))`
   - `qp(z) = [1 + 7 * Iv(z)] * 0.5 * rho * vm(z)^2`
2. **Building wall geometry and pressure coefficients (`7.2.1, 7.2.2`):**
   - Windward wall `D` reference height strips follow `Figure 7.4` (`h <= b`,
     `b < h <= 2b`, `h > 2b`). Route decision 1: leeward (`E`) and side walls
     (`A, B, C`) use `ze = h`, and internal pressure uses `zi = ze`.
   - Side-wall zone lengths along depth `d` follow `Figure 7.5` using
     `e = min(b, 2h)`.
   - `Table 7.1` values of `cpe,10` and `cpe,1` are clamped below `h/d = 0.25`,
     interpolated linearly on `[0.25, 1.0]` and `[1.0, 5.0]`, and rejected above
     `h/d = 5.0`.
   - Loaded-area interpolation (`Figure 7.2`): for `1 < A < 10 m2`,
     `cpe = cpe,1 - (cpe,1 - cpe,10) * log10(A)`.
3. **Internal and net pressures (`7.2.9, 5.2`):**
   - Route decision 2: default envelope evaluates `cpi = -0.3` and `cpi = +0.2`
     (or dominant-face `cpi` to `7.2.9(4)-(5)`).
   - `we = qp(ze) * cpe`, `wi = qp(zi) * cpi`, `wnet = we - wi`.
   - Route decision 3: individual wall pressures do not apply the `0.85..1.0`
     overall-building `D + E` correlation factor of `7.2.2(3)`.
