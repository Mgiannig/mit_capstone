"""Application layer shared by the API and the command line: builds the contour slots,
runs stage one and stage two and turns the result into a JSON ready dictionary."""

from __future__ import annotations

from typing import Dict, List, Optional

from .config import Aircraft, load_aircraft, load_ulds
from .loading.aircraft import ULDItem, assign_positions
from .metrics import build_instructions, plan_metrics, uld_metrics
from .models import BoxType, PackingRules, Placement, Plan, ULDSlot, ULDType
from .packing import columns


def aircraft_slots(ac: Aircraft, catalog: Dict[str, ULDType], choice: Optional[Dict[str, str]] = None) -> List[ULDSlot]:
    """One slot per aircraft position, in the order of the aircraft configuration."""
    slots = []
    for p in ac.positions:
        u = ac.uld_for(p, catalog, (choice or {}).get(p.id))
        # Position limits are gross weights, so the cargo may take the limit minus the tare.
        slots.append(ULDSlot(p.id, u, None if p.max_kg is None else p.max_kg - u.tare_kg, p.id))
    return slots


def build_contours(
    types: Dict[str, BoxType],
    demand: Dict[str, int],
    rules: PackingRules,
    slots: List[ULDSlot],
    open_types: List[ULDType],
    max_ulds: Optional[int],
    payload_kg: Optional[float],
    volume_cm3: Optional[float],
    group_limits: Optional[list],
    order: str = "size",
    seed: int = 0,
) -> Plan:
    """Stage one: build the contours with version 0 of the heuristic, greedy columns
    (``packing/columns.py``). ``order`` "arrival" feeds the boxes in a random arrival
    order instead of sorted by size."""
    return columns.build(types, demand, rules, slots, open_types, max_ulds, payload_kg, volume_cm3, group_limits, order, seed)


def run_plan(
    types: Dict[str, BoxType],
    demand: Dict[str, int],
    rules: Optional[PackingRules] = None,
    aircraft: Optional[str] = None,
    uld_codes: Optional[List[str]] = None,
    uld_counts: Optional[Dict[str, int]] = None,
    max_ulds: Optional[int] = None,
    existing: Optional[List[ULDSlot]] = None,
    stage2: bool = True,
    stage2_method: str = "mip",
    respect_volumetric_capacity: bool = True,
    solver: str = "highs",
) -> Plan:
    """Plan a flight.

    * With ``aircraft``: the aircraft positions are the contours (charter style,
      ``max_load``), or the pool of contours to open from (``min_ulds``).
    * With ``uld_codes`` / ``uld_counts``: contours from the catalog without an aircraft.
    * ``existing``: contours already being built (replanning as cargo arrives); closed
      ones are kept as they are, open ones continue to be filled.
    """
    rules = rules or PackingRules()
    catalog = load_ulds()
    ac = load_aircraft(aircraft) if aircraft else None
    warnings: List[str] = []
    slots: List[ULDSlot] = list(existing or [])
    open_types: List[ULDType] = []
    payload = volume = None
    if ac is not None:
        payload = ac.payload_kg
        if respect_volumetric_capacity:
            volume = ac.max_volume_cm3
        free = aircraft_slots(ac, catalog)
        taken = {s.position for s in slots if s.position}
        # Both modes use the aircraft positions in order; positions left empty are the
        # contours saved in "min_ulds" mode.
        slots += [s for s in free if s.position not in taken]
        max_ulds = len(slots)  # never open contours beyond the aircraft positions
        if ac.illustrative:
            warnings.append(f"Aircraft {ac.code}: positions, arms, limits and envelope come from public sources, not from the operating carrier's weight and balance manual; confirm with the carrier before operational use.")
    else:
        codes = list(uld_codes or [])
        if uld_counts:
            k = len(slots)
            for code, n in uld_counts.items():
                for _ in range(int(n)):
                    k += 1
                    slots.append(ULDSlot(f"U{k:02d}", catalog[code]))
            if rules.mode == "min_ulds":
                open_types = [catalog[c] for c in codes] or [catalog[next(iter(uld_counts))]]
        elif codes:
            open_types = [catalog[c] for c in codes]
            if rules.mode == "max_load":
                raise ValueError("max_load mode needs a fixed set of contours: give an aircraft or uld_counts")
        elif not slots:
            raise ValueError("give an aircraft, uld_codes or uld_counts")
    for u in {s.uld_type.code: s.uld_type for s in slots}.values():
        if u.status != "reference":
            warnings.append(f"ULD {u.code}: contour values are assumptions ({u.source[:90]}...)")
            break
    groups = [(set(g.positions), g.max_kg) for g in ac.groups] if ac is not None else None
    plan = build_contours(types, demand, rules, slots, open_types, max_ulds, payload, volume, groups)
    plan.warnings = warnings + plan.warnings
    if ac is not None and stage2:
        items = [ULDItem(u.uld_id, u.uld_type.code.split("@")[0], u.uld_type.height, u.gross_weight) for u in plan.ulds if u.placements]
        heights = {c: v.height for c, v in catalog.items()}
        a = assign_positions(ac, items, heights, stage2_method, solver=solver)
        for u in plan.ulds:
            u.position = a.positions.get(u.uld_id, None) if u.placements else None
        plan.assignment = a.to_dict()
        plan.assignment["illustrative_aircraft"] = ac.illustrative
    return plan


def plan_to_dict(plan: Plan, demand: Dict[str, int], divisor: float = 6000.0, include_placements: bool = False,
                 include_instructions: bool = True) -> dict:
    ulds = []
    for u in plan.ulds:
        if not u.placements and not u.closed:
            continue
        d = uld_metrics(u, plan)
        d["closed"] = u.closed
        d["contents"] = u.count_by_type()
        if include_instructions:
            d["build_instructions"] = build_instructions(u, plan)
        if include_placements:
            d["placements"] = [p.to_dict() for p in u.placements]
        ulds.append(d)
    return {
        "summary": plan_metrics(plan, demand, divisor),
        "ulds": ulds,
        "unplaced": plan.unplaced,
        "stage2": plan.assignment,
        "rules": {k: (list(v) if isinstance(v, tuple) else v) for k, v in plan.rules.__dict__.items()},
        "warnings": plan.warnings,
        "valid": all(not d["violations"] for d in ulds),
    }


def placements_from_dicts(rows: List[dict], types: Dict[str, BoxType]) -> List[Placement]:
    out = []
    for i, r in enumerate(rows):
        b = types.get(r["box_type"])
        out.append(Placement(r["box_type"], float(r["x"]), float(r["y"]), float(r["z"]), float(r["dx"]), float(r["dy"]),
                             float(r["dz"]), float(r.get("weight", b.weight if b else 0.0)),
                             r.get("product", b.product if b else "flower"), int(r.get("column", i)), int(r.get("seq", i))))
    return out
