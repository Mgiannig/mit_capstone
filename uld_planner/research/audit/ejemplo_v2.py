"""Audit of 6 December 2026: two small examples of the heuristic with improvement (claude/auditoria-heuristicos.md).

One PAG contour and three box types of Table 4.1 of Delivery 3 (catalog dimensions), as in
``research/pseudocode/ejemplo_v0.py``.

* Example A: the 23 boxes of the example of the base heuristic. No rebuild is better and the
  heuristic with improvement keeps the plan of the base heuristic. The same boxes built with rule r_1 alone show how the side
  by side stacks work.
* Example B: 108 full and 24 half boxes. The base heuristic leaves 4 half boxes out; the
  heuristic with improvement rebuilds the contour with rule r_1 and loads them all.

    PYTHONPATH=src python research/audit/ejemplo_v2.py
"""
from __future__ import annotations

import dataclasses
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "batches"))

import run  # noqa: E402
from uld_planner.models import PackingRules  # noqa: E402
from uld_planner.packing import columns as v0, rebuild as rb  # noqa: E402
from uld_planner.packing.validate import validate_uld  # noqa: E402

CATALOG = {"F": (100.0, 50.0, 21.0, 14.35), "H": (100.0, 25.0, 21.0, 7.18), "Q": (100.0, 25.0, 10.5, 3.59)}   # Table 4.1 of Delivery 3
base, _, PAYLOAD, _, _ = run.flight("C1")
TYPES = {t: dataclasses.replace(base[f"C1_{t}"], id=t, length=d[0], width=d[1], height=d[2], weight=d[3]) for t, d in CATALOG.items()}


def stacks(load) -> str:
    """The boxes of a contour by stack (same x and y), from the floor up."""
    by_xy: dict = {}
    for p in sorted(load.placements, key=lambda p: (p.x, p.y, p.z)):
        by_xy.setdefault((round(p.x, 2), round(p.y, 2)), []).append(p)
    lines = []
    for (x, y), ps in sorted(by_xy.items()):
        runs: list = []
        for p in ps:
            if runs and runs[-1][0] == p.box_type and abs(runs[-1][3] - p.z) < 1e-6:
                runs[-1][1] += 1
                runs[-1][3] = p.z + p.dz
            else:
                runs.append([p.box_type, 1, p.z, p.z + p.dz])
        lines.append(f"    x={x:g} y={y:g}: " + "; ".join(f"{n} {t} from {z0:g} to {z1:g} cm" for t, n, z0, z1 in runs))
    return "\n".join(lines)


def describe(plan) -> None:
    for u in plan.ulds:
        if u.placements:
            cx, cy, _ = u.center_of_gravity()
            print(f"  {u.uld_id}: {len(u.placements)} boxes; center of gravity ({cx:.1f}, {cy:.1f}); validator: {validate_uld(u, plan.rules, u.uld_type.payload_kg) or 'ok'}")
            print(stacks(u))


def example(title: str, demand: dict) -> None:
    print("=" * 8, title, demand)
    p0 = v0.build(TYPES, dict(demand), PackingRules(), run.slots()[:1], payload_kg=PAYLOAD)
    print("base heuristic: left unloaded", p0.unplaced or "nothing")
    describe(p0)
    planner = rb.Planner(TYPES, PackingRules(), run.slots()[:1], payload_kg=PAYLOAD)
    p2 = planner.add_batch(dict(demand), final=True)
    rep = planner.report
    print("heuristic with improvement: left unloaded", p2.unplaced or "nothing", "| rule kept:", rep.rules, "| rebuilds tried:", rep.evaluations)
    print("  score after construction", rep.score_constructive[0], "-> final", rep.score_final[0])
    for m in rep.moves:
        print(f"  accepted: neighborhood {m.neighborhood}, contour {m.contour}, rule {m.rule}: {m.before} -> {m.after}")
    describe(p2)


def main() -> int:
    a = {"F": 5, "H": 12, "Q": 6}
    example("Example A", a)
    for rule in (rb.SPLIT, rb.AREA):
        planner = rb.Planner(TYPES, PackingRules(), run.slots()[:1], payload_kg=PAYLOAD, rule_set=(rule,), improve=False)
        print(f"the same boxes built with rule {rule.name} alone:")
        describe(planner.add_batch(dict(a), final=True))
    example("Example B", {"F": 108, "H": 24})
    return 0


if __name__ == "__main__":
    sys.exit(main())
