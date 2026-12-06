"""How many blueberry pallets fit on the calibration flights next to the flowers that flew.

Today the operation carries no blueberries; the sponsor asks whether they could be
carried. This run takes the four calibration flights of Delivery 3 (C1 to C4) and asks,
for each one: with all the flowers that flew on board (run R1 of the calibration, the
70.8% that goes on the 22 main deck positions), how many blueberry pallets fit as well?

* Flowers: the boxes that flew, with the calibrated dimensions and weights. Mandatory.
* Blueberries: full pallets of the team's workbook (120 x 103 x 151.6 cm, 452 kg, nothing
  on top). Mixed contours, as in Delivery 3: up to two pallets in the middle of a
  contour, at least 25 cm from the edges of its base, flowers around them. The pallets
  are placed first, in the first contours.
* A number of pallets n is feasible when the n pallets and every flower box of the
  flight are loaded, within the payload of the 22 positions of the calibration.
* Builders: base heuristic (``columns.build``) and heuristic with improvement with full information
  (``rebuild.build_v2``, one batch with everything).

Base heuristic is run for every n from 0 to 44 (two pallets in each of the 22 contours).
Heuristic with improvement is run for n = 0, for the largest n feasible with the base heuristic, and upward from
there until three numbers in a row are not feasible.

As a reference, base heuristic is also run with exclusive contours (``v0x``: a contour holds
pallets or flowers, as in the exclusive mode of Delivery 3), for every n from 0 to 44.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights.py          # runs, about 10 minutes
    PYTHONPATH=src python research/blueberries/real_flights.py --report # checks and tables
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional

from uld_planner.models import BLUEBERRY, PackingRules
from uld_planner.packing import columns
from uld_planner.packing import rebuild as rb
from uld_planner.packing.validate import validate_uld

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
OUT = HERE / "resultados_vuelos.json"
CG = "center of gravity outside the tolerance"
CHW_AIRCRAFT_KG = 64707.0   # chargeable weight target of the aircraft (scripts/calibration.py)
MAX_PALLETS = 44
STOP_AFTER = 3              # heuristic with improvement: numbers in a row that are not feasible before stopping


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bt = _load("batches_run", PKG / "research" / "batches" / "run.py")
br = _load("blueberries_run", HERE / "run.py")
_WORKBOOK = br.scenarios()["E10_NUC"]
PALLET = _WORKBOOK.types["P125_ALTO"]                      # the full pallet of the team's workbook
CORE_MAX = int(_WORKBOOK.params["core_max_pallets"])       # pallets per contour
CORE_MARGIN = float(_WORKBOOK.params["core_margin_cm"])    # distance to the edges of the base


def rules(n: int, exclusive: bool = False, core: int = 0) -> PackingRules:
    """``core``: pallets per contour in mixed contours (default: the workbook's, two)."""
    if n == 0:
        return PackingRules()                               # exactly run R1 of the calibration
    if exclusive:
        return PackingRules(segregate=True, berry_policy="reserved", berry_reserved_kg=n * PALLET.weight)
    return PackingRules(berry_policy="reserved", berry_reserved_kg=n * PALLET.weight, berry_core=core or CORE_MAX, core_margin=CORE_MARGIN)


def build(cid: str, n: int, algorithm: str):
    real, demand, payload, _, _ = bt.flight(cid)
    types = dict(real)
    dem = dict(demand)
    if n:
        types[PALLET.id] = PALLET
        dem[PALLET.id] = n
    t0 = time.perf_counter()
    if algorithm in ("v0", "v0x", "v0c1"):   # v0c1: base heuristic with one pallet per contour (sensitivity)
        r = rules(n, exclusive=algorithm == "v0x", core=1 if algorithm == "v0c1" else 0)
        plan, report = columns.build(types, dem, r, bt.slots(), payload_kg=payload), None
    else:
        plan, report = rb.build_v2(types, dem, rules(n), bt.slots(), payload_kg=payload)
    return plan, report, time.perf_counter() - t0, types, demand, payload


def measure(plan, types, demand: Dict[str, int], n: int, payload: float) -> dict:
    used = [u for u in plan.ulds if u.placements]
    loaded = plan.loaded_counts()
    flowers = sum(q for t, q in loaded.items() if types[t].product != BLUEBERRY)
    pallets = loaded.get(PALLET.id, 0)
    left = {t: q for t, q in plan.unplaced.items() if q > 0 and types[t].product != BLUEBERRY}
    gross = sum(types[p.box_type].weight for u in used for p in u.placements)
    cm3 = sum(types[t].volume * q for t, q in loaded.items())
    viol = [v for u in used for v in validate_uld(u, plan.rules, u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg)]
    berry = [u for u in used if any(p.product == BLUEBERRY for p in u.placements)]
    over, margins = 0, []
    for u in berry:
        for q in (p for p in u.placements if p.product == BLUEBERRY):
            over += sum(1 for p in u.placements if p.product != BLUEBERRY and p.z >= q.z + q.dz - 1e-6
                        and p.x < q.x + q.dx - 1e-6 and q.x < p.x + p.dx - 1e-6 and p.y < q.y + q.dy - 1e-6 and q.y < p.y + p.dy - 1e-6)
            margins.append(min(q.x, u.uld_type.length - q.x - q.dx, q.y, u.uld_type.width - q.y - q.dy))
    feasible = pallets == n and not left
    limit = None
    if not feasible:
        if pallets < n:
            limit = "pallets"                                   # a pallet did not fit
        elif payload - gross < min(types[t].weight for t in left) - 1e-6:
            limit = "weight"                                    # not even the lightest box left fits in the payload
        else:
            limit = "space"
    return {
        "feasible": feasible, "limit": limit,
        "flower_boxes": sum(demand.values()), "flower_boxes_loaded": flowers, "flower_boxes_left": sum(left.values()),
        "pallets_loaded": pallets, "contours_used": len(used), "contours_with_pallets": len(berry),
        "max_pallets_in_a_contour": max((sum(1 for p in u.placements if p.product == BLUEBERRY) for u in berry), default=0),
        "min_pallet_margin_cm": None if not margins else round(min(margins), 2), "flower_boxes_over_pallets": over,
        "flower_boxes_in_pallet_contours": sum(1 for u in berry for p in u.placements if p.product != BLUEBERRY),
        "last_contour_boxes": len(used[-1].placements) if used else 0,
        "volume_share": round(cm3 / 1e6 / bt.VOLUME_M3, 4), "gross_kg": round(gross, 1), "payload_kg": round(payload, 1),
        "payload_left_kg": round(payload - gross, 1),
        "cg_outside": sum(1 for v in viol if v == CG), "other_violations": sorted({v for v in viol if v != CG}),
    }


def one(cid: str, n: int, algorithm: str) -> dict:
    plan, report, secs, types, demand, payload = build(cid, n, algorithm)
    row = {"flight": cid, "pallets": n, "algorithm": algorithm, "seconds": round(secs, 2), **measure(plan, types, demand, n, payload)}
    if report is not None:
        row["improvement"] = {"evaluations": report.evaluations, "moves": len(report.moves)}
    assert row["flower_boxes_over_pallets"] == 0 and not row["other_violations"], row
    assert row["gross_kg"] <= row["payload_kg"] + 1e-6, row
    return row


def run(flights: List[str]) -> None:
    runs = []
    for cid in flights:
        v0 = [one(cid, n, "v0") for n in range(MAX_PALLETS + 1)]
        vx = [one(cid, n, "v0x") for n in range(MAX_PALLETS + 1)]
        runs += v0 + vx
        print(f"{cid} v0x (exclusive contours): feasible n = {[r['pallets'] for r in vx if r['feasible']]}", flush=True)
        best0 = max(r["pallets"] for r in v0 if r["feasible"])
        print(f"{cid} v0: feasible n = {[r['pallets'] for r in v0 if r['feasible']]}", flush=True)
        todo, misses, n = [0, best0], 0, best0 + 1
        for m in todo:
            r = one(cid, m, "v2"); runs.append(r)
            print(f"{cid} v2 n={m:2d} feasible={r['feasible']} contours={r['contours_used']} {r['seconds']:.1f}s", flush=True)
        while n <= MAX_PALLETS and misses < STOP_AFTER:
            r = one(cid, n, "v2"); runs.append(r)
            misses = 0 if r["feasible"] else misses + 1
            print(f"{cid} v2 n={n:2d} feasible={r['feasible']} left={r['flower_boxes_left']} limit={r['limit']} {r['seconds']:.1f}s", flush=True)
            n += 1
        OUT.write_text(json.dumps({"pallet": {"id": PALLET.id, "length": PALLET.length, "width": PALLET.width, "height": PALLET.height, "weight": PALLET.weight},
                                   "core_max": CORE_MAX, "core_margin_cm": CORE_MARGIN, "chw_aircraft_kg": CHW_AIRCRAFT_KG, "runs": runs}, indent=1), encoding="utf8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--flights", nargs="+", default=list(bt.FLIGHTS))
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    if a.report:
        import real_flights_report
        return real_flights_report.main()
    run(a.flights)
    print(f"written: {OUT}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.exit(main())
