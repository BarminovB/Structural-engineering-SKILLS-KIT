# Reference data for the EC3 member stability skill

These generated JSON files provide deterministic reference inputs, curve tables
and published comparison values for `skills/engineering/ec3-member-stability/SKILL.md`.
Use them instead of recalling profile constants or standard parameters from memory.

| File | Contents | Status |
|---|---|---|
| `buckling_curves_and_factors.json` | Imperfection factors (Table 6.1), flexural curve selection rules (Table 6.2), LTB curve parameters (6.3.2.2 and 6.3.2.3), linear end-moment `C1` table and Annex B expressions | Transcribed from secondary sources; pending confirmation against the licensed standard |
| `torsional_and_warping_properties.json` | Nominal dimensions, computed `A, Iy, Iz, Wel,y, Wpl,y, iy, iz, It, Iw` and CEN buckling curves for 18 IPE profiles, `HEB320` and `HEM500` | Computed from nominal dimensions; pending engineering verification |
| `worked_examples.json` | Four published member stability benchmark cases (LTB, flexural + torsional compression, and two `N + My` beam-columns) with sources and tolerances | Published comparison values; not SESK values |

Status of all three: **Draft - Engineering Verification Pending. Not for design use.**

## How to use

1. Read nominal dimensions and compare computed `iy, iz, It, Iw` and selected
   CEN buckling curves against `torsional_and_warping_properties.json` within
   `1e-4` relative difference.
2. Check curve factors, `C1` values and Annex B interaction expressions against
   `buckling_curves_and_factors.json`.
3. Run your implementation on all four cases in `worked_examples.json` and
   verify that every quantity matches within its stated `rel_tol`. Note that two
   cases include `source_section_properties` where the published worked example
   used rounded catalogue section values (`A = 11600 mm2` for `IPE 500`); test
   the stability equations with those properties for exact formula comparison,
   and report nominal-geometry results separately.

## Editing

Do not edit the JSON files by hand. Regenerate them with:

```bash
python engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py
```

`test_reference.py` in that benchmark folder fails if any JSON file differs
from the generator output.
