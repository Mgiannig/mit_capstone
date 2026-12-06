"""Blueberry pallets on the calibration flights when the flowers arrive by trucks.

Same question and rules as ``real_flights.py`` (every flower box of the flight on board,
full pallets, mixed contours with up to two pallets), with the flowers arriving by
trucks as in ``research/batches``: one truck per postharvest site, in a random order.

Assumption: the blueberry pallets are at the airport before the first truck of
flowers. They are planned first, as one batch, and go to the first contours; every
truck of flowers is then planned on top of what is already built.

* ``v0``: base heuristic truck by truck (``Planner(improve=False)``).
* ``v2m``: heuristic with improvement and manifest (pallets and flowers), truck by truck.

A number of pallets n fits in an arrival order when, after the last truck, the n pallets
and every flower box of the flight are loaded. For each flight the run starts at the
largest n that fits with full information (``resultados_vuelos.json``) plus one and goes
down until n fits in every arrival order tried. Arrival orders: the first ``--orders-v0``
seeds for the base heuristic and the first ``--orders-v2`` for the heuristic with improvement (same seeds as
``research/batches``).

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks.py     # about 40 minutes on two cores
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_flights as rf  # noqa: E402

bt, rb = rf.bt, rf.rb
OUT = HERE / "resultados_camiones.json"
FLIGHTS = ["C1", "C2", "C3", "C4"]


def one(args) -> dict:
    cid, n, seed, algorithm = args
    real, demand, payload, _, _ = bt.flight(cid)
    types = dict(real)
    trucks = bt.batches(cid, "one")
    seq = [trucks[i]["boxes"] for i in bt.arrival(len(trucks), seed)]
    manifest = dict(demand)
    if n:
        types[rf.PALLET.id] = rf.PALLET
        seq = [{rf.PALLET.id: n}] + seq                  # the pallets are there before the first truck
        manifest[rf.PALLET.id] = n
    planner = rb.Planner(types, rf.rules(n), bt.slots(), payload_kg=payload, improve=algorithm == "v2m",
                         manifest=manifest if algorithm == "v2m" else None)
    t0 = time.perf_counter()
    for i, b in enumerate(seq):
        plan = planner.add_batch(dict(b), final=i == len(seq) - 1)
    row = {"flight": cid, "pallets": n, "seed": seed, "algorithm": algorithm, "trucks": len(trucks),
           "seconds": round(time.perf_counter() - t0, 1), **rf.measure(plan, types, demand, n, payload)}
    assert row["flower_boxes_over_pallets"] == 0 and not row["other_violations"] and row["gross_kg"] <= row["payload_kg"] + 1e-6, row
    return row


def sweep(pool, cid: str, algorithm: str, start: int, seeds: int, runs: list) -> None:
    n = start
    while n >= 0:
        rows = pool.map(one, [(cid, n, s, algorithm) for s in range(seeds)], chunksize=1)
        runs += rows
        fits = sum(r["feasible"] for r in rows)
        print(f"{cid} {algorithm} n={n:2d}: fits in {fits} of {seeds} orders; boxes left (max) {max(r['flower_boxes_left'] for r in rows)}; "
              f"{sum(r['seconds'] for r in rows) / seeds:.1f} s per order", flush=True)
        if fits == seeds:
            break
        n -= 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--flights", nargs="+", default=FLIGHTS)
    ap.add_argument("--orders-v0", type=int, default=30)
    ap.add_argument("--orders-v2", type=int, default=10)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    full = json.loads((HERE / "resultados_vuelos.json").read_text(encoding="utf8"))["runs"]
    best = {(c, alg): max(r["pallets"] for r in full if r["flight"] == c and r["algorithm"] == alg and r["feasible"]) for c in a.flights for alg in ("v0", "v2")}
    runs = []
    with Pool(2) as pool:
        for cid in a.flights:
            runs += pool.map(one, [(cid, 0, s, "v0") for s in range(a.orders_v0)], chunksize=1)   # flowers alone, as in research/batches
            sweep(pool, cid, "v0", best[(cid, "v0")] + 1, a.orders_v0, runs)
            sweep(pool, cid, "v2m", best[(cid, "v2")] + 1, a.orders_v2, runs)
            Path(a.out).write_text(json.dumps({"orders_v0": a.orders_v0, "orders_v2": a.orders_v2, "full_information_max": {f"{c}|{g}": v for (c, g), v in best.items()},
                                               "runs": runs}, indent=1), encoding="utf8")
    print(f"written: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
