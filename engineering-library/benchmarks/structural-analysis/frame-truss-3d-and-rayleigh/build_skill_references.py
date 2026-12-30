"""Generate script-verified reference data for the structural-frame-analysis-3d skill."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "structural-frame-analysis-3d" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_element_constants() -> dict:
    return {
        "schema_version": "1.0",
        "generated_by": "engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/build_skill_references.py",
        "dof_order_local": list(rc.DOF_NAMES),
        "releasable_dofs": list(rc.RELEASABLE),
        "local_axis_convention": {
            "x": "Along member from node i to node j",
            "z": "Projection of z_ref orthogonal to x (default global +Z, or global +X for vertical members)",
            "y": "Cross product z x x (completes right-handed triad; major bending axis Iy in Eurocode 3)",
        },
        "bending_planes": {
            "x_z_plane": {"deflection": "uz", "rotation": "ry = -duz/dx", "inertia": "Iy"},
            "x_y_plane": {"deflection": "uy", "rotation": "rz = +duy/dx", "inertia": "Iz"},
        },
        "bernoulli_eigenvalue_roots_lambda": {
            "cantilever": 1.8751040687119611,
            "propped_cantilever": 3.9266023120479187,
            "simply_supported": math.pi,
            "fixed_fixed": 4.730040744862704,
        },
    }


def build_benchmarks() -> dict:
    # 1. SOFiSTiK BE3 overhanging beam
    E3, b3, h3 = 30000.0, 7.0, 30.0
    Iy3 = b3 * h3**3 / 12.0
    sec3 = {"E": E3, "G": E3 / 2.6, "A": b3 * h3, "Iy": Iy3, "Iz": h3 * b3**3 / 12.0, "J": 0.229 * h3 * b3**3}
    be3_model = {
        "nodes": {"A": [0, 0, 0], "B": [100, 0, 0], "M": [200, 0, 0], "C": [300, 0, 0], "D": [400, 0, 0]},
        "members": [
            {"id": "AB", "i": "A", "j": "B", **sec3, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
            {"id": "BM", "i": "B", "j": "M", **sec3},
            {"id": "MC", "i": "M", "j": "C", **sec3},
            {"id": "CD", "i": "C", "j": "D", **sec3, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
        ],
        "supports": {"B": ["ux", "uy", "uz", "rx"], "C": ["uy", "uz"]},
    }
    r3 = rc.analyse_static(be3_model)
    My3 = abs(r3["member_end_forces"]["BM"][10])
    sigma3 = My3 * (h3 / 2.0) / Iy3

    # 2. SOFiSTiK BE40 rigid portal frame (inextensible analytical limit, k = 1.25 and k = 5/9)
    big = 1e9
    be40_table3 = {
        "nodes": {"1": [0, 0, 0], "2": [0, 0, 5], "3": [6, 0, 5], "4": [6, 0, 0]},
        "members": [
            {"id": "C1", "i": "1", "j": "2", "E": 1.0, "G": 1.0, "A": big, "Iy": 4000.0, "Iz": 4000.0, "J": 4000.0},
            {"id": "B", "i": "2", "j": "3", "E": 1.0, "G": 1.0, "A": big, "Iy": 6000.0, "Iz": 6000.0, "J": 6000.0, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
            {"id": "C2", "i": "4", "j": "3", "E": 1.0, "G": 1.0, "A": big, "Iy": 4000.0, "Iz": 4000.0, "J": 4000.0},
        ],
        "supports": {"1": list(rc.DOF_NAMES), "4": list(rc.DOF_NAMES), "2": ["uy", "rx", "rz"], "3": ["uy", "rx", "rz"]},
    }
    r40 = rc.analyse_static(be40_table3)

    # 3. 3D Spatial L-Bent Frame (biaxial bending + St. Venant torsion)
    Es, Gs, I = 210000.0, 81000.0, 1.0e7
    J = 2.0 * I
    a, b, P = 2000.0, 1500.0, 10000.0
    sec_l = {"E": Es, "G": Gs, "A": 1.0e4, "Iy": I, "Iz": I, "J": J}
    l_model = {
        "nodes": {"O": [0, 0, 0], "K": [a, 0, 0], "T": [a, b, 0]},
        "members": [{"id": "OK", "i": "O", "j": "K", **sec_l}, {"id": "KT", "i": "K", "j": "T", **sec_l}],
        "supports": {"O": list(rc.DOF_NAMES)},
        "nodal_loads": {"T": [0, 0, -P, 0, 0, 0]},
    }
    rl = rc.analyse_static(l_model)

    # 4. SOFiSTiK BE25 beam eigenfrequencies (10 consistent-mass elements)
    Eb, bh, mu = 200e6, 0.01, 0.25
    sec25 = {"E": Eb, "G": Eb / 2.6, "A": bh * bh, "Iy": bh**4 / 12.0, "Iz": bh**4 / 12.0, "J": 0.1406 * bh**4, "mass_per_length": mu}
    nodes25 = {f"N{k}": [k / 10.0, 0.0, 0.0] for k in range(11)}
    mem25 = [{"id": f"E{k}", "i": f"N{k}", "j": f"N{k+1}", **sec25} for k in range(10)]
    be25_results = {}
    for cname, extra in (
        ("cantilever", {"N0": ["ux", "uz", "ry"]}),
        ("propped_cantilever", {"N0": ["ux", "uz", "ry"], "N10": ["uz"]}),
        ("simply_supported", {"N0": ["ux", "uz"], "N10": ["uz"]}),
        ("fixed_fixed", {"N0": ["ux", "uz", "ry"], "N10": ["ux", "uz", "ry"]}),
    ):
        sup = {n: ["uy", "rx", "rz"] + extra.get(n, []) for n in nodes25}
        mres = rc.modal_analysis({"nodes": nodes25, "members": mem25, "supports": sup}, n_modes=1)
        be25_results[cname] = {"f1_Hz": round(mres["modes"][0]["frequency_Hz"], 6)}

    # 5. Two-storey 2D/3D shear-moment frame (Rayleigh vs exact modal T1)
    Ec, Ic, Ib = 2.1e11, 8.356e-5, 1.177e-4
    m_story = 25000.0
    col_s = {"E": Ec, "G": 8.1e10, "A": 0.01, "Iy": Ic, "Iz": Ic, "J": 1e-6}
    bm_s = {"E": Ec, "G": 8.1e10, "A": 0.01, "Iy": Ib, "Iz": Ib, "J": 1e-6}
    frame2 = {
        "nodes": {"B1": [0, 0, 0], "B2": [6, 0, 0], "F1L": [0, 0, 3.5], "F1R": [6, 0, 3.5], "F2L": [0, 0, 7.0], "F2R": [6, 0, 7.0]},
        "members": [
            {"id": "C1L", "i": "B1", "j": "F1L", **col_s}, {"id": "C1R", "i": "B2", "j": "F1R", **col_s},
            {"id": "C2L", "i": "F1L", "j": "F2L", **col_s}, {"id": "C2R", "i": "F1R", "j": "F2R", **col_s},
            {"id": "G1", "i": "F1L", "j": "F1R", **bm_s}, {"id": "G2", "i": "F2L", "j": "F2R", **bm_s},
        ],
        "supports": {
            "B1": list(rc.DOF_NAMES), "B2": list(rc.DOF_NAMES),
            "F1L": ["uy", "rx", "rz"], "F1R": ["uy", "rx", "rz"],
            "F2L": ["uy", "rx", "rz"], "F2R": ["uy", "rx", "rz"],
        },
        "nodal_masses": {
            "F1L": [m_story / 2, 0, 0], "F1R": [m_story / 2, 0, 0],
            "F2L": [m_story / 2, 0, 0], "F2R": [m_story / 2, 0, 0],
        },
    }
    ray2 = rc.rayleigh_period(frame2, "X")
    mod2 = rc.modal_analysis(frame2, n_modes=2, mass="lumped")

    return {
        "schema_version": "1.0",
        "generated_by": "engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/build_skill_references.py",
        "cases": [
            {
                "id": "sofistik_be3_overhanging_beam",
                "source": "SOFiSTiK Verification Manual BE3 (2023) / Timoshenko (1940)",
                "units": "N, mm, MPa",
                "expected": {
                    "uz_midspan_mm": {"value": round(r3["displacements"]["M"][2], 6), "published": 0.529, "rel_tol": 2e-3},
                    "sigma_max_MPa": {"value": round(sigma3, 6), "published": 47.619, "rel_tol": 1e-4},
                },
            },
            {
                "id": "sofistik_be40_portal_frame_linear",
                "source": "SOFiSTiK Verification Manual BE40 Table 3 (2023) / Schneider (2010)",
                "units": "kN, m, kNm",
                "expected": {
                    "H_base_kN": {"value": round(r40["reactions"]["1"][0], 6), "published": 5.54, "rel_tol": 3e-3},
                    "M_base_kNm": {"value": round(abs(r40["reactions"]["1"][4]), 6), "published": 9.23, "rel_tol": 3e-3},
                    "M_knee_kNm": {"value": round(abs(r40["member_end_forces"]["C1"][10]), 6), "published": 18.46, "rel_tol": 3e-3},
                },
            },
            {
                "id": "spatial_3d_l_bent_torsion_and_bending",
                "source": "Closed-form Castigliano energy solution",
                "units": "N, mm, MPa",
                "expected": {
                    "uz_tip_mm": {"value": round(rl["displacements"]["T"][2], 6), "analytical": round(-(P * a**3 / (3 * Es * I) + P * b**3 / (3 * Es * I) + P * a * b**2 / (Gs * J)), 6), "rel_tol": 1e-9},
                    "Tx_support_Nmm": {"value": round(rl["member_end_forces"]["OK"][3], 6), "analytical": P * b, "rel_tol": 1e-9},
                },
            },
            {
                "id": "sofistik_be25_beam_eigenfrequencies",
                "source": "SOFiSTiK Verification Manual BE25 (2023) / Timoshenko (1937)",
                "units": "Hz",
                "expected": be25_results,
            },
            {
                "id": "two_storey_frame_rayleigh_vs_modal",
                "source": "Independent modal eigenvalue vs Rayleigh quotient cross-check",
                "units": "s",
                "expected": {
                    "T1_modal_s": {"value": round(mod2["modes"][0]["period_s"], 6)},
                    "T1_rayleigh_s": {"value": round(ray2["period_s"], 6)},
                    "T2_modal_s": {"value": round(mod2["modes"][1]["period_s"], 6)},
                },
            },
        ],
    }


def build_all() -> dict[str, dict]:
    return {
        "element_formulation_constants.json": build_element_constants(),
        "analytical_and_fem_benchmarks.json": build_benchmarks(),
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_all().items():
        (REFERENCES_DIR / filename).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    readme = (
        "# Structural Frame Analysis 3D — Generated Reference Data\n\n"
        "Status: **Draft - FEM Analysis Verification Pending**.\n\n"
        "Generated automatically by "
        "`engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/build_skill_references.py`. "
        "Do not edit these JSON files by hand.\n\n"
        "- `element_formulation_constants.json` — local DOF order, axis convention, bending-plane mapping and Bernoulli eigenvalue roots.\n"
        "- `analytical_and_fem_benchmarks.json` — static, 3D torsion/bending, modal eigenfrequency and Rayleigh period benchmark values.\n"
    )
    (REFERENCES_DIR / "README.md").write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    write_all()
    print(f"Wrote reference files to {REFERENCES_DIR}")
