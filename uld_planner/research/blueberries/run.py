"""Blueberry scenarios of Delivery 3 with the base heuristic and with the heuristic with improvement, full information.

The scenarios are those of section 5.4 of Delivery 3: flowers only, and blueberries at 5%,
10%, 20% and 30% of the chargeable weight of the aircraft, in two build modes of the
team's workbook ``sets_prueba_heuristico_v1.xlsx``:

* ``NUC``, "mixed" in Delivery 3: up to two blueberry pallets in the middle of a contour,
  at least 25 cm from the edges of its base, flowers around them.
* ``SEG``, "exclusive" in Delivery 3: a contour holds blueberry pallets or flowers.

10%, 20% and 30% are read from the workbook. 5% is derived from it with the workbook's
own formulas, as in Delivery 3 (``scripts/d3_scenario_5pct.py``). Nothing is changed in
the scenarios. Only the builder changes: ``columns.build`` (base heuristic) or
``rebuild.build_v2`` (heuristic with improvement with full information: one batch with everything).

Every scenario is run with three payloads: the workbook's (52,480 kg), 53,000 kg (the
variant already run for Delivery 3) and no payload limit (``space``), which shows what
the space alone would take. The last one is a diagnostic, not a loading plan: it tells
whether weight or space stops each builder.

Checks made in every run: heuristic with improvement without its improvement phase builds the plan of
base heuristic box by box; heuristic with improvement loads the same blueberry pallets as the base heuristic, leaves
them where the base heuristic put them, and loads at least the same full box equivalents of
flowers; no flower box stands on a pallet or above it.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/run.py
    PYTHONPATH=src python research/blueberries/run.py --ids E00_FLOR E05_NUC E10_NUC E20_NUC E30_NUC \
        --payloads 53977 54884 --out research/blueberries/resultados_control.json
    PYTHONPATH=src python research/blueberries/report.py

The second line is a control run with two more payloads (see ``PAYLOADS``): it checks
that the payload decides whether weight or space stops the load.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import openpyxl

from uld_planner.config import load_ulds
from uld_planner.data.scenarios import SCENARIO_FILE, Scenario, load_scenarios
from uld_planner.metrics import uld_metrics
from uld_planner.models import BLUEBERRY, Plan, ULDSlot
from uld_planner.packing import columns
from uld_planner.packing import rebuild as rb
from uld_planner.scenarios import SCENARIO_ULD, scenario_metrics

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
sys.path.insert(0, str(PKG / "scripts"))
import d3_scenario_5pct as s5  # noqa: E402

SHARES = (0.05, 0.10, 0.20, 0.30)
MODES = ("NUC", "SEG")
# Payload of the aircraft in kg. None: the workbook's. "space": no payload limit.
# 53,977 and 54,884 kg are the lowest and the highest of the Boeing figures listed in
# claude/PENDIENTES.md (section 1, item 1). They are a control run, not part of the default.
PAYLOADS: Dict[str, Optional[float]] = {"workbook": None, "53000": 53000.0, "space": 1e9, "53977": 53977.0, "54884": 54884.0}
DEFAULT_PAYLOADS = ("workbook", "53000", "space")
ALGORITHMS = ("v0", "v2")


def scenarios() -> Dict[str, Scenario]:
    """The nine scenarios of section 5.4 of Delivery 3, by id."""
    base = load_scenarios()
    wb = openpyxl.load_workbook(SCENARIO_FILE, data_only=True)
    out = {"E00_FLOR": base["E00_FLOR"]}
    for share in SHARES:
        for mode in MODES:
            sid = f"E{round(share * 100):02d}_{mode}"
            if sid in base:
                out[sid] = base[sid]
            else:
                out[sid], _ = s5.scenario(share, mode, base[f"E10_{mode}"], wb)
    return out


def setup(sc: Scenario, payload_kg: Optional[float]) -> Tuple[Scenario, List[ULDSlot], float, float]:
    """Contours, payload left for the main deck and gross weight of the rest of the
    aircraft, exactly as ``uld_planner.scenarios.run_scenario`` sets them."""
    p = dict(sc.params)
    if payload_kg is not None:
        p["payload_kg"] = float(payload_kg)
    sc = replace(sc, params=p)
    uld = replace(load_ulds()[SCENARIO_ULD], tare_kg=0.0)
    rest_gross = p["chw_rest_kg"] * p["flower_density_kg_m3"] * p["divisor"] / 1e6
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(int(p["positions"]))]
    return sc, slots, p["payload_kg"] - rest_gross, rest_gross


def build(sc: Scenario, algorithm: str, payload_kg: Optional[float], improve: bool = True) -> Tuple[Plan, dict, Optional[rb.Report]]:
    sc, slots, payload_md, rest_gross = setup(sc, payload_kg)
    if algorithm == "v0":
        plan, report = columns.build(sc.types, dict(sc.demand), sc.rules(), slots, payload_kg=payload_md), None
    else:
        plan, report = rb.build_v2(sc.types, dict(sc.demand), sc.rules(), slots, payload_kg=payload_md, improve=improve)
    return plan, scenario_metrics(sc, plan, "size", 0, rest_gross), report


def placements(plan: Plan) -> list:
    return [[(p.box_type, round(p.x, 6), round(p.y, 6), round(p.z, 6), p.dx, p.dy, p.dz) for p in u.placements] for u in plan.ulds]


def details(sc: Scenario, plan: Plan, m: dict, payload_kg: Optional[float]) -> dict:
    """What the scenario indicators do not say: what stops the builder and which contours
    the validator flags."""
    types = plan.box_types
    used = [u for u in plan.ulds if u.placements]
    payload = sc.params["payload_kg"] if payload_kg is None else payload_kg
    gross = sum(types[p.box_type].weight for u in used for p in u.placements)
    rest_gross = sc.params["chw_rest_kg"] * sc.params["flower_density_kg_m3"] * sc.params["divisor"] / 1e6
    left = payload - rest_gross - gross
    flowers_left = {t: q for t, q in plan.unplaced.items() if q > 0 and types[t].product != BLUEBERRY}
    lightest = min((types[t].weight for t in flowers_left), default=None)
    if not flowers_left:
        limit = "pool"          # the optional flower pool ran out
    elif left < lightest - 1e-6:
        limit = "weight"        # not even the lightest box left fits in the payload
    else:
        limit = "space"
    flagged = {u.uld_id: v for u in used for v in [uld_metrics(u, plan)["violations"]] if v}
    berry = [u for u in used if any(p.product == BLUEBERRY for p in u.placements)]
    over, margins, offsets = 0, [], []
    for u in berry:
        pallets = [p for p in u.placements if p.product == BLUEBERRY]
        for q in pallets:
            # Flower boxes standing on a pallet or above it (the pallets take nothing on top).
            over += sum(1 for p in u.placements if p.product != BLUEBERRY and p.z >= q.z + q.dz - 1e-6
                        and p.x < q.x + q.dx - 1e-6 and q.x < p.x + p.dx - 1e-6 and p.y < q.y + q.dy - 1e-6 and q.y < p.y + p.dy - 1e-6)
            margins.append(min(q.x, u.uld_type.length - q.x - q.dx, q.y, u.uld_type.width - q.y - q.dy))
        x0, x1 = min(q.x for q in pallets), max(q.x + q.dx for q in pallets)
        y0, y1 = min(q.y for q in pallets), max(q.y + q.dy for q in pallets)
        offsets.append(max(abs((x0 + x1) / 2 - u.uld_type.length / 2), abs((y0 + y1) / 2 - u.uld_type.width / 2)))
    return {
        "payload_left_kg": round(left, 1),
        "lightest_flower_left_kg": None if lightest is None else round(lightest, 3),
        "limit": limit,
        "violations": flagged,
        "contours_with_blueberries": len(berry),
        "max_pallets_in_a_contour": max((sum(1 for p in u.placements if p.product == BLUEBERRY) for u in berry), default=0),
        "flower_boxes_in_blueberry_contours": sum(1 for u in berry for p in u.placements if p.product != BLUEBERRY),
        "flower_boxes_over_pallets": over,
        "min_pallet_margin_cm": None if not margins else round(min(margins), 2),
        "max_pallet_block_offset_cm": None if not offsets else round(max(offsets), 2),
        # The contours are filled in order: the last one in use is where the load stopped.
        "last_contour": None if not used else {"id": used[-1].uld_id, "boxes": len(used[-1].placements),
                                               "cargo_m3": round(used[-1].cargo_volume / 1e6, 2)},
        "median_contour_m3": None if not used else round(sorted(u.cargo_volume for u in used)[len(used) // 2] / 1e6, 2),
    }


def pallets(plan: Plan) -> list:
    return [[(p.box_type, round(p.x, 6), round(p.y, 6), round(p.z, 6), p.dx, p.dy, p.dz) for p in u.placements if p.product == BLUEBERRY]
            for u in plan.ulds]


def run(ids: List[str], payloads: List[str], out: Path) -> dict:
    scs = scenarios()
    runs = []
    for sid in ids:
        sc = scs[sid]
        for label in payloads:
            payload = PAYLOADS[label]
            t0 = time.perf_counter()
            plan0, m0, _ = build(sc, "v0", payload)
            s0 = time.perf_counter() - t0
            base, _, _ = build(sc, "v2", payload, improve=False)
            same = placements(base) == placements(plan0)
            t0 = time.perf_counter()
            plan2, m2, rep = build(sc, "v2", payload)
            s2 = time.perf_counter() - t0
            assert same, (sid, label, "heuristic with improvement without improvement differs from the base heuristic")
            assert m2["blueberry_pallets_loaded"] == m0["blueberry_pallets_loaded"], (sid, label)
            assert m2["fbe_loaded"] >= m0["fbe_loaded"] - 1e-6, (sid, label)
            same_pallets = pallets(plan2) == pallets(plan0)
            assert same_pallets, (sid, label, "the improvement moved a blueberry pallet")
            for algorithm, plan, m, secs in (("v0", plan0, m0, s0), ("v2", plan2, m2, s2)):
                row = {"scenario": sid, "mode": sc.mode, "payload": label, "algorithm": algorithm, "seconds": round(secs, 2),
                       "metrics": m, **details(sc, plan, m, payload)}
                assert row["flower_boxes_over_pallets"] == 0, (sid, label, algorithm)
                if algorithm == "v2":
                    row["improvement"] = {"evaluations": rep.evaluations, "moves": len(rep.moves), "sweeps": rep.sweeps,
                                          "rules": dict(rep.rules), "baseline_equals_v0": same, "pallets_as_v0": same_pallets}
                runs.append(row)
            print(f"{sid:9s} {label:9s} v0: FE {m0['fbe_loaded']:7.1f} boxes {m0['flower_boxes_loaded']:5d} flagged {m0['contours_with_violations']} "
                  f"| v2: FE {m2['fbe_loaded']:7.1f} boxes {m2['flower_boxes_loaded']:5d} flagged {m2['contours_with_violations']} "
                  f"moves {len(rep.moves):2d} {s2:6.1f}s", flush=True)
            out.write_text(json.dumps({"params": dict(sc.params), "runs": runs}, indent=1, default=str), encoding="utf8")
    return {"runs": runs}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="+", default=None, help="scenario ids (default: the nine of Delivery 3)")
    ap.add_argument("--payloads", nargs="+", default=list(DEFAULT_PAYLOADS), choices=list(PAYLOADS))
    ap.add_argument("--out", default=str(HERE / "resultados.json"))
    a = ap.parse_args(argv)
    ids = a.ids or list(scenarios())
    run(ids, a.payloads, Path(a.out))
    print(f"written: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
