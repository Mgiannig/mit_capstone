"""Blueberry pallets by trucks when the blueberries arrive together with the flowers.

``real_flights_trucks.py`` assumed that the blueberry pallets are at the airport before
the first truck of flowers. On 3 December 2026 Mariano asked to assume instead that the
blueberries arrive together with the flowers. Nothing is known about how they would
arrive, so the reading taken here is the one that follows from the truck model of
``research/batches`` (one truck is what one site dispatched to the flight): the
blueberries come in one more truck, at any moment of the window in which the trucks of
flowers arrive.

* ``position`` p: number of flower trucks that arrived before the blueberry truck. p = 0
  is the earlier assumption (pallets before every flower truck); p = T, with T flower
  trucks, is the blueberry truck arriving last.
* When the blueberry truck arrives its pallets go to the middle of the first contours
  that are still empty, up to two in each one, as in every other run. A contour that
  already holds flowers takes no pallet: a core is built on an empty base. Flowers
  that arrive later are built around the cores.
* Everything else as in ``real_flights_trucks.py``: every flower box of the flight on
  board, full pallets, one truck per postharvest site, the same arrival orders of the
  flower trucks (same seeds), every truck planned on top of what is already built.

Two runs:

* ``grid`` (base heuristic truck by truck): every position from 0 to T, the 30 arrival
  orders, and every number of pallets from 1 to the full information maximum of
  base heuristic plus one. Written to ``resultados_camiones_juntos_v0.csv``.
* ``v2m`` (heuristic with improvement and manifest, truck by truck): the first 10 arrival orders.
  ``--case drawn``: each order with one position drawn for it (``drawn``).
  ``--case last``: the blueberry truck arrives after the last truck of flowers. For
  each order the search starts at the largest number that fits with the base heuristic in that
  order and position, goes up while it fits and down while it does not. Then the
  largest number that fits in the 10 cases is confirmed in every one of them. Written
  to ``resultados_camiones_juntos_v2m.json`` and ``resultados_camiones_juntos_v2m_ultimo.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py grid               # about 25 minutes on two cores
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py v2m --case drawn   # about 45 minutes on two cores
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py v2m --case last    # about 30 minutes on two cores
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_flights as rf  # noqa: E402

bt, rb = rf.bt, rf.rb
GRID = HERE / "resultados_camiones_juntos_v0.csv"
V2M = {"drawn": HERE / "resultados_camiones_juntos_v2m.json", "last": HERE / "resultados_camiones_juntos_v2m_ultimo.json"}
FLIGHTS = ["C1", "C2", "C3", "C4"]
ORDERS_V0, ORDERS_V2 = 30, 10
FIELDS = ["flight", "pallets", "seed", "position", "trucks", "feasible", "limit", "flower_boxes_left", "pallets_loaded", "empty_at_arrival",
          "contours_used", "contours_with_pallets", "max_pallets_in_a_contour", "min_pallet_margin_cm", "payload_left_kg", "cg_outside"]


def drawn(cid: str, seed: int) -> int:
    """Position of the blueberry truck drawn for arrival order ``seed``: each of the
    T + 1 positions is equally likely."""
    return int(np.random.default_rng(10_000 + seed).integers(0, len(bt.batches(cid, "one")) + 1))


def one(args) -> dict:
    """``position`` None with no pallets: the flowers alone."""
    cid, n, seed, position, algorithm = args
    real, demand, payload, _, _ = bt.flight(cid)
    types = dict(real)
    trucks = bt.batches(cid, "one")
    seq = [(False, trucks[i]["boxes"]) for i in bt.arrival(len(trucks), seed)]
    manifest = dict(demand)
    if n:
        types[rf.PALLET.id] = rf.PALLET
        seq.insert(position, (True, {rf.PALLET.id: n}))
        manifest[rf.PALLET.id] = n
    planner = rb.Planner(types, rf.rules(n), bt.slots(), payload_kg=payload, improve=algorithm == "v2m",
                         manifest=manifest if algorithm == "v2m" else None)
    t0 = time.perf_counter()
    empty = None
    for i, (berries, b) in enumerate(seq):
        if berries:
            empty = sum(1 for c in planner.contours if not c.load.placements)
        plan = planner.add_batch(dict(b), final=i == len(seq) - 1)
    row = {"flight": cid, "pallets": n, "seed": seed, "position": position, "algorithm": algorithm, "trucks": len(trucks), "empty_at_arrival": empty,
           "seconds": round(time.perf_counter() - t0, 1), **rf.measure(plan, types, demand, n, payload)}
    assert row["flower_boxes_over_pallets"] == 0 and not row["other_violations"] and row["gross_kg"] <= row["payload_kg"] + 1e-6, row
    assert row["max_pallets_in_a_contour"] <= rf.CORE_MAX and (row["min_pallet_margin_cm"] is None or row["min_pallet_margin_cm"] >= rf.CORE_MARGIN), row
    assert empty is None or row["pallets_loaded"] <= rf.CORE_MAX * empty, row
    return row


def full_information_max() -> dict:
    full = json.loads((HERE / "resultados_vuelos.json").read_text(encoding="utf8"))["runs"]
    return {(c, a): max(r["pallets"] for r in full if r["flight"] == c and r["algorithm"] == a and r["feasible"]) for c in FLIGHTS for a in ("v0", "v2")}


def grid(flights) -> None:
    best = full_information_max()
    rows = []
    with Pool(2) as pool:
        for cid in flights:
            t0 = time.perf_counter()
            trucks = len(bt.batches(cid, "one"))
            tasks = [(cid, 0, s, None, "v0") for s in range(ORDERS_V0)]
            tasks += [(cid, n, s, p, "v0") for p in range(trucks + 1) for s in range(ORDERS_V0) for n in range(1, best[(cid, "v0")] + 2)]
            got = pool.map(one, tasks, chunksize=40)
            rows += got
            print(f"{cid}: {len(got)} runs, {time.perf_counter() - t0:.0f} s", flush=True)
    with GRID.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"written: {GRID}")


def grid_max() -> dict:
    """(flight, seed, position) -> largest number of pallets that fits with the base heuristic."""
    out = {}
    with GRID.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["position"] != "" and r["feasible"] == "True":
                k = (r["flight"], int(r["seed"]), int(r["position"]))
                out[k] = max(out.get(k, 0), int(r["pallets"]))
    return out


def v2m(flights, case: str) -> None:
    """The runs are written after every round, and a run already in the file is not
    repeated: the script can be stopped and started again."""
    start = grid_max()
    out = V2M[case]
    runs = []
    if out.exists():                                          # resume: keep what is already there, once
        seen = set()
        for r in json.loads(out.read_text(encoding="utf8"))["runs"]:
            if (r["flight"], r["seed"], r["pallets"]) not in seen:
                seen.add((r["flight"], r["seed"], r["pallets"]))
                runs.append(r)
    with Pool(2) as pool:
        for cid in flights:
            cases = [(s, drawn(cid, s) if case == "drawn" else len(bt.batches(cid, "one"))) for s in range(ORDERS_V2)]
            done = {(r["seed"], r["pallets"]): r for r in runs if r["flight"] == cid}      # (seed, n) -> row

            def run(pairs):
                pairs = [((s, p), n) for (s, p), n in dict.fromkeys(pairs) if (s, n) not in done]
                if not pairs:
                    return
                for r in pool.map(one, [(cid, n, s, p if n else None, "v2m") for (s, p), n in pairs], chunksize=1):
                    done[(r["seed"], r["pallets"])] = r
                    runs.append(r)
                out.write_text(json.dumps({"orders": ORDERS_V2, "case": case, "runs": runs}, indent=1), encoding="utf8")

            # First the largest number that fits with the base heuristic in each case, then up or down from it.
            todo = {(s, p): start.get((cid, s, p), 0) for s, p in cases}
            best = {}
            while todo:
                run([(k, n) for k, n in todo.items()])
                nxt = {}
                for (s, p), n in todo.items():
                    ok = done[(s, n)]["feasible"]
                    up, down = done.get((s, n + 1)), done.get((s, n - 1))
                    if ok and (up is None or up["feasible"]):
                        nxt[(s, p)] = n + 1                    # it fits: try one more (or step to it, when it was already run)
                    elif ok:
                        best[(s, p)] = n                       # it fits and one more does not
                    elif n == 0:
                        best[(s, p)] = None                    # not even the flowers alone
                    elif down is None or not down["feasible"]:
                        nxt[(s, p)] = n - 1                    # it does not fit: try one fewer
                    else:
                        best[(s, p)] = n - 1                   # one fewer fits
                todo = nxt
            # The largest number that fits in every case, confirmed in every case.
            robust = min(v for v in best.values() if v is not None) if all(v is not None for v in best.values()) else 0
            while robust > 0:
                run([((s, p), robust) for s, p in cases])
                if all(done[(s, robust)]["feasible"] for s, _ in cases):
                    break
                robust -= 1
            print(f"{cid} v2m: positions {[p for _, p in cases]}; largest per case {[best[k] for k in cases]}; fits in the {ORDERS_V2} cases: {robust}; "
                  f"{sum(r['seconds'] for r in done.values()) / len(done):.1f} s per run, {len(done)} runs", flush=True)
            out.write_text(json.dumps({"orders": ORDERS_V2, "case": case, "runs": runs}, indent=1), encoding="utf8")
    print(f"written: {out}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["grid", "v2m"])
    ap.add_argument("--flights", nargs="+", default=FLIGHTS)
    ap.add_argument("--case", choices=["drawn", "last"], default="drawn")
    a = ap.parse_args(argv)
    if a.what == "grid":
        grid(a.flights)
    else:
        v2m(a.flights, a.case)
    return 0


if __name__ == "__main__":
    sys.exit(main())
