"""Upper bound of what fits on the 22 positions of a flight, and how close the heuristics get.

The gap test (``gap.py``, ``gap_real.py``) measures the heuristics against a proven
optimum on one row of the contour. It cannot be run on a whole flight (thousands of
boxes). This script gives the whole flight a ceiling instead: a volume that no arrangement
of that flight's boxes can exceed, and the share of that ceiling each heuristic reached in
the runs of the final comparison (``research/batches/resumen_final_20.json``).

The ceiling (arrangements in rows: boxes with their length along the contour, which is how
both heuristics place every box):

* Every box is 100 cm long and the usable base is 303 cm long: three rows.
* Box heights are g or 2g (g = 10.5 cm times the k_vol of the flight). Pushing boxes down
  never takes them out of the contour (it narrows upwards), so heights can be taken as
  multiples of g: the contour is cut in layers of height g, and a box in the layer that
  ends at height g*j fits the band width at that height.
* In one layer of one row the boxes are intervals of the width. Without T boxes every
  width is a multiple of 12.5 cm (25 cm when the flight has no O boxes), so they cover at
  most the largest such multiple below the band width: 200 of 210 cm, 175 of 187, 150 of
  150 and 100 of 107. That is the "module" ceiling.
* T boxes are 33 cm wide and can use part of what the module leaves. With k of them in a
  layer of a row the cover is at most the best sum of k times 33 and multiples of the
  module. The T boxes of the flight (flown plus extra) are spread over the layers where
  they gain the most (a small integer program).
* The ceiling is also at most the volume of all the boxes offered.

``check`` solves, for every flight, the position model of ``gap_real.py`` on one row with
the dimensions of that flight and as many boxes of every type as the row can take, with
0, 1, 3 and 12 T boxes: its optimum must equal the ceiling of one row.

    PYTHONPATH=src python research/gap/gap_flights.py bound     # seconds
    PYTHONPATH=src python research/gap/gap_flights.py check     # see cota_vuelos_check.json for the seconds of each model
    PYTHONPATH=src python research/gap/gap_flights.py rows      # every box of both heuristics is lengthwise, in three rows
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "batches"))

import run as batches  # noqa: E402

DEMAND20 = PKG / "research" / "blueberries" / "demanda_20_vuelos.csv"
SUMMARY20 = PKG / "research" / "batches" / "resumen_final_20.json"
OUT = HERE / "cota_vuelos.json"
CHECK = HERE / "cota_vuelos_check.json"
ROWS = 3                 # 303 cm of usable length, boxes 100 cm long
T_MAX = 6                # T boxes side by side in one layer of one row: 6 x 33 = 198 cm


def flights() -> Dict[str, dict]:
    """Box types of every flight (run R2: what flew plus the optional extra boxes)."""
    out: Dict[str, dict] = {}
    with DEMAND20.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if not r["Corrida"].endswith("_R2") or int(r["Cantidad"]) <= 0:
                continue
            t = r["Item_ID"].split("_")[-1]
            d = out.setdefault(r["Escenario"], {}).setdefault(
                t, {"length": float(r["Largo (cm)"]), "width": float(r["Ancho (cm)"]), "height": float(r["Alto (cm)"]), "flown": 0, "extra": 0})
            d["flown" if r["Clase"] == "FLOR_REAL" else "extra"] += int(r["Cantidad"])
    return out


def best_sum(dims, limit: float) -> float:
    """Largest sum of sizes in ``dims`` (any number of each) not above ``limit``."""
    reach, frontier = {0.0}, [0.0]
    while frontier:
        v = frontier.pop()
        for d in dims:
            w = round(v + d, 6)
            if w <= limit + 1e-9 and w not in reach:
                reach.add(w)
                frontier.append(w)
    return max(reach)


def geometry(types: Dict[str, dict]) -> dict:
    """Layers of one row for the box sizes of a flight: per band, how many layers end in
    it, what the module covers and what k T boxes add (k = 0 .. T_MAX)."""
    u = batches.slots()[0].uld_type
    heights = sorted({round(v["height"], 9) for v in types.values()})
    g = heights[0]
    if any(abs(v["height"] / g - round(v["height"] / g)) > 1e-9 for v in types.values()) or any(abs(v["length"] - 100.0) > 1e-9 for v in types.values()):
        raise ValueError("the ceiling needs boxes 100 cm long with heights that are multiples of the smallest one")
    if int(u.length // 100.0) != ROWS:
        raise ValueError("the usable length no longer holds three box lengths")
    module = sorted({v["width"] for t, v in types.items() if t != "T"})
    t_width = types["T"]["width"] if "T" in types else None
    bands: Dict[float, dict] = {}
    layers = int(math.floor(u.height / g + 1e-9))
    for j in range(1, layers + 1):
        w = u.band_width(g * j)
        b = bands.setdefault(w, {"band_width": w, "layers": 0})
        b["layers"] += 1
    for w, b in bands.items():
        b["module"] = best_sum(module, w)
        gain = [0.0]
        for k in range(1, T_MAX + 1):
            best = b["module"]
            if t_width is not None:
                for a in range(1, k + 1):
                    if a * t_width <= w + 1e-9:
                        best = max(best, a * t_width + best_sum(module, w - a * t_width))
            gain.append(round(best - b["module"], 6))
        b["t_gain"] = gain
    return {"g": g, "layers": layers, "bands": list(bands.values()), "row_cm": 100.0}


def spread_t(geo: dict, slots_per_layer: int, n_t: int) -> float:
    """Most width (cm, summed over layers and rows) that ``n_t`` T boxes can add to the
    module: how many layers of each band get k T boxes. Integer program, a few variables."""
    import pulp

    if n_t <= 0:
        return 0.0
    prob = pulp.LpProblem("spread_t", pulp.LpMaximize)
    x = {(i, k): pulp.LpVariable(f"x_{i}_{k}", 0, b["layers"] * slots_per_layer, cat="Integer")
         for i, b in enumerate(geo["bands"]) for k in range(1, T_MAX + 1)}
    prob += pulp.lpSum(geo["bands"][i]["t_gain"][k] * v for (i, k), v in x.items())
    for i, b in enumerate(geo["bands"]):
        prob += pulp.lpSum(x[(i, k)] for k in range(1, T_MAX + 1)) <= b["layers"] * slots_per_layer
    prob += pulp.lpSum(k * v for (_, k), v in x.items()) <= n_t
    prob.solve(pulp.HiGHS(msg=False, threads=1))   # one thread, like the position model: HiGHS keeps one scheduler per process
    if pulp.LpStatus[prob.status] != "Optimal":
        raise RuntimeError("the T boxes could not be spread")
    return float(pulp.value(prob.objective) or 0.0)


def ceiling(types: Dict[str, dict], positions: int = batches.POSITIONS) -> dict:
    geo = geometry(types)
    g = geo["g"]
    slots = positions * ROWS
    n_t = sum(v["flown"] + v["extra"] for t, v in types.items() if t == "T")
    module_cm3 = slots * 100.0 * g * sum(b["module"] * b["layers"] for b in geo["bands"])
    t_cm3 = 100.0 * g * spread_t(geo, slots, n_t)
    stock_cm3 = sum(v["length"] * v["width"] * v["height"] * (v["flown"] + v["extra"]) for v in types.values())
    return {"g_cm": g, "layers": geo["layers"], "bands": geo["bands"], "t_boxes_offered": n_t,
            "module_m3": module_cm3 / 1e6, "t_gain_m3": t_cm3 / 1e6, "offered_m3": stock_cm3 / 1e6,
            "ceiling_m3": min(module_cm3 + t_cm3, stock_cm3) / 1e6}


def bound() -> dict:
    summary = json.loads(SUMMARY20.read_text(encoding="utf8"))
    left_out = summary.get("left_out", {})          # rule of minimum load (research/batches/flight_set.py): shown apart
    summary = {**summary["flights"], **left_out}
    total = batches.VOLUME_M3
    out = {"volume_22_positions_m3": total, "flights": {}, "left_out": {}}
    for f, types in sorted(flights().items()):
        c = ceiling(types)
        s = summary[f]
        share = c["ceiling_m3"] / total
        runs = {"real_flight": s["real_volume"], "base_full": s["full"]["v0"]["volume"], "improvement_full": s["full"]["v2"]["volume"],
                "base_trucks_mean": s["trucks_summary"]["v0"]["volume"]["mean"], "base_trucks_min": s["trucks_summary"]["v0"]["volume"]["min"],
                "base_trucks_max": s["trucks_summary"]["v0"]["volume"]["max"],
                "improvement_manifest_trucks_mean": s["trucks_summary"]["v2m"]["volume"]["mean"],
                "improvement_manifest_trucks_min": s["trucks_summary"]["v2m"]["volume"]["min"],
                "improvement_manifest_trucks_max": s["trucks_summary"]["v2m"]["volume"]["max"]}
        out["left_out" if f in left_out else "flights"][f] = {"calibration_id": s.get("calibration_id"), "criterion1": s.get("criterion1"), "k_vol": s["k_vol"],
                             "t_share_of_boxes": c["t_boxes_offered"] / sum(v["flown"] + v["extra"] for v in types.values()),
                             **c, "module_share": c["module_m3"] / total, "ceiling_share": share, "runs": runs,
                             "of_ceiling": {k: v / share for k, v in runs.items()},
                             "above_ceiling": [k for k, v in runs.items() if v > share + 5e-5]}   # shares are kept with four decimals
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
    return out


def _check_one(args) -> dict:
    import gap_real

    from uld_planner.models import BoxType

    f, types, n_t, limit = args
    uld = gap_real.row()
    # Heights as exact multiples of g kept with six decimals: the position model keeps its grid
    # with six decimals, and g, 2g, 3g... must come out the same whichever boxes add up to them.
    g = round(geometry(types)["g"], 6)
    if any(abs(g * j - top) < 1e-3 for j in range(1, 60) for top, _ in uld.bands):
        raise ValueError("a layer ends on the edge of a band: rounding g could move it")
    exact = {t: {**v, "height": round(v["height"] / geometry(types)["g"]) * g} for t, v in types.items()}
    geo = geometry(exact)
    bt = {t: BoxType(t, v["length"], v["width"], v["height"], 1.0, orientation="fixed") for t, v in exact.items()}
    # as many boxes of every type as one row can take, and n_t T boxes
    demand = {t: int(math.ceil(uld.usable_volume() / bt[t].volume)) for t in bt if t != "T"}
    if "T" in bt and n_t > 0:
        demand["T"] = n_t
    expected = 100.0 * geo["g"] * (sum(b["module"] * b["layers"] for b in geo["bands"]) + spread_t(geo, 1, demand.get("T", 0))) / 1e3
    r = gap_real.position_model(bt, demand, uld, "highs", limit, "volume")
    return {"flight": f, "t_boxes": demand.get("T", 0), "status": r["status"], "optimum_liters": r["liters"], "ceiling_liters": round(expected, 3),
            "equal": r["status"] == "Optimal" and abs(r["liters"] - expected) < 2e-3, "seconds": r["seconds"], "validator": r["validator"],
            "variables": r["variables"]}


def check(limit: float, workers: int, t_boxes=(0, 1, 3, 12)) -> list:
    """Can be stopped and started again: every model is kept when it ends."""
    from concurrent.futures import as_completed

    res = json.loads(CHECK.read_text(encoding="utf8")) if CHECK.exists() else []
    have = {(r["flight"], r["t_boxes"]) for r in res}
    todo = [(f, types, n_t, limit) for f, types in sorted(flights().items()) for n_t in (t_boxes if "T" in types else (0,)) if (f, n_t) not in have]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for k, fut in enumerate(as_completed([ex.submit(_check_one, a) for a in todo]), 1):
            r = fut.result()
            res.append(r)
            res.sort(key=lambda x: (x["flight"], x["t_boxes"]))
            CHECK.write_text(json.dumps(res, indent=1), encoding="utf8")
            print(f"{k}/{len(todo)} {r['flight']} T={r['t_boxes']}: {r['status']} {r['optimum_liters']} against {r['ceiling_liters']} in {r['seconds']} s", flush=True)
    return res


def rows_check() -> list:
    """The ceiling holds for arrangements with every box lengthwise. This runs the two
    heuristics on the four calibration flights (full information, what flew plus the
    extra boxes in one go) and counts boxes by their size along the contour and by the
    row they start in."""
    from uld_planner.models import PackingRules
    from uld_planner.packing import columns, rebuild

    out = []
    for cid in batches.FLIGHTS:
        types, demand, payload, extra_types, extra = batches.flight(cid)
        every, stock = {**types, **extra_types}, {**demand, **extra}
        for name in ("v0", "v2"):
            if name == "v0":
                plan = columns.build(every, dict(stock), PackingRules(), batches.slots(), payload_kg=payload)
            else:
                plan, _ = rebuild.build_v2(every, dict(stock), PackingRules(), batches.slots(), payload_kg=payload)
            used = [u for u in plan.ulds if u.placements]
            starts: Dict[str, int] = {}
            for u in used:
                x0 = min(p.x for p in u.placements)
                for p in u.placements:
                    k = str(round(p.x - x0, 3))
                    starts[k] = starts.get(k, 0) + 1
            boxes = sum(len(u.placements) for u in used)
            out.append({"flight": cid, "algorithm": name, "boxes": boxes,
                        "lengthwise": sum(abs(p.dx - 100.0) < 1e-9 for u in used for p in u.placements), "row_starts_cm": starts,
                        "volume_share": sum(p.volume for u in used for p in u.placements) / 1e6 / batches.VOLUME_M3})
    (HERE / "cota_vuelos_filas.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["bound", "check", "rows"])
    ap.add_argument("--limit", type=float, default=300.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--t-boxes", nargs="*", type=int, default=[0, 1, 3, 12], help="check: T boxes offered to one row")
    a = ap.parse_args()
    if a.what == "bound":
        o = bound()
        for f, d in o["flights"].items():
            r, c = d["runs"], d["of_ceiling"]
            print(f"{f} T {d['t_boxes_offered']:4d} module {d['module_share']:.4f} ceiling {d['ceiling_share']:.4f} | base full {r['base_full']:.4f} ({100 * c['base_full']:.1f}%) "
                  f"improvement full {r['improvement_full']:.4f} ({100 * c['improvement_full']:.1f}%) | trucks base {r['base_trucks_mean']:.4f} ({100 * c['base_trucks_mean']:.1f}%) "
                  f"improvement+manifest {r['improvement_manifest_trucks_mean']:.4f} ({100 * c['improvement_manifest_trucks_mean']:.1f}%) {d['above_ceiling'] or ''}")
    elif a.what == "rows":
        for r in rows_check():
            print(f"{r['flight']} {r['algorithm']}: {r['lengthwise']} of {r['boxes']} boxes lengthwise; row starts {r['row_starts_cm']}; volume used {r['volume_share']:.4f}")
    else:
        res = check(a.limit, a.workers, tuple(a.t_boxes))
        print(f"{len(res)} models; optimum equal to the ceiling of one row in {sum(r['equal'] for r in res)}; not proven: {sum(r['status'] != 'Optimal' for r in res)}")
        for r in res:
            if not r["equal"]:
                print(r)
