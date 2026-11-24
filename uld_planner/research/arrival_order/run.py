"""Runs the experiments of the arrival order study and writes one JSON file per call.

Usage (from uld_planner/):
    PYTHONPATH=src:research/arrival_order python research/arrival_order/run.py A C1_R1 C1_R2 ...
    experiments: A (rules by arrival model), K (contours open at once), B (buffer),
                 P (plan first, by contours open and buffer), N (plan first when the boxes
                 that arrive differ from the manifest)
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import sim

OUT = Path(__file__).resolve().parent / "results"
_RUNS = None
_PLANS = {}


def plan_of(name: str):
    if name not in _PLANS:
        _PLANS[name] = sim.blueprint(instance(name))
    return _PLANS[name]


def noisy(run: dict, noise: float, seed: int) -> dict:
    """The boxes that really arrive: every type of the manifest times a factor drawn
    uniformly between 1 - noise and 1 + noise, rescaled to the volume of the manifest."""
    import random
    rng = random.Random(1000 + seed)
    types = run["types"]
    demand = {t: q * rng.uniform(1 - noise, 1 + noise) for t, q in sorted(run["demand"].items())}
    # Same total volume as the manifest, so that the space stays the limit and only the mix moves.
    k = sum(types[t].volume * q for t, q in run["demand"].items()) / sum(types[t].volume * q for t, q in demand.items())
    return dict(run, demand={t: max(0, int(round(q * k))) for t, q in demand.items()})


def instance(name: str) -> dict:
    global _RUNS
    if name == "HET":
        return sim.real_dimension_run()
    if name.startswith("HET"):  # HET1, HET2, ...: only the bases that ship the most volume
        return sim.real_dimension_run(families=int(name[3:]))
    if _RUNS is None:
        _RUNS = sim.load_runs()
    return _RUNS[name]


def one(job):
    inst, pol, model, seed, K, B, validate = job[:7]
    noise = job[7] if len(job) > 7 else 0.0
    run = instance(inst)
    t0 = time.perf_counter()
    if pol == "plan":
        specs, planned = plan_of(inst)
        if noise:
            run = noisy(run, noise, seed)
        cs, un, peak = sim.simulate_plan(run, sim.the_uld(), model, seed, K, B, specs, planned)
    else:
        if noise:
            run = noisy(run, noise, seed)
        cs, un, peak = sim.simulate(run["types"], run["demand"], sim.the_uld(), run["payload"], sim.POLICIES[pol], model, seed, K, B)
    m = sim.measure(run, cs, un, peak, validate)
    m.update(instance=inst, policy=pol, order=model, seed=seed, K=K, B=B, noise=noise, runtime_s=round(time.perf_counter() - t0, 3))
    return m


def jobs(exp: str, insts):
    out = []
    for inst in insts:
        if exp == "A":
            for model in ("random", "small_first", "p70_small", "trucks"):
                for pol in ("v0", "same", "split", "split_bf", "skyline"):
                    for seed in range(10):
                        out.append((inst, pol, model, seed, None, 0, True))
        elif exp == "K":
            for model in ("random", "trucks"):
                for pol in ("same", "split_bf", "skyline"):
                    for K in (1, 2, 3, 4, 6, 8, 12, 22):
                        for seed in range(5):
                            out.append((inst, pol, model, seed, K, 0, False))
        elif exp == "B":
            for model in ("random", "trucks"):
                for pol in ("split_bf", "skyline"):
                    for K in (2, 4):
                        for B in (0, 10, 25, 50, 100, 200):
                            for seed in range(5):
                                out.append((inst, pol, model, seed, K, B, False))
        elif exp == "P":
            for model in ("random", "trucks"):
                for K in (2, 3, 4, 6, 8, 22):
                    for B in (0, 50):
                        for seed in range(5):
                            out.append((inst, "plan", model, seed, K, B, B == 0))
        elif exp == "F":  # who builds (rule and contours open) by how many kinds of box share the flight
            for pol in ("v0", "split", "split_bf"):
                for K in (1, 2, 4):
                    for seed in range(5):
                        out.append((inst, pol, "random", seed, K, 0, False))
            for K in (4, 6):
                for seed in range(5):
                    out.append((inst, "plan", "random", seed, K, 0, False))
        elif exp == "N":
            for pol in ("plan", "split_bf"):
                for K in (6, 22):
                    for noise in (0.0, 0.1, 0.2, 0.3):
                        for seed in range(5):
                            out.append((inst, pol, "random", seed, K, 0, False, noise))
        else:
            raise SystemExit("experiment must be A, K, B, P, N or F")
    return out


if __name__ == "__main__":
    import os
    exp, insts = sys.argv[1], sys.argv[2:]
    only = os.environ.get("ORDERS")  # optional: run one arrival model per call (long experiments)
    todo = [j for j in jobs(exp, insts) if not only or j[2] in only.split(",")]
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    with Pool(2) as pool:
        rows = pool.map(one, todo, chunksize=4)
    name = f"exp{exp}_" + "_".join(insts) + (f"_{only}" if only else "") + ".json"
    (OUT / name).write_text(json.dumps(rows, indent=1), encoding="utf8")
    print(name, len(rows), "runs", f"{time.time() - t0:.0f}s")
