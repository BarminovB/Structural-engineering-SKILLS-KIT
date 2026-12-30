# Methodology: Single-Span Steel Portal Frame Hangar

1. **Geometry:** symmetric 5-node portal (`BL`, `EL`, `A`, `ER`, `BR`) in the global `X-Z` plane with span $L$, eaves height $h_e$, pitch $\alpha \in [5^\circ, 30^\circ]$, apex height $h_a = h_e + (L/2)\tan\alpha$.
2. **Actions:** roof permanent load + member self-weight; snow load (`EN 1991-1-3` $\mu_1 = 0.8$); wind peak velocity pressure $q_p(h_a)$ and wall zones `D/E` (`EN 1991-1-4`); seismic base shear (`EN 1998-1`, 1 storey $\implies \lambda = 1.0$) using the Rayleigh fundamental period $T_1$ from `structural-frame-analysis-3d`.
3. **Combinations (`EN 1990` CEN recommended):** `ULS_GRAV`, `ULS_GRAV_WIND`, `ULS_WIND_DOM`, `ULS_UPLIFT`, `ULS_SEISMIC`, `SLS_GRAV` ($\delta_{\text{apex}} \le L/200$), `SLS_WIND` ($\delta_{\text{eaves}} \le h_e/150$).
4. **Member checks:** peak $(N_{Ed}, M_{y,Ed}, V_{Ed})$ checked with `EN 1993-1-1` §6.3.1–6.3.3 + Annex B (`ec3-member-stability`).
