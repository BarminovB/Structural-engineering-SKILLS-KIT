# Engineering Benchmark Library

## Purpose

Benchmarks provide independent evidence for calculation implementations. They must be designed independently of the implementation under test wherever practicable.

## Package structure

```text
<benchmark-id>/
  metadata.json            identity, basis, scope, expected results, tolerances, sources, limitations
  input.json               benchmark inputs
  methodology.md           equations, assumptions, units and calculation sequence
  reference_calculation.py independent implementation; imports no candidate package
  test_reference.py        tests of the independent implementation; no candidate package required
  test_benchmark.py        comparison against the pinned candidate package; skipped when it is not installed
  verification_report.md   execution evidence, engineering decision and limitations
```

## Running a benchmark

Run each benchmark package in its own pytest invocation. The packages share module file names, so collecting several packages in one session is not supported.

```bash
python -m pytest -q engineering-library/benchmarks/en1991-1-4/peak-velocity-pressure-terrain-iii/test_reference.py
```

`test_reference.py` requires only pytest. `test_benchmark.py` requires the pinned candidate package and is skipped when it is not installed.

## Required benchmark metadata

Record in `metadata.json`: benchmark ID and title, discipline, calculation scope, standard and edition, National Annex basis, units, expected results, tolerances, sources with their use and limitations, status, limitations, and the file references for inputs, methodology, independent implementation, tests and verification report.

Record equations, assumptions and the calculation sequence in `methodology.md`. Record the verification date, evidence references and engineering decision in `verification_report.md`.

## Status

Draft → Evidence Checked → CI Passed — Engineering Verification Pending → Verified for Specific Scope → Approved for Specific Scope.

A benchmark status is specific to the exact inputs, method, and implementation scope. Do not treat AI-generated expected values as ground truth.

## Initial benchmark families

- Steel: section classification, bending, shear, buckling, LTB, beam-column interaction, second-order frames.
- Wind: buildings, walls, pipe racks, open frames, canopies, cylinders, lattice structures.
- Reinforced concrete: flexure, shear, T-beams, crack width, short- and long-term deflection, creep, shrinkage, axial-force/bending interaction.
- Structural analysis: elementary determinate systems, frame benchmarks, stability and second-order response.
