# Methodology: 3D Linear Elastic Frame/Truss FEM Analysis and Rayleigh Period

## 1. Local Coordinate System and Sign Convention

For a straight member from node $i$ to node $j$ of length $L = \|\mathbf{x}_j - \mathbf{x}_i\| > 0$:

- Local $\mathbf{e}_x = (\mathbf{x}_j - \mathbf{x}_i) / L$.
- Local $\mathbf{e}_z$ is the unit projection of reference vector $\mathbf{z}_{\text{ref}}$ orthogonal to $\mathbf{e}_x$. Default $\mathbf{z}_{\text{ref}} = (0, 0, 1)$ for non-vertical members and $(1, 0, 0)$ for vertical members ($|\mathbf{e}_x \cdot \mathbf{E}_Z| > 1 - 10^{-9}$).
- Local $\mathbf{e}_y = \mathbf{e}_z \times \mathbf{e}_x$ completes a right-handed triad.

This orientation matches Eurocode 3 (`EN 1993-1-1` §1.7) cross-section axes directly:
- Bending in the local $x\text{-}z$ plane (`uz`, rotation `ry = -duz/dx`) uses major-axis inertia $I_y$.
- Bending in the local $x\text{-}y$ plane (`uy`, rotation `rz = +duy/dx`) uses minor-axis inertia $I_z$.
- Torsion about local $x$ (`rx`) uses St. Venant torsional constant $J = I_t$.

## 2. Element Matrices, Distributed Loads and End Releases

- **Frame element (12-DOF):** uncoupled axial ($EA/L$), St. Venant torsion ($GJ/L$) and Euler-Bernoulli cubic Hermitian flexure in $x\text{-}z$ ($EI_y$) and $x\text{-}y$ ($EI_z$).
- **Truss element:** axial stiffness $EA/L$ only along local $x$; uncoupled rotational DOFs are automatically detected as inactive when no frame member frames into a node.
- **Uniform distributed loads:** work-equivalent fixed-end nodal force vector $\mathbf{f}_e$ in local coordinates (projected from global via $\mathbf{R}$ if specified globally).
- **Moment/torsion releases:** exact static condensation of released local rotational DOFs on both $\mathbf{k}_e$ and $\mathbf{f}_e$:
  $$\mathbf{k}_c = \mathbf{k}_{aa} - \mathbf{k}_{ar}\mathbf{k}_{rr}^{-1}\mathbf{k}_{ra}, \qquad \mathbf{f}_c = \mathbf{f}_a - \mathbf{k}_{ar}\mathbf{k}_{rr}^{-1}\mathbf{f}_r.$$

## 3. Static Solution, Equilibrium and Stability Guard

- Active DOFs are solved by Cholesky factorisation $\mathbf{K}_{aa} = \mathbf{L}\mathbf{L}^T$. A non-positive pivot ($s \le 10^{-13} \max_i |K_{ii}|$) raises `ValueError` (mechanism or insufficient support restraint).
- Support reactions are recovered from $\mathbf{R} = \mathbf{K}\mathbf{U} - \mathbf{F}$ on restrained DOFs, and global 6-component force/moment equilibrium residuals about the origin are reported for every run.

## 4. Modal Eigenvalues and Rayleigh Fundamental Period

- **Modal analysis:** generalized symmetric eigenproblem $\mathbf{K}_{aa}\boldsymbol{\phi} = \omega^2 \mathbf{M}_{aa}\boldsymbol{\phi}$ transformed via $\mathbf{L}^{-1}\mathbf{M}_{aa}\mathbf{L}^{-T}\mathbf{y} = \mu \mathbf{y}$ ($\mu = 1/\omega^2$) and solved by cyclic Jacobi rotations. Supports both consistent 12-DOF Euler-Bernoulli mass matrices and lumped translational masses.
- **Modal participation and effective mass:** computed against the full rigid-body influence vector $\mathbf{r}_d$ across all nodes (including restrained boundary nodes so boundary consistent-mass terms are preserved):
  $$\Gamma_{n,d} = \frac{\boldsymbol{\phi}_n^T \mathbf{M} \mathbf{r}_d}{\boldsymbol{\phi}_n^T \mathbf{M} \boldsymbol{\phi}_n}, \qquad M_{\text{eff},n,d} = \frac{(\boldsymbol{\phi}_n^T \mathbf{M} \mathbf{r}_d)^2}{\boldsymbol{\phi}_n^T \mathbf{M} \boldsymbol{\phi}_n}.$$
- **Rayleigh's method (`EN 1998-1` §4.3.3.2.2(3), eq. 4.9):** applies static lateral forces $F_k = m_k g$ along the chosen global axis (`X`, `Y`, or `Z`) to compute static displacements $s_k$, yielding
  $$T_{\text{Rayleigh}} = 2\pi \sqrt{\frac{\sum_k m_k s_k^2}{\sum_k F_k s_k}}.$$
  By Rayleigh's theorem, $\omega_{\text{Rayleigh}} \ge \omega_1$ and therefore $T_{\text{Rayleigh}} \le T_1$ for the corresponding lumped-mass model.
