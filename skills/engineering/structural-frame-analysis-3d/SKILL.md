---
name: structural-frame-analysis-3d
description: Use when implementing or verifying linear elastic 3D space-frame and space-truss finite element analysis, member end-releases, modal eigenfrequencies or Rayleigh fundamental period estimation in pure standard-library Python. Covers 12-DOF Euler-Bernoulli beams, 3D trusses, distributed loads, equilibrium checks, modal participation and EN 1998-1 Rayleigh period approximation.
---

# 3D Structural Frame and Truss FEM Analysis

## 1. Purpose and scope

Specify a compact, transparent, standard-library-only 3D linear elastic finite
element analysis (FEM) solver for spatial frames and trusses (SESK Decision
D-020). The solver supplies internal forces (`N, Vy, Vz, Tx, My, Mz`), nodal
displacements, support reactions, modal eigenfrequencies and the Rayleigh
fundamental period $T_1$ required by `ec8-seismic-actions-and-lateral-force` and
typical-structure applications (portal frames, pipe racks, pipe bridges and
stair towers).

In scope:
- 3D spatial frame elements (12-DOF Euler-Bernoulli flexure about local `y` and
  `z`, axial deformation and St. Venant uniform torsion).
- 3D space-truss elements (axial stiffness only, auto-eliminating uncoupled
  rotational DOFs).
- Uniformly distributed member loads (local or global) and nodal point loads.
- Rotational end-releases (`rx`, `ry`, `rz`) via exact static condensation on
  both the element stiffness matrix and equivalent nodal load vector.
- Consistent and lumped mass modal eigenvalue analysis (symmetric Jacobi
  eigensolver) with modal participation factors $\Gamma_n$ and effective modal
  masses $M_{\text{eff},n}$.
- Rayleigh's quotient fundamental period $T_1$ (`EN 1998-1` §4.3.3.2.2(3),
  eq. `4.9`).
- Sway sensitivity check $\theta = P d_r / (V h)$ and $\alpha_{cr} = 1/\theta$
  (`EN 1993-1-1 §5.2.1` / `EN 1998-1 §4.4.2.2`) with amplification $1/(1-\theta)$.
- Multi-mode response spectrum combination (`SRSS` and Der Kiureghian `CQC`,
  `EN 1998-1 §4.3.3.3.2`).

Out of scope (must raise `ValueError` or be rejected explicitly):
- Timoshenko shear deformation; warping torsion (`7-DOF` thin-walled beams).
- Geometric nonlinearity (`P-Delta` / second-order effects) and material
  plasticity.
- Tension-only cables, contact/gap springs, shells or continuum solid elements.
- Large sparse meshes exceeding ~300 active DOFs (dense $O(n^3)$ Cholesky and
  Jacobi solvers are intended for compact structural models).

## 2. When to use and when not to use

Use when:
- computing member internal forces and displacements of 2D/3D steel or concrete
  frames, braced towers, trusses, pipe racks or portal frames without third-party
  FEA dependencies;
- computing fundamental period $T_1$ via Rayleigh's method or exact modal
  eigenvalues for `EN 1998-1` seismic design.

Do not use:
- for slender frames where second-order sensitivity $\theta > 0.10$ (`EN 1998-1`
  §4.4.2.2) or $\alpha_{cr} < 10$ (`EN 1993-1-1` §5.2.1) requires geometric
  nonlinearity without an explicit amplification/second-order extension;
- for open thin-walled members dominated by restrained warping torsion.

## 3. Required inputs

- `nodes`: mapping `{node_id: [X, Y, Z]}` in consistent length units.
- `members`: list of member dictionaries with `id`, `i`, `j`, `type` (`"frame"`
  or `"truss"`), positive finite `E`, `A`, and for frame members `G`, `Iy`,
  `Iz`, `J`, optional `z_ref`, `releases`, `loads`, `mass_per_length`.
- `supports`: mapping `{node_id: [dof_names...]}` from `("ux","uy","uz","rx","ry","rz")`.
- `nodal_loads`: optional `{node_id: [Fx, Fy, Fz, Mx, My, Mz]}`.
- `nodal_masses`: optional `{node_id: [mx, my, mz]}` for dynamic/Rayleigh runs.

## 4. Applicable standards, references and data

- Classical matrix structural analysis (Euler-Bernoulli beam theory, St. Venant
  torsion, static condensation, consistent/lumped mass, Rayleigh quotient).
- `EN 1998-1:2004` §4.3.3.2.2(3) eq. `(4.9)` (Rayleigh fundamental period).
- Generated reference data in `references/`:
  - `references/README.md`
  - `references/element_formulation_constants.json`
  - `references/analytical_and_fem_benchmarks.json`

## 5. Workflow

1. Read `references/element_formulation_constants.json` to lock DOF order and
   local-to-Eurocode axis alignment before writing code.
2. Implement vector/matrix primitives, Cholesky factorisation (with strict
   positive-definite mechanism guard) and cyclic Jacobi eigensolver.
3. Implement `local_axes` (with `z_ref` validation), 12-DOF frame and truss
   stiffness matrices, uniform distributed load work-equivalent nodal forces and
   exact static condensation for rotational end-releases.
4. Assemble global $\mathbf{K}$, $\mathbf{F}$ (and $\mathbf{M}$ when dynamic),
   partition restrained and inactive (zero-stiffness) DOFs, solve
   $\mathbf{K}_{aa}\mathbf{u}_a = \mathbf{F}_a$, recover support reactions and
   member local end forces, and verify the 6-component global equilibrium
   residual.
5. Implement `modal_analysis` ($\mathbf{L}^{-1}\mathbf{M}_{aa}\mathbf{L}^{-T}$
   Jacobi eigenproblem with full-vector participation factors $\Gamma_n$ and
   effective masses) and `rayleigh_period` (static $F_i = m_i g$ lateral load
   solve).
6. Verify every module against `references/analytical_and_fem_benchmarks.json`
   and mechanism/rejection tests before advancing to reporting or seismic checks.

## 6. Equations, units and assumptions

### 6.1 Local axis convention (aligned with Eurocode 3 §1.7)

- $\mathbf{e}_x = (\mathbf{x}_j - \mathbf{x}_i)/L$.
- $\mathbf{e}_z = \text{unit}(\mathbf{z}_{\text{ref}} - (\mathbf{z}_{\text{ref}}\cdot\mathbf{e}_x)\mathbf{e}_x)$, defaulting to $(0,0,1)$ for non-vertical members and $(1,0,0)$ for vertical members ($|e_{x,Z}| > 1 - 10^{-9}$).
- $\mathbf{e}_y = \mathbf{e}_z \times \mathbf{e}_x$.
- Bending in the $x\text{-}z$ plane (`uz`, `ry = -duz/dx`) uses major-axis inertia $I_y$; bending in the $x\text{-}y$ plane (`uy`, `rz = +duy/dx`) uses minor-axis inertia $I_z$.

### 6.2 Element stiffness, fixed-end loads and condensation

- Axial: $k_{0,0} = k_{6,6} = -k_{0,6} = EA/L$.
- Torsion: $k_{3,3} = k_{9,9} = -k_{3,9} = GJ/L$.
- Flexure in $x\text{-}y$ (`uy, rz`) and $x\text{-}z$ (`uz, ry`) uses standard
  cubic Hermitian coefficients $12EI/L^3$, $\pm 6EI/L^2$, $4EI/L$, $2EI/L$ with
  the negative $6EI/L^2$ coupling on $(u_z, r_y)$.
- Work-equivalent nodal loads for local uniform $(w_x, w_y, w_z)$:
  $f_0 = f_6 = w_x L/2$; $f_1 = f_7 = w_y L/2$, $f_5 = -f_{11} = w_y L^2/12$;
  $f_2 = f_8 = w_z L/2$, $f_4 = -f_{10} = -w_z L^2/12$.
- Static condensation for released rotational DOFs $r$ and retained DOFs $a$:
  $$\mathbf{k}_c = \mathbf{k}_{aa} - \mathbf{k}_{ar}\mathbf{k}_{rr}^{-1}\mathbf{k}_{ra}, \qquad \mathbf{f}_c = \mathbf{f}_a - \mathbf{k}_{ar}\mathbf{k}_{rr}^{-1}\mathbf{f}_r.$$

### 6.3 Modal eigenproblem and Rayleigh's method

- Generalized eigenproblem $\mathbf{K}_{aa}\boldsymbol{\phi} = \omega^2\mathbf{M}_{aa}\boldsymbol{\phi}$ solved via Cholesky $\mathbf{K}_{aa} = \mathbf{L}\mathbf{L}^T$, symmetric $\mathbf{A} = \mathbf{L}^{-1}\mathbf{M}_{aa}\mathbf{L}^{-T}$, eigenvalues $\mu = 1/\omega^2$, eigenvectors $\boldsymbol{\phi} = \mathbf{L}^{-T}\mathbf{y}$.
- Rayleigh's method (`EN 1998-1` eq. `4.9`): apply static forces $F_k = m_k g$ in direction $d \in \{X, Y, Z\}$ to obtain displacements $s_k$, then
  $$T_{\text{Rayleigh}} = 2\pi \sqrt{\frac{\sum_k m_k s_k^2}{\sum_k F_k s_k}}.$$
- **Applicability and limits of Rayleigh's method:**
  - Always produces a rigorous upper bound on the fundamental frequency ($\omega_R \ge \omega_1$, hence $T_R \le T_1$) for the corresponding lumped-mass model; typically within $0.1\text{--}1\%$ for regular frames dominated by a single translational mode.
  - Because $T_R \le T_1$, it is conservative on the descending branch ($T > T_C$) of a response spectrum, where shorter periods yield equal or higher $S_d(T)$.
  - It is **not** sufficient on its own for torsionally irregular or higher-mode-dominated structures where modal response spectrum analysis (`EN 1998-1` §4.3.3.3) is mandatory.

## 7. Route decisions

1. **Consistent SI vs arbitrary consistent units:** all element equations are
   dimensionally homogeneous; the caller must supply consistent units (e.g.
   `N, m, kg, Pa, s` for dynamics, or `N, mm, MPa` for statics).
2. **Inactive rotational DOFs at pure truss nodes:** automatically detected from
   zero rows in global $\mathbf{K}$ and excluded from $\mathbf{K}_{aa}$; applying
   a moment load to an inactive rotational DOF raises `ValueError`.
3. **Full-vector modal participation:** $\Gamma_n$ uses the full mass matrix
   $\mathbf{M}$ and full rigid-body vector $\mathbf{r}_d$ across restrained and
   free nodes so consistent-mass boundary terms are not lost.

## 8. Expected output structure

- `analyse_static(model)` -> `displacements`, `reactions`, `member_end_forces`,
  `equilibrium_residual`, `inactive_dofs`.
- `modal_analysis(model, n_modes, mass)` -> `modes` (`omega`, `frequency_Hz`,
  `period_s`, `shape`, `gamma`, `effective_mass`) and `total_mass`.
- `rayleigh_period(model, direction, g)` -> `period_s`, `displacements`,
  `masses`.

## 9. Failure modes and unsupported conditions

- **Axis swap between local `y` and `z`:** swapping `Iy` and `Iz` silently
  inverts major/minor stiffnesses when coupled to EC3 profiles; verify with the
  `x-z` bending sign test.
- **Forgetting to condense $\mathbf{f}_e$ alongside $\mathbf{k}_e$:** condensing
  only $\mathbf{k}_e$ leaves non-zero fixed-end moments at a released hinge under
  UDL.
- **Omitting boundary nodes in consistent-mass $\Gamma_n$:** truncating $\mathbf{r}_d$
  to active DOFs underestimates $\Gamma_1$ on coarse meshes (`1.254` instead of
  `4/pi = 1.273`).
- **Mechanism or collinear `z_ref`:** must raise `ValueError`, never return
  `NaN` or huge garbage displacements.

## 10. Tests, benchmarks and acceptance criteria

- All benchmarks in `references/analytical_and_fem_benchmarks.json` (`SOFiSTiK`
  `BE3`, `BE40`, `BE25`, `BE57`, 3D spatial L-bent frame, 2-storey Rayleigh vs
  modal frame) are reproduced within stated tolerances.
- 3D space truss virtual-work check and moment-release propped cantilever match
  closed-form analytical solutions to `< 1e-9`.
- Global 6-component equilibrium residuals are `< 1e-8` relative to applied loads.
- Rayleigh's theorem ($T_{\text{Rayleigh}} \le T_1$) is verified against exact
  lumped-mass modal eigenvalues.
- Mechanism, zero-length, double torsion release, collinear `z_ref` and
  unsupported element types raise `ValueError`.
- Independent 3D commercial FEM cross-checks on multi-storey spatial asymmetric
  frames are recorded before the status leaves `Draft`.

## 11. References and versioning

- SESK Decision D-020 (own 3D linear frame/truss FEM solver).
- `SOFiSTiK` Verification Manual (2023): `BE3`, `BE25`, `BE40`, `BE57`.
- Timoshenko, S. (1937, 1940); Biggs, J.M. (1964); Schneider (2010).
- Benchmark and reference generator:
  `engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/`.
- Skill version: 1.0.0, 2026-12-27.
