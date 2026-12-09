"""The analyses that only had the four calibration flights, on the other 16 eligible flights.

``final20.py`` extended the comparison of the final deliverable (base heuristic and
heuristic with improvement and manifest, one truck per postharvest site) to the 20
candidate flights of Delivery 3. On 6 December 2026 Mariano asked to extend the rest of
what ``run.py`` runs on C1 to C4 as well. This script runs, with the same code and the
same arrival orders (seeds), on the 16 flights that are not calibration flights:

* ``trucks``: heuristic with improvement without the manifest, one truck per site
  (30 orders); two trucks per site, base heuristic and heuristic with improvement
  (30 orders) and heuristic with improvement and manifest (10 orders); trucks capped at
  500 and at 250 boxes, base heuristic and heuristic with improvement (10 orders).
* ``blocks`` (waiting): trucks planned in blocks of 2 and of 4 consecutive arrivals,
  base heuristic and heuristic with improvement (10 orders).
* ``follow``: the plan computed once from the manifest and filled by the trucks
  (``run.py follow``), one and two trucks per site, 30 orders.

These are the same runs, orders and algorithms that ``resultados_trucks.json``,
``resultados_manifest.json``, ``resultados_blocks.json`` and ``resultados_follow.json``
hold for C1 to C4. The four calibration flights are not run again.

It can be stopped and started again: every run is appended to
``resultados_extra_20.jsonl`` when it ends, and the runs already there are skipped.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/extend20.py run       # about three and a half hours on two cores
    PYTHONPATH=src python research/batches/extend20.py follow    # a few minutes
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
import final20 as f20run  # noqa: E402

bt = f20run.bt
OUT = HERE / "resultados_extra_20.jsonl"
FOLLOW = HERE / "resultados_follow_20.json"
SCENARIOS = ["one", "two", "cap500", "cap250"]
KEEP = [k for k in f20run.KEEP if k != "trucks"]
_TRUCKS: dict = {}


def new_flights() -> list:
    sc = f20run.use_20_flights()
    return [c for c, s in sc.items() if not s.get("calibration_id")]


def build_trucks(flights) -> None:
    for cid in flights:
        _, demand, _, _, _ = bt.flight(cid)
        for sc in SCENARIOS:
            tr = bt.batches(cid, sc)
            assert {t: sum(b["boxes"].get(t, 0) for b in tr) for t in demand} == demand, (cid, sc)
            _TRUCKS[(cid, sc)] = tr


def one(task) -> dict:
    cid, kind, scenario, k, seed, alg = task
    tr = _TRUCKS[(cid, scenario)]
    order = bt.arrival(len(tr), seed)
    if kind == "blocks":
        seq = []
        for j in range(0, len(order), k):
            block: dict = {}
            for i in order[j:j + k]:
                for t, n in tr[i]["boxes"].items():
                    block[t] = block.get(t, 0) + n
            seq.append(block)
    else:
        seq = [tr[i]["boxes"] for i in order]
    r = bt.run_sequence(cid, seq, alg != "v0", manifest=alg == "v2m")
    return {"flight": cid, "kind": kind, "scenario": scenario, "k": k, "seed": seed, "algorithm": alg,
            "trucks_of_the_flight": len(tr), "trucks": r["trucks"], **{key: r[key] for key in KEEP}}


def tasks(flights) -> list:
    """Short runs first. Then the heuristic with improvement seed by seed, so that an
    interrupted run leaves the same orders done in every flight."""
    out = [(c, "trucks", "two", None, s, "v0") for c in flights for s in range(30)]
    out += [(c, "trucks", sc, None, s, "v0") for c in flights for sc in ("cap500", "cap250") for s in range(10)]
    out += [(c, "blocks", "one", k, s, "v0") for c in flights for k in (2, 4) for s in range(10)]
    out += [(c, "blocks", "one", k, s, "v2") for s in range(10) for k in (2, 4) for c in flights]
    out += [(c, "trucks", "one", None, s, "v2") for s in range(30) for c in flights]
    out += [(c, "trucks", "two", None, s, "v2") for s in range(30) for c in flights]
    out += [(c, "trucks", sc, None, s, "v2") for s in range(10) for sc in ("cap500", "cap250") for c in flights]
    out += [(c, "trucks", "two", None, s, "v2m") for s in range(10) for c in flights]
    return out


def done() -> dict:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                except ValueError:                 # a line cut short when the run was stopped
                    continue
                out[(r["flight"], r["kind"], r["scenario"], r["k"], r["seed"], r["algorithm"])] = r
    return out


def run(flights, limit_s: float) -> None:
    flights = flights or new_flights()
    f20run.use_20_flights()
    build_trucks(flights)
    have = done()
    todo = [t for t in tasks(flights) if t not in have]
    print(f"{len(have)} runs already there, {len(todo)} to go", flush=True)
    t0 = time.perf_counter()
    with Pool(2) as pool, OUT.open("a", encoding="utf8") as f:
        for i, r in enumerate(pool.imap_unordered(one, todo, chunksize=1), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"{i}/{len(todo)} {r['flight']} {r['kind']} {r['scenario']} {r['seed']} {r['algorithm']}; {time.perf_counter() - t0:.0f} s so far", flush=True)
            if limit_s and time.perf_counter() - t0 > limit_s:
                pool.terminate()
                print(f"stopped after {i} runs ({limit_s:.0f} s limit); start again to go on", flush=True)
                return
    print("done", flush=True)


def follow(flights) -> None:
    flights = flights or new_flights()
    f20run.use_20_flights()
    bt.section_follow(flights, ["one", "two"], 30, FOLLOW)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["run", "follow", "count"])
    ap.add_argument("--flights", nargs="+", default=None)
    ap.add_argument("--limit", type=float, default=0, help="stop after this many seconds (the runs done are kept)")
    a = ap.parse_args(argv)
    if a.what == "run":
        run(a.flights, a.limit)
    elif a.what == "follow":
        follow(a.flights)
    else:
        flights = a.flights or new_flights()
        have = done()
        todo = [t for t in tasks(flights) if t not in have]
        print(f"{len(have)} done, {len(todo)} to go:", {a_: sum(1 for t in todo if t[5] == a_) for a_ in ("v0", "v2", "v2m")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
