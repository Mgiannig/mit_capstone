"""How much the result depends on how many box bases share the flight (real catalog).
Usage (from ``uld_planner/``): PYTHONPATH=src:research/arrival_order:research/heuristic_v1 python3 research/heuristic_v1/run_bases.py"""
import json
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import hm
import sim
from instances import catalog_run

OUT = Path(__file__).resolve().parent / "results"
NS = [1, 2, 3, 5, 10, 20, None]


def one(job):
    n, rule, K, B, seed = job
    run = catalog_run(n, seed=0)
    uld = sim.the_uld()
    if rule == "v0_sorted":
        m = sim.reference_sorted(run)
    elif rule == "plan":
        cs, un, peak = hm.simulate_hm(run, uld, hm.size_order(run["types"], run["demand"], "area"), hm.PROFILES["careful"], first_contour=True)
        m = sim.measure(run, cs, un, peak, validate=False)
    else:
        stream = sim.arrival_order(run["types"], run["demand"], "random", random.Random(seed))
        cs, un, peak = hm.simulate_hm(run, uld, stream, hm.PROFILES[rule], K=K, B=B)
        m = sim.measure(run, cs, un, peak, validate=False)
    return dict(n_bases=n if n is not None else run["bases"], all=n is None, sizes=run["sizes"], rule=rule, K=K, B=B, seed=seed,
                volume_share=float(m["volume_share"]))


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "a"
    jobs = []
    for n in NS:
        if part == "a":
            jobs += [(n, "v0_sorted", 22, 0, 0), (n, "plan", 22, 0, 0)] + [(n, "first", 1, 0, s) for s in (0, 1)] + [(n, "careful", 4, 0, s) for s in (0, 1)]
        else:
            jobs += [(n, "careful", 4, 200, 0)]
    with Pool(2) as pool:
        rows = pool.map(one, jobs, chunksize=1)
    (OUT / f"BASES_{part}.json").write_text(json.dumps(rows))
    print(len(rows), "runs")
