# Verification report: Single-span steel portal frame hangar

**Benchmark:** SESK-TYP-HANGAR-PORTAL-001  
**Status:** Draft - Portal Frame Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Global static equilibrium across all 7 EN 1990 combinations | 6-component equilibrium residual in `structural-frame-analysis-3d` | Residual `< 1e-7` on all 7 combinations |
| Pinned vs fixed base stiffness & Rayleigh period response | Comparative parametric check (fixed base lowers sway & $T_1$) | Monotonic physical trend verified |
| 1-storey EN 1998-1 $\lambda$ factor | `EC8 §4.3.3.2.2(1)` (`n = 1 <= 2 => lambda = 1.0`) | `lambda = 1.0` exact |
| Coupled EC1 + EC8 + 3D FEM + EC3 end-to-end hangar benchmark (`18 m` span, `IPE450`/`IPE400`, `S355`) | Regenerated against `skills/engineering/hangar-portal-frame/references/worked_example_hangar_18m.json` | Exact match |
| Out-of-scope guards | Span `> 40 m`, pitch `< 5°` or `> 30°`, invalid base type or steel grade | All raise `ValueError` |

## 2. Test execution

Local run on 2026-12-27 with:

```bash
python -m pytest -q engineering-library/benchmarks/typical-structures/hangar-portal-frame/test_reference.py
```

Environment: Python 3.12.10, pytest 9.2.0, zero third-party packages. A passing
test run is software regression evidence, not engineering verification.

## 3. Engineering decision

No approval is granted. The coupled portal frame workflow awaits direct clause
confirmation against the licensed Eurocode editions and independent 2nd-order
(`P-Delta` / `GMNIA`) commercial FEM benchmarks including haunched eaves and
full `EN 1991-1-4` Table `7.4a` roof wind zones. Status remains
**Draft - Portal Frame Verification Pending**.
