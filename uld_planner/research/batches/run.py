"""Truck batches: base heuristic and heuristic with improvement on the calibration flights.

The cargo of a flight arrives in trucks (``scripts/trucks.py``). The order in which they
arrive is not known, so every run draws it: ``--seeds N`` arrival orders per flight, the
same ones for every algorithm (paired comparison).

Sections:

* ``trucks``: every truck is planned when it arrives, on top of what is already built,
  with the base heuristic and with the heuristic with improvement. Also the full information case (one batch).
* ``manifest``: the same with the heuristic with improvement knowing the manifest of the flight: every rebuild
  is judged by the projected end of the flight.
* ``follow``: the plan is computed once from the manifest (the full information plan) and
  the boxes of every truck go to the places the plan keeps for their type
  (``uld_planner/packing/follow.py``).
* ``blocks``: waiting. The trucks are planned in blocks of consecutive arrivals.
* ``final``: the comparison of the final deliverable. One truck per postharvest site,
  the same arrival orders, with the base heuristic, heuristic with improvement and heuristic with improvement and manifest,
  and the full information case. Same numbers as ``trucks`` and ``manifest``; it also
  keeps the volume and the chargeable weight loaded with the extra boxes, which are the
  measures of the calibration of Delivery 3 (volume used and gain against the real flight).

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/run.py trucks --seeds 30
    PYTHONPATH=src python research/batches/run.py manifest --scenarios one --seeds 30
    PYTHONPATH=src python research/batches/run.py follow --seeds 30
    PYTHONPATH=src python research/batches/run.py blocks --seeds 10
    PYTHONPATH=src python research/batches/run.py final --seeds 30
    PYTHONPATH=src python research/batches/report.py
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import statistics
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from uld_planner.config import load_ulds
from uld_planner.models import BoxType, PackingRules, ULDSlot
from uld_planner.packing import follow as fo
from uld_planner.packing import rebuild as rb
from uld_planner.packing.validate import validate_uld

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
sys.path.insert(0, str(PKG / "scripts"))
import trucks as tk  # noqa: E402

DEMAND = PKG / "calibration" / "demanda_calibracion.csv"
ULD = "PAG_MD767_ELITE"
POSITIONS = 22
VOLUME_M3 = 298.397      # 22 positions, as in scripts/calibration.py
DIVISOR = 6000.0
FBE = {"F": 1.0, "H": 0.5, "Q": 0.25, "T": 0.3333, "O": 0.125}
FLIGHTS = ["C1", "C2", "C3", "C4"]
CG = "center of gravity outside the tolerance"
# name: arguments of trucks.trucks(). The first two follow the sponsor ("one or two
# trucks a day"); the caps have no source and are there to see how much the size of
# the truck matters.
SCENARIOS = {"one": {"per_site": 1}, "two": {"per_site": 2}, "cap500": {"cap": 500}, "cap250": {"cap": 250}}


def slots() -> List[ULDSlot]:
    uld = replace(load_ulds()[ULD], tare_kg=0.0)
    return [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]


def flight(cid: str):
    """Run R1 of the calibration (what flew) and the optional extra boxes of run R2."""
    types, demand, extra, payload = {}, {}, {}, None
    with DEMAND.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["Corrida"] != f"{cid}_R2" or int(r["Cantidad"]) <= 0:
                continue
            is_extra = r["Clase"] != "FLOR_REAL"
            tid = r["Item_ID"] + ("_X" if is_extra else "")
            types[tid] = BoxType(tid, float(r["Largo (cm)"]), float(r["Ancho (cm)"]), float(r["Alto (cm)"]),
                                 float(r["Peso bruto (kg)"]), priority=1 if is_extra else 0, fbe=FBE[r["Item_ID"].split("_")[-1]])
            (extra if is_extra else demand)[tid] = int(r["Cantidad"])
            payload = float(r["Payload disponible 22 PAG (kg)"])
    real = {t: b for t, b in types.items() if t in demand}
    return real, demand, payload, {t: b for t, b in types.items() if t in extra}, extra


def batches(cid: str, scenario: str) -> List[dict]:
    """The trucks of the flight with the type names of the calibration."""
    out = []
    for b in tk.trucks(cid, **SCENARIOS[scenario]):
        out.append({"id": b["id"], "site": b["site"], "boxes": {f"{cid}_{t}": n for t, n in b["boxes"].items()}})
    return out


def arrival(n: int, seed: int) -> List[int]:
    """Arrival order number ``seed`` of ``n`` trucks."""
    return [int(i) for i in np.random.default_rng(seed).permutation(n)]


def measure(plan, types, demand) -> dict:
    loaded = plan.loaded_counts()
    used = [u for u in plan.ulds if u.placements]
    cm3 = sum(types[t].volume * q for t, q in loaded.items())
    viol = [v for u in used for v in validate_uld(u, plan.rules, u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg)]
    return {
        "boxes": sum(demand.values()),
        "loaded": sum(q for t, q in loaded.items() if types[t].priority == 0),
        "contours": len(used),
        "last_contour_boxes": len(used[-1].placements) if used else 0,
        "volume_share": round(cm3 / 1e6 / VOLUME_M3, 4),
        "chw_kg": round(cm3 / DIVISOR, 1),
        "cg_outside": sum(1 for v in viol if v == CG),
        "other_violations": sorted({v for v in viol if v != CG}),
    }


def open_between_trucks(touched: List[List[int]]) -> int:
    """Contours that stay open between one truck and the next: a contour that already has
    boxes when a truck is done and gets more boxes from a later truck. Returns the
    largest number of them at any time. Contours started and finished by the same truck
    do not count: one truck fills them one after the other."""
    first, last = {}, {}
    for j, cs in enumerate(touched):
        for c in cs:
            first.setdefault(c, j)
            last[c] = j
    return max((sum(1 for c in first if first[c] <= j < last[c]) for j in range(len(touched))), default=0)


def run_sequence(cid: str, seq: List[Dict[str, int]], improve: bool, with_extra: bool = True, manifest: bool = False) -> dict:
    """Plan the batches of ``seq`` in that order. ``improve=False`` is the base heuristic building
    on what is already there; ``improve=True`` adds destroy and rebuild (heuristic with improvement).
    ``manifest=True``: heuristic with improvement knows the manifest of the flight (the boxes that flew,
    by type) and judges every rebuild by the projected end of the flight."""
    types, demand, payload, xtypes, extra = flight(cid)
    planner = rb.Planner(types, PackingRules(), slots(), payload_kg=payload, improve=improve,
                         manifest=dict(demand) if manifest else None)
    touched, seconds, snap = [], [], None
    plan = None
    for i, b in enumerate(seq):
        last = i == len(seq) - 1
        if last and with_extra:
            snap = (planner.contours, dict(planner.unplaced), list(planner.warnings), copy.deepcopy(planner.report), planner.batches,
                    copy.deepcopy(planner.pending))
        before = [len(c.load.placements) for c in planner.contours]
        fixed = [[(p, p.x, p.y, p.z) for p in c.load.placements] for c in planner.contours]
        t0 = time.perf_counter()
        plan = planner.add_batch(dict(b), final=last)
        seconds.append(time.perf_counter() - t0)
        touched.append([k for k, c in enumerate(planner.contours) if len(c.load.placements) > (before[k] if k < len(before) else 0)])
        for old, c in zip(fixed, planner.contours):      # boxes of earlier trucks did not move
            assert all(now is p and (now.x, now.y, now.z) == (x, y, z) for (p, x, y, z), now in zip(old, c.load.placements))
    m = measure(plan, types, demand)
    rep = planner.report
    m.update({
        "trucks": len(seq), "open_between_trucks": open_between_trucks(touched),
        "touched": touched,
        "contours_per_truck": round(statistics.mean(len(t) for t in touched), 2),
        "seconds": round(sum(seconds), 2), "seconds_worst_truck": round(max(seconds), 2),
        "evaluations": rep.evaluations, "moves": len(rep.moves),
        "accepted": {f"{h}:{r}": n for (h, r), n in sorted(rep.accepted().items())},
        "rule_shares": {k: round(v, 3) for k, v in sorted(rep.rule_shares().items())},
        "never_worse_per_truck": all(f >= c for f, c in zip(rep.score_final, rep.score_constructive)),
    })
    if with_extra:
        # Room left: the last truck again, not as the last batch, and then the optional
        # extra boxes of run R2 of Delivery 3 as one more batch.
        planner.contours, planner.unplaced, planner.warnings, planner.report, planner.batches, planner.pending = snap
        planner.add_batch(dict(seq[-1]), final=False)
        plan_x = planner.add_batch(dict(extra), types=xtypes, final=True)
        loaded = plan_x.loaded_counts()
        m["extra_offered"] = sum(extra.values())
        m["extra_loaded"] = sum(q for t, q in loaded.items() if t in extra)
        m["real_loaded_with_extra"] = sum(q for t, q in loaded.items() if t in demand)
        # Volume and chargeable weight in the 22 positions with the extra boxes (the
        # "volume used" and the "CHW loaded" of run R2 of the calibration).
        both = {**types, **xtypes}
        cm3 = sum(both[t].volume * q for t, q in loaded.items())
        m["extra_loaded_by_type"] = {t: q for t, q in sorted(loaded.items()) if t in extra and q}
        m["volume_share_with_extra"] = round(cm3 / 1e6 / VOLUME_M3, 4)
        m["chw_with_extra_kg"] = round(cm3 / DIVISOR, 1)
    return m


def section_trucks(flights: List[str], scenarios: List[str], seeds: int, out: Path) -> None:
    data = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for cid in flights:
        _, demand, _, _, _ = flight(cid)
        key = f"{cid}|full"
        if key not in data:
            data[key] = {"v0": run_sequence(cid, [demand], False), "v2": run_sequence(cid, [demand], True)}
            out.write_text(json.dumps(data, indent=1), encoding="utf8")
        for sc in scenarios:
            tr = batches(cid, sc)
            assert {t: sum(b["boxes"].get(t, 0) for b in tr) for t in demand} == demand
            for seed in range(seeds):
                key = f"{cid}|{sc}|{seed}"
                if key in data:
                    continue
                order = arrival(len(tr), seed)
                seq = [tr[i]["boxes"] for i in order]
                data[key] = {"order": [tr[i]["id"] for i in order],
                             "v0": run_sequence(cid, seq, False), "v2": run_sequence(cid, seq, True)}
                out.write_text(json.dumps(data, indent=1), encoding="utf8")
                r = data[key]
                print(key, "v0", r["v0"]["loaded"], r["v0"]["contours"], r["v0"]["cg_outside"], r["v0"]["extra_loaded"],
                      "| v2", r["v2"]["loaded"], r["v2"]["contours"], r["v2"]["cg_outside"], r["v2"]["extra_loaded"],
                      "open", r["v0"]["open_between_trucks"], r["v2"]["open_between_trucks"], "s", r["v2"]["seconds"], flush=True)


LIMITS = [None, 8, 6, 4, 3]     # contours in progress at the same time (None: no limit)


def section_follow(flights: List[str], scenarios: List[str], seeds: int, out: Path) -> None:
    """The plan is computed once from the manifest and the trucks fill it."""
    data = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for cid in flights:
        types, demand, payload, _, _ = flight(cid)
        for name, improve in (("v0", False), ("v2", True)):
            planner = rb.Planner(types, PackingRules(), slots(), payload_kg=payload, improve=improve)
            plan = planner.add_batch(dict(demand), final=True)
            m = measure(plan, types, demand)
            data[f"{cid}|{name}|plan"] = m
            for sc in scenarios:
                tr = batches(cid, sc)
                for seed in range(seeds):
                    seq = [tr[i]["boxes"] for i in arrival(len(tr), seed)]
                    row = {}
                    for limit in LIMITS:
                        r = fo.follow(plan, seq, limit)
                        assert r["complete"] and r["contours"] == m["contours"]
                        row["none" if limit is None else str(limit)] = {k: r[k] for k in ("in_progress_max", "waiting_max", "trucks_with_waiting")}
                    data[f"{cid}|{name}|{sc}|{seed}"] = row
            print(cid, name, "plan", m["contours"], "contours", flush=True)
        out.write_text(json.dumps(data, indent=1), encoding="utf8")


def section_blocks(flights: List[str], sizes: List[int], seeds: int, out: Path, scenario: str = "one") -> None:
    """Waiting: the trucks are planned in blocks of ``k`` consecutive arrivals instead of
    one by one (the boxes of the first trucks of a block wait for the last one)."""
    data = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for cid in flights:
        tr = batches(cid, scenario)
        for k in sizes:
            for seed in range(seeds):
                key = f"{cid}|{scenario}|k{k}|{seed}"
                if key in data:
                    continue
                order = arrival(len(tr), seed)
                seq = []
                for j in range(0, len(order), k):
                    block: Dict[str, int] = {}
                    for i in order[j:j + k]:
                        for t, n in tr[i]["boxes"].items():
                            block[t] = block.get(t, 0) + n
                    seq.append(block)
                data[key] = {"blocks": len(seq), "v0": run_sequence(cid, seq, False), "v2": run_sequence(cid, seq, True)}
                out.write_text(json.dumps(data, indent=1), encoding="utf8")
                r = data[key]
                print(key, "v0", r["v0"]["contours"], r["v0"]["extra_loaded"], "| v2", r["v2"]["contours"], r["v2"]["extra_loaded"], flush=True)


def section_manifest(flights: List[str], scenarios: List[str], seeds: int, out: Path) -> None:
    """Heuristic with improvement truck by truck with the manifest, on the same arrival orders as ``trucks``."""
    data = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for cid in flights:
        for sc in scenarios:
            tr = batches(cid, sc)
            for seed in range(seeds):
                key = f"{cid}|{sc}|{seed}"
                if key in data:
                    continue
                order = arrival(len(tr), seed)
                data[key] = {"order": [tr[i]["id"] for i in order],
                             "v2m": run_sequence(cid, [tr[i]["boxes"] for i in order], True, manifest=True)}
                out.write_text(json.dumps(data, indent=1), encoding="utf8")
                r = data[key]["v2m"]
                print(key, "v2m", r["loaded"], r["contours"], r["cg_outside"], r["extra_loaded"], "open", r["open_between_trucks"], "s", r["seconds"], flush=True)


def section_final(flights: List[str], seeds: int, out: Path, scenario: str = "one") -> None:
    """The comparison of the final deliverable: full information and truck by truck (one
    truck per postharvest site) with the base heuristic, heuristic with improvement and heuristic with improvement and manifest."""
    data = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for cid in flights:
        _, demand, _, _, _ = flight(cid)
        key = f"{cid}|full"
        if key not in data:
            data[key] = {"v0": run_sequence(cid, [demand], False), "v2": run_sequence(cid, [demand], True)}
            out.write_text(json.dumps(data, indent=1), encoding="utf8")
        tr = batches(cid, scenario)
        for seed in range(seeds):
            key = f"{cid}|{scenario}|{seed}"
            if key in data:
                continue
            order = arrival(len(tr), seed)
            seq = [tr[i]["boxes"] for i in order]
            data[key] = {"order": [tr[i]["id"] for i in order],
                         "v0": run_sequence(cid, seq, False), "v2": run_sequence(cid, seq, True),
                         "v2m": run_sequence(cid, seq, True, manifest=True)}
            out.write_text(json.dumps(data, indent=1), encoding="utf8")
            r = data[key]
            print(key, *(f"{a} {r[a]['contours']} {r[a]['extra_loaded']} {r[a]['volume_share_with_extra']}" for a in ("v0", "v2", "v2m")), flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("section", choices=["trucks", "follow", "blocks", "manifest", "final"])
    ap.add_argument("--flights", nargs="+", default=FLIGHTS)
    ap.add_argument("--scenarios", nargs="+", default=["one", "two"])
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--tag", default="")
    ap.add_argument("--sizes", nargs="+", type=int, default=[2, 4])
    a = ap.parse_args(argv)
    if a.section == "trucks":
        section_trucks(a.flights, a.scenarios, a.seeds, HERE / f"resultados_trucks{a.tag}.json")
    if a.section == "blocks":
        section_blocks(a.flights, a.sizes, a.seeds, HERE / f"resultados_blocks{a.tag}.json")
    if a.section == "manifest":
        section_manifest(a.flights, a.scenarios, a.seeds, HERE / f"resultados_manifest{a.tag}.json")
    if a.section == "final":
        section_final(a.flights, a.seeds, HERE / f"resultados_final{a.tag}.json")
    if a.section == "follow":
        section_follow(a.flights, a.scenarios, a.seeds, HERE / f"resultados_follow{a.tag}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
