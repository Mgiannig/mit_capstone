"""Three choices of the mixed contours, each one against its alternative.

The runs of ``real_flights.py`` and ``real_flights_20.py`` build mixed contours in one
way: up to two blueberry pallets in the middle of a contour, nothing on them, and the
pallets placed before the flowers. This script compares each of those three choices
with its alternative, on the 20 candidate flights, with full information and the engine
of the base heuristic. The question is the same: with every flower box of the flight on board,
how many full pallets fit?

* ``side``: no core. The pallets are placed as ordinary boxes, on the floor from the
  corner of the contour; the flowers take the rest of the floor. Against ``v0`` of
  ``real_flights.py`` (pallets in the middle).
* ``flowers_first``: the flowers are built first and the pallets go, as cores, to the
  contours the flowers leave empty (blueberry policy "residual"). Against ``v0``
  (pallets first).
* ``top_v0`` and ``top_split``: flowers may stand on the pallets, with no weight limit
  (the most favorable case; nothing says how much weight a pallet takes). ``top_v0``
  stacks as the base heuristic does (one stack on each pallet) and ``top_split`` lets several
  stacks share the top of a pallet (rule SPLIT of the heuristic with improvement). Against ``v0`` and
  against ``base_split`` (rule SPLIT with nothing on the pallets).

``top_*`` and ``base_split`` use a builder written here, because the base heuristic never puts a
box on a blueberry core: it is the loop of ``columns.build`` with the fill of
``rebuild.py``. With the rule of the base heuristic and nothing on the pallets it gives the plan
of ``columns.build`` box by box (checked in ``check_builder``). ``columns.py`` and
``rebuild.py`` are not modified.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_choices.py      # about 10 minutes on two cores
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

from uld_planner.models import BLUEBERRY, PackingRules, Plan
from uld_planner.packing import columns as v0
from uld_planner.packing import rebuild as rb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flights20  # noqa: E402
import real_flights as rf  # noqa: E402

OUT = HERE / "resultados_elecciones.json"
VARIANTS = ["side", "flowers_first", "top_v0", "base_split", "top_split"]
PALLET_TOP = replace(rf.PALLET, max_load_on_top=None)      # a pallet that takes boxes on top, with no weight limit


def use_20_flights() -> None:
    """Point the reader of the calibration flights at the 20 flights of ``flights20.py``
    (F01 to F20). Called by ``main`` and by the report."""
    rf.bt.DEMAND = flights20.DEMAND20


def build_rule(types, demand, rules, slots, payload, rule: rb.Rule, on_top: bool) -> Plan:
    """``columns.build`` with the fill of ``rebuild.py``: every contour is built with
    ``rule``. ``on_top``: the flowers first go on the pallets of the contour, then on
    the floor."""
    t0 = time.perf_counter()
    warnings: list = []
    budget = v0._Budget(payload, None, None)
    contours = budget.contours
    contours.extend(v0._Contour.from_slot(s) for s in slots)
    lots = v0._lots(types, demand, rules, warnings)
    for lot in lots:
        if rules.berry_core > 0 and all(types[t].product == BLUEBERRY for t in lot):
            ranked = sorted((types[t] for t in lot), key=v0._sort_key)
            for c in contours:
                if any(lot.values()):
                    v0._build_core(c, lot, ranked, rules, budget)
            continue
        ranked = sorted((types[t] for t in lot), key=lambda b: rb.ORDERS[rule.order](b, lot))
        for c in contours:
            revisit = [k for k in c.columns if k.top is not None and types[k.top].product == BLUEBERRY] if on_top else []
            rb._fill(c, lot, ranked, rule, rules, budget, revisit)
    unplaced = {}
    for lot in lots:
        for t, q in lot.items():
            if q > 0:
                unplaced[t] = unplaced.get(t, 0) + q
    for c in contours:
        if c.load.placements:
            c.load.rule = rule.name
            v0._center(c, 0)
    return Plan([c.load for c in contours], unplaced, dict(types), rules, warnings, time.perf_counter() - t0)


def build(cid: str, n: int, variant: str):
    real, demand, payload, _, _ = rf.bt.flight(cid)
    types, dem = dict(real), dict(demand)
    core = PackingRules(berry_policy="reserved", berry_reserved_kg=n * rf.PALLET.weight, berry_core=rf.CORE_MAX, core_margin=rf.CORE_MARGIN)
    if n:
        types[rf.PALLET.id] = PALLET_TOP if variant.startswith("top") else rf.PALLET
        dem[rf.PALLET.id] = n
    if variant == "side":
        r = PackingRules(berry_policy="reserved", berry_reserved_kg=n * rf.PALLET.weight) if n else PackingRules()
        plan = v0.build(types, dem, r, rf.bt.slots(), payload_kg=payload)
    elif variant == "flowers_first":
        r = PackingRules(berry_policy="residual", berry_core=rf.CORE_MAX, core_margin=rf.CORE_MARGIN) if n else PackingRules()
        plan = v0.build(types, dem, r, rf.bt.slots(), payload_kg=payload)
    elif variant in ("top_v0", "base_v0"):
        plan = build_rule(types, dem, core if n else PackingRules(), rf.bt.slots(), payload, rb.V0, variant == "top_v0")
    elif variant in ("top_split", "base_split"):
        plan = build_rule(types, dem, core if n else PackingRules(), rf.bt.slots(), payload, rb.SPLIT, variant == "top_split")
    else:
        raise ValueError(variant)
    return plan, types, demand, payload


def one(args) -> dict:
    cid, n, variant = args
    t0 = time.perf_counter()
    plan, types, demand, payload = build(cid, n, variant)
    row = {"flight": cid, "pallets": n, "variant": variant, "seconds": round(time.perf_counter() - t0, 2), **rf.measure(plan, types, demand, n, payload)}
    assert not row["other_violations"] and row["gross_kg"] <= row["payload_kg"] + 1e-6, row
    assert row["max_pallets_in_a_contour"] <= 2, row
    if not variant.startswith("top"):
        assert row["flower_boxes_over_pallets"] == 0, row
    return row


def check_builder(cid: str = "F01", ns=(0, 3, 5, 6)) -> None:
    """The builder of this script with the rule of the base heuristic and nothing on the pallets
    is ``columns.build``: same boxes in the same places."""
    for n in ns:
        a, _, _, types, _, _ = rf.build(cid, n, "v0")
        b, _, _, _ = build(cid, n, "base_v0")
        key = lambda plan: [(u.uld_id, p.box_type, round(p.x, 6), round(p.y, 6), round(p.z, 6), p.dx, p.dy, p.dz) for u in plan.ulds for p in u.placements]
        assert key(a) == key(b) and a.unplaced == b.unplaced, (cid, n)


def flight_runs(cid: str) -> list:
    runs = [one((cid, n, v)) for v in VARIANTS for n in range(rf.MAX_PALLETS + 1)]
    best = {v: max((r["pallets"] for r in runs if r["variant"] == v and r["feasible"]), default=None) for v in VARIANTS}
    print(cid, best, flush=True)
    return runs


def main() -> int:
    use_20_flights()
    check_builder()
    flights = [s["id"] for s in json.loads(flights20.FLIGHTS20.read_text(encoding="utf8"))]
    with Pool(2) as pool:
        runs = [r for rows in pool.map(flight_runs, flights, chunksize=1) for r in rows]
    OUT.write_text(json.dumps({"variants": VARIANTS, "runs": runs}, indent=1), encoding="utf8")
    print(f"written: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
