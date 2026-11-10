"""Weight and balance assignment of built contours to positions (after Desai et al., 2023).

Model (binary a[u, p] = contour u at position p):
    minimize   d                                   deviation of the cargo moment from target
    subject to sum_p a[u, p] = 1                    every contour gets one position
               sum_u a[u, p] <= 1                   one contour per position
               a[u, p] = 0 if not compatible        ULD type and height must suit the position
               w_u a[u, p] <= max_kg[p]             position weight limit
               -d <= sum w_u (arm_p - target) a <= d
               fwd W <= sum w_u arm_p a <= aft W    cargo center of gravity inside the envelope
               |sum w_u lat_p a| <= lateral limit   lateral imbalance
               sum_{p in G} w_u a[u, p] <= max_G     row, zone and cumulative limits
Desai et al. (2023) also model cumulative shear, fuel stages and crushable cargo; those
need the airline's weight and balance manual and are left out. A greedy rule (heaviest
contour first, to the free position that keeps the running moment closest to target)
gives a starting solution and the fallback when no solver is available.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..config import Aircraft, Position


@dataclass
class ULDItem:
    uld_id: str
    base_code: str
    height: float
    gross_kg: float


@dataclass
class Assignment:
    positions: Dict[str, str]  # uld_id -> position id
    method: str
    cg_arm_m: Optional[float]
    deviation_kg_m: float
    lateral_kg_m: float
    feasible: bool
    runtime_s: float
    messages: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "positions": self.positions,
            "method": self.method,
            "cargo_cg_arm_m": None if self.cg_arm_m is None else round(self.cg_arm_m, 3),
            "deviation_kg_m": round(self.deviation_kg_m, 1),
            "lateral_moment_kg_m": round(self.lateral_kg_m, 1),
            "feasible": self.feasible,
            "runtime_s": round(self.runtime_s, 3),
            "messages": self.messages,
        }


def compatible(item: ULDItem, pos: Position, catalog_heights: Dict[str, float]) -> bool:
    if item.base_code not in pos.uld_types:
        return False
    limit = pos.max_height if pos.max_height is not None else catalog_heights.get(item.base_code, item.height)
    return item.height <= limit + 1e-6


def _summary(ac: Aircraft, items: List[ULDItem], assign: Dict[str, str]):
    pos = {p.id: p for p in ac.positions}
    W = sum(i.gross_kg for i in items)
    if W <= 0:
        return None, 0.0, 0.0
    m = sum(i.gross_kg * pos[assign[i.uld_id]].arm_m for i in items)
    lat = sum(i.gross_kg * pos[assign[i.uld_id]].lat_m for i in items)
    target = ac.cg_target_arm_m if ac.cg_target_arm_m is not None else m / W
    return m / W, abs(m - target * W), lat


def _check(ac: Aircraft, items: List[ULDItem], assign: Dict[str, str], heights: Dict[str, float]) -> List[str]:
    msgs = []
    pos = {p.id: p for p in ac.positions}
    if len(set(assign.values())) != len(assign):
        msgs.append("two contours share a position")
    for i in items:
        p = pos.get(assign.get(i.uld_id, ""))
        if p is None:
            msgs.append(f"{i.uld_id} has no position")
            continue
        if not compatible(i, p, heights):
            msgs.append(f"{i.uld_id} is not compatible with {p.id}")
        if p.max_kg is not None and i.gross_kg > p.max_kg + 1e-6:
            msgs.append(f"{i.uld_id} exceeds the limit of {p.id}")
    W = sum(i.gross_kg for i in items)
    if W > ac.payload_kg + 1e-6:
        msgs.append(f"total {W:.0f} kg exceeds the payload {ac.payload_kg:.0f} kg")
    for g in ac.groups:
        load = sum(i.gross_kg for i in items if assign.get(i.uld_id) in g.positions)
        if load > g.max_kg + 1e-6:
            msgs.append(f"{g.name}: {load:.0f} kg above the limit of {g.max_kg:.0f} kg")
    cg, _, lat = _summary(ac, items, assign) if not msgs else (None, 0, 0)
    if cg is not None:
        if ac.cg_fwd_limit_arm_m is not None and cg < ac.cg_fwd_limit_arm_m - 1e-6:
            msgs.append("cargo center of gravity forward of the limit")
        if ac.cg_aft_limit_arm_m is not None and cg > ac.cg_aft_limit_arm_m + 1e-6:
            msgs.append("cargo center of gravity aft of the limit")
        if ac.lateral_imbalance_max_kg_m is not None and abs(lat) > ac.lateral_imbalance_max_kg_m + 1e-6:
            msgs.append("lateral imbalance above the limit")
    return msgs


def assign_greedy(ac: Aircraft, items: List[ULDItem], heights: Dict[str, float]) -> Assignment:
    t0 = time.perf_counter()
    target = ac.cg_target_arm_m if ac.cg_target_arm_m is not None else sum(p.arm_m for p in ac.positions) / len(ac.positions)
    free = list(ac.positions)
    assign: Dict[str, str] = {}
    moment, lat = 0.0, 0.0
    msgs = []
    group_load = [0.0] * len(ac.groups)

    def groups_ok(p: Position, w: float) -> bool:
        return all(group_load[k] + w <= g.max_kg + 1e-6 for k, g in enumerate(ac.groups) if p.id in g.positions)

    for it in sorted(items, key=lambda i: -i.gross_kg):
        opts = [p for p in free if compatible(it, p, heights) and (p.max_kg is None or it.gross_kg <= p.max_kg)
                and groups_ok(p, it.gross_kg)]
        if not opts:
            msgs.append(f"no free compatible position for {it.uld_id}")
            continue
        best = min(opts, key=lambda p: (abs(moment + it.gross_kg * (p.arm_m - target)), abs(lat + it.gross_kg * p.lat_m), abs(p.arm_m - target)))
        assign[it.uld_id] = best.id
        moment += it.gross_kg * (best.arm_m - target)
        lat += it.gross_kg * best.lat_m
        for k, g in enumerate(ac.groups):
            if best.id in g.positions:
                group_load[k] += it.gross_kg
        free.remove(best)
    placed = [i for i in items if i.uld_id in assign]
    cg, dev, latm = _summary(ac, placed, assign)
    msgs += _check(ac, placed, assign, heights)
    return Assignment(assign, "greedy", cg, dev, latm, not msgs, time.perf_counter() - t0, msgs)


def assign_mip(ac: Aircraft, items: List[ULDItem], heights: Dict[str, float], time_limit: float = 20.0,
               solver: str = "highs", gap_abs_kg_m: float = 500.0) -> Assignment:
    """Exact assignment. The objective is a moment, so the stopping gap is absolute:
    500 kg m is a 1 cm shift of the center of gravity of a 50 t load."""
    import pulp

    t0 = time.perf_counter()
    target = ac.cg_target_arm_m if ac.cg_target_arm_m is not None else sum(p.arm_m for p in ac.positions) / len(ac.positions)
    prob = pulp.LpProblem("weight_and_balance", pulp.LpMinimize)
    pairs = [(i, p) for i in items for p in ac.positions
             if compatible(i, p, heights) and (p.max_kg is None or i.gross_kg <= p.max_kg)]
    a = {(i.uld_id, p.id): pulp.LpVariable(f"a_{k}", cat="Binary") for k, (i, p) in enumerate(pairs)}
    d = pulp.LpVariable("dev", lowBound=0)
    prob += d
    for i in items:
        vs = [a[(i.uld_id, p.id)] for p in ac.positions if (i.uld_id, p.id) in a]
        prob += pulp.lpSum(vs) == 1
    for p in ac.positions:
        vs = [a[(i.uld_id, p.id)] for i in items if (i.uld_id, p.id) in a]
        if vs:
            prob += pulp.lpSum(vs) <= 1
    mom = pulp.lpSum(i.gross_kg * (p.arm_m - target) * a[(i.uld_id, p.id)] for i, p in pairs)
    prob += mom <= d
    prob += -mom <= d
    W = sum(i.gross_kg for i in items)
    arm = pulp.lpSum(i.gross_kg * p.arm_m * a[(i.uld_id, p.id)] for i, p in pairs)
    if ac.cg_fwd_limit_arm_m is not None:
        prob += arm >= ac.cg_fwd_limit_arm_m * W
    if ac.cg_aft_limit_arm_m is not None:
        prob += arm <= ac.cg_aft_limit_arm_m * W
    if ac.lateral_imbalance_max_kg_m is not None:
        lat = pulp.lpSum(i.gross_kg * p.lat_m * a[(i.uld_id, p.id)] for i, p in pairs)
        prob += lat <= ac.lateral_imbalance_max_kg_m
        prob += -lat <= ac.lateral_imbalance_max_kg_m
    for g in ac.groups:
        terms = [i.gross_kg * a[(i.uld_id, p.id)] for i, p in pairs if p.id in g.positions]
        if terms:
            prob += pulp.lpSum(terms) <= g.max_kg
    s = make_solver(solver, time_limit, gap_abs=gap_abs_kg_m)
    prob.solve(s)
    status = pulp.LpStatus[prob.status]
    if status not in ("Optimal", "Not Solved") or any(v.value() is None for v in a.values()):
        g = assign_greedy(ac, items, heights)
        g.messages.insert(0, f"MIP status {status}; greedy solution returned")
        g.method = "greedy (MIP fallback)"
        return g
    assign = {u: p for (u, p), v in a.items() if v.value() is not None and v.value() > 0.5}
    cg, dev, latm = _summary(ac, items, assign)
    msgs = _check(ac, items, assign, heights)
    return Assignment(assign, f"mip ({status.lower()})", cg, dev, latm, not msgs, time.perf_counter() - t0, msgs)


def make_solver(name: str, time_limit: float, gap: float = 1e-4, gap_abs: Optional[float] = None):
    import pulp

    name = name.lower()
    kw = {"gapRel": gap}
    if gap_abs is not None:
        kw["gapAbs"] = gap_abs
    if name == "gurobi":
        return pulp.GUROBI(msg=False, timeLimit=time_limit, **kw)
    if name == "cbc":
        return pulp.PULP_CBC_CMD(msg=False, timeLimit=time_limit, **kw)
    return pulp.HiGHS(msg=False, timeLimit=time_limit, **kw)


def assign_positions(ac: Aircraft, items: List[ULDItem], heights: Dict[str, float], method: str = "mip",
                     time_limit: float = 20.0, solver: str = "highs") -> Assignment:
    if len(items) > len(ac.positions):
        a = assign_greedy(ac, items, heights)
        a.messages.insert(0, "more contours than positions")
        return a
    if method == "greedy":
        return assign_greedy(ac, items, heights)
    try:
        return assign_mip(ac, items, heights, time_limit, solver)
    except Exception as exc:  # solver missing or failed
        g = assign_greedy(ac, items, heights)
        g.messages.insert(0, f"MIP unavailable ({exc}); greedy solution returned")
        return g
