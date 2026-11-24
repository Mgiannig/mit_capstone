"""Run the order scenarios and the order search ("modelo libre") on the real flights.

  PYTHONPATH=src:research/arrival_order:research/heuristic_v1:research/order_scenarios \
      python3 research/order_scenarios/run_orders.py v1 C1_R1 C1_R2

Environment: N_RANDOM (random orders, default 40), N_ILS (steps of the search, default 150),
BUDGET_S (wall seconds per instance before stopping cleanly, default 150), SEED (default 0),
TAG (suffix of the summary file).
Every evaluation is appended to ``results/<engine>_<instance>.jsonl`` as soon as it ends, so
a run that stops can be repeated and continues where it stopped (same seeds, same sequence).
When the sequence is complete the summary goes to ``results/<engine>_<instance>.json``.

Search ("modelo libre"). Start from the best fixed sorting rule. At each step move one box
size to another place in the order, or swap two sizes (one or the other with probability
one half), load the flight with the new order and keep it if it is at least as good
(``orders.objective``). It is a plain local search with random moves; by construction it
never returns less than the best fixed rule.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from instances import real_flight_run
import orders as O

OUT = Path(__file__).resolve().parent / "results"
N_RANDOM = int(os.environ.get("N_RANDOM", "40"))
N_ILS = int(os.environ.get("N_ILS", "150"))
BUDGET_S = float(os.environ.get("BUDGET_S", "150"))
SEED = int(os.environ.get("SEED", "0"))
TAG = os.environ.get("TAG", "")  # suffix of the summary file, to keep runs with other N_ILS or SEED apart


class _Stop(Exception):
    pass


def one(job):
    engine, inst = job
    flight, r = inst.split("_")
    run = real_flight_run(flight, r == "R2")
    log = OUT / f"{engine}_{inst}.jsonl"
    cache = {}
    if log.exists():
        for line in log.read_text().splitlines():
            row = json.loads(line)
            cache[(row["mode"], tuple(row["order"]))] = row
    deadline = time.time() + BUDGET_S
    new = 0

    def ev(order, mode="prio"):
        nonlocal new
        key = (mode, tuple(order))
        if key not in cache:
            if time.time() > deadline:
                raise _Stop()
            row = O.evaluate(engine, run, list(order), mode)
            row.update(mode=mode, order=list(order))
            with log.open("a") as f:
                f.write(json.dumps(row) + "\n")
            cache[key] = row
            new += 1
        return cache[key]

    try:
        fixed = O.fixed_orders(run)
        res_fixed = {k: ev(o) for k, o in fixed.items()}
        res_mix = {k: ev(o, "mix") for k, o in fixed.items()} if r == "R2" else {}
        rng = random.Random(1000 + SEED)
        S = O.sizes(run)
        res_random = []
        for _ in range(N_RANDOM):
            o = S[:]
            rng.shuffle(o)
            res_random.append(ev(o))
        start = max(fixed, key=lambda k: O.objective(res_fixed[k]))
        cur, cur_row = fixed[start][:], res_fixed[start]
        rng = random.Random(2000 + SEED)
        n = len(cur)
        trace = []
        for it in range(N_ILS):
            cand = cur[:]
            if rng.random() < 0.5:
                s = cand.pop(rng.randrange(n))
                cand.insert(rng.randrange(n), s)
            else:
                i, j = rng.sample(range(n), 2)
                cand[i], cand[j] = cand[j], cand[i]
            if cand != cur:
                row = ev(cand)
                if O.objective(row) >= O.objective(cur_row):
                    cur, cur_row = cand, row
            trace.append([it + 1, cur_row["real_loaded_share"], cur_row["volume_share"], cur_row["contours_used"], cur_row["contours_cg_out"]])
    except _Stop:
        return f"{engine} {inst}: stopped at the time budget, {new} new runs, {len(cache)} on file (repeat the command to continue)"
    strip = lambda row: {k: v for k, v in row.items() if k != "order"}
    out = dict(engine=engine, instance=inst, flight=run["flight"], sizes=len(S), boxes=sum(run["demand"].values()),
               real_boxes=run["real_boxes"], real_volume_share=run["real_volume_m3"] / O.VOLUME_22_M3,
               n_random=N_RANDOM, n_ils=N_ILS, seed=SEED,
               fixed={k: dict(order=fixed[k], **strip(v)) for k, v in res_fixed.items()},
               fixed_mix={k: strip(v) for k, v in res_mix.items()},
               random=[strip(v) for v in res_random],
               search=dict(start=start, order=cur, trace=trace, **strip(cur_row)))
    (OUT / f"{engine}_{inst}{TAG}.json").write_text(json.dumps(out))
    return f"{engine} {inst}: complete, {new} new runs, {len(cache)} on file"


def main():
    engine, insts = sys.argv[1], sys.argv[2:]
    OUT.mkdir(exist_ok=True)
    with Pool(min(2, len(insts))) as pool:
        for msg in pool.imap(one, [(engine, i) for i in insts]):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
