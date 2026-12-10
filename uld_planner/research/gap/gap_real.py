"""Gap of the two heuristics against the optimum on one row of the real contour.

Second version of the test of Section 3.6 of Delivery 3 (the first one is ``gap.py``).
What changes, and why:

* **The container is real.** ``gap.py`` shrinks the contour until it holds 80% of the
  sample, so with 10 boxes the container is 66 by 80 cm and the packing has five boxes.
  Here the container is one row of the sponsor's contour at its real size: 100 cm long
  (one box length; the usable base is 303 cm long, so a PAG is three such rows), 210 cm
  wide and 254 cm high, with its four bands. It holds about 80 boxes of the mix of
  Table 4.1. The tension comes from the size of the sample, not from the container.
* **Two objectives.** The optimum is computed twice: maximizing volume (the measure of
  the calibration) and maximizing full box equivalents (the objective of Section 3.3,
  and what the heuristic with improvement compares). Each heuristic is measured against
  both.
* **Certificate instead of the supported model.** At this size the position model with
  support does not close with HiGHS. Whether the optimum can be reached with every box
  fully supported is checked by construction: the heuristic with improvement is run on
  exactly the boxes the optimum loaded; if it places them all, that is a supported
  packing with the volume of the optimum and the gap of that sample is exact.

Everything else is as in ``gap.py``: boxes of Table 4.1 of Delivery 3 drawn with its
shares, boxes not turned (their length along the row), every box known in advance, and
the position model on the normal patterns (no support, no center of gravity), which is
a relaxation of what the heuristics do: the gap against it can only overstate.

    PYTHONPATH=src python research/gap/gap_real.py run                 # about 15 minutes on two cores
    PYTHONPATH=src python research/gap/gap_real.py run --gurobi all    # every model with Gurobi (full license); writes resultados_gap_real_gurobi.jsonl
    PYTHONPATH=src python research/gap/gap_real_report.py
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "batches"))

import gap  # noqa: E402  (box types, samples and normal patterns of the first version)
import run as batches  # noqa: E402
from uld_planner.exact.mip_packing import solver_status  # noqa: E402
from uld_planner.models import BoxType, PackingRules, Placement, ULDLoad, ULDSlot, ULDType  # noqa: E402
from uld_planner.packing import columns as v0  # noqa: E402
from uld_planner.packing import rebuild as v2  # noqa: E402
from uld_planner.packing.validate import validate_uld  # noqa: E402

OUT = HERE / "resultados_gap_real.jsonl"
ROW_CM = 100.0
SIZES = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 200]
SEEDS = 30


def row() -> ULDType:
    """One row of the sponsor's contour at its real size: one box length of the base,
    the full usable width and height and the four bands."""
    real = batches.slots()[0].uld_type
    return dataclasses.replace(real, code="ROW", name="one row (100 cm) of the sponsor contour", length=ROW_CM, tare_kg=0.0)


def value(b: BoxType, objective: str) -> float:
    return b.volume / 1e3 if objective == "volume" else b.objective_value


def measures(types: Dict[str, BoxType], loaded: Dict[str, int]) -> dict:
    return {"liters": round(sum(types[t].volume / 1e3 * q for t, q in loaded.items()), 3),
            "fbe": round(sum(types[t].objective_value * q for t, q in loaded.items()), 4),
            "boxes": int(sum(loaded.values()))}


def heuristics(types, demand, uld) -> dict:
    out = {}
    for name in ("v0", "v2"):
        slot = [ULDSlot("S1", uld)]
        t0 = time.perf_counter()
        if name == "v0":
            plan = v0.build(types, dict(demand), PackingRules(), slot)
        else:
            plan, _ = v2.build_v2(types, dict(demand), PackingRules(), slot)
        seconds = time.perf_counter() - t0
        load = plan.ulds[0]
        out[name] = {**measures(types, load.count_by_type()), "loaded": load.count_by_type(), "seconds": round(seconds, 4),
                     "validator": sorted(set(validate_uld(load, PackingRules())))}
    return out


def position_model(types, demand, uld: ULDType, solver: str, time_limit: float, objective: str = "volume", threads: int = 1) -> dict:
    """Position model for the cross section of the row (boxes span the row and are not
    turned): one binary per box type and corner position on the normal patterns, at most
    one box over each grid point, at most the sample of each type. No support and no
    center of gravity. ``objective``: "volume" (liters) or "fbe" (full box equivalents)."""
    import pulp

    t0 = time.perf_counter()
    H = uld.height
    if any(abs(types[t].length - uld.length) > 1e-9 or types[t].orientation != "fixed" for t in demand):
        raise ValueError("the position model needs boxes that span the row and are not turned")
    Y = gap.normal([(types[t].width, q) for t, q in demand.items()], uld.width)
    Z = gap.normal([(types[t].height, q) for t, q in demand.items()], H)
    prob = pulp.LpProblem("row_positions", pulp.LpMaximize)
    u: Dict[tuple, object] = {}
    for t in demand:
        w, h = types[t].width, types[t].height
        for y in Y:
            for z in Z:
                if z + h <= H + 1e-9 and y + w <= uld.band_width(z + h) + 1e-9:
                    u[(t, y, z)] = pulp.LpVariable(f"u_{t}_{len(u)}", cat="Binary")
    prob += pulp.lpSum(value(types[t], objective) * v for (t, _, _), v in u.items())
    for t, q in demand.items():
        prob += pulp.lpSum(v for (tt, _, _), v in u.items() if tt == t) <= q
    cover: Dict[tuple, list] = {}
    for (t, y, z), v in u.items():
        w, h = types[t].width, types[t].height
        for yy in Y:
            if y - 1e-9 <= yy < y + w - 1e-9:
                for zz in Z:
                    if z - 1e-9 <= zz < z + h - 1e-9:
                        cover.setdefault((yy, zz), []).append(v)
    for vs in cover.values():
        if len(vs) > 1:
            prob += pulp.lpSum(vs) <= 1
    if solver == "gurobi":
        sol = pulp.GUROBI(msg=False, timeLimit=time_limit, gapRel=1e-9, Threads=threads)
    else:
        sol = pulp.HiGHS(msg=False, timeLimit=time_limit, gapRel=1e-9, threads=threads)
    prob.solve(sol)
    status, bound = solver_status(prob, pulp.LpStatus[prob.status])
    obj = pulp.value(prob.objective)
    placements: List[Placement] = []
    loaded: Dict[str, int] = {}
    for k, ((t, y, z), v) in enumerate(u.items()):
        if v.value() is not None and v.value() > 0.5:
            b = types[t]
            loaded[t] = loaded.get(t, 0) + 1
            placements.append(Placement(t, 0.0, y, z, b.length, b.width, b.height, b.weight, b.product, k, k))
    errors = validate_uld(ULDLoad("m", uld, placements), PackingRules(min_support=0, enforce_cg=False)) if placements else []
    if status == "Optimal" and obj is not None:
        bound = obj
    return {"solver": solver, "objective": objective, "status": status, "value": None if obj is None else round(obj, 4),
            "bound": None if bound is None else round(bound, 4), **measures(types, loaded), "loaded": loaded,
            "seconds": round(time.perf_counter() - t0, 2), "variables": len(u), "constraints": len(prob.constraints),
            "positions": [len(Y), len(Z)], "validator": sorted(set(errors))}


def certificate(types, loaded: Dict[str, int], uld) -> dict:
    """Is the optimum reachable with every box fully supported? The heuristic with
    improvement gets exactly the boxes the optimum loaded; if it places all of them, its
    plan is a supported packing with the volume of the optimum."""
    if not loaded:
        return {"supported": True, "left": 0}
    plan, _ = v2.build_v2(types, dict(loaded), PackingRules(), [ULDSlot("S1", uld)])
    load = plan.ulds[0]
    left = int(sum(loaded.values()) - len(load.placements))
    other = [e for e in validate_uld(load, PackingRules()) if e != "center of gravity outside the tolerance"]
    return {"supported": left == 0 and not other, "left": left}


def one(args) -> dict:
    n, seed, time_limit, gurobi = args
    types = gap.box_types()
    demand = gap.sample(n, seed)
    uld = row()
    main = "gurobi" if gurobi == "all" else "highs"
    rec = {"n": n, "seed": seed, "demand": demand, "sample": measures(types, demand),
           "row_liters": round(uld.usable_volume() / 1e3, 3), "time_limit": time_limit, "heuristics": heuristics(types, demand, uld)}
    for objective in ("volume", "fbe"):
        rec[f"optimum_{objective}"] = position_model(types, demand, uld, main, time_limit, objective)
    rec["certificate"] = certificate(types, rec["optimum_volume"]["loaded"], uld)
    if gurobi == "check":
        rec["optimum_volume_gurobi"] = gap.with_gurobi(position_model, types, demand, uld, "gurobi", time_limit, "volume")
    return rec


def done() -> Dict[tuple, dict]:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[(d["n"], d["seed"])] = d
    return out


def run(sizes, seeds: int, time_limit: float, workers: int, gurobi: str) -> None:
    have = done()
    todo = [(n, sd, time_limit, gurobi) for n in sizes for sd in range(seeds) if (n, sd) not in have]
    print(f"{len(todo)} instances to go, {workers} processes", flush=True)
    k = 0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for f in as_completed([ex.submit(one, a) for a in todo]):
            d = f.result()
            with OUT.open("a", encoding="utf8") as fh:
                fh.write(json.dumps(d, ensure_ascii=False) + "\n")
            k += 1
            o, h = d["optimum_volume"], d["heuristics"]
            print(f"{k}/{len(todo)} n={d['n']} seed={d['seed']}: optimum {o['status']} {o['liters']} L in {o['seconds']} s; "
                  f"base {h['v0']['liters']}, improvement {h['v2']['liters']}; supported certificate {d['certificate']['supported']}", flush=True)
    print("done", flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run"])
    ap.add_argument("--sizes", nargs="*", type=int, default=SIZES)
    ap.add_argument("--seeds", type=int, default=SEEDS)
    ap.add_argument("--time-limit", type=float, default=300.0, help="seconds per model")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--gurobi", choices=["check", "all", "no"], default="check",
                    help="check: HiGHS solves and Gurobi repeats what its license allows; all: Gurobi solves everything; no: HiGHS only")
    a = ap.parse_args(argv)
    if a.gurobi == "all":   # kept apart from the HiGHS runs, so both sets of results can be compared
        global OUT
        OUT = HERE / "resultados_gap_real_gurobi.jsonl"
    run(a.sizes, a.seeds, a.time_limit, a.workers, a.gurobi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
