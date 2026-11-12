"""Runs the test scenarios of the team's workbook through stage one and reports the
indicators its sheet "Metricas" asks for, on the 22 side by side main deck positions.

The rest of the aircraft has no geometry in the workbook: it is taken as full of
flowers at its chargeable weight target, and only enters the aircraft totals and the
payload left for the main deck.
"""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional, Tuple

from .config import load_ulds
from .data.scenarios import Scenario
from .metrics import uld_metrics
from .models import BLUEBERRY, Plan, ULDSlot
from .service import build_contours

SCENARIO_ULD = "PAG_MD767_ELITE"


def run_scenario(sc: Scenario, order: str = "size", seed: int = 0, uld_code: str = SCENARIO_ULD,
                 payload_kg: Optional[float] = None, core_pallets: Optional[int] = None) -> Tuple[Plan, dict]:
    """Build the main deck contours of a scenario. ``payload_kg`` replaces the aircraft
    payload of the workbook (a very large value shows what the space alone would take);
    ``core_pallets`` replaces its maximum of blueberry pallets per contour in the core mode."""
    p = dict(sc.params)
    if payload_kg is not None:
        p["payload_kg"] = float(payload_kg)
    sc = replace(sc, params=p)
    # The workbook's payload is already net of the ULD tare it counts, so the contours
    # carry no tare here; the payload left for the main deck is what remains after the
    # rest of the aircraft at its target, at the flower density.
    uld = replace(load_ulds()[uld_code], tare_kg=0.0)
    rest_gross = p["chw_rest_kg"] * p["flower_density_kg_m3"] * p["divisor"] / 1e6
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(int(p["positions"]))]
    demand = dict(sc.demand)
    plan = build_contours(sc.types, demand, sc.rules(core_pallets), slots, [], None, p["payload_kg"] - rest_gross, None, None,
                          order=order, seed=seed)
    return plan, scenario_metrics(sc, plan, order, seed, rest_gross)


def scenario_metrics(sc: Scenario, plan: Plan, order: str, seed: int, rest_gross: float) -> dict:
    p, types = sc.params, plan.box_types
    loaded = plan.loaded_counts()
    used = [u for u in plan.ulds if u.placements]
    per_uld = [uld_metrics(u, plan) for u in used]
    flowers = {t: q for t, q in loaded.items() if types[t].product != BLUEBERRY}
    berries = {t: q for t, q in loaded.items() if types[t].product == BLUEBERRY}
    flower_cm3 = sum(types[t].volume * q for t, q in flowers.items())
    berry_cm3 = sum(types[t].volume * q for t, q in berries.items())
    berry_kg = sum(types[t].weight * q for t, q in berries.items())
    gross = sum(types[t].weight * q for t, q in loaded.items())
    # Flowers bill by volume (below break even density); blueberry pallets by gross weight.
    chw = flower_cm3 / p["divisor"] + berry_kg
    products = [{x.product for x in u.placements} for u in used]
    out = {
        "scenario": sc.id,
        "mode": sc.mode,
        "order": order,
        "seed": seed if order == "arrival" else None,
        "flower_boxes_loaded": int(sum(flowers.values())),
        "flower_boxes_left": int(sum(q for t, q in plan.unplaced.items() if types[t].product != BLUEBERRY)),
        "fbe_loaded": round(sum(types[t].fbe * q for t, q in flowers.items()), 1),
        "blueberry_pallets_loaded": int(sum(berries.values())),
        "blueberry_pallets_left": int(sum(q for t, q in plan.unplaced.items() if types[t].product == BLUEBERRY)),
        "contours_used": len(used),
        "blueberry_contours": sum(1 for s in products if s == {BLUEBERRY}),
        "mixed_contours": sum(1 for s in products if len(s) > 1),
        "cargo_m3": round((flower_cm3 + berry_cm3) / 1e6, 1),
        "volume_utilization": round((flower_cm3 + berry_cm3) / 1e6 / p["volume_md_m3"], 4),
        "chw_md_kg": round(chw),
        "chw_vs_target": round(chw / p["chw_target_md_kg"], 4),
        "chw_aircraft_kg": round(chw + p["chw_rest_kg"]),
        "gross_md_kg": round(gross),
        "gross_aircraft_kg": round(gross + rest_gross),
        "payload_kg": round(p["payload_kg"]),
        "max_contour_gross_kg": round(max((u.gross_weight for u in used), default=0.0)),
        "max_cg_offset_pct": round(max((max(abs(m["cg_offset_x_pct"]), abs(m["cg_offset_y_pct"])) for m in per_uld), default=0.0), 1),
        "contours_with_violations": sum(1 for m in per_uld if m["violations"]),
        "real_median_fill": p["real_median_fill"],
        "real_best_fill": p["real_best_fill"],
        "loaded_by_type": dict(loaded),
        "left_by_type": dict(plan.unplaced),
        "runtime_s": round(plan.runtime_s, 3),
    }
    return out


TABLE_COLUMNS = [
    "scenario", "order", "seed", "flower_boxes_loaded", "fbe_loaded", "blueberry_pallets_loaded", "contours_used",
    "blueberry_contours", "mixed_contours", "volume_utilization", "chw_md_kg", "chw_vs_target", "gross_aircraft_kg", "payload_kg",
    "max_cg_offset_pct", "contours_with_violations",
]


def scenario_table(rows: List[dict]) -> str:
    """Markdown table of the main indicators, one row per run."""
    def cell(v):
        return "" if v is None else str(v)

    lines = ["| " + " | ".join(TABLE_COLUMNS) + " |", "|" + "---|" * len(TABLE_COLUMNS)]
    lines += ["| " + " | ".join(cell(r[c]) for c in TABLE_COLUMNS) + " |" for r in rows]
    return "\n".join(lines)
