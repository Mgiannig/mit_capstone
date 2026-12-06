"""Blueberry pallets on the 20 candidate flights of Delivery 3, full information.

Same question and rules as ``real_flights.py``, on the 20 flights prepared by
``flights20.py``: with every flower box of the flight on board, how many full blueberry
pallets fit as well? For each flight:

* ``v0``: base heuristic, mixed contours with up to two pallets, 0 to 44 pallets.
* ``v0c1``: the same with one pallet per contour, 0 to 22 pallets (sensitivity).
* ``v0x``: base heuristic with exclusive contours, 0 to 44 pallets (reference).
* ``v2``: heuristic with improvement with full information, mixed contours with up to two pallets: without
  pallets, with the maximum of the base heuristic, and upward until three numbers in a row do
  not fit.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/flights20.py
    PYTHONPATH=src python research/blueberries/real_flights_20.py        # about 15 minutes on two cores
"""

from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flights20  # noqa: E402
import real_flights as rf  # noqa: E402

rf.bt.DEMAND = flights20.DEMAND20     # the reader of the calibration flights, pointed at the 20 flights
OUT = HERE / "resultados_20_vuelos.json"


def flight_runs(cid: str) -> list:
    runs = [rf.one(cid, n, "v0") for n in range(rf.MAX_PALLETS + 1)]
    runs += [rf.one(cid, n, "v0c1") for n in range(len(rf.bt.slots()) + 1)]
    runs += [rf.one(cid, n, "v0x") for n in range(rf.MAX_PALLETS + 1)]
    feasible = [r["pallets"] for r in runs if r["algorithm"] == "v0" and r["feasible"]]
    runs.append(rf.one(cid, 0, "v2"))
    if feasible:                       # the flowers alone fit with the base heuristic
        best0 = max(feasible)
        if best0:
            runs.append(rf.one(cid, best0, "v2"))
        n, misses = best0 + 1, 0
        while n <= rf.MAX_PALLETS and misses < rf.STOP_AFTER:
            r = rf.one(cid, n, "v2")
            runs.append(r)
            misses = 0 if r["feasible"] else misses + 1
            n += 1
    best = {a: max((r["pallets"] for r in runs if r["algorithm"] == a and r["feasible"]), default=None) for a in ("v0", "v2", "v0c1", "v0x")}
    print(cid, best, flush=True)
    return runs


def main() -> int:
    flights = [s["id"] for s in json.loads(flights20.FLIGHTS20.read_text(encoding="utf8"))]
    with Pool(2) as pool:
        runs = [r for rows in pool.map(flight_runs, flights, chunksize=1) for r in rows]
    OUT.write_text(json.dumps({"pallet": {"id": rf.PALLET.id, "length": rf.PALLET.length, "width": rf.PALLET.width, "height": rf.PALLET.height,
                                          "weight": rf.PALLET.weight}, "core_max": rf.CORE_MAX, "core_margin_cm": rf.CORE_MARGIN,
                               "chw_aircraft_kg": rf.CHW_AIRCRAFT_KG, "runs": runs}, indent=1), encoding="utf8")
    print(f"written: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
