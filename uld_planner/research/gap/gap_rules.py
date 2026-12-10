"""What the gap test on one row measures of the heuristic with improvement.

The improvement phase destroys and rebuilds contours with other rules. With one contour
(one row) there is nothing after it to rebuild, so the phase comes down to building that
row with each of its three rules and keeping the best. This script checks it on the
samples of ``gap_real.py``: the heuristic with improvement against the best of the three
rules run one at a time. The rebuild across contours and the manifest are not exercised
by the row test; the ceiling of the flights (``gap_flights.py``) covers the whole
algorithm.

    PYTHONPATH=src python research/gap/gap_rules.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "batches"))

import gap  # noqa: E402
import gap_real  # noqa: E402
from uld_planner.models import PackingRules, ULDSlot  # noqa: E402
from uld_planner.packing import rebuild as v2  # noqa: E402

OUT = HERE / "reglas_en_una_fila.json"


def main() -> int:
    types, row = gap.box_types(), gap_real.row()
    same = total = 0
    evaluations = set()
    accepted = {}
    for n in gap_real.SIZES:
        for seed in range(gap_real.SEEDS):
            demand = gap.sample(n, seed)
            plan, report = v2.build_v2(types, dict(demand), PackingRules(), [ULDSlot("S1", row)])
            full = gap_real.measures(types, plan.ulds[0].count_by_type())
            best = None
            for rule in v2.DEFAULT_RULES:
                p, _ = v2.build_v2(types, dict(demand), PackingRules(), [ULDSlot("S1", row)], rule_set=(rule,), improve=False)
                m = gap_real.measures(types, p.ulds[0].count_by_type())
                if best is None or m["fbe"] > best["fbe"] + 1e-9:
                    best = m
            total += 1
            same += abs(full["fbe"] - best["fbe"]) < 1e-9 and abs(full["liters"] - best["liters"]) < 1e-6
            evaluations.add(report.evaluations)
            for mv in report.moves:
                key = f"{mv.neighborhood}:{mv.rule}"
                accepted[key] = accepted.get(key, 0) + 1
    out = {"samples": total, "improvement_equals_best_of_three_rules": same, "rules": [r.name for r in v2.DEFAULT_RULES],
           "evaluations_per_sample": sorted(evaluations), "accepted_rebuilds": accepted}
    OUT.write_text(json.dumps(out, indent=1), encoding="utf8")
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
