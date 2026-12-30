"""Independent verification tests for 3D linear frame/truss FEM solver and Rayleigh period."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reference_calculation as rc  # noqa: E402
from build_skill_references import REFERENCES_DIR, build_all  # noqa: E402


def test_generated_skill_references_are_up_to_date():
    for filename, expected_payload in build_all().items():
        path = REFERENCES_DIR / filename
        assert path.is_file(), f"Missing reference file: {path}"
        assert json.loads(path.read_text(encoding="utf-8")) == expected_payload


def test_sofistik_be3_overhanging_beam():
    E, b, h = 30000.0, 7.0, 30.0
    Iy = b * h**3 / 12.0
    sec = {"E": E, "G": E / 2.6, "A": b * h, "Iy": Iy, "Iz": h * b**3 / 12.0, "J": 0.229 * h * b**3}
    model = {
        "nodes": {"A": [0, 0, 0], "B": [100, 0, 0], "M": [200, 0, 0], "C": [300, 0, 0], "D": [400, 0, 0]},
        "members": [
            {"id": "AB", "i": "A", "j": "B", **sec, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
            {"id": "BM", "i": "B", "j": "M", **sec},
            {"id": "MC", "i": "M", "j": "C", **sec},
            {"id": "CD", "i": "C", "j": "D", **sec, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
        ],
        "supports": {"B": ["ux", "uy", "uz", "rx"], "C": ["uy", "uz"]},
    }
    res = rc.analyse_static(model)
    assert res["displacements"]["M"][2] == pytest.approx(0.5291005291, rel=1e-6)
    My_mid = abs(res["member_end_forces"]["BM"][10])
    assert My_mid * (h / 2.0) / Iy == pytest.approx(47.6190476, rel=1e-6)
    assert max(abs(x) for x in res["equilibrium_residual"]) < 1e-8


@pytest.mark.parametrize(
    ("EIc", "EIb", "expected_H", "expected_M1", "expected_M3"),
    [
        (4000.0, 6000.0, 5.5384615, 9.2307692, 18.4615385),  # BE40 Table 3 (k = 1.25)
        (6000.0, 4000.0, 7.0434783, 11.7391304, 23.4782609),  # BE40 eq (1)-(3) literal Table 1 (k = 5/9)
    ],
)
def test_sofistik_be40_portal_frame_linear(EIc, EIb, expected_H, expected_M1, expected_M3):
    big = 1e9
    model = {
        "nodes": {"1": [0, 0, 0], "2": [0, 0, 5], "3": [6, 0, 5], "4": [6, 0, 0]},
        "members": [
            {"id": "C1", "i": "1", "j": "2", "E": 1.0, "G": 1.0, "A": big, "Iy": EIc, "Iz": EIc, "J": EIc},
            {"id": "B", "i": "2", "j": "3", "E": 1.0, "G": 1.0, "A": big, "Iy": EIb, "Iz": EIb, "J": EIb, "loads": [{"w": [0, 0, -10.0], "system": "global"}]},
            {"id": "C2", "i": "4", "j": "3", "E": 1.0, "G": 1.0, "A": big, "Iy": EIc, "Iz": EIc, "J": EIc},
        ],
        "supports": {"1": list(rc.DOF_NAMES), "4": list(rc.DOF_NAMES), "2": ["uy", "rx", "rz"], "3": ["uy", "rx", "rz"]},
    }
    res = rc.analyse_static(model)
    assert res["reactions"]["1"][0] == pytest.approx(expected_H, rel=1e-4)
    assert abs(res["reactions"]["1"][4]) == pytest.approx(expected_M1, rel=1e-4)
    assert abs(res["member_end_forces"]["C1"][10]) == pytest.approx(expected_M3, rel=1e-4)
    assert max(abs(x) for x in res["equilibrium_residual"]) < 1e-8


def test_3d_spatial_l_bent_biaxial_and_torsion():
    E, G, I = 210000.0, 81000.0, 1.0e7
    J = 2.0 * I
    a, b, P = 2000.0, 1500.0, 10000.0
    sec = {"E": E, "G": G, "A": 1.0e4, "Iy": I, "Iz": I, "J": J}
    model = {
        "nodes": {"O": [0, 0, 0], "K": [a, 0, 0], "T": [a, b, 0]},
        "members": [{"id": "OK", "i": "O", "j": "K", **sec}, {"id": "KT", "i": "K", "j": "T", **sec}],
        "supports": {"O": list(rc.DOF_NAMES)},
        "nodal_loads": {"T": [0, 0, -P, 0, 0, 0]},
    }
    res = rc.analyse_static(model)
    exact_uz = -(P * a**3 / (3 * E * I) + P * b**3 / (3 * E * I) + P * a * b**2 / (G * J))
    assert res["displacements"]["T"][2] == pytest.approx(exact_uz, rel=1e-11)
    assert res["member_end_forces"]["OK"][3] == pytest.approx(P * b, rel=1e-11)
    assert max(abs(x) for x in res["equilibrium_residual"]) < 1e-7


def test_3d_space_truss_tripod_virtual_work():
    # Symmetric 3-leg 3D tripod supporting vertical load P = 90 kN at apex (0, 0, 4)
    E, A, P = 210e9, 2.0e-3, 90e3
    R, H = 3.0, 4.0
    L = math.hypot(R, H)
    nodes = {
        "A": [0.0, 0.0, H],
        "S1": [R, 0.0, 0.0],
        "S2": [-R / 2.0, R * math.sqrt(3) / 2.0, 0.0],
        "S3": [-R / 2.0, -R * math.sqrt(3) / 2.0, 0.0],
    }
    model = {
        "nodes": nodes,
        "members": [
            {"id": f"M{k}", "i": f"S{k}", "j": "A", "type": "truss", "E": E, "A": A}
            for k in (1, 2, 3)
        ],
        "supports": {f"S{k}": ["ux", "uy", "uz"] for k in (1, 2, 3)},
        "nodal_loads": {"A": [0.0, 0.0, -P, 0.0, 0.0, 0.0]},
    }
    res = rc.analyse_static(model)
    # By symmetry each leg carries compression N = (P/3) * (L/H); virtual work uz = -3 * (N * (L/3H) * L) / (EA)
    N_leg = (P / 3.0) * (L / H)
    uz_exact = -3.0 * (N_leg * (L / (3.0 * H)) * L) / (E * A)
    assert res["displacements"]["A"][2] == pytest.approx(uz_exact, rel=1e-11)
    assert abs(res["displacements"]["A"][0]) < 1e-15
    assert abs(res["displacements"]["A"][1]) < 1e-15
    assert res["member_end_forces"]["M1"][0] == pytest.approx(N_leg, rel=1e-11)


def test_moment_end_releases_propped_cantilever_udl():
    # Propped cantilever built using fixed-fixed supports + ry release at j
    E, Iy, L, q = 210e9, 1.0e-4, 6.0, 12000.0
    sec = {"E": E, "G": 81e9, "A": 0.01, "Iy": Iy, "Iz": Iy, "J": 1e-5}
    model = {
        "nodes": {"A": [0, 0, 0], "B": [L, 0, 0]},
        "members": [{"id": "AB", "i": "A", "j": "B", **sec, "releases": {"j": ["ry"]}, "loads": [{"w": [0, 0, -q], "system": "global"}]}],
        "supports": {"A": list(rc.DOF_NAMES), "B": list(rc.DOF_NAMES)},
    }
    res = rc.analyse_static(model)
    assert res["reactions"]["A"][2] == pytest.approx(5.0 * q * L / 8.0, rel=1e-11)
    assert res["reactions"]["B"][2] == pytest.approx(3.0 * q * L / 8.0, rel=1e-11)
    assert abs(res["reactions"]["A"][4]) == pytest.approx(q * L**2 / 8.0, rel=1e-11)
    assert abs(res["member_end_forces"]["AB"][10]) < 1e-9


@pytest.mark.parametrize(
    ("extra_supports", "expected_Hz"),
    [
        ({"N0": ["ux", "uz", "ry"]}, 0.457),
        ({"N0": ["ux", "uz", "ry"], "N10": ["uz"]}, 2.004),
        ({"N0": ["ux", "uz"], "N10": ["uz"]}, 1.283),
        ({"N0": ["ux", "uz", "ry"], "N10": ["ux", "uz", "ry"]}, 2.907),
    ],
)
def test_sofistik_be25_beam_eigenfrequencies(extra_supports, expected_Hz):
    E, bh, mu = 200e6, 0.01, 0.25
    sec = {"E": E, "G": E / 2.6, "A": bh * bh, "Iy": bh**4 / 12.0, "Iz": bh**4 / 12.0, "J": 0.1406 * bh**4, "mass_per_length": mu}
    nodes = {f"N{k}": [k / 10.0, 0.0, 0.0] for k in range(11)}
    members = [{"id": f"E{k}", "i": f"N{k}", "j": f"N{k+1}", **sec} for k in range(10)]
    supports = {n: ["uy", "rx", "rz"] + extra_supports.get(n, []) for n in nodes}
    res = rc.modal_analysis({"nodes": nodes, "members": members, "supports": supports}, n_modes=1)
    assert res["modes"][0]["frequency_Hz"] == pytest.approx(expected_Hz, rel=1e-3)


def test_sofistik_be57_response_spectrum_and_rayleigh():
    E, L, b, h, rho = 206842e6, 6.096, 0.037026, 0.3556, 104730.0
    sec = {"E": E, "G": E / 2.6, "A": b * h, "Iy": b * h**3 / 12.0, "Iz": h * b**3 / 12.0, "J": 0.3 * h * b**3, "mass_per_length": rho * b * h}
    nodes = {f"N{k}": [k * L / 10.0, 0.0, 0.0] for k in range(11)}
    members = [{"id": f"E{k}", "i": f"N{k}", "j": f"N{k+1}", **sec} for k in range(10)]
    supports = {n: ["uy", "rx", "rz"] for n in nodes}
    supports["N0"] = supports["N0"] + ["ux", "uz"]
    supports["N10"] = supports["N10"] + ["uz"]
    model = {"nodes": nodes, "members": members, "supports": supports}

    modal = rc.modal_analysis(model, n_modes=3)
    mode = max(modal["modes"], key=lambda m: m["effective_mass"]["Z"])
    assert mode["frequency_Hz"] == pytest.approx(6.10, rel=1e-3)
    assert mode["gamma"]["Z"] == pytest.approx(4.0 / math.pi, rel=1e-4)
    assert mode["effective_mass"]["Z"] / modal["total_mass"]["Z"] == pytest.approx(8.0 / math.pi**2, rel=1e-4)

    pts = [(0.20, 2.0), (0.181818, 1.818181), (0.166667, 1.666667), (0.165289, 1.652893), (0.163934, 1.639344), (0.162602, 1.626016)]
    Sa = rc.interpolate_spectrum([(t, s * 10.0) for t, s in pts], mode["period_s"])
    resp = rc.single_mode_spectral_response(model, mode, "Z", Sa)
    assert resp["displacements"]["N5"][2] * 1000.0 == pytest.approx(14.22, rel=2e-3)

    ray = rc.rayleigh_period(model, "Z")
    # Rayleigh upper bound on frequency => T_rayleigh <= T_exact (for lumped mass model)
    lumped_modal = rc.modal_analysis(model, n_modes=1, mass="lumped")
    assert ray["period_s"] <= lumped_modal["modes"][0]["period_s"] * (1.0 + 1e-12)
    assert ray["period_s"] == pytest.approx(lumped_modal["modes"][0]["period_s"], rel=1e-3)


def test_rayleigh_upper_bound_two_storey_frame():
    Ec, Ic, Ib = 2.1e11, 8.356e-5, 1.177e-4
    col = {"E": Ec, "G": 8.1e10, "A": 0.01, "Iy": Ic, "Iz": Ic, "J": 1e-6}
    bm = {"E": Ec, "G": 8.1e10, "A": 0.01, "Iy": Ib, "Iz": Ib, "J": 1e-6}
    model = {
        "nodes": {"B1": [0, 0, 0], "B2": [6, 0, 0], "F1L": [0, 0, 3.5], "F1R": [6, 0, 3.5], "F2L": [0, 0, 7.0], "F2R": [6, 0, 7.0]},
        "members": [
            {"id": "C1L", "i": "B1", "j": "F1L", **col}, {"id": "C1R", "i": "B2", "j": "F1R", **col},
            {"id": "C2L", "i": "F1L", "j": "F2L", **col}, {"id": "C2R", "i": "F1R", "j": "F2R", **col},
            {"id": "G1", "i": "F1L", "j": "F1R", **bm}, {"id": "G2", "i": "F2L", "j": "F2R", **bm},
        ],
        "supports": {
            "B1": list(rc.DOF_NAMES), "B2": list(rc.DOF_NAMES),
            "F1L": ["uy", "rx", "rz"], "F1R": ["uy", "rx", "rz"],
            "F2L": ["uy", "rx", "rz"], "F2R": ["uy", "rx", "rz"],
        },
        "nodal_masses": {"F1L": [12500, 0, 0], "F1R": [12500, 0, 0], "F2L": [12500, 0, 0], "F2R": [12500, 0, 0]},
    }
    ray = rc.rayleigh_period(model, "X")
    mod = rc.modal_analysis(model, n_modes=2, mass="lumped")
    assert ray["period_s"] <= mod["modes"][0]["period_s"] * (1.0 + 1e-12)
    assert ray["period_s"] == pytest.approx(mod["modes"][0]["period_s"], rel=1e-2)


def test_out_of_scope_and_mechanism_rejections():
    sec = {"E": 210e9, "G": 81e9, "A": 0.01, "Iy": 1e-4, "Iz": 1e-4, "J": 1e-5}
    # 1. Unrestrained rigid-body mechanism
    with pytest.raises(ValueError, match="positive definite"):
        rc.analyse_static({"nodes": {"A": [0, 0, 0], "B": [3, 0, 0]}, "members": [{"id": "M", "i": "A", "j": "B", **sec}], "supports": {"A": ["ux", "uy", "uz"]}})
    # 2. Zero-length member
    with pytest.raises(ValueError, match="zero-length"):
        rc.analyse_static({"nodes": {"A": [0, 0, 0], "B": [0, 0, 0]}, "members": [{"id": "M", "i": "A", "j": "B", **sec}], "supports": {"A": list(rc.DOF_NAMES)}})
    # 3. Torsion released at both ends
    with pytest.raises(ValueError, match="torsion released"):
        rc.analyse_static({"nodes": {"A": [0, 0, 0], "B": [3, 0, 0]}, "members": [{"id": "M", "i": "A", "j": "B", **sec, "releases": {"i": ["rx"], "j": ["rx"]}}], "supports": {"A": list(rc.DOF_NAMES), "B": list(rc.DOF_NAMES)}})
    # 4. Collinear z_ref
    with pytest.raises(ValueError, match="parallel"):
        rc.local_axes([0, 0, 0], [0, 0, 5], z_ref=[0, 0, 1])
    # 5. Unsupported member type
    with pytest.raises(ValueError, match="unsupported member type"):
        rc.analyse_static({"nodes": {"A": [0, 0, 0], "B": [3, 0, 0]}, "members": [{"id": "M", "i": "A", "j": "B", "type": "cable", **sec}], "supports": {"A": list(rc.DOF_NAMES)}})


def test_p_delta_sway_sensitivity_regimes():
    r1 = rc.p_delta_sway_sensitivity(1000e3, 200e3, 0.04, 4.0)  # theta = 0.05, alpha_cr = 20
    assert r1["theta"] == pytest.approx(0.05, rel=1e-12)
    assert r1["alpha_cr"] == pytest.approx(20.0, rel=1e-12)
    assert r1["regime"] == "first_order_sufficient"
    r2 = rc.p_delta_sway_sensitivity(1000e3, 100e3, 0.06, 4.0)  # theta = 0.15, alpha_cr = 6.667
    assert r2["regime"] == "amplified_sway_required"
    assert r2["amplification_factor"] == pytest.approx(1.0 / 0.85, rel=1e-12)
    r3 = rc.p_delta_sway_sensitivity(1000e3, 50e3, 0.08, 4.0)  # theta = 0.40, alpha_cr = 2.5
    assert r3["regime"] == "full_nonlinear_second_order_required"


def test_cqc_and_srss_modal_combinations():
    # Identical frequencies => rho = 1.0 => CQC equals absolute sum |R1 + R2|
    assert rc.cqc_correlation(10.0, 10.0, 0.05, 0.05) == pytest.approx(1.0, rel=1e-12)
    assert rc.combine_modal_responses([3.0, 4.0], [10.0, 10.0], method="CQC") == pytest.approx(7.0, rel=1e-12)
    assert rc.combine_modal_responses([3.0, 4.0], [10.0, 10.0], method="SRSS") == pytest.approx(5.0, rel=1e-12)
    # Well-separated frequencies (r = 5.0) => CQC closely approaches SRSS
    cqc_sep = rc.combine_modal_responses([3.0, 4.0], [10.0, 50.0], method="CQC")
    assert cqc_sep == pytest.approx(5.0, rel=5e-3)
