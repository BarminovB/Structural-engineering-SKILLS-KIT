# Using SESK Skills with Small Models

**Target class:** local small coding and reasoning models (3B to 8B parameters, reference target: **Qwen 3.5 4B**)  
**Status:** Operational guide (Decision D-017)  
**Last updated:** 2026-12-27

## 1. Purpose

SESK skills are model-independent Markdown specifications paired with deterministic JSON reference data. While large frontier agents can load three or four skills at once and self-direct a 15-file workflow, a 4B-class model loses instructions in long prompts, confuses signatures across simultaneous files, and tends to stop as soon as Python runs without a syntax error.

This guide defines the runtime configuration and step-gated workflow that allow a small model such as **Qwen 3.5 4B** to produce verifiable engineering software from SESK skills without lowering any engineering or verification standard.

## 2. Runtime configuration for Qwen 3.5 4B

Default local inference settings frequently break engineering tasks silently (for example by truncating context at 2048–4096 tokens). Configure the runtime explicitly before starting:

| Setting | Recommended value | Engineering reason |
|---|---|---|
| Quantisation | `Q6_K` or `Q8_0` (minimum `Q4_K_M`) | Aggressive 3-bit / low 4-bit quantisation degrades bracket nesting, subscript variable fidelity (`Wpl_y` vs `Wel_y`) and JSON key accuracy on 4B weights. |
| Context window (`num_ctx`) | `32768` (minimum `16384`) | A single engineering skill plus reference JSON and code takes 6k–10k tokens. Below `16384`, early clause equations and scope rules are truncated silently. |
| Temperature | `0.10` (`0.05` to `0.15`) | Minimises transcription slips in formulas, constants and JSON field names. |
| `top_p` / `top_k` | `top_p = 0.90`, `top_k = 20` | Suppresses low-probability token substitutions in equations. |
| `repeat_penalty` | `1.00` to `1.05` | Never set above `1.05`: structured Python modules legitimately repeat identifiers (`section`, `fy`, `epsilon`, `result`); high penalties force broken synonyms. |
| Max output tokens (`num_predict`) | `8192` (minimum `4096`) | Gives room for a concise `<think>` trace plus a complete Python module without mid-file truncation. |

Example Ollama `Modelfile`:

```dockerfile
FROM qwen3.5:4b
PARAMETER num_ctx 32768
PARAMETER num_predict 8192
PARAMETER temperature 0.1
PARAMETER top_p 0.9
PARAMETER top_k 20
PARAMETER repeat_penalty 1.02
```

## 3. Six operating rules for small models

1. **One skill — or one bounded section — at a time.** Never paste UI, packaging and Eurocode formulas into the same prompt. Feed only the skill section needed for the current deliverable.
2. **One module per turn.** Follow the fixed architecture layout (`design_specification.md` → `section.py` → `<method_1>.py` → `<method_2>.py` → `check.py` → `report.py` & `cli.py` → `verification/` → `tests/`).
3. **Use `references/*.json` as an executable gate after every module.** Do not rely on the model deciding to check its numbers. Run a short Python assertion against the skill's `references/*.json` immediately after each calculation module is written, and feed any `AssertionError` back before moving to the next file.
4. **Forbid mental arithmetic and memory recall.** Instruct the model in the system prompt never to recall profile dimensions, normative tables or worked-example targets from weights, and never to `round()` intermediate floats.
5. **Keep workspace isolation strict.** Run the model in a clean directory containing only the task brief and the required skill folder(s). Do not expose other packages or assessor scripts.
6. **Zero self-approval.** The model must always mark outputs `Draft - Engineering Verification Pending` and `Not approved for design use.` Acceptance is judged externally by pytest, independent analytical or FEM reference benchmarks, and verification against the licensed normative standard.

## 4. Standard system prompt

```text
You are a disciplined Python structural engineering developer executing a bounded task from attached engineering skills.

Rules:
1. Read the assigned SKILL.md and its references/*.json files before writing code. Never recall section dimensions, normative limits, partial factors or benchmark values from memory.
2. Keep thinking brief and focused on units, clauses and function interfaces. Let Python compute numbers.
3. Use only the Python standard library at runtime (pytest for tests). Pass encoding="utf-8" on every file read or write.
4. Keep full float precision in all calculation modules; never call round() on intermediate or stored results.
5. Reject out-of-scope or invalid inputs with ValueError (and CLI exit code 2 on stderr without a traceback).
6. Never mark any calculation Verified or Approved. State "Draft - Engineering Verification Pending" and "Not approved for design use."
```

## 5. Step-by-step prompt templates

Replace `<package>`, `<engineering-skill>` and `<task-file>` with the target names. Advance to Step `N + 1` only when the runnable check of Step `N` exits with code `0`.

### Step 1 — Design Specification (before code)

> Read `<task-file>` and `project-initialization-and-design-specification/SKILL.md`, plus Sections 1–7 of `<engineering-skill>/SKILL.md`. Write **only** `docs/design_specification.md` (`Status: Draft`, `Version: 0.1.0`) covering purpose, functional and non-functional requirements, explicit out-of-scope list with rejection behaviour, input/output units and signs, one-way module table, design basis with all route decisions, acceptance criteria and verification plan. Write no Python code yet.

*Check:* verify that `docs/design_specification.md` exists and contains explicit `Out of scope`, `Route decisions`, `Acceptance criteria` and `Verification plan` sections.

### Step 2 — Geometry / Data Models

> Read `<engineering-skill>/SKILL.md` (geometry and input equations) and `<engineering-skill>/references/README.md`. Write **only** `src/<package>/__init__.py` and `src/<package>/section.py` using `@dataclass(frozen=True)` with `__post_init__` validation (rejecting `bool`, `NaN`, `inf`, non-positive or overlapping dimensions with `ValueError`) and full-precision float properties.

*Check:* run a one-line Python check comparing every entry in `<engineering-skill>/references/<geometry_file>.json` within `1e-4` relative tolerance.

### Step 3 — Normative Classification or Regime Limits

> Read `<engineering-skill>/SKILL.md` (classification / regime equations and route decisions) and `<engineering-skill>/references/<limits_file>.json`. Write **only** `src/<package>/<regime_module>.py` with clause references and explicit units in docstrings.

*Check:* evaluate every regime / class case in `<engineering-skill>/references/` and assert exact match.

### Step 4 — Capacities, Interaction and Scope Guard

> Read `<engineering-skill>/SKILL.md` (resistance / action equations, route decisions and worked example) and `<engineering-skill>/references/worked_examples.json`. Write `src/<package>/<resistance_module>.py` and `src/<package>/check.py`, enforcing every out-of-scope condition with `ValueError` and recording active route notes on `CheckResult`.

*Check:* run all cases in `worked_examples.json` through `check.py` and verify that every expected value matches within its stated tolerance.

### Step 5 — Calculation Report and CLI

> Read `calculation-reporting-and-documentation/SKILL.md` (or the report requirements in `<task-file>`). Write `src/<package>/report.py` (defining `VERIFICATION_STATUS = "Draft - Engineering Verification Pending"` and `STATUS_NOTICE = "Not approved for design use."` at the top of the report, plus numbered sections and `Limitations`) and `src/<package>/cli.py` (`--json` printing one valid JSON object to stdout, Markdown report otherwise, exit codes `0` pass / `1` fail / `2` invalid or out-of-scope on stderr with no traceback).

*Check:* run `python -m <package>.cli` on a passing case (`--json` and Markdown), a failing case (exit `1`), and an out-of-scope case (exit `2`).

### Step 6 — Independent Verification Package and Tests

> Read `independent-calculation-and-benchmark/SKILL.md`. Create `verification/` (`metadata.json`, `methodology.md`, an independent `reference_*.py` module that imports nothing from `src/<package>`, and `verification_report.md` separating test execution from pending engineering verification) plus `conftest.py` and `tests/test_*.py` (covering independent comparisons, three-point boundary tests at every threshold, out-of-scope rejections, CLI exit codes and report status).

*Check:* run `python -m pytest -q -p no:cacheprovider` and verify zero failures and zero collection errors.

### Step 7 — Optional Desktop User Interface

> Only after Steps 1–6 pass: read `engineering-user-interface/SKILL.md`. Update `docs/design_specification.md` first, then write `src/<package>/ui_presenter.py` (toolkit-free, importing `VERIFICATION_STATUS` from `report.py`), `src/<package>/ui_tk.py` (importing `ui_presenter` and `tkinter` only), `tests/test_ui_presenter.py` and headless-skippable `tests/test_ui_tk.py`.

*Check:* re-run `python -m pytest -q -p no:cacheprovider` and verify CLI/presenter equivalence.

## 6. Recording measured model limits

Whenever a small-model evaluation is executed (both single-prompt baseline and step-gated run), record in the project evaluation log:

- exact model name, parameter count, quantisation file, inference engine and `num_ctx`;
- which step stalled or deviated first in single-prompt mode versus step-gated mode;
- any ambiguity in a `SKILL.md` or `references/*.json` file exposed by the run, and the skill revision made to close that gap.
