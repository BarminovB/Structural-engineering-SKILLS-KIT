# Methodology — EN 1992-1-1:2004 reinforced concrete rectangular section checks

## 1. Design basis

- Standard: `EN 1992-1-1:2004` (+AC2:2010), CEN recommended values:
  `gamma_c = 1.5`, `gamma_s = 1.15`, `alpha_cc = 1.0` (with explicit `alpha_cc`
  input when comparing with `0.85` literature examples), `Es = 200000 MPa`
  (horizontal plastic branch `3.2.7(2)b`).

## 2. Calculation models and route decisions

1. **Concrete properties (`Table 3.1`):** analytical expressions for `fcm, fctm,
   fctk,0.05, Ecm, eps_c2, eps_cu2, n_exp` and rectangular stress-block factors
   `lambda_sb, eta_sb, eps_c3, eps_cu3`, capturing the high-strength transition
   above `fck = 50 MPa`.
2. **ULS `M_Rd(N_Ed)` (`3.1.7(1)`, `6.1`):** plane-section strain compatibility
   using Figure 3.5 strain pivots (`Pivot B` top strain `eps_cu2` for `x <= h`,
   `Pivot C` at depth `(1 - eps_c2 / eps_cu2) * h` for `x > h`) integrated over
   `400` fibres, solving `Fc(x) + Fs2(x) + Fs1(x) = N_Ed` by bisection.
3. **ULS pure-bending design (`3.1.7(3)`):** rectangular stress block with
   ductility limit `xi_lim = 0.45` (`fck <= 50`) or `0.35` (`fck > 50`).
4. **ULS shear (`6.2.2`, `6.2.3`):** `V_Rd,c` with `C_Rd,c = 0.18 / gamma_c`,
   `k <= 2.0`, `rho_l <= 0.02`, `sigma_cp <= 0.2 fcd`; variable-angle truss for
   vertical stirrups (`1.0 <= cot_theta <= 2.5`, `z = 0.9 d`,
   `nu_1 = 0.6 * (1 - fck / 250)`).
5. **SLS cracked elastic stresses and direct crack width (`7.2`, `7.3.4`):**
   linear-elastic cracked concrete in compression (`alpha_e = Es / Ec,eff`),
   `hc,ef = min(2.5(h - d), (h - x)/3, h/2)` (`7.3.2(3)`), `eq. (7.9)` mean
   strain difference and `eq. (7.11)` `sr,max` (`k3 = 3.4, k4 = 0.425`).
