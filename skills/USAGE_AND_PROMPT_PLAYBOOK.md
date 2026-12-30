# SESK Usage and Prompt Playbook

**Purpose:** Practical guide showing how an AI coding agent uses the Structural
Engineering Skills Kit (SESK), which skills to combine for common structural
engineering tasks, and ready-to-use prompt templates.

For runtime tuning and step-gated execution on small local models (`3B–8B`,
reference target **Qwen 3.5 4B**), pair this playbook with
[USING_SKILLS_WITH_SMALL_MODELS.md](USING_SKILLS_WITH_SMALL_MODELS.md).

---

## 1. What SESK skills actually do for a language model

Without structured skills, an LLM asked to *"write a Eurocode structural
calculator in Python"* typically:
- recalls formulas and profile dimensions from model weights (often with silent
  5–20 % errors or mixed standard editions);
- skips subtle Eurocode branches (for example `Sd(0) = (2/3) ag S` vs `ag S`,
  `beta * ag` lower bound, `lambda = 1.0` for `<= 2` storeys, `hc,ef <= (h-x)/3`);
- mixes calculation math, CLI parsing, report formatting and UI code into one
  untestable script;
- writes weak self-confirming tests and declares the output "Eurocode compliant".

When SESK skills are attached:
1. **Domain rules & route decisions (`engineering/*/SKILL.md`):** lock the exact
   standard edition, CEN recommended parameters, sign conventions, units and
   out-of-scope `ValueError` rejections.
2. **Executable ground truth (`engineering/*/references/*.json`):** force the
   model to verify every module against script-generated section tables,
   normative thresholds and published benchmarks (`SOFiSTiK`, `SBE_MS8`, `JRC`,
   `ECP`, `eurocodeapplied`) rather than memory.
3. **Software discipline (`core-development/*/SKILL.md`):** enforce
   specification-first development, one-way module imports, full-precision
   floats, deterministic Markdown reports and an optional thin Tkinter UI.
4. **Objective verification (`verification/*/SKILL.md`):** separate automated
   pytest/CI passes from engineering verification, require three-point boundary
   tests and independent references, and enforce `Draft - <Scope> Verification Pending`
   status notices until normative and analytical/FEM verification criteria are met.

---

## 2. Quick skill-selection matrix

| What you want to build or check | Skills to attach |
|---|---|
| Single steel cross-section check (`N, My, Vz`) | `ec3-cross-section-resistance` + `python-engineering-development` + `calculation-reporting-and-documentation` |
| Steel column / beam-column buckling check | `ec3-cross-section-resistance` + `ec3-member-stability` + `unit-regression-and-boundary-testing` |
| Reinforced concrete rectangular beam / column (`ULS + SLS`) | `ec2-reinforced-concrete-beam-and-section` + `python-engineering-development` + `calculation-reporting-and-documentation` |
| Wind pressures on a rectangular building | `ec1-wind-actions` + `calculation-reporting-and-documentation` |
| 3D frame/truss analysis, modal frequencies or Rayleigh `T1` | `structural-frame-analysis-3d` + `independent-calculation-and-benchmark` |
| Seismic spectra, base shear (`LFM`) or equipment anchor forces | `ec8-seismic-actions-and-lateral-force` + `structural-frame-analysis-3d` |
| Complete typical structure (hangar, pipe rack, pipe bridge, stair tower) | `project-initialization-and-design-specification` + `engineering-software-architecture` + `<typical-structure-skill>` + `calculation-reporting-and-documentation` + `independent-calculation-and-benchmark` (+ `engineering-user-interface` if GUI is wanted) |
| Audit or verify an existing Python calculation script | `unit-regression-and-boundary-testing` + `benchmark-design-and-management` + `engineering-verification-and-evidence-reporting` |

---

## 3. Ready-to-use prompt templates

Copy and adapt any template below into your coding agent (Codex, Gemini CLI,
Claude, Qwen, etc.) from a workspace that has access to `skills/`.

### Scenario 1 — Single-element engineering module (RC beam ULS + SLS)

```text
Use the following SESK skills:
- skills/engineering/ec2-reinforced-concrete-beam-and-section/SKILL.md (and its references/*.json)
- skills/core-development/python-engineering-development/SKILL.md
- skills/core-development/calculation-reporting-and-documentation/SKILL.md

Task:
Build a zero-dependency Python package `rc_beam_check` that checks a rectangular
reinforced concrete beam (b, h, d, d2, As1, As2, C12/15..C90/105, B500) for:
1. ULS bending with axial compression M_Rd(N_Ed) and flexural reinforcement design;
2. ULS shear resistance VRd,c and vertical stirrups Asw/s / VRd,max;
3. SLS cracked-elastic stresses and direct crack width wk (EN 1992-1-1 §7.3.4).

Verification gate:
- Reproduce every case in `references/worked_examples.json` within stated tolerances.
- Add three-point boundary tests at fck = 50 MPa, d = 200 mm, rho_l = 0.02 and hc,ef cap.
- Mark all reports "Draft - Reinforced Concrete Section Verification Pending. Not approved for design use."
```

### Scenario 2 — Full typical-structure application with CLI and Tkinter GUI (Hangar)

```text
Use the following SESK skills in order:
1. skills/core-development/project-initialization-and-design-specification/SKILL.md
2. skills/core-development/engineering-software-architecture/SKILL.md
3. skills/engineering/hangar-portal-frame/SKILL.md (and its references/*.json, plus its composed EC1, EC8, 3D FEM and EC3 skills)
4. skills/core-development/calculation-reporting-and-documentation/SKILL.md
5. skills/core-development/engineering-user-interface/SKILL.md
6. skills/verification/independent-calculation-and-benchmark/SKILL.md

Phase A (stop and wait for confirmation before writing Python):
Write `docs/design_specification.md` covering geometry bounds (6-40 m span,
5-30 deg pitch), EN 1990 combinations, unit conversions between 3D FEM (N, m, Pa)
and EC3 checks (kN, kNm, mm, MPa), module dependency graph, acceptance criteria
and out-of-scope ValueError rules.

Phase B (after specification approval):
Implement the calculation core, CLI (`--json` and Markdown `--report`),
toolkit-free `ui_presenter.py`, thin `ui_tk.py` drawing the portal elevation and
utilisation chart, and independent `verification/` + `tests/` suites.
Run `python -m pytest -q` and report exact test counts and deviations against
`references/worked_example_hangar_18m.json`.
```

### Scenario 3 — 3D spatial structure with Rayleigh period and EC8 seismic check

```text
Use:
- skills/engineering/structural-frame-analysis-3d/SKILL.md (and references/*.json)
- skills/engineering/ec8-seismic-actions-and-lateral-force/SKILL.md (and references/*.json)
- skills/engineering/stair-tower/SKILL.md (and references/worked_example_stair_tower_4lvl.json)

Task:
Model a 4-storey freestanding braced steel stair tower (3.5 m x 3.0 m plan,
3.2 m storey height, S355) in 3D using pure standard-library Python.
1. Compute the Rayleigh fundamental period T1 and compare it against exact
   lumped-mass modal eigenvalues (confirm T_Rayleigh <= T1).
2. Compute EN 1998-1 Lateral Force Method storey forces (verifying lambda = 0.85
   for 4 storeys and lambda = 1.0 for 2 storeys) and EN 1991-1-4 wind forces.
3. Verify 6-component global equilibrium residuals < 1e-6, column/brace buckling
   to EN 1993-1-1 §6.3.1, base uplift reactions and H/200 top drift.
```

### Scenario 4 — Auditing and verifying an existing calculation script

```text
Use:
- skills/verification/unit-regression-and-boundary-testing/SKILL.md
- skills/verification/benchmark-design-and-management/SKILL.md
- skills/verification/engineering-verification-and-evidence-reporting/SKILL.md
- skills/engineering/ec3-member-stability/SKILL.md (and references/*.json)

Task:
Audit `<path/to/existing_script.py>` without modifying its formulas first:
1. Check units, sign conventions, premature round(), and silent out-of-scope inputs.
2. Build an independent test suite (no shared helper code) comparing the script
   against `ec3-member-stability/references/worked_examples.json` and three-point
   boundaries at lambda_bar = 0.2, lambda_bar_LT = 0.4, h/b = 1.2 / 2.0, psi = -0.5.
3. Write `verification/verification_report.md` listing every discrepancy with
   exact numbers, separating pytest execution from objective engineering
   verification criteria (licensed standard clauses and independent FEM analysis).
```

### Scenario 5 — Adding a new Eurocode skill to SESK itself

```text
Use:
- skills/README.md (format and quality checklist)
- skills/verification/benchmark-design-and-management/SKILL.md
- skills/verification/engineering-verification-and-evidence-reporting/SKILL.md

Task:
Author a new engineering skill `skills/engineering/<skill-name>/SKILL.md` together
with its independent benchmark and generator under
`engineering-library/benchmarks/<standard>/<topic>/`:
1. Never copy copyrighted standard prose, tables or figures; cite sources with
   explicit `rights_status`.
2. Generate `skills/engineering/<skill-name>/references/*.json` via
   `build_skill_references.py` and add a pytest regeneration check.
3. Include three-point boundary tests, out-of-scope ValueError tests and
   objective D-009 status (`Draft - <Scope> Verification Pending`).
```

---

## 4. Five rules for getting reliable results from any model

1. **Always require `design_specification.md` before code** for multi-module
   applications; fixing a wrong sign convention or unit boundary on page 1 is
   10x cheaper than debugging 8 Python files.
2. **Name the `references/*.json` file explicitly in your prompt** and require a
   pytest comparison against it — this eliminates silent formula hallucinations.
3. **Watch unit boundaries when composing skills:**
   - `structural-frame-analysis-3d`: consistent SI (`m`, `N`, `Pa`, `kg`, `s`)
   - `ec1-wind-actions`: `m`, `m/s`, `kPa`
   - `ec8-seismic-actions-and-lateral-force`: `m`, `s`, `m/s2`, `kg`, `N` / `kN`
   - `ec3-*` and `ec2-*`: `mm`, `mm2`, `mm4`, `MPa`, `kN`, `kNm`
4. **Enforce step-gating on small models (`<= 8B`):** feed one skill section and
   build one module per turn using
   [USING_SKILLS_WITH_SMALL_MODELS.md](USING_SKILLS_WITH_SMALL_MODELS.md).
5. **Treat green tests as software regression evidence only:** a package leaves
   `Draft` only when its clauses are confirmed against the licensed standard and
   the stated independent analytical / FEM verification criteria are satisfied.
