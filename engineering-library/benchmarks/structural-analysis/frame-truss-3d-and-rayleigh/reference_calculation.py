"""Independent 3D linear elastic frame and truss reference solver (SESK).

Standard library only. This module is the independent reference for the
skill ``structural-frame-analysis-3d``; it imports no SESK package code.

Model input is a plain dictionary (JSON friendly)::

    {
      "nodes": {"N1": [x, y, z], ...},
      "members": [
        {"id": "M1", "i": "N1", "j": "N2", "type": "frame" | "truss",
         "E": .., "G": .., "A": .., "Iy": .., "Iz": .., "J": ..,
         "mass_per_length": .. (optional), "polar_radius_sq": .. (optional),
         "z_ref": [x, y, z] (optional),
         "releases": {"i": ["ry", "rz"], "j": ["rx"]} (optional, frame only),
         "loads": [{"w": [wx, wy, wz], "system": "local" | "global"}]}
      ],
      "supports": {"N1": ["ux", "uy", "uz", "rx", "ry", "rz"]},
      "nodal_loads": {"N2": [Fx, Fy, Fz, Mx, My, Mz]},
      "nodal_masses": {"N2": [mx, my, mz]}
    }

Units are consistent user units (for example N, mm, MPa or N, m, kg, Pa).
Sign and axis conventions are stated in ``methodology.md``.
"""

from __future__ import annotations

import copy
import math
from typing import Dict, List, Sequence, Tuple

DOF_NAMES = ("ux", "uy", "uz", "rx", "ry", "rz")
DOF_INDEX = {name: k for k, name in enumerate(DOF_NAMES)}
DIRECTION_INDEX = {"X": 0, "Y": 1, "Z": 2}
RELEASABLE = ("rx", "ry", "rz")
G_ACC = 9.81

Matrix = List[List[float]]


# ---------------------------------------------------------------------------
# Small dense linear algebra helpers
# ---------------------------------------------------------------------------


def zeros(n: int, m: int | None = None) -> Matrix:
    return [[0.0] * (n if m is None else m) for _ in range(n)]


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def cross(a: Sequence[float], b: Sequence[float]) -> List[float]:
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def norm(a: Sequence[float]) -> float:
    return math.sqrt(dot(a, a))


def mat_vec(a: Matrix, v: Sequence[float]) -> List[float]:
    return [dot(row, v) for row in a]


def transpose(a: Matrix) -> Matrix:
    return [list(col) for col in zip(*a)]


def mat_mul(a: Matrix, b: Matrix) -> Matrix:
    bt = transpose(b)
    return [[dot(row, col) for col in bt] for row in a]


def invert_small(a: Matrix) -> Matrix:
    """Gauss-Jordan inverse with partial pivoting (for condensation blocks)."""
    n = len(a)
    aug = [list(map(float, a[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[piv][col]) < 1e-300:
            raise ValueError("singular condensation block: release pattern creates a mechanism")
        aug[col], aug[piv] = aug[piv], aug[col]
        p = aug[col][col]
        aug[col] = [v / p for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0.0:
                fac = aug[r][col]
                aug[r] = [vr - fac * vc for vr, vc in zip(aug[r], aug[col])]
    return [row[n:] for row in aug]


def cholesky(a: Matrix) -> Matrix:
    """Lower-triangular Cholesky factor; rejects non positive definite matrices."""
    n = len(a)
    scale = max((abs(a[i][i]) for i in range(n)), default=1.0) or 1.0
    low = zeros(n)
    for j in range(n):
        s = a[j][j] - sum(low[j][k] * low[j][k] for k in range(j))
        if s <= 1e-13 * scale:
            raise ValueError(
                "stiffness matrix is not positive definite: the structure is unstable "
                "or insufficiently restrained"
            )
        ljj = math.sqrt(s)
        low[j][j] = ljj
        for i in range(j + 1, n):
            low[i][j] = (a[i][j] - sum(low[i][k] * low[j][k] for k in range(j))) / ljj
    return low


def forward_sub(low: Matrix, b: Sequence[float]) -> List[float]:
    n = len(low)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(low[i][k] * y[k] for k in range(i))) / low[i][i]
    return y


def backward_sub_t(low: Matrix, y: Sequence[float]) -> List[float]:
    """Solve L^T x = y."""
    n = len(low)
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (y[i] - sum(low[k][i] * x[k] for k in range(i + 1, n))) / low[i][i]
    return x


def jacobi_eigen(a: Matrix, tol: float = 1e-14, max_sweeps: int = 100) -> Tuple[List[float], Matrix]:
    """Cyclic Jacobi eigen-solution of a real symmetric matrix.

    Returns eigenvalues and a matrix whose columns are the eigenvectors.
    """
    n = len(a)
    a = [row[:] for row in a]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(max_sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        diag = sum(a[i][i] ** 2 for i in range(n)) or 1.0
        if off <= tol * tol * diag:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) < 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2.0 * apq)
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p] = c * vkp - s * vkq
                    v[k][q] = s * vkp + c * vkq
    return [a[i][i] for i in range(n)], v


# ---------------------------------------------------------------------------
# Element formulation
# ---------------------------------------------------------------------------


def local_axes(xi: Sequence[float], xj: Sequence[float], z_ref: Sequence[float] | None = None):
    """Member length and rotation matrix rows (ex, ey, ez).

    ex points from node i to node j. Local z is the component of ``z_ref``
    normal to ex; default ``z_ref`` is global +Z, or global +X for members
    parallel to global Z. Local y = z x x completes a right-handed triad.
    """
    d = [float(xj[k]) - float(xi[k]) for k in range(3)]
    length = norm(d)
    if not length > 0.0:
        raise ValueError("zero-length member")
    ex = [c / length for c in d]
    if z_ref is None:
        z_ref = (1.0, 0.0, 0.0) if abs(ex[2]) > 1.0 - 1e-9 else (0.0, 0.0, 1.0)
    zr = [float(c) for c in z_ref]
    proj = dot(zr, ex)
    ez = [zr[k] - proj * ex[k] for k in range(3)]
    nz = norm(ez)
    if nz < 1e-9:
        raise ValueError("z_ref is parallel to the member axis")
    ez = [c / nz for c in ez]
    ey = cross(ez, ex)
    return length, [ex, ey, ez]


def _put(k: Matrix, i: int, j: int, v: float) -> None:
    k[i][j] += v
    if i != j:
        k[j][i] += v


def frame_local_stiffness(E: float, G: float, A: float, Iy: float, Iz: float, J: float, L: float) -> Matrix:
    """12x12 Euler-Bernoulli space-frame stiffness, local DOF order ux uy uz rx ry rz (i, j)."""
    k = zeros(12)
    ea, gj = E * A / L, G * J / L
    _put(k, 0, 0, ea); _put(k, 0, 6, -ea); _put(k, 6, 6, ea)
    _put(k, 3, 3, gj); _put(k, 3, 9, -gj); _put(k, 9, 9, gj)
    a, b, c, d = 12 * E * Iz / L**3, 6 * E * Iz / L**2, 4 * E * Iz / L, 2 * E * Iz / L
    _put(k, 1, 1, a); _put(k, 1, 5, b); _put(k, 1, 7, -a); _put(k, 1, 11, b)
    _put(k, 5, 5, c); _put(k, 5, 7, -b); _put(k, 5, 11, d)
    _put(k, 7, 7, a); _put(k, 7, 11, -b); _put(k, 11, 11, c)
    a, b, c, d = 12 * E * Iy / L**3, 6 * E * Iy / L**2, 4 * E * Iy / L, 2 * E * Iy / L
    _put(k, 2, 2, a); _put(k, 2, 4, -b); _put(k, 2, 8, -a); _put(k, 2, 10, -b)
    _put(k, 4, 4, c); _put(k, 4, 8, b); _put(k, 4, 10, d)
    _put(k, 8, 8, a); _put(k, 8, 10, b); _put(k, 10, 10, c)
    return k


def truss_local_stiffness(E: float, A: float, L: float) -> Matrix:
    k = zeros(12)
    ea = E * A / L
    _put(k, 0, 0, ea); _put(k, 0, 6, -ea); _put(k, 6, 6, ea)
    return k


def udl_equivalent_nodal_loads(wx: float, wy: float, wz: float, L: float) -> List[float]:
    """Work-equivalent nodal loads (local) of a uniform member load (force per length)."""
    f = [0.0] * 12
    f[0] = f[6] = wx * L / 2.0
    f[1] = f[7] = wy * L / 2.0
    f[5], f[11] = wy * L**2 / 12.0, -wy * L**2 / 12.0
    f[2] = f[8] = wz * L / 2.0
    f[4], f[10] = -wz * L**2 / 12.0, wz * L**2 / 12.0
    return f


def frame_consistent_mass(m: float, L: float, r2: float) -> Matrix:
    """12x12 consistent mass (m = mass per length, r2 = polar radius of gyration squared)."""
    M = zeros(12)
    c = m * L / 420.0
    _put(M, 0, 0, 140 * c); _put(M, 0, 6, 70 * c); _put(M, 6, 6, 140 * c)
    _put(M, 3, 3, 140 * r2 * c); _put(M, 3, 9, 70 * r2 * c); _put(M, 9, 9, 140 * r2 * c)
    _put(M, 1, 1, 156 * c); _put(M, 1, 5, 22 * L * c); _put(M, 1, 7, 54 * c); _put(M, 1, 11, -13 * L * c)
    _put(M, 5, 5, 4 * L * L * c); _put(M, 5, 7, 13 * L * c); _put(M, 5, 11, -3 * L * L * c)
    _put(M, 7, 7, 156 * c); _put(M, 7, 11, -22 * L * c); _put(M, 11, 11, 4 * L * L * c)
    _put(M, 2, 2, 156 * c); _put(M, 2, 4, -22 * L * c); _put(M, 2, 8, 54 * c); _put(M, 2, 10, 13 * L * c)
    _put(M, 4, 4, 4 * L * L * c); _put(M, 4, 8, -13 * L * c); _put(M, 4, 10, -3 * L * L * c)
    _put(M, 8, 8, 156 * c); _put(M, 8, 10, 22 * L * c); _put(M, 10, 10, 4 * L * L * c)
    return M


def truss_consistent_mass(m: float, L: float) -> Matrix:
    M = zeros(12)
    c = m * L / 6.0
    for t in range(3):
        _put(M, t, t, 2 * c); _put(M, t, 6 + t, c); _put(M, 6 + t, 6 + t, 2 * c)
    return M


def lumped_mass(m: float, L: float) -> Matrix:
    M = zeros(12)
    for t in (0, 1, 2, 6, 7, 8):
        M[t][t] = m * L / 2.0
    return M


def condense(k: Matrix, f: Sequence[float], released: Sequence[int]) -> Tuple[Matrix, List[float]]:
    """Static condensation of released local DOFs (moment or torsion releases)."""
    if not released:
        return [row[:] for row in k], list(f)
    rel = list(released)
    keep = [i for i in range(12) if i not in rel]
    inv = invert_small([[k[p][q] for q in rel] for p in rel])
    kc = zeros(12)
    fc = [0.0] * 12
    for a in keep:
        ka = [sum(k[a][rel[p]] * inv[p][q] for p in range(len(rel))) for q in range(len(rel))]
        fc[a] = f[a] - sum(ka[q] * f[rel[q]] for q in range(len(rel)))
        for b in keep:
            kc[a][b] = k[a][b] - sum(ka[q] * k[rel[q]][b] for q in range(len(rel)))
    return kc, fc


def _transformation(rot: Matrix) -> Matrix:
    t = zeros(12)
    for blk in range(4):
        for r in range(3):
            for c in range(3):
                t[3 * blk + r][3 * blk + c] = rot[r][c]
    return t


# ---------------------------------------------------------------------------
# Model preparation and assembly
# ---------------------------------------------------------------------------


def _validate_positive(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return float(value)


def prepare(model: dict) -> dict:
    nodes = model["nodes"]
    order = list(nodes.keys())
    index = {name: k for k, name in enumerate(order)}
    members = []
    for mem in model["members"]:
        mtype = mem.get("type", "frame")
        if mtype not in ("frame", "truss"):
            raise ValueError(f"unsupported member type: {mtype}")
        L, rot = local_axes(nodes[mem["i"]], nodes[mem["j"]], mem.get("z_ref"))
        E = _validate_positive("E", mem["E"])
        A = _validate_positive("A", mem["A"])
        if mtype == "frame":
            G = _validate_positive("G", mem["G"])
            Iy = _validate_positive("Iy", mem["Iy"])
            Iz = _validate_positive("Iz", mem["Iz"])
            J = _validate_positive("J", mem["J"])
            k = frame_local_stiffness(E, G, A, Iy, Iz, J, L)
        else:
            if mem.get("releases") or mem.get("loads"):
                raise ValueError("truss members take neither releases nor member loads")
            Iy = Iz = J = 0.0
            k = truss_local_stiffness(E, A, L)
        f = [0.0] * 12
        for load in mem.get("loads", []):
            w = [float(c) for c in load["w"]]
            system = load.get("system", "local")
            if system == "global":
                w = mat_vec(rot, w)
            elif system != "local":
                raise ValueError(f"unknown load system: {system}")
            fl = udl_equivalent_nodal_loads(w[0], w[1], w[2], L)
            f = [a + b for a, b in zip(f, fl)]
        released: List[int] = []
        rel = mem.get("releases", {})
        for end, offset in (("i", 0), ("j", 6)):
            for name in rel.get(end, []):
                if name not in RELEASABLE:
                    raise ValueError(f"only rotational releases are supported, got {name}")
                released.append(offset + DOF_INDEX[name])
        if 3 in released and 9 in released:
            raise ValueError("torsion released at both ends creates a mechanism")
        kc, fc = condense(k, f, sorted(released))
        m = float(mem.get("mass_per_length", 0.0))
        r2 = float(mem.get("polar_radius_sq", (Iy + Iz) / A if mtype == "frame" else 0.0))
        members.append(
            {
                "id": mem["id"], "type": mtype, "i": index[mem["i"]], "j": index[mem["j"]],
                "L": L, "rot": rot, "T": _transformation(rot), "k": kc, "f": fc,
                "released": sorted(released), "m": m, "r2": r2, "load_total_global": None,
                "loads_raw": mem.get("loads", []),
            }
        )
    return {"order": order, "index": index, "members": members}


def _dofs(mem: dict) -> List[int]:
    return [6 * mem["i"] + k for k in range(6)] + [6 * mem["j"] + k for k in range(6)]


def _restrained(model: dict, prep: dict) -> set:
    fixed = set()
    for node, dofs in model.get("supports", {}).items():
        for name in dofs:
            fixed.add(6 * prep["index"][node] + DOF_INDEX[name])
    return fixed


def assemble(model: dict, prep: dict, mass: str | None = None):
    n = 6 * len(prep["order"])
    K = zeros(n)
    F = [0.0] * n
    M = zeros(n) if mass else None
    for mem in prep["members"]:
        T = mem["T"]
        Tt = transpose(T)
        kg = mat_mul(Tt, mat_mul(mem["k"], T))
        fg = mat_vec(Tt, mem["f"])
        dofs = _dofs(mem)
        for a in range(12):
            F[dofs[a]] += fg[a]
            for b in range(12):
                K[dofs[a]][dofs[b]] += kg[a][b]
        if mass and mem["m"] > 0.0:
            if mass == "lumped":
                ml = lumped_mass(mem["m"], mem["L"])
            elif mem["type"] == "truss":
                ml = truss_consistent_mass(mem["m"], mem["L"])
            else:
                ml = frame_consistent_mass(mem["m"], mem["L"], mem["r2"])
            mg = mat_mul(Tt, mat_mul(ml, T))
            for a in range(12):
                for b in range(12):
                    M[dofs[a]][dofs[b]] += mg[a][b]
    for node, load in model.get("nodal_loads", {}).items():
        base = 6 * prep["index"][node]
        for k, v in enumerate(load):
            F[base + k] += float(v)
    if mass:
        for node, mvals in model.get("nodal_masses", {}).items():
            base = 6 * prep["index"][node]
            for k, v in enumerate(mvals):
                M[base + k][base + k] += float(v)
    return K, F, M


def _active_dofs(K: Matrix, fixed: set) -> Tuple[List[int], List[int]]:
    free = [d for d in range(len(K)) if d not in fixed]
    inactive = [d for d in free if all(K[d][c] == 0.0 for c in range(len(K)))]
    active = [d for d in free if d not in inactive]
    return active, inactive


def _node_vectors(prep: dict, vec: Sequence[float]) -> Dict[str, List[float]]:
    return {name: list(vec[6 * k: 6 * k + 6]) for k, name in enumerate(prep["order"])}


def member_end_forces(prep: dict, U: Sequence[float], include_member_loads: bool = True) -> Dict[str, List[float]]:
    """Local member end forces (force on member from node), order ux..rz at i then j."""
    out = {}
    for mem in prep["members"]:
        ue = [U[d] for d in _dofs(mem)]
        ul = mat_vec(mem["T"], ue)
        fl = mat_vec(mem["k"], ul)
        if include_member_loads:
            fl = [a - b for a, b in zip(fl, mem["f"])]
        out[mem["id"]] = fl
    return out


# ---------------------------------------------------------------------------
# Analyses
# ---------------------------------------------------------------------------


def analyse_static(model: dict) -> dict:
    prep = prepare(model)
    K, F, _ = assemble(model, prep)
    fixed = _restrained(model, prep)
    active, inactive = _active_dofs(K, fixed)
    for d in inactive:
        if F[d] != 0.0:
            raise ValueError(f"load applied to a DOF without stiffness (node {prep['order'][d // 6]}, {DOF_NAMES[d % 6]})")
    Kaa = [[K[a][b] for b in active] for a in active]
    low = cholesky(Kaa)
    ua = backward_sub_t(low, forward_sub(low, [F[a] for a in active]))
    U = [0.0] * len(K)
    for a, val in zip(active, ua):
        U[a] = val
    KU = mat_vec(K, U)
    reactions_vec = [KU[d] - F[d] if d in fixed else 0.0 for d in range(len(K))]
    reactions = {
        name: reactions_vec[6 * k: 6 * k + 6]
        for k, name in enumerate(prep["order"])
        if name in model.get("supports", {})
    }
    # Global equilibrium of applied loads and reactions about the origin.
    res = [0.0] * 6
    for k, name in enumerate(prep["order"]):
        xyz = [float(c) for c in model["nodes"][name]]
        tot = [F[6 * k + c] + reactions_vec[6 * k + c] for c in range(6)]
        for c in range(3):
            res[c] += tot[c]
        mom = cross(xyz, tot[:3])
        for c in range(3):
            res[3 + c] += tot[3 + c] + mom[c]
    return {
        "displacements": _node_vectors(prep, U),
        "reactions": reactions,
        "member_end_forces": member_end_forces(prep, U),
        "equilibrium_residual": res,
        "inactive_dofs": [(prep["order"][d // 6], DOF_NAMES[d % 6]) for d in inactive],
        "_U": U,
        "_prep": prep,
    }


def modal_analysis(model: dict, n_modes: int | None = None, mass: str = "consistent") -> dict:
    if mass not in ("consistent", "lumped"):
        raise ValueError("mass must be 'consistent' or 'lumped'")
    prep = prepare(model)
    K, _, M = assemble(model, prep, mass=mass)
    fixed = _restrained(model, prep)
    active, _ = _active_dofs(K, fixed)
    n = len(active)
    Kaa = [[K[a][b] for b in active] for a in active]
    Maa = [[M[a][b] for b in active] for a in active]
    low = cholesky(Kaa)
    B_cols = [forward_sub(low, col) for col in transpose(Maa)]  # B_cols[i] = column i of B = L^-1 M
    A_cols = [forward_sub(low, row) for row in transpose(B_cols)]  # L^-1 B^T = L^-1 M L^-T (columns)
    A = [[0.5 * (A_cols[j][i] + A_cols[i][j]) for j in range(n)] for i in range(n)]
    mu, vecs = jacobi_eigen(A)
    order = sorted(range(n), key=lambda i: -mu[i])
    tol = 1e-12 * max(abs(v) for v in mu)
    n_total = len(K)
    influence_full = {
        d: [1.0 if k % 6 == label else 0.0 for k in range(n_total)]
        for d, label in DIRECTION_INDEX.items()
    }
    total_mass = {d: dot(r, mat_vec(M, r)) for d, r in influence_full.items()}
    modes = []
    for idx in order:
        if mu[idx] <= tol:
            continue
        y = [vecs[r][idx] for r in range(n)]
        phi = backward_sub_t(low, y)
        trans = [abs(phi[k]) if active[k] % 6 < 3 else 0.0 for k in range(n)]
        kmax = max(range(n), key=lambda k: trans[k])
        scale = phi[kmax] if trans[kmax] > 0 else max(phi, key=abs)
        phi = [v / scale for v in phi]
        full = [0.0] * n_total
        for a, val in zip(active, phi):
            full[a] = val
        Mphi_full = mat_vec(M, full)
        gen_mass = dot(full, Mphi_full)
        omega = 1.0 / math.sqrt(mu[idx])
        gamma = {d: dot(Mphi_full, r) / gen_mass for d, r in influence_full.items()}
        meff = {d: dot(Mphi_full, r) ** 2 / gen_mass for d, r in influence_full.items()}
        modes.append(
            {
                "omega": omega,
                "frequency_Hz": omega / (2.0 * math.pi),
                "period_s": 2.0 * math.pi / omega,
                "shape": _node_vectors(prep, full),
                "gamma": gamma,
                "effective_mass": meff,
                "_phi_full": full,
            }
        )
        if n_modes is not None and len(modes) >= n_modes:
            break
    return {"modes": modes, "total_mass": total_mass, "_prep": prep}


def lumped_node_masses(model: dict) -> Dict[str, float]:
    """Translational mass per node: nodal masses (max component) plus half of each member mass."""
    masses = {name: 0.0 for name in model["nodes"]}
    for mem in model["members"]:
        m = float(mem.get("mass_per_length", 0.0))
        if m > 0.0:
            L, _ = local_axes(model["nodes"][mem["i"]], model["nodes"][mem["j"]], mem.get("z_ref"))
            masses[mem["i"]] += m * L / 2.0
            masses[mem["j"]] += m * L / 2.0
    for node, mvals in model.get("nodal_masses", {}).items():
        masses[node] += float(max(mvals[:3]))
    return masses


def rayleigh_period(model: dict, direction: str, g: float = G_ACC) -> dict:
    """Rayleigh fundamental period from static deflections under F_i = m_i g in ``direction``."""
    if direction not in DIRECTION_INDEX:
        raise ValueError("direction must be X, Y or Z")
    c = DIRECTION_INDEX[direction]
    masses = lumped_node_masses(model)
    load_model = copy.deepcopy(model)
    load_model["nodal_loads"] = {}
    for mem in load_model["members"]:
        mem.pop("loads", None)
    for node, m in masses.items():
        if m > 0.0:
            vec = [0.0] * 6
            vec[c] = m * g
            load_model["nodal_loads"][node] = vec
    res = analyse_static(load_model)
    num = sum(m * res["displacements"][n][c] ** 2 for n, m in masses.items())
    den = sum(m * g * res["displacements"][n][c] for n, m in masses.items())
    if not den > 0.0:
        raise ValueError("Rayleigh quotient undefined: no positive work of the lateral forces")
    period = 2.0 * math.pi * math.sqrt(num / den)
    return {"period_s": period, "displacements": {n: res["displacements"][n][c] for n in masses}, "masses": masses}


def single_mode_spectral_response(model: dict, mode: dict, direction: str, Sa: float) -> dict:
    """Peak response of one mode to spectral acceleration Sa (consistent units)."""
    gamma = mode["gamma"][direction]
    factor = gamma * Sa / mode["omega"] ** 2
    U = [factor * v for v in mode["_phi_full"]]
    prep = prepare(model)
    return {
        "displacements": _node_vectors(prep, U),
        "member_end_forces": member_end_forces(prep, U, include_member_loads=False),
        "spectral_displacement": Sa / mode["omega"] ** 2,
    }


def interpolate_spectrum(points: Sequence[Sequence[float]], period: float) -> float:
    """Linear interpolation of (T, Sa) points; rejects periods outside the given range."""
    pts = sorted((float(t), float(s)) for t, s in points)
    if not pts[0][0] <= period <= pts[-1][0]:
        raise ValueError("period outside the tabulated spectrum")
    for (t0, s0), (t1, s1) in zip(pts, pts[1:]):
        if t0 <= period <= t1:
            return s0 + (s1 - s0) * (period - t0) / (t1 - t0)
    return pts[-1][1]


def p_delta_sway_sensitivity(
    storey_vertical_load_N: float,
    storey_horizontal_shear_N: float,
    storey_drift_m: float,
    storey_height_m: float,
) -> dict:
    """EN 1993-1-1 §5.2.1(4)B (alpha_cr) and EN 1998-1 §4.4.2.2 (theta) sway sensitivity."""
    P = _validate_positive("storey_vertical_load_N", storey_vertical_load_N)
    V = _validate_positive("storey_horizontal_shear_N", storey_horizontal_shear_N)
    dr = _validate_positive("storey_drift_m", storey_drift_m)
    h = _validate_positive("storey_height_m", storey_height_m)
    theta = (P * dr) / (V * h)
    alpha_cr = 1.0 / theta
    if theta <= 0.10:
        regime, k_amp = "first_order_sufficient", 1.0
    elif theta <= 0.20:
        regime, k_amp = "amplified_sway_required", 1.0 / (1.0 - theta)
    elif theta <= 1.0 / 3.0:
        regime, k_amp = "ec3_amplified_only_ec8_second_order_required", 1.0 / (1.0 - theta)
    else:
        regime, k_amp = "full_nonlinear_second_order_required", float("inf")
    return {"theta": theta, "alpha_cr": alpha_cr, "amplification_factor": k_amp, "regime": regime}


def cqc_correlation(omega_i: float, omega_j: float, xi_i: float = 0.05, xi_j: float = 0.05) -> float:
    """Der Kiureghian (1981) CQC modal correlation coefficient rho_ij (EN 1998-1 §4.3.3.3.2)."""
    wi = _validate_positive("omega_i", omega_i)
    wj = _validate_positive("omega_j", omega_j)
    xi = _validate_positive("xi_i", xi_i)
    xj = _validate_positive("xi_j", xi_j)
    r = wj / wi
    num = 8.0 * math.sqrt(xi * xj) * (xi + r * xj) * (r ** 1.5)
    den = (1.0 - r * r) ** 2 + 4.0 * xi * xj * r * (1.0 + r * r) + 4.0 * (xi * xi + xj * xj) * (r * r)
    return num / den


def combine_modal_responses(
    modal_values: Sequence[float],
    omegas: Sequence[float],
    method: str = "CQC",
    damping_ratio: float = 0.05,
) -> float:
    """Combine modal peak responses by SRSS or CQC (EN 1998-1 §4.3.3.3.2)."""
    if len(modal_values) != len(omegas) or not modal_values:
        raise ValueError("modal_values and omegas must be non-empty sequences of equal length")
    if method == "SRSS":
        return math.sqrt(sum(float(v) ** 2 for v in modal_values))
    if method == "CQC":
        total = 0.0
        for i, vi in enumerate(modal_values):
            for j, vj in enumerate(modal_values):
                rho = cqc_correlation(omegas[i], omegas[j], damping_ratio, damping_ratio)
                total += rho * float(vi) * float(vj)
        return math.sqrt(max(total, 0.0))
    raise ValueError("method must be 'SRSS' or 'CQC'")
