---
name: python-engineering-development
description: Use when implementing or modifying Python calculation modules, data models and command-line entry points for an engineering application. Enforces explicit units, clause traceability, deterministic arithmetic, strict scope guards and full-precision internal calculations.
---

# Python Engineering Development

## 1. Purpose and scope

Write clear, deterministic, traceable Python code for structural engineering
calculations so that each function can be audited directly alongside the design
standard and verified independently.

The skill covers Python language conventions for engineering modules: data
models, units and sign conventions, clause docstrings, floating-point
discipline, error handling for invalid and out-of-scope inputs, determinism and
the command-line contract. It does not choose the design standard formulas (see
the engineering skills), the layer graph (see
`engineering-software-architecture`), the desktop view (see
`engineering-user-interface`) or the release archive.

## 2. When to use and when not to use

Use when:

- implementing a new engineering calculation package in Python from an accepted
  Design Specification and an engineering skill;
- adding or refactoring a formula, a geometric model, a check function or a
  command-line entry point;
- reviewing AI-generated Python calculation code for unit mistakes, hidden
  defaults, premature rounding or swallowed domain errors.

Do not use:

- before the Design Specification states the scope, units, route decisions and
  acceptance criteria;
- to justify performance micro-optimisations, metaprogramming or heavy
  numerical dependencies where plain standard-library math is sufficient.

## 3. Required inputs

- The Design Specification (supported scope, out-of-scope list, input/output
  schema, module table, route decisions).
- The applicable engineering skill(s) with exact standard edition, clause
  numbers, equations, variable symbols, units and limitations.
- Target Python version (`>=3.10` unless stated otherwise) and runtime
  dependency rule (standard library only by default).

## 4. Applicable standards and sources

Every normative formula, factor or limit implemented in code comes from the
applicable engineering skill and the Design Specification. Code comments and
docstrings cite the exact standard, edition and clause (for example
`EN 1993-1-1:2005, 6.2.9.1(5)`), and name the secondary source whenever a value
was transcribed from one. Never invent a clause number, a National Annex factor
or a fallback approximation.

## 5. Workflow

1. **Set explicit units and signs at every boundary.** State units in field
   names or docstrings:
   - internal geometry and stress formulas use consistent base units (such as
     `mm`, `mm2`, `mm3`, `mm4`, `N`, `MPa = N/mm2`);
   - external design actions and resistances carry unit suffixes where unit
     mix-ups are common (`N_Ed_kN`, `M_y_Ed_kNm`, `M_c_y_Rd_kNm`);
   - convert once at the boundary (`kN -> N` by `* 1000.0`, `kNm -> Nmm` by
     `* 1.0e6`) and state the sign convention (for example compression and
     sagging positive).
2. **Define immutable data models.** Use `@dataclass(frozen=True)` with type
   annotations for inputs, intermediate properties, classifications and check
   results. Validate geometric and physical invariants in `__post_init__` (for
   example positive thicknesses, finite floats via `math.isfinite`, geometric
   fit such as `h > 2 * tf + 2 * r`) and raise `ValueError` with a clear
   message.
3. **Write one pure function per clause or logical step.** Keep functions
   short and readable next to the standard:
   - use variable names that match the standard's notation (`fy`, `tw`, `tf`,
     `Wpl_y`, `Av_z`, `rho`, `gamma_M0`);
   - declare partial factors and normative constants as named module constants,
     never bare magic numbers buried in expressions;
   - put the clause reference, required units and any route decision in the
     function docstring.
4. **Compute in full `float` precision; never round inside the core.** Carry
   IEEE 754 `float` values through every intermediate step and store unrounded
   floats on result objects. Format to fixed decimal places only when rendering
   human-readable text or UI tables. Do not use `round()` inside resistance,
   classification or utilisation functions.
5. **Guard division, roots and domain boundaries.**
   - check denominators and square-root arguments explicitly (`max(0.0, ...)`
     only where truncation at zero is mathematically intended, such as a
     clamped reduction factor, never to hide invalid geometry);
   - reject `bool` when validating numbers (`isinstance(x, bool)` is a subclass
     of `int` in Python) and reject `NaN` / `inf` inputs;
   - handle zero resistance / zero action ratios explicitly (`0.0` when action
     is `0.0`, `math.inf` when positive action acts on zero resistance).
6. **Enforce scope boundaries with `ValueError`.** Check unsupported steel or
   concrete grades, negative or tensile actions where excluded, slender/Class 4
   sections, shear buckling susceptibility or other out-of-scope regimes
   before returning a result. Never clamp an out-of-scope input to the nearest
   supported case or return `PASS` with a warning.
7. **Record active engineering notes on the result.** Whenever a conditional
   clause triggers (shear reduction `rho > 0`, axial reduction applied, Class 3
   elastic stress check, or a route decision for combined loading), append a
   concise, factual note citing the clause to `result.notes` (`tuple[str, ...]`).
8. **Provide a deterministic, quiet CLI.** In `cli.py`:
   - use `argparse` with `main(argv: list[str] | None = None) -> int`;
   - catch expected input and scope errors (`OSError`, `ValueError`, `KeyError`,
     `TypeError`, `json.JSONDecodeError`), print a concise `error: ...` line to
     `sys.stderr` without a traceback, and return exit code `2`;
   - support `--json` (serialising the dataclass tree with
     `dataclasses.asdict`, printing only valid JSON to `sys.stdout`) and
     `--report <path>` where specified;
   - return `0` when the check passes and `1` when the check fails.
9. **Keep dependencies zero or minimal.** Use Python's standard library
   (`dataclasses`, `math`, `json`, `argparse`, `pathlib`, `typing`) unless the
   Design Specification records an approved supporting dependency.

## 6. Expected output structure

```python
@dataclass(frozen=True)
class ISection:
    """Nominal dimensions of a rolled I or H section in mm."""
    name: str
    h: float
    b: float
    tw: float
    tf: float
    r: float

    def __post_init__(self) -> None: ...
```

Module qualities:

- `from __future__ import annotations` at the top of every module;
- explicit type hints on every public function and dataclass field;
- UTF-8 source and file I/O (`encoding="utf-8"` stated on every `read_text` /
  `write_text` / `open` call — never rely on Windows locale defaults);
- no mutable module-level state, no wall-clock timestamps or random numbers in
  calculation outputs, no network calls.

## 7. Failure modes and unsupported conditions

- Unit mismatch (`kN` passed where `N` is expected, or `kNm` divided by `mm3`
  without `1e6` / `1e3` scaling) producing answers off by `10^3` or `10^6`.
- Intermediate `round(val, 1)` calls causing cascading rounding error and
  spurious failures near class or utilisation boundaries.
- Out-of-scope inputs silently falling through an `else` branch and returning a
  plausible-looking number.
- `open(path)` called without `encoding="utf-8"`, breaking on Windows when a
  report or JSON file contains non-ASCII symbols (`mm²`, en-dash, Greek
  letters).
- `bool` values (`True` / `False`) accepted as `1.0` / `0.0`, or `NaN` passing
  `<` / `>` checks silently (`NaN > limit` is `False` in Python!).
- CLI printing progress banners or warnings to `stdout` alongside `--json`,
  corrupting machine parsing.
- Broad `except Exception:` blocks inside calculation functions hiding programming
  bugs (`NameError`, `ZeroDivisionError`, `AttributeError`).

## 8. Tests, benchmarks and acceptance criteria

Code produced with this skill is accepted when:

- every public dataclass is `frozen=True` and rejects non-positive,
  geometrically impossible, `bool`, `NaN` and `inf` dimensions or actions with
  `ValueError`;
- every normative formula function names its standard clause and units in its
  docstring;
- internal results are unrounded `float`s and deterministic across repeated runs
  and platforms;
- every file read/write explicitly specifies `encoding="utf-8"`;
- `cli.main([...])` returns `0` on pass, `1` on fail, and `2` (with no
  traceback and a message on `stderr`) on invalid JSON, missing keys, invalid
  numbers or out-of-scope engineering cases;
- `--json` outputs a single valid JSON object on `stdout` whose values match
  the Python `CheckResult`.

## 9. References and versioning

- SESK decisions D-002 (traceability chain), D-007 (architecture), D-012
  (independent calculation ownership).
- Companion skills: `engineering-software-architecture`,
  `calculation-reporting-and-documentation`, `testing-packaging-and-release`.
- Skill version: 1.0.0, 2026-12-27. Change the version when a coding rule, CLI
  exit-code convention or acceptance criterion changes, and record the change
  in the project work log.
