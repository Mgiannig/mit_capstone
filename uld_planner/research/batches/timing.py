"""Computing times of the two heuristics, measured on one machine.

The run files of ``run.py`` and ``final20.py`` keep the seconds of every run, but they
were produced on Claude's working copy and do not say on which machine. This script
runs a sample again on the machine where it is started, one run at a time, and writes
down the machine with the times.

* Flights: the 20 candidate flights of Delivery 3 (F01 to F20).
* Runs per flight: full information with the base heuristic and with the heuristic with
  improvement; truck by truck (one truck per postharvest site, arrival orders 0, 1 and
  2) with the base heuristic and with the heuristic with improvement and manifest.
* Measures: seconds of the whole flight and seconds of the slowest truck, as measured
  by ``run.run_sequence`` (time of the planner only: reading the data is not counted).

It can be stopped and started again: every run is appended to ``tiempos_maquina.jsonl``
and the runs already there are skipped. ``--budget`` stops it after that many seconds.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/timing.py            # about half an hour
    PYTHONPATH=src python research/batches/timing.py --budget 140
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import final20 as f20run  # noqa: E402

OUT = HERE / "tiempos_maquina.jsonl"
INFO = HERE / "tiempos_maquina_info.json"
ORDERS = 3
KEEP = ["boxes", "loaded", "contours", "trucks", "seconds", "seconds_worst_truck", "evaluations", "moves"]


def machine() -> dict:
    cpu = platform.processor()
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf8").splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    return {"processor": cpu, "processors_available": os.cpu_count(), "system": platform.platform(), "python": platform.python_version(),
            "processes_used": 1}


def tasks(flights) -> list:
    """The short runs first, then flight by flight."""
    out = [(c, "full", None, "v0") for c in flights]
    out += [(c, "trucks", s, "v0") for c in flights for s in range(ORDERS)]
    out += [(c, "full", None, "v2") for c in flights]
    out += [(c, "trucks", s, "v2m") for s in range(ORDERS) for c in flights]
    return out


def one(task) -> dict:
    """As ``final20.one``, without the optional extra boxes: they are planned after the
    flight is complete and their time is not part of ``seconds``."""
    cid, kind, seed, alg = task
    bt = f20run.bt
    if kind == "full":
        _, demand, _, _, _ = bt.flight(cid)
        seq = [demand]
    else:
        tr = f20run._TRUCKS[cid]
        seq = [tr[i]["boxes"] for i in bt.arrival(len(tr), seed)]
    return bt.run_sequence(cid, seq, alg != "v0", with_extra=False, manifest=alg == "v2m")


def done() -> dict:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[(r["flight"], r["kind"], r["seed"], r["algorithm"])] = r
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--flights", nargs="+", default=None)
    ap.add_argument("--budget", type=float, default=0, help="stop after this many seconds (the runs done are kept)")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    sc = f20run.use_20_flights(a.flights)
    info = machine()
    if INFO.exists():
        old = json.loads(INFO.read_text(encoding="utf8"))
        assert {k: old[k] for k in ("processor", "python")} == {k: info[k] for k in ("processor", "python")}, "tiempos_maquina.jsonl was started on another machine"
    else:
        INFO.write_text(json.dumps(info, indent=1), encoding="utf8")
    have = done()
    todo = [t for t in tasks(a.flights or list(sc)) if t not in have]
    n = 0
    with OUT.open("a", encoding="utf8") as f:
        for t in todo:
            if a.budget and time.perf_counter() - t0 > a.budget:
                break
            r = one(t)
            f.write(json.dumps({"flight": t[0], "kind": t[1], "seed": t[2], "algorithm": t[3], **{k: r[k] for k in KEEP}}) + "\n")
            f.flush()
            n += 1
    print(f"{len(have) + n} of {len(have) + len(todo)} runs done ({n} now, {time.perf_counter() - t0:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
