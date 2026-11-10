"""Output maximization version of the three dimensional packing MIP for one contour.

Follows the structure of Paquay, Schyns and Limbourg (2016) and Chen, Lee and Shen
(1995): continuous corner coordinates, a loading binary per box, an orientation binary
for the turn around the vertical axis and six relative position binaries per pair of
boxes with big M non overlap constraints. The contour's half spaces are imposed on the
worst corner of each loaded box.

Support is optional: "none" (geometric relaxation, an upper bound for any heuristic that
also enforces support) or "center" (the center of a box base must rest on the floor or on
the top face of a loaded box). The center of gravity constraint is not modeled, which
again makes the MIP a relaxation. Gaps against it therefore overstate the true gap.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import BoxType, Placement, ULDType


@dataclass
class MIPResult:
    status: str
    objective: Optional[float]
    bound: Optional[float]
    loaded: Dict[str, int]
    placements: List[Placement]
    runtime_s: float
    n_boxes: int
    n_binaries: int
    notes: List[str] = field(default_factory=list)


def solve_packing_mip(
    types: Dict[str, BoxType],
    demand: Dict[str, int],
    uld: ULDType,
    weight_cap: Optional[float] = None,
    objective: str = "volume",
    support: str = "none",
    time_limit: float = 60.0,
    solver: str = "highs",
) -> MIPResult:
    import pulp

    from ..loading.aircraft import make_solver

    t0 = time.perf_counter()
    boxes: List[BoxType] = []
    for tid, q in demand.items():
        boxes.extend([types[tid]] * int(q))
    n = len(boxes)
    L, W, H = uld.length, uld.width, uld.height
    cap = uld.payload_kg if weight_cap is None else weight_cap
    prob = pulp.LpProblem("uld_packing", pulp.LpMaximize)
    s = [pulp.LpVariable(f"s{i}", cat="Binary") for i in range(n)]
    x = [pulp.LpVariable(f"x{i}", 0, L) for i in range(n)]
    y = [pulp.LpVariable(f"y{i}", 0, W) for i in range(n)]
    z = [pulp.LpVariable(f"z{i}", 0, H) for i in range(n)]
    r = []
    lx, ly, lz = [], [], []
    nbin = n
    for i, b in enumerate(boxes):
        if b.orientation != "fixed" and abs(b.length - b.width) > 1e-9:
            ri = pulp.LpVariable(f"r{i}", cat="Binary")
            nbin += 1
            lx.append(b.length + (b.width - b.length) * ri)
            ly.append(b.width + (b.length - b.width) * ri)
        else:
            ri = None
            lx.append(b.length)
            ly.append(b.width)
        r.append(ri)
        lz.append(b.height)
    Mx, My, Mz = L + max(max(b.length, b.width) for b in boxes), W + max(max(b.length, b.width) for b in boxes), H + max(b.height for b in boxes)
    val = [(b.volume / 1e3 if objective == "volume" else b.objective_value) for b in boxes]
    prob += pulp.lpSum(v * si for v, si in zip(val, s))
    for i in range(n):
        prob += x[i] + lx[i] <= L + Mx * (1 - s[i])
        prob += y[i] + ly[i] <= W + My * (1 - s[i])
        prob += z[i] + lz[i] <= H + Mz * (1 - s[i])
        for h in uld.halfspaces:
            X = x[i] + lx[i] if h.ax > 0 else x[i]
            Y = y[i] + ly[i] if h.ay > 0 else y[i]
            Z = z[i] + lz[i] if h.az > 0 else z[i]
            Mh = abs(h.ax) * Mx + abs(h.ay) * My + abs(h.az) * Mz + abs(h.b)
            prob += h.ax * X + h.ay * Y + h.az * Z <= h.b + Mh * (1 - s[i])
    prob += pulp.lpSum(b.weight * si for b, si in zip(boxes, s)) <= cap
    for i in range(n):
        for j in range(i + 1, n):
            p = [pulp.LpVariable(f"p{i}_{j}_{k}", cat="Binary") for k in range(6)]
            nbin += 6
            prob += x[i] + lx[i] <= x[j] + Mx * (1 - p[0])
            prob += x[j] + lx[j] <= x[i] + Mx * (1 - p[1])
            prob += y[i] + ly[i] <= y[j] + My * (1 - p[2])
            prob += y[j] + ly[j] <= y[i] + My * (1 - p[3])
            prob += z[i] + lz[i] <= z[j] + Mz * (1 - p[4])
            prob += z[j] + lz[j] <= z[i] + Mz * (1 - p[5])
            prob += pulp.lpSum(p) >= s[i] + s[j] - 1
            if boxes[i].id == boxes[j].id:
                prob += s[i] >= s[j]  # symmetry breaking between identical boxes
    if support == "center":
        for i in range(n):
            f = pulp.LpVariable(f"floor{i}", cat="Binary")
            prob += z[i] <= Mz * (1 - f)
            qs = []
            for j in range(n):
                if i == j:
                    continue
                q = pulp.LpVariable(f"q{i}_{j}", cat="Binary")
                nbin += 1
                qs.append(q)
                prob += q <= s[j]
                prob += z[i] - z[j] - lz[j] <= Mz * (1 - q)
                prob += z[j] + lz[j] - z[i] <= Mz * (1 - q)
                prob += x[i] + 0.5 * lx[i] >= x[j] - Mx * (1 - q)
                prob += x[i] + 0.5 * lx[i] <= x[j] + lx[j] + Mx * (1 - q)
                prob += y[i] + 0.5 * ly[i] >= y[j] - My * (1 - q)
                prob += y[i] + 0.5 * ly[i] <= y[j] + ly[j] + My * (1 - q)
            prob += f + pulp.lpSum(qs) >= s[i]
    sol = make_solver(solver, time_limit)
    prob.solve(sol)
    status = pulp.LpStatus[prob.status]
    obj = pulp.value(prob.objective)
    status, bound = solver_status(prob, status)
    if status == "Optimal" and obj is not None:
        bound = obj
    loaded: Dict[str, int] = {}
    placements: List[Placement] = []
    for i, b in enumerate(boxes):
        if s[i].value() is not None and s[i].value() > 0.5:
            loaded[b.id] = loaded.get(b.id, 0) + 1
            rot = r[i] is not None and r[i].value() > 0.5
            dx, dy = (b.width, b.length) if rot else (b.length, b.width)
            placements.append(Placement(b.id, x[i].value(), y[i].value(), z[i].value(), dx, dy, b.height, b.weight, b.product, i, i))
    return MIPResult(status, obj, bound, loaded, placements, time.perf_counter() - t0, n, nbin)


def solver_status(prob, pulp_status: str):
    """True termination status and best bound. PuLP reports a HiGHS run stopped by the
    time limit with an incumbent as 'Optimal'; the solver model tells the difference."""
    model = getattr(prob, "solverModel", None)
    try:
        if model is not None and hasattr(model, "getModelStatus"):
            ms = model.modelStatusToString(model.getModelStatus())
            info = model.getInfo()
            bound = float(info.mip_dual_bound)
            # PuLP hands a maximization to HiGHS as a minimization of the negated
            # objective, so the bound comes back with the opposite sign. Both models here
            # maximize a nonnegative objective, so the upper bound is its absolute value.
            if prob.sense == -1:
                bound = abs(bound)
            if "optimal" in ms.lower():
                return "Optimal", bound
            if "time limit" in ms.lower():
                return "TimeLimit", bound
            return ms, bound
        if model is not None and hasattr(model, "ObjBound"):  # gurobipy
            st = "Optimal" if model.Status == 2 else ("TimeLimit" if model.Status == 9 else str(model.Status))
            return st, float(model.ObjBound)
    except Exception:
        pass
    return pulp_status, None


def knapsack_bound(types: Dict[str, BoxType], demand: Dict[str, int], uld: ULDType, weight_cap: Optional[float] = None,
                   objective: str = "volume") -> float:
    """Linear relaxation of the volume and weight knapsack: a valid upper bound for any
    instance size (no geometry)."""
    import pulp

    cap = uld.payload_kg if weight_cap is None else weight_cap
    V = uld.usable_volume()
    prob = pulp.LpProblem("knapsack_bound", pulp.LpMaximize)
    q = {t: pulp.LpVariable(f"q{k}", 0, demand[t]) for k, t in enumerate(demand)}
    val = {t: (types[t].volume / 1e3 if objective == "volume" else types[t].objective_value) for t in demand}
    prob += pulp.lpSum(val[t] * q[t] for t in demand)
    prob += pulp.lpSum(types[t].volume * q[t] for t in demand) <= V
    prob += pulp.lpSum(types[t].weight * q[t] for t in demand) <= cap
    prob.solve(pulp.HiGHS(msg=False))
    return float(pulp.value(prob.objective) or 0.0)
