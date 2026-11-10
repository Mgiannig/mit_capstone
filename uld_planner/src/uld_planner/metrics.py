"""Indicators of a plan: per contour and per flight."""

from __future__ import annotations

from typing import Dict, List, Optional

from .economics import break_even_density
from .models import BLUEBERRY, Plan, ULDLoad
from .packing.validate import validate_uld


def uld_metrics(load: ULDLoad, plan: Plan) -> dict:
    u = load.uld_type
    usable = u.usable_volume()
    types = plan.box_types
    cx, cy, cz = load.center_of_gravity()
    flowers = [p for p in load.placements if p.product != BLUEBERRY]
    berries = [p for p in load.placements if p.product == BLUEBERRY]
    cap = load.weight_cap if load.weight_cap is not None else u.payload_kg
    vol = load.cargo_volume
    return {
        "uld_id": load.uld_id,
        "uld_type": u.code,
        "position": load.position,
        "boxes": len(load.placements),
        "flower_boxes": len(flowers),
        "blueberry_boxes": len(berries),
        "fbe": round(sum(types[p.box_type].fbe for p in flowers), 3),
        "cargo_kg": round(load.cargo_weight, 1),
        "gross_kg": round(load.gross_weight, 1),
        "blueberry_kg": round(sum(p.weight for p in berries), 1),
        "weight_cap_kg": round(cap, 1),
        "weight_utilization": round(load.cargo_weight / cap, 4) if cap else None,
        "cargo_m3": round(vol / 1e6, 3),
        "usable_m3": round(usable / 1e6, 3),
        "volume_utilization": round(vol / usable, 4) if usable else None,
        "density_kg_m3": round(load.cargo_weight / (vol / 1e6), 1) if vol else None,
        "cg_offset_x_pct": round(100 * (cx - u.length / 2) / u.length, 2),
        "cg_offset_y_pct": round(100 * (cy - u.width / 2) / u.width, 2),
        "cg_height_cm": round(cz, 1),
        "sort_rule": load.rule,
        "violations": validate_uld(load, plan.rules, cap),
    }


def plan_metrics(plan: Plan, demand: Dict[str, int], divisor: float = 6000.0) -> dict:
    types = plan.box_types
    loaded = plan.loaded_counts()
    used = [u for u in plan.ulds if u.placements]

    def tot(counts, fn):
        return sum(fn(types[t]) * q for t, q in counts.items())

    is_f = lambda b: b.product != BLUEBERRY
    flower_demand = {t: q for t, q in demand.items() if is_f(types[t])}
    flower_loaded = {t: q for t, q in loaded.items() if is_f(types[t])}
    berry_loaded = {t: q for t, q in loaded.items() if not is_f(types[t])}
    vol = tot(loaded, lambda b: b.volume)
    kg = tot(loaded, lambda b: b.weight)
    usable_used = sum(u.uld_type.usable_volume() for u in used)
    usable_all = sum(u.uld_type.usable_volume() for u in plan.ulds)
    out = {
        "contours_available": len(plan.ulds),
        "contours_used": len(used),
        "boxes_demanded": int(sum(demand.values())),
        "boxes_loaded": int(sum(loaded.values())),
        "flower_boxes_demanded": int(sum(flower_demand.values())),
        "flower_boxes_loaded": int(sum(flower_loaded.values())),
        "fbe_demanded": round(tot(flower_demand, lambda b: b.fbe), 2),
        "fbe_loaded": round(tot(flower_loaded, lambda b: b.fbe), 2),
        "blueberry_boxes_loaded": int(sum(berry_loaded.values())),
        "blueberry_kg_loaded": round(tot(berry_loaded, lambda b: b.weight), 1),
        "cargo_kg": round(kg, 1),
        "gross_kg_with_tare": round(kg + sum(u.uld_type.tare_kg for u in used), 1),
        "cargo_m3": round(vol / 1e6, 3),
        "volume_utilization_used_contours": round(vol / usable_used, 4) if usable_used else None,
        "volume_utilization_all_contours": round(vol / usable_all, 4) if usable_all else None,
        "density_kg_m3": round(kg / (vol / 1e6), 1) if vol else None,
        "volumetric_kg": round(vol / divisor, 1),
        "chargeable_kg": round(max(kg, vol / divisor), 1),
        "paid_air_kg": round(max(0.0, vol / divisor - kg), 1),
        "break_even_kg_m3": round(break_even_density(divisor), 1),
        "unplaced_boxes": int(sum(plan.unplaced.values())),
        "runtime_s": round(plan.runtime_s, 3),
    }
    if out["fbe_demanded"]:
        out["fbe_service_level"] = round(out["fbe_loaded"] / out["fbe_demanded"], 4)
    return out


def build_instructions(load: ULDLoad, plan: Plan) -> List[dict]:
    """Column by column instructions for the people building the contour, in build
    order (Brandt and Nickel, 2019: the plan of each ULD must be shown to the workers)."""
    cols: Dict[int, List] = {}
    for p in load.placements:
        cols.setdefault(p.column, []).append(p)
    steps = []
    for c, ps in sorted(cols.items(), key=lambda kv: min(p.seq for p in kv[1])):
        ps = sorted(ps, key=lambda p: p.z)
        b = plan.box_types[ps[0].box_type]
        turned = abs(ps[0].dx - b.length) > 1e-6
        steps.append({
            "step": len(steps) + 1,
            "box_type": b.id,
            "box_name": b.name or b.id,
            "product": b.product,
            "count": len(ps),
            "x_cm": round(ps[0].x, 1),
            "y_cm": round(ps[0].y, 1),
            "z_from_cm": round(ps[0].z, 1),
            "z_to_cm": round(ps[-1].z + ps[-1].dz, 1),
            "footprint_cm": [ps[0].dx, ps[0].dy],
            "turned_90": bool(turned),
        })
    return steps
