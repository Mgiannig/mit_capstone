"""Experiments of the version 1 candidate on real flights with real box dimensions.

Usage (from ``uld_planner/``):
  PYTHONPATH=src:research/arrival_order:research/heuristic_v1 python3 research/heuristic_v1/run_v1.py ARR C1 C2
  ... run_v1.py PLAN C1 C2 C3 C4
Results go to ``research/heuristic_v1/results/<exp>_<flights>.json`` (one row per run).
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import hm
import sim
from instances import real_flight_run

OUT = Path(__file__).resolve().parent / "results"
SEEDS = int(os.environ.get("SEEDS", "5"))
KS = [int(k) for k in os.environ.get("KS", "1,2,4,6,22").split(",")]
MODELS = os.environ.get("MODELS", "random,trucks").split(",")
PROFS = os.environ.get("PROFS", "careful,first").split(",")
BUF = [int(b) for b in os.environ.get("BUF", "0").split(",")]


def one(job):
    exp, flight, extra, rule, model, K, B, seed = job
    run = real_flight_run(flight, extra)
    uld = sim.the_uld()
    t = time.time()
    if exp == "PLAN":
        stream = hm.size_order(run["types"], run["demand"], rule)
        cs, un, peak = hm.simulate_hm(run, uld, stream, hm.PROFILES["careful"], first_contour=True)
    else:
        stream = sim.arrival_order(run["types"], run["demand"], model, random.Random(seed))
        cs, un, peak = hm.simulate_hm(run, uld, stream, hm.PROFILES[rule], K=None if K >= 22 else K, B=B)
    m = sim.measure(run, cs, un, peak)
    return dict(exp=exp, run=f"{flight}_R{2 if extra else 1}", rule=rule, model=model, K=K, B=B, seed=seed,
                secs=round(time.time() - t, 2), **{k: float(v) for k, v in m.items()})


def main():
    exp, flights = sys.argv[1], sys.argv[2:]
    jobs = []
    for f in flights:
        for extra in (False, True):
            if exp == "PLAN":
                jobs += [(exp, f, extra, o, "", 22, 0, 0) for o in ("LWH", "area", "volume")]
            else:
                jobs += [(exp, f, extra, p, mo, K, B, s) for p in PROFS for mo in MODELS for K in KS for B in BUF for s in range(SEEDS)]
    with Pool(2) as pool:
        rows = pool.map(one, jobs, chunksize=1)
    tag = os.environ.get("TAG", "")
    path = OUT / f"{exp}{tag}_{'_'.join(flights)}.json"
    path.write_text(json.dumps(rows))
    print(path.name, len(rows), "runs")


if __name__ == "__main__":
    main()
