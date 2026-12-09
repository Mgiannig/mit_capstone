"""Blueberry pallets by trucks on the 20 flights, the blueberries arriving with the flowers.

``real_flights_trucks_together.py`` ran this on the four calibration flights (C1 to C4):
the base heuristic on every position of the blueberry truck and the 30 arrival orders,
and the heuristic with improvement and manifest on 10 orders with one position each. On
6 December 2026 Mariano asked to run everything on the 20 candidate flights of
Delivery 3 (F01 to F20 of ``flights20.py``; F01, F02, F09 and F11 are C1 to C4),
including every position with the heuristic with improvement and manifest.

Same model and same code: every run is ``real_flights_trucks_together.one``. A case is
a flight, an arrival order of the flower trucks (seed) and a position of the blueberry
truck (p flower trucks arrive before it, p from 0 to T). For each case the script looks
for the largest number of pallets that fits with every flower box of the flight on board.

* ``v0`` (base heuristic): one pallet is run first; it gives the number of contours that
  are still empty when the blueberry truck arrives. The pallets only go to empty
  contours, up to ``CORE_MAX`` in each one, so no number above ``CORE_MAX`` times that
  count can fit. The search goes down from min(full information maximum + 1,
  CORE_MAX x empty contours) until a number fits. ``check`` compares the result with
  the full grid of C1 to C4 (every number of pallets, 18,960 runs).
* ``v2m`` (heuristic with improvement and manifest): the search starts at the largest
  number that fits with the base heuristic in that case, goes up while it fits and down
  while it does not, as in ``real_flights_trucks_together.py v2m``. One run takes
  between 20 and 50 seconds and there are 9,120 cases with the 30 orders: every case
  would take about 78 hours on two cores. On 7 December 2026 Mariano decided to run
  two cases per arrival order instead (``--positions both``): the blueberry truck
  after every flower truck (``last``, the worst case of the base heuristic) and the
  position drawn for that order (``drawn``), with the 30 orders and the 20 flights.

It can be stopped and started again: every case is appended to its file when it ends
(``resultados_camiones_juntos_20_v0.jsonl`` and ``..._v2m.jsonl``) and the cases already
there are skipped. ``--workers`` sets the number of processes.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py v0
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py check
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py v2m --positions both --orders 0 10
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py v2m --positions both     # about 10 hours on two cores
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py status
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
sys.path.insert(0, str(HERE.parent / "batches"))
import final20 as f20run  # noqa: E402
import real_flights_trucks_together as tt  # noqa: E402

rf, bt = tt.rf, tt.bt
OUT = {"v0": HERE / "resultados_camiones_juntos_20_v0.jsonl", "v2m": HERE / "resultados_camiones_juntos_20_v2m.jsonl"}
FULL = HERE / "resultados_20_vuelos.json"
ORDERS = 30
KEEP = ["pallets", "feasible", "limit", "flower_boxes_left", "pallets_loaded", "empty_at_arrival", "contours_used", "contours_with_pallets",
        "max_pallets_in_a_contour", "min_pallet_margin_cm", "payload_left_kg", "cg_outside", "seconds"]
_SC: dict = {}


def setup() -> dict:
    """Point the reader of the calibration flights and the trucks at the 20 flights.
    Also the initializer of the worker processes."""
    if not _SC:
        _SC.update(f20run.scenarios())
        bt.DEMAND = f20run.f20.DEMAND20
        bt.tk.scenarios = lambda: _SC
    return _SC


def trucks(cid: str) -> int:
    return len(bt.batches(cid, "one"))


def full_information_max() -> dict:
    """flight -> largest number of pallets that fits with the base heuristic and full information."""
    out: dict = {}
    for r in json.loads(FULL.read_text(encoding="utf8"))["runs"]:
        if r["algorithm"] == "v0" and r["feasible"]:
            out[r["flight"]] = max(out.get(r["flight"], 0), r["pallets"])
    return out


def _run(cid: str, n: int, seed: int, position: int, algorithm: str) -> dict:
    r = tt.one((cid, n, seed, position if n else None, algorithm))
    return {k: r.get(k) for k in KEEP}


def case_v0(args) -> dict:
    cid, seed, position, top = args
    first = _run(cid, 1, seed, position, "v0")
    tried = [first]
    best = first if first["feasible"] else None
    n = min(top, rf.CORE_MAX * first["empty_at_arrival"])
    while n >= 2:
        r = _run(cid, n, seed, position, "v0")
        tried.append(r)
        if r["feasible"]:
            best = r
            break
        n -= 1
    return {"flight": cid, "seed": seed, "position": position, "algorithm": "v0", "best": best["pallets"] if best else 0,
            "empty_at_arrival": first["empty_at_arrival"], "tried": [[r["pallets"], r["feasible"]] for r in tried], "best_run": best,
            "seconds": round(sum(r["seconds"] for r in tried), 1)}


def case_v2m(args) -> dict:
    cid, seed, position, start = args
    tried: dict = {}

    def fits(n: int) -> bool:
        if n not in tried:
            tried[n] = _run(cid, n, seed, position, "v2m")
        return tried[n]["feasible"]

    n = start
    if fits(n):
        while n < rf.MAX_PALLETS and fits(n + 1):
            n += 1
        best = n
    else:
        while n > 0 and not fits(n - 1):
            n -= 1
        best = n - 1 if n > 0 else None           # None: not even the flowers alone
    return {"flight": cid, "seed": seed, "position": position, "algorithm": "v2m", "start": start, "best": best,
            "tried": [[k, tried[k]["feasible"]] for k in sorted(tried)], "best_run": tried.get(best),
            "seconds": round(sum(r["seconds"] for r in tried.values()), 1)}


def done(algorithm: str) -> dict:
    out = {}
    if OUT[algorithm].exists():
        for line in OUT[algorithm].read_text(encoding="utf8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                except ValueError:                 # a line cut short when the run was stopped
                    continue
                out[(r["flight"], r["seed"], r["position"])] = r
    return out


def positions(cid: str, seed: int, which: str) -> list:
    """``all``: every position, 0 to T. ``last``: the blueberry truck after every flower
    truck. ``drawn``: the position drawn for that arrival order (``tt.drawn``).
    ``both``: last and drawn."""
    t = trucks(cid)
    if which == "all":
        return list(range(t + 1))
    out = ([t] if which in ("last", "both") else []) + ([tt.drawn(cid, seed)] if which in ("drawn", "both") else [])
    return sorted(set(out))


def _go(algorithm: str, function, todo: list, workers: int, limit: float) -> None:
    print(f"{algorithm}: {len(todo)} cases to go, {workers} processes", flush=True)
    t0 = time.perf_counter()
    with Pool(workers, initializer=setup) as pool, OUT[algorithm].open("a", encoding="utf8") as f:
        for i, r in enumerate(pool.imap_unordered(function, todo, chunksize=1), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if i % (500 if algorithm == "v0" else 20) == 0:
                print(f"{i}/{len(todo)} {r['flight']} order {r['seed']} position {r['position']}: {r['best']} pallets; {time.perf_counter() - t0:.0f} s so far", flush=True)
            if limit and time.perf_counter() - t0 > limit:
                pool.terminate()
                print(f"stopped after {i} cases ({limit:.0f} s limit); start again to go on", flush=True)
                return
    print("done", flush=True)


def run_v0(flights, orders, which: str, workers: int, limit: float) -> None:
    sc = setup()
    top = full_information_max()
    have = done("v0")
    todo = [(c, s, p, top[c] + 1) for c in (flights or sc) for s in range(*orders) for p in positions(c, s, which)]
    _go("v0", case_v0, [t for t in todo if t[:3] not in have], workers, limit)


def run_v2m(flights, orders, which: str, workers: int, limit: float) -> None:
    """Order by order, so that an interrupted run leaves the same orders done in every position."""
    sc = setup()
    start = done("v0")
    have = done("v2m")
    todo = []
    for s in range(*orders):
        for c in flights or sc:
            for p in positions(c, s, which):
                assert (c, s, p) in start, f"run v0 first: {(c, s, p)}"
                if (c, s, p) not in have:
                    todo.append((c, s, p, start[(c, s, p)]["best"]))
    _go("v2m", case_v2m, todo, workers, limit)


def check() -> None:
    """The search of ``v0`` against the full grid of C1 to C4."""
    sc = setup()
    grid = tt.grid_max()
    mine = done("v0")
    cases = 0
    for cid, s in sc.items():
        c = s.get("calibration_id")
        if not c:
            continue
        for p in range(trucks(cid) + 1):
            for seed in range(ORDERS):
                assert mine[(cid, seed, p)]["best"] == grid.get((c, seed, p), 0), (cid, c, seed, p, mine[(cid, seed, p)]["best"], grid.get((c, seed, p), 0))
                cases += 1
    print(f"the four calibration flights: the same largest number of pallets as the full grid in the {cases} cases")


def status() -> None:
    sc = setup()
    total = sum((trucks(c) + 1) * ORDERS for c in sc)
    for a in ("v0", "v2m"):
        d = done(a)
        secs = sum(r["seconds"] for r in d.values())
        runs = sum(len(r["tried"]) for r in d.values())
        print(f"{a}: {len(d)} of {total} cases, {runs} runs, {secs / 3600:.1f} hours of computing" + (f", {secs / runs:.1f} s per run" if runs else ""))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["v0", "v2m", "check", "status"])
    ap.add_argument("--flights", nargs="+", default=None)
    ap.add_argument("--orders", nargs=2, type=int, default=[0, ORDERS], help="arrival orders: from (included) and to (not included)")
    ap.add_argument("--positions", choices=["all", "last", "drawn", "both"], default="all")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=float, default=0, help="stop after this many seconds (the cases done are kept)")
    a = ap.parse_args(argv)
    if a.what == "v0":
        run_v0(a.flights, a.orders, a.positions, a.workers, a.limit)
    elif a.what == "v2m":
        run_v2m(a.flights, a.orders, a.positions, a.workers, a.limit)
    elif a.what == "check":
        check()
    else:
        status()
    return 0


if __name__ == "__main__":
    sys.exit(main())
