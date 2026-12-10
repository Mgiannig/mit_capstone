"""Gap of the two heuristics against an exact model on small instances.

Section 3.6 of Delivery 3 says the heuristic is compared, on samples of 10 to 100 boxes,
with an optimal solution, and that the difference is the gap. This script runs that test.

Instance. ``n`` boxes drawn from the five types of Table 4.1 of Delivery 3 (catalog
dimensions) with the shares of that table, and one container: a slice of the sponsor's
contour one box long (100 cm) whose stepped profile is scaled so that the container holds
``TIGHT`` of the volume of the sample. Not every box fits, so what to load is a decision.
Boxes keep their length along the slice (they are not turned), for the heuristics and for
the exact models alike, so the problem is the cross section of the contour.

Answers per instance, all of them with every box known in advance:

* the base heuristic (``packing.columns.build``) and the heuristic with improvement
  (``packing.rebuild.build_v2``);
* ``optimum``: a position model on the normal patterns (one binary per box type and corner
  position, at most one box over each grid point), maximizing the volume loaded, with no
  support and no center of gravity constraints. It is a relaxation of what the heuristics
  do, so the gap against it is an upper bound of the true gap;
* ``supported``: the same model asking that the whole base of every box rests on the floor
  or on other boxes. Its answer is a feasible supported packing, so it is a lower bound of
  the best supported packing. Where it equals ``optimum`` the gap is exact;
* cross checks: the position model again with Gurobi where the size limited license of
  ``gurobipy`` allows it, and, for 10 boxes, the big M model of ``exact/mip_packing.py``
  (Paquay et al. 2016, Chen et al. 1995) with the stepped contour added.

    PYTHONPATH=src python research/gap/gap.py run                  # 30 samples per size, about an hour on two cores
    PYTHONPATH=src python research/gap/gap.py run --gurobi all     # every model with Gurobi (needs a full license); writes resultados_gap_gurobi.jsonl
    PYTHONPATH=src python research/gap/gap_report.py               # tablas_gap_es.md and resumen_gap.json (and the Gurobi ones if that file is there)
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "batches"))

import run as batches  # noqa: E402
from uld_planner.exact.mip_packing import solver_status  # noqa: E402
from uld_planner.models import BoxType, PackingRules, Placement, ULDLoad, ULDSlot, ULDType  # noqa: E402
from uld_planner.packing import columns as v0  # noqa: E402
from uld_planner.packing import rebuild as v2  # noqa: E402
from uld_planner.packing.validate import validate_uld  # noqa: E402

OUT = HERE / "resultados_gap.jsonl"
# Table 4.1 of Delivery 3: length, width, height (cm), weight (kg), share of the boxes
CATALOG = {
    "F": (100.0, 50.0, 21.0, 14.35, 0.224),
    "H": (100.0, 25.0, 21.0, 7.18, 0.414),
    "Q": (100.0, 25.0, 10.5, 3.59, 0.312),
    "T": (100.0, 33.0, 10.5, 4.78, 0.039),
    "O": (100.0, 12.5, 10.5, 1.79, 0.011),
}
SLICE_CM = 100.0   # one box long
TIGHT = 0.8        # volume of the container over the volume of the sample
SIZES = [10, 15, 20, 25, 30, 40, 50, 60, 75, 100]
SEEDS = 30
BIGM_UP_TO = 10      # boxes: the big M model is only run as a cross check on the smallest size


def box_types() -> Dict[str, BoxType]:
    base, _, _, _, _ = batches.flight("C1")
    # Boxes keep their length along the slice (not turned), for the heuristics and for the exact models alike.
    return {t: dataclasses.replace(base[f"C1_{t}"], id=t, length=d[0], width=d[1], height=d[2], weight=d[3], orientation="fixed")
            for t, d in CATALOG.items()}


def sample(n: int, seed: int) -> Dict[str, int]:
    rng = np.random.default_rng(1000 * n + seed)
    p = np.array([d[4] for d in CATALOG.values()])
    counts = rng.multinomial(n, p / p.sum())
    return {t: int(q) for t, q in zip(CATALOG, counts) if q}


def container(types: Dict[str, BoxType], demand: Dict[str, int]) -> ULDType:
    """Slice of the sponsor's contour, one box long, scaled in width and height by the
    same factor so that its volume is TIGHT times the volume of the sample."""
    real = batches.slots()[0].uld_type
    cross = 0.0
    z_from = 0.0
    for z_to, bw in real.bands:
        cross += (z_to - z_from) * bw
        z_from = z_to
    pool = sum(types[t].volume * q for t, q in demand.items())
    g = math.sqrt(TIGHT * pool / (cross * SLICE_CM))
    bands = [(round(z * g, 1), round(w * g, 1)) for z, w in real.bands]
    return dataclasses.replace(real, code="SLICE", name=f"contour slice scaled by {g:.3f}", length=SLICE_CM,
                               width=bands[0][1], height=bands[-1][0], bands=bands, tare_kg=0.0)


def heuristics(types, demand, uld) -> dict:
    out = {}
    for name in ("v0", "v2"):
        slot = [ULDSlot("S1", uld)]
        t0 = time.perf_counter()
        if name == "v0":
            plan = v0.build(types, dict(demand), PackingRules(), slot)
        else:
            plan, _ = v2.build_v2(types, dict(demand), PackingRules(), slot)
        load = plan.ulds[0]
        errors = validate_uld(load, PackingRules())
        out[name] = {"liters": round(load.cargo_volume / 1e3, 3), "boxes": len(load.placements), "loaded": load.count_by_type(),
                     "seconds": round(time.perf_counter() - t0, 4), "validator": sorted(set(errors))}
    return out


def exact(types, demand, uld: ULDType, solver: str, time_limit: float, threads: int = 1) -> dict:
    import pulp

    t0 = time.perf_counter()
    boxes: List[BoxType] = []
    for tid, q in demand.items():
        boxes.extend([types[tid]] * int(q))
    n = len(boxes)
    L, W, H = uld.length, uld.width, uld.height
    prob = pulp.LpProblem("slice_packing", pulp.LpMaximize)
    s = [pulp.LpVariable(f"s{i}", cat="Binary") for i in range(n)]
    x = [pulp.LpVariable(f"x{i}", 0, L) for i in range(n)]
    y = [pulp.LpVariable(f"y{i}", 0, W) for i in range(n)]
    z = [pulp.LpVariable(f"z{i}", 0, H) for i in range(n)]
    r, lx, ly, lz = [], [], [], []
    nbin = n
    # A turned box needs its length across the width; without room for that, no box turns.
    can_turn = any(max(b.length, b.width) <= W + 1e-9 and min(b.length, b.width) <= L + 1e-9 for b in boxes)
    flat = (not can_turn) and all(abs(b.length - L) < 1e-9 for b in boxes)   # every box spans the slice
    for i, b in enumerate(boxes):
        if can_turn and b.orientation != "fixed" and abs(b.length - b.width) > 1e-9:
            ri = pulp.LpVariable(f"r{i}", cat="Binary")
            nbin += 1
            lx.append(b.length + (b.width - b.length) * ri)
            ly.append(b.width + (b.length - b.width) * ri)
        else:
            ri = None
            lx.append(b.length)
            ly.append(b.width)
        r.append(ri)
        lz.append(b.height)
    big = max(max(b.length, b.width) for b in boxes)
    Mx, My, Mz = L + big, W + big, H + max(b.height for b in boxes)
    prob += pulp.lpSum(b.volume / 1e3 * si for b, si in zip(boxes, s))
    for i in range(n):
        prob += x[i] + lx[i] <= L + Mx * (1 - s[i])
        prob += y[i] + ly[i] <= W + My * (1 - s[i])
        prob += z[i] + lz[i] <= H + Mz * (1 - s[i])
        # stepped contour: a box whose top is above the start of band k fits the width of band k
        z_from = 0.0
        prev = None
        for k, (z_to, bw) in enumerate(uld.bands):
            if k > 0 and bw < W - 1e-9:
                t = pulp.LpVariable(f"t{i}_{k}", cat="Binary")
                nbin += 1
                prob += z[i] + lz[i] <= z_from + Mz * t
                prob += y[i] + ly[i] <= bw + My * (1 - t) + My * (1 - s[i])
                if prev is not None:
                    prob += t <= prev
                prev = t
            z_from = z_to
    prob += pulp.lpSum(b.weight * si for b, si in zip(boxes, s)) <= uld.payload_kg
    prob += pulp.lpSum(b.volume * si for b, si in zip(boxes, s)) <= uld.usable_volume() + 1e-6   # valid cut
    for i in range(n):
        for j in range(i + 1, n):
            same = boxes[i].id == boxes[j].id
            p = {}
            if not flat:
                p[0] = pulp.LpVariable(f"p{i}_{j}_0", cat="Binary")
                p[1] = pulp.LpVariable(f"p{i}_{j}_1", cat="Binary")
                prob += x[i] + lx[i] <= x[j] + Mx * (1 - p[0])
                prob += x[j] + lx[j] <= x[i] + Mx * (1 - p[1])
            p[2] = pulp.LpVariable(f"p{i}_{j}_2", cat="Binary")
            prob += y[i] + ly[i] <= y[j] + My * (1 - p[2])
            if not (same and flat):   # identical boxes in the cross section: i is never to the right of j
                p[3] = pulp.LpVariable(f"p{i}_{j}_3", cat="Binary")
                prob += y[j] + ly[j] <= y[i] + My * (1 - p[3])
            p[4] = pulp.LpVariable(f"p{i}_{j}_4", cat="Binary")
            p[5] = pulp.LpVariable(f"p{i}_{j}_5", cat="Binary")
            prob += z[i] + lz[i] <= z[j] + Mz * (1 - p[4])
            prob += z[j] + lz[j] <= z[i] + Mz * (1 - p[5])
            nbin += len(p)
            prob += pulp.lpSum(p.values()) >= s[i] + s[j] - 1
            if same:
                prob += s[i] >= s[j]
                if flat:
                    prob += y[i] <= y[j] + My * (2 - s[i] - s[j])
    if solver == "gurobi":
        sol = pulp.GUROBI(msg=False, timeLimit=time_limit, gapRel=1e-6, Threads=threads)
    else:
        sol = pulp.HiGHS(msg=False, timeLimit=time_limit, gapRel=1e-6, threads=threads)
    prob.solve(sol)
    status, bound = solver_status(prob, pulp.LpStatus[prob.status])
    obj = pulp.value(prob.objective)
    placements: List[Placement] = []
    loaded: Dict[str, int] = {}
    for i, b in enumerate(boxes):
        if s[i].value() is not None and s[i].value() > 0.5:
            loaded[b.id] = loaded.get(b.id, 0) + 1
            rot = r[i] is not None and r[i].value() > 0.5
            dx, dy = (b.width, b.length) if rot else (b.length, b.width)
            placements.append(Placement(b.id, x[i].value(), y[i].value(), z[i].value(), dx, dy, b.height, b.weight, b.product, i, i))
    errors = validate_uld(ULDLoad("m", uld, placements), PackingRules(min_support=0, enforce_cg=False)) if placements else []
    if status == "Optimal" and obj is not None:
        bound = obj
    return {"solver": solver, "status": status, "liters": None if obj is None else round(obj, 3), "bound": None if bound is None else round(bound, 3),
            "boxes": len(placements), "loaded": loaded, "seconds": round(time.perf_counter() - t0, 2), "binaries": nbin,
            "variables": len(prob.variables()), "constraints": len(prob.constraints), "cross_section_only": flat, "validator": sorted(set(errors))}


def normal(sizes_counts, limit: float) -> List[float]:
    """Normal patterns: every sum of box sizes (each type at most as many times as it is
    in the sample) below ``limit``. A packing without support can always be pushed left and
    down until every box sits at such coordinates, so nothing is lost by using only them."""
    reach = {0.0}
    for size, count in sizes_counts:
        for _ in range(count):
            new = {round(v + size, 6) for v in reach if v + size < limit - 1e-9}
            if new <= reach:
                break
            reach |= new
    return sorted(reach)


def exact_grid(types, demand, uld: ULDType, solver: str, time_limit: float, support: bool, threads: int = 1) -> dict:
    """Position model for the cross section (boxes are not turned and span the slice): one
    binary per box type and corner position on the normal patterns, at most one box over
    each grid point. ``support`` asks that the whole base of a box rests on the floor or
    on top faces of other boxes; with it the grid is no longer proven to hold the optimum,
    so that answer is a lower bound of the best supported packing."""
    import pulp

    t0 = time.perf_counter()
    W, H = uld.width, uld.height
    if any(abs(types[t].length - uld.length) > 1e-9 or types[t].orientation != "fixed" for t in demand):
        raise ValueError("the position model needs boxes that span the slice and are not turned")
    Y = normal([(types[t].width, q) for t, q in demand.items()], W)
    Z = normal([(types[t].height, q) for t, q in demand.items()], H)
    prob = pulp.LpProblem("slice_positions", pulp.LpMaximize)
    u: Dict[tuple, object] = {}
    for t in demand:
        w, h = types[t].width, types[t].height
        for y in Y:
            for z in Z:
                if z + h <= H + 1e-9 and y + w <= uld.band_width(z + h) + 1e-9:
                    u[(t, y, z)] = pulp.LpVariable(f"u_{t}_{len(u)}", cat="Binary")
    prob += pulp.lpSum(types[t].volume / 1e3 * v for (t, _, _), v in u.items())
    for t, q in demand.items():
        prob += pulp.lpSum(v for (tt, _, _), v in u.items() if tt == t) <= q
    cover: Dict[tuple, list] = {}
    tops: Dict[tuple, list] = {}
    for (t, y, z), v in u.items():
        w, h = types[t].width, types[t].height
        for yy in Y:
            if y - 1e-9 <= yy < y + w - 1e-9:
                tops.setdefault((yy, round(z + h, 6)), []).append(v)
                for zz in Z:
                    if z - 1e-9 <= zz < z + h - 1e-9:
                        cover.setdefault((yy, zz), []).append(v)
    for vs in cover.values():
        if len(vs) > 1:
            prob += pulp.lpSum(vs) <= 1
    if support:
        for (t, y, z), v in u.items():
            if z > 1e-9:
                w = types[t].width
                for yy in Y:
                    if y - 1e-9 <= yy < y + w - 1e-9:
                        prob += pulp.lpSum(tops.get((yy, round(z, 6)), [])) >= v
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
    rules = PackingRules(enforce_cg=False) if support else PackingRules(min_support=0, enforce_cg=False)
    errors = validate_uld(ULDLoad("m", uld, placements), rules) if placements else []
    if status == "Optimal" and obj is not None:
        bound = obj
    return {"solver": solver, "support": support, "status": status, "liters": None if obj is None else round(obj, 3),
            "bound": None if bound is None else round(bound, 3), "boxes": len(placements), "loaded": loaded,
            "seconds": round(time.perf_counter() - t0, 2), "variables": len(u), "constraints": len(prob.constraints),
            "positions": [len(Y), len(Z)], "validator": sorted(set(errors))}


def with_gurobi(fn, *args) -> dict:
    """Runs a model with Gurobi; says so when gurobipy or a license for the size is missing."""
    try:
        return fn(*args)
    except Exception as e:  # no gurobipy, or model too large for the size limited license
        return {"solver": "gurobi", "status": "not run", "why": str(e)[:160]}


def one(args) -> dict:
    n, seed, time_limit, gurobi = args
    types = box_types()
    demand = sample(n, seed)
    uld = container(types, demand)
    pool = sum(types[t].volume * q for t, q in demand.items()) / 1e3
    main = "gurobi" if gurobi == "all" else "highs"
    rec = {"n": n, "seed": seed, "demand": demand, "pool_liters": round(pool, 3), "container_liters": round(uld.usable_volume() / 1e3, 3),
           "container": {"length": uld.length, "width": uld.width, "height": uld.height, "bands": uld.bands},
           "time_limit": time_limit, "heuristics": heuristics(types, demand, uld)}
    rec["optimum"] = exact_grid(types, demand, uld, main, time_limit, False)
    rec["supported"] = exact_grid(types, demand, uld, main, time_limit, True)
    if gurobi == "check":
        rec["optimum_gurobi"] = with_gurobi(exact_grid, types, demand, uld, "gurobi", time_limit, False)
    if gurobi != "no" and n <= BIGM_UP_TO:
        rec["bigm_gurobi"] = with_gurobi(exact, types, demand, uld, "gurobi", time_limit)
    return rec


def done() -> Dict[tuple, dict]:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[(d["n"], d["seed"])] = d
    return out


def run(sizes, seeds: int, time_limit: float, workers: int, limit: float, gurobi: str) -> None:
    have = done()
    todo = [(n, sd, time_limit, gurobi) for sd in range(seeds) for n in sizes if (n, sd) not in have]
    print(f"{len(todo)} instances to go, {workers} processes", flush=True)
    t0 = time.perf_counter()
    k = 0
    it = iter(todo)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        pending = set()
        more = True
        while True:
            while more and len(pending) < workers:
                a = None if (limit and time.perf_counter() - t0 + 2 * time_limit > limit) else next(it, None)
                if a is None:
                    more = False
                    break
                pending.add(ex.submit(one, a))
            if not pending:
                break
            f = next(as_completed(list(pending)))
            pending.discard(f)
            d = f.result()
            with OUT.open("a", encoding="utf8") as fh:
                fh.write(json.dumps(d, ensure_ascii=False) + "\n")
            k += 1
            o, sp, h = d["optimum"], d["supported"], d["heuristics"]
            print(f"{k}/{len(todo)} n={d['n']} seed={d['seed']}: optimum {o['status']} {o['liters']} in {o['seconds']} s; supported {sp['status']} {sp['liters']} "
                  f"in {sp['seconds']} s; base {h['v0']['liters']}, improvement {h['v2']['liters']}", flush=True)
    print("done" if k == len(todo) else f"stopped after {k} instances; start again to go on", flush=True)


def status() -> None:
    have = done()
    by: Dict[int, list] = {}
    for (n, _), d in sorted(have.items()):
        by.setdefault(n, []).append(d)
    for n, ds in sorted(by.items()):
        print(f"n={n}: {len(ds)} instances, optimum proven in {sum(d['optimum']['status'] == 'Optimal' for d in ds)}, "
              f"supported proven in {sum(d['supported']['status'] == 'Optimal' for d in ds)}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run", "status"])
    ap.add_argument("--sizes", nargs="*", type=int, default=SIZES)
    ap.add_argument("--seeds", type=int, default=SEEDS)
    ap.add_argument("--time-limit", type=float, default=180.0, help="seconds per model")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=float, default=0.0, help="stop starting instances after this many seconds")
    ap.add_argument("--gurobi", choices=["check", "all", "no"], default="check",
                    help="check: HiGHS solves and Gurobi repeats what its license allows; all: Gurobi solves everything; no: HiGHS only")
    a = ap.parse_args(argv)
    if a.gurobi == "all":   # kept apart from the HiGHS runs, so both sets of results can be compared
        global OUT
        OUT = HERE / "resultados_gap_gurobi.jsonl"
    if a.what == "run":
        run(a.sizes, a.seeds, a.time_limit, a.workers, a.limit, a.gurobi)
    else:
        status()
    return 0


if __name__ == "__main__":
    sys.exit(main())
