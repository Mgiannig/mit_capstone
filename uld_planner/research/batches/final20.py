"""The comparison of the final deliverable on the 20 candidate flights of Delivery 3.

``run.py final`` compares, on the four calibration flights, the real flight (no
heuristic), base heuristic and heuristic with improvement and manifest, with the load arriving by
trucks. This script runs the same comparison, with the same code, on the 20 candidate
flights of Delivery 3: the four calibration flights and the 16 that were eligible and
were not selected. They are flights F01 to F20 of ``research/blueberries/flights20.py``
(from the fullest to the emptiest), prepared from ``data/`` with the formulas of the
calibration.

* Trucks: one truck per postharvest site, built by ``scripts/trucks.py`` from the same
  records (``calibration/cajas_por_guia.csv`` and ``data/flight_list.xlsx``).
* Runs per flight: full information (base heuristic and heuristic with improvement) and 30 arrival orders
  truck by truck (base heuristic and heuristic with improvement and manifest), with the measures of
  ``run.py``: contours used by what flew, optional extra boxes of run R2 that still
  fit, volume and chargeable weight with them.
* The four calibration flights are not run again: their records are those of
  ``resultados_final.json`` (C1 to C4). ``check`` runs some of them again as F01, F02,
  F09 and F11 and compares.
* Heuristic with improvement without the manifest is not run here: heuristic with improvement of the final deliverable
  uses the manifest.

It can be stopped and started again: every run is appended to
``resultados_final_20.jsonl`` when it ends, and the runs already there are skipped.
The extra boxes loaded are kept by type, so that the report can work out the weight
on board and say whether space or weight stopped them.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/final20.py check     # the four calibration flights come out the same
    PYTHONPATH=src python research/batches/final20.py run       # about two hours on two cores
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bt = _load("batches_run_20", HERE / "run.py")
f20 = _load("flights20_for_final", PKG / "research" / "blueberries" / "flights20.py")
tk = bt.tk

OUT = HERE / "resultados_final_20.jsonl"
OLD = HERE / "resultados_final.json"          # the four calibration flights, run.py final
ORDERS = 30
KEEP = ["boxes", "loaded", "contours", "last_contour_boxes", "volume_share", "chw_kg", "cg_outside", "other_violations", "trucks", "open_between_trucks",
        "seconds", "seconds_worst_truck", "evaluations", "moves", "never_worse_per_truck", "extra_offered", "extra_loaded", "real_loaded_with_extra",
        "volume_share_with_extra", "chw_with_extra_kg", "extra_loaded_by_type"]
SAME = ["boxes", "loaded", "contours", "last_contour_boxes", "cg_outside", "extra_offered", "extra_loaded", "real_loaded_with_extra",
        "volume_share_with_extra", "chw_with_extra_kg"]
_TRUCKS: dict = {}


def scenarios() -> dict:
    """The 20 flights with what ``scripts/trucks.py`` needs. The flight code is read from
    ``calibration/vuelos.csv`` and is not written to the outputs."""
    with (PKG / "calibration" / "vuelos.csv").open(encoding="utf8") as f:
        table = list(csv.DictReader(f))
    out = {}
    for s in json.loads(f20.FLIGHTS20.read_text(encoding="utf8")):
        rows = [r for r in table if r["date"] == s["date"] and abs(float(r["chw_kg"]) - s["chw_kg"]) < 0.5
                and {t: int(r[t]) for t in tk.TYPES} == {t: int(s["boxes"][t]) for t in tk.TYPES}]
        assert len(rows) == 1, s["id"]
        out[s["id"]] = {**s, "flight": rows[0]["flight"]}
    return out


def use_20_flights(flights=None) -> dict:
    """Point ``run.py`` and ``trucks.py`` at the 20 flights and build their trucks once
    (those of ``flights`` only, when given). ``trucks.py`` is shared with other scripts:
    a caller that goes on to use the calibration flights has to restore ``tk.scenarios``."""
    sc = scenarios()
    bt.DEMAND = f20.DEMAND20
    tk.scenarios = lambda: sc
    for cid in flights or sc:
        if cid not in _TRUCKS:
            _TRUCKS[cid] = bt.batches(cid, "one")
    return sc


def one(task) -> dict:
    cid, kind, seed, alg = task
    if kind == "full":
        _, demand, _, _, _ = bt.flight(cid)
        order = None
        r = bt.run_sequence(cid, [demand], alg == "v2")
    else:
        tr = _TRUCKS[cid]
        order = bt.arrival(len(tr), seed)
        r = bt.run_sequence(cid, [tr[i]["boxes"] for i in order], alg != "v0", manifest=alg == "v2m")
    return {"flight": cid, "kind": kind, "seed": seed, "algorithm": alg, "order": order, **{k: r[k] for k in KEEP}}


def tasks(flights) -> list:
    """Short runs first; then heuristic with improvement and manifest order by order, so that an
    interrupted run leaves the same orders done in every flight."""
    out = [(c, "trucks", s, "v0") for c in flights for s in range(ORDERS)]
    out += [(c, "full", None, a) for a in ("v0", "v2") for c in flights]
    out += [(c, "trucks", s, "v2m") for s in range(ORDERS) for c in flights]
    return out


def done() -> dict:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                r = json.loads(line)
                if all(k in r for k in KEEP):     # runs stored before a measure was added are run again
                    out[(r["flight"], r["kind"], r["seed"], r["algorithm"])] = r
    return out


def records() -> dict:
    """Every run of the 20 flights: (flight, kind, seed, algorithm) -> measures. The four
    calibration flights come from ``resultados_final.json``."""
    sc = scenarios()
    out = done()
    old = json.loads(OLD.read_text(encoding="utf8"))
    for cid, s in sc.items():
        c = s.get("calibration_id")
        if not c:
            continue
        for a in ("v0", "v2"):
            out[(cid, "full", None, a)] = {"flight": cid, "kind": "full", "seed": None, "algorithm": a, **{k: old[f"{c}|full"][a][k] for k in KEEP}}
        for seed in range(ORDERS):
            for a in ("v0", "v2m"):
                out[(cid, "trucks", seed, a)] = {"flight": cid, "kind": "trucks", "seed": seed, "algorithm": a, **{k: old[f"{c}|one|{seed}"][a][k] for k in KEEP}}
    return out


def check(with_v2m: bool = True) -> None:
    """F01, F02, F09 and F11 are C1 to C4: same boxes, same trucks and the same results
    as ``resultados_final.json``."""
    sc = use_20_flights()
    old = json.loads(OLD.read_text(encoding="utf8"))
    runs = 0
    for cid, s in sc.items():
        c = s.get("calibration_id")
        if not c:
            continue
        mine = [b["boxes"] for b in _TRUCKS[cid]]
        bt.DEMAND = PKG / "calibration" / "demanda_calibracion.csv"
        tk.scenarios = _CALIBRATION_SCENARIOS
        theirs = [{k.replace(c + "_", cid + "_"): n for k, n in b["boxes"].items()} for b in bt.batches(c, "one")]
        use_20_flights()
        assert mine == theirs, (cid, "trucks")
        todo = [(cid, "full", None, "v0")] + [(cid, "trucks", seed, "v0") for seed in range(3)]
        if with_v2m and cid == "F01":
            todo.append((cid, "trucks", 0, "v2m"))
        for t in todo:
            r = one(t)
            o = old[f"{c}|full"][t[3]] if t[1] == "full" else old[f"{c}|one|{t[2]}"][t[3]]
            assert all(r[k] == o[k] for k in SAME), (t, {k: (r[k], o[k]) for k in SAME if r[k] != o[k]})
            runs += 1
    print(f"the four calibration flights: same trucks and {runs} runs equal to resultados_final.json")


_CALIBRATION_SCENARIOS = tk.scenarios


def run(flights) -> None:
    sc = use_20_flights()
    flights = flights or [c for c, s in sc.items() if not s.get("calibration_id")]
    have = done()
    todo = [t for t in tasks(flights) if t not in have]
    print(f"{len(have)} runs already there, {len(todo)} to go", flush=True)
    t0 = time.perf_counter()
    with Pool(2) as pool, OUT.open("a", encoding="utf8") as f:
        for i, r in enumerate(pool.imap_unordered(one, todo, chunksize=1), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if r["algorithm"] != "v0" or i % 60 == 0:
                print(f"{i}/{len(todo)} {r['flight']} {r['kind']} {r['seed']} {r['algorithm']}: contours {r['contours']}, extra {r['extra_loaded']}, "
                      f"{r['seconds']} s; {time.perf_counter() - t0:.0f} s so far", flush=True)
    print("done", flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["check", "run"])
    ap.add_argument("--flights", nargs="+", default=None)
    a = ap.parse_args(argv)
    if a.what == "check":
        check()
    else:
        run(a.flights)
    return 0


if __name__ == "__main__":
    sys.exit(main())
