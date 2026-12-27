# Project initialization: EC3 cross-section resistance pilot

**Version:** 0.1.0  
**Date:** 2026-12-27  
**Status:** Draft

## Purpose

A small calculation package that checks the cross-section resistance of a
rolled I or H section to EN 1993-1-1:2005 and produces a calculation report.
It is the first pilot application built to test the Skills Kit method.

## Users

Structural engineering workflows and AI coding agents requiring a traceable
cross-section check with its verification evidence.

## Scope

- Rolled doubly symmetric I and H sections with equal flanges.
- Steel grades S235, S275 and S355.
- Axial compression, major-axis bending and vertical shear.
- Cross-section classification and resistances only.

Out of scope: member buckling, lateral-torsional buckling, shear buckling,
Class 4 sections, tension, minor-axis and biaxial bending, other steel grades.

## Design basis

EN 1993-1-1:2005, first generation, CEN recommended values, no National
Annex, gamma_M0 = 1.0, eta = 1.2.

## Constraints

- Python 3.10 or later, standard library only.
- Runs locally; no network access.
- Library, command-line interface and Markdown report; no graphical interface.

## Repository location

`pilot/ec3-cross-section/` in the SESK repository, branch WIP.

## Open questions

| # | Question | Owner | Status |
|---|---|---|---|
| 1 | Are the transcribed Table 5.2 limits and clause formulas correct against the licensed standard? | Normative verification | Open |
| 2 | Is the chosen route for the web under combined bending and compression confirmed against independent FEM / stress-integration benchmarks? | Analytical / FEM verification | Open |
| 3 | May the comparison values from the listed secondary sources remain in the tests at release? | Project owner | Open |
| 4 | Should the supported grades be extended to S460 (eta changes)? | Project owner | Deferred |
