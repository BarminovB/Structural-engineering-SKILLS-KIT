# Methodology: EN 1998-1:2004 Response Spectra and Lateral Force Method

## 1. Ground Types and CEN Spectrum Tables (`3.1.2`, `Tables 3.2, 3.3, 3.4`)

- Design ground acceleration on Type A ground: $a_g = \gamma_I \cdot a_{gR}$ (`3.2.1(3)`).
- Ground classes `A..E` map directly to CEN recommended $(S, T_B, T_C, T_D)$ for Type 1 ($M_s > 5.5$) and Type 2 ($M_s \le 5.5$). Classes `S1` and `S2` are rejected with `ValueError`.
- Damping correction (`eq. 3.6`): $\eta = \max(\sqrt{10 / (5 + \xi)},\; 0.55)$ with $\xi$ in percent.

## 2. Elastic and Design Spectra (`3.2.2.2`, `3.2.2.3`, `3.2.2.5`)

- Horizontal elastic spectrum $S_e(T)$ (`eqs. 3.2–3.5`) for $0 \le T \le 4.0\text{ s}$ with plateau factor `2.5` and elastic displacement spectrum $S_{De}(T) = S_e(T)(T / 2\pi)^2$ (`eq. 3.7`).
- Vertical elastic spectrum $S_{ve}(T)$ (`eqs. 3.8–3.11`) with $S = 1.0$, plateau factor `3.0` and $a_{vg}/a_g = 0.90$ (Type 1) or $0.45$ (Type 2).
- Horizontal design spectrum $S_d(T)$ (`eqs. 3.13–3.16`): starts at $S_d(0) = \frac{2}{3} a_g S$, plateaus at $a_g S \cdot (2.5 / q)$ on $[T_B, T_C]$, and enforces the lower bound $\beta a_g$ ($\beta = 0.20$) on $T > T_C$.

## 3. Fundamental Period and Lateral Force Method (`4.3.3.2`)

- Empirical estimate (`eq. 4.6`, $H \le 40\text{ m}$): $T_1 = C_t H^{3/4}$.
- Rayleigh approximation (`eq. 4.9`): $T_1 = 2\pi \sqrt{\sum m_i s_i^2 / (g \sum m_i s_i)}$, where $s_i$ are lateral static deflections under $F_i = m_i g$ (computed using `structural-frame-analysis-3d`).
- Eligibility (`4.3.3.2.1(2)`): requires elevation regularity and $T_1 \le \min(4 T_C, 2.0\text{ s})$.
- Correction factor (`4.3.3.2.2(1)`): $\lambda = 0.85$ if $T_1 \le 2 T_C$ and number of storeys $n > 2$; otherwise $\lambda = 1.0$.
- Base shear (`eq. 4.5`): $F_b = S_d(T_1) m_{\text{total}} \lambda$, distributed across storeys via `eq. (4.10)` (mode/Rayleigh shape $s_i$) or `eq. (4.11)` (linear height $z_i$).

## 4. Non-Structural Elements (`4.3.5.2`)

- `eq. (4.25)`: $S_a = \max(\alpha S [3(1 + z/H)/(1 + (1 - T_a/T_1)^2) - 0.5],\; \alpha S)$ with $\alpha = a_g / g$.
- `eq. (4.24)`: $F_a = S_a W_a \gamma_a / q_a$.
