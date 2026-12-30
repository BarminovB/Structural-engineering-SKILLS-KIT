# Verification report: 3D steel truss pipe bridge

**Benchmark:** SESK-TYP-PIPE-BRIDGE-001  
**Status:** Draft - Pipe Bridge Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

- True 3D spatial truss assembly (`structural-frame-analysis-3d`) with global equilibrium residual `< 1e-6`.
- Midspan top-chord SLS compression force cross-checked against closed-form truss moment equilibrium $N = (0.5 w L^2)/(8 H)$.
- Lateral Rayleigh fundamental period $T_1$, `EN 1998-1` base shear, `EN 1993-1-1` §6.3.1 buckling checks and `L/300` SLS deflection check.

## 2. Engineering decision

No approval is granted. Direct clause confirmation against licensed Eurocodes and independent 3D commercial FEM verification (including gusset-plate eccentricities, secondary chord bending and wind-induced vortex shedding) remain open. Status remains **Draft - Pipe Bridge Verification Pending**.
