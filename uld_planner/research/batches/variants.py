"""Design check around heuristic with improvement. It is not part of the proposal: it is an alternative that
was tried, kept out of ``packing/rebuild.py`` so that the module stays as documented.

``BestImprovement``: instead of accepting the first rebuild that improves the plan (first
improvement), every contour and rule of the neighborhood is tried and the best one is
accepted (best improvement). The VNS literature discusses both.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/variants.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Dict, Optional

from uld_planner.models import BoxType, PackingRules, Plan
from uld_planner.packing import rebuild as rb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402


class BestImprovement(rb.Planner):
    """Heuristic with improvement with best improvement: same rules, neighborhoods and acceptance."""

    def add_batch(self, demand: Dict[str, int], types: Optional[Dict[str, BoxType]] = None, final: bool = False) -> Plan:
        t0 = time.perf_counter()
        if types:
            self.types.update(types)
        self.batches += 1
        base = self.rule_set[0]
        assign = [base] * len(self.contours)
        best = self._evaluate(demand, assign, final)
        self.report.score_constructive.append(best.score)
        sweeps, improved = 0, self.improve and len(self.rule_set) > 1
        while improved and sweeps < self.max_sweeps:
            improved = False
            sweeps += 1
            for hood in self.neighborhoods:
                top = None
                assign += [base] * (len(best.contours) - len(assign))
                for i in range(len(best.contours)):
                    if not self._worth_trying(best, i):
                        continue
                    for rule in self.rule_set:
                        trial = assign[:i] + [rule] + (assign[i + 1:] if hood == "one" else [rule] * (len(assign) - i - 1))
                        if trial == assign:
                            continue
                        cand = self._evaluate(demand, trial, final)
                        self.report.evaluations += 1
                        if cand.score > best.score and (top is None or cand.score > top[0].score):
                            top = (cand, trial, i, rule)
                if top is not None:
                    cand, trial, i, rule = top
                    self.report.moves.append(rb.Move(self.batches, sweeps, best.contours[i].load.uld_id, rule.name, hood, best.score, cand.score))
                    assign, best, improved = trial, cand, True
                    break
        self.report.sweeps += sweeps
        self.report.score_final.append(best.score)
        for i, c in enumerate(best.contours):
            if i >= len(self.contours) or len(c.load.placements) > len(self.contours[i].load.placements):
                self.report.rules[c.load.uld_id] = (assign[i] if i < len(assign) else base).name
        self.contours = best.contours
        for lot in best.lots:
            for t, q in lot.items():
                if q > 0:
                    self.unplaced[t] = self.unplaced.get(t, 0) + q
        self.report.runtime_s += time.perf_counter() - t0
        return self.plan()


def check_best() -> dict:
    """First against best improvement with full information, runs R1 and R2."""
    out = {}
    for cid in R.FLIGHTS:
        types, demand, payload, xtypes, extra = R.flight(cid)
        for run, t, d in ((f"{cid}_R1", types, demand), (f"{cid}_R2", {**types, **xtypes}, {**demand, **extra})):
            row = {}
            for name, cls in (("first", rb.Planner), ("best", BestImprovement)):
                p = cls(t, PackingRules(), R.slots(), payload_kg=payload)
                t0 = time.perf_counter()
                plan = p.add_batch(dict(d), final=True)
                m = R.measure(plan, t, d)
                loaded = plan.loaded_counts()
                row[name] = {"contours": m["contours"], "cg_outside": m["cg_outside"], "volume_share": m["volume_share"],
                             "extra_loaded": sum(q for k, q in loaded.items() if k in extra), "moves": len(p.report.moves),
                             "evaluations": p.report.evaluations, "seconds": round(time.perf_counter() - t0, 1),
                             "score": [float(x) for x in p.report.score_final[-1]]}
            row["same_score"] = row["first"]["score"] == row["best"]["score"]
            out[run] = row
            print(run, {k: (v["contours"], v["extra_loaded"], v["cg_outside"], v["evaluations"], v["seconds"]) for k, v in row.items() if k != "same_score"},
                  "same" if row["same_score"] else "DIFFERENT", flush=True)
    return out


def main(argv=None) -> int:
    data = check_best()
    (HERE / "resultados_best.json").write_text(json.dumps(data, indent=1), encoding="utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
