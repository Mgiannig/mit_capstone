"""Small example for the pseudocode of the base heuristic (claude/heuristicos-pseudocodigos.md).

One PAG contour and a handful of boxes of three types of Table 4.1 of Delivery 3
(catalog dimensions, not the calibrated ones). Prints, column by column, what
Algorithm 1 places and in which order.

    PYTHONPATH=src python research/pseudocode/ejemplo_v0.py
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "batches"))

import run  # noqa: E402
from uld_planner.models import PackingRules  # noqa: E402
from uld_planner.packing import columns as v0  # noqa: E402

CATALOG = {"F": (100.0, 50.0, 21.0, 14.35), "H": (100.0, 25.0, 21.0, 7.18), "Q": (100.0, 25.0, 10.5, 3.59)}   # Table 4.1 of Delivery 3
DEMAND = {"F": 5, "H": 12, "Q": 6}


def main() -> int:
    base, _, payload, _, _ = run.flight("C1")
    types = {t: dataclasses.replace(base[f"C1_{t}"], id=t, length=d[0], width=d[1], height=d[2], weight=d[3]) for t, d in CATALOG.items()}
    slot = run.slots()[:1]
    u = slot[0].uld_type
    plan = v0.build(types, dict(DEMAND), PackingRules(), slot, payload_kg=payload)
    load = plan.ulds[0]
    print(f"contour: base {u.length:g} x {u.width:g} cm, bands (height up to, width) {u.bands}")
    print(f"demand {DEMAND}; left unloaded {plan.unplaced}")
    print("order placed | type | x (length) | y (width) | from height | to height")
    for n, p in enumerate(sorted(load.placements, key=lambda p: p.seq), 1):
        print(f"{n:2d} | {p.box_type} | {p.x:g} | {p.y:g} | {p.z:g} | {p.z + p.dz:g}")
    print("summary by column (same x and y), from the floor up:")
    cols: dict = {}
    for p in sorted(load.placements, key=lambda p: p.seq):
        cols.setdefault((round(p.x, 3), round(p.y, 3)), []).append(p)
    for k, (_, ps) in enumerate(cols.items(), 1):
        runs: list = []
        for p in ps:
            if runs and runs[-1][0] == p.box_type:
                runs[-1][1] += 1
            else:
                runs.append([p.box_type, 1])
        print(f"column {k}: " + ", then ".join(f"{q} {t}" for t, q in runs) + f"; top at {ps[-1].z + ps[-1].dz:g} cm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
