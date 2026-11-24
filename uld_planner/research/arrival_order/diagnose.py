"""Where version 0 loses the volume in arrival order: the space above a wider box that a
narrower box closed, as a share of the 22 contours."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

import sim

EPS = 1e-6


def allowed_height(u, y1: float) -> float:
    h = 0.0
    z_from = 0.0
    for z_to, bw in u.bands:
        if y1 <= bw + EPS:
            h = z_to
        z_from = z_to
    return h or u.height


def decompose(run: dict, seed: int) -> dict:
    uld = sim.the_uld()
    cs, un, _ = sim.simulate(run["types"], run["demand"], uld, run["payload"], sim.POLICIES["v0"], "random", seed)
    total = run["volume_m3"] * 1e6
    used = sum(c.cm3 for c in cs)
    lost = top = floor = 0.0
    behind = sum(c.lost_behind for c in cs)
    section = uld.usable_volume() / uld.length
    unopened = sum((uld.length - c.x_end) * section for c in cs)
    capped = stacks = 0
    for c in cs:
        for row in c.rows:
            for s in row.segs:
                room = max(0.0, allowed_height(uld, s.y1) - s.z) * (s.y1 - s.y0) * s.lx
                if s.dead:
                    lost += room
                    capped += 1
                elif s.z > EPS:
                    top += room
                    stacks += 1
                else:
                    floor += room
    return {"used": used / total, "lost_beside_narrower_box": lost / total, "left_above_stacks": top / total,
            "free_floor_in_rows": floor / total, "lost_behind_shorter_box": behind / total,
            "length_never_opened": unopened / total, "narrowing_events": capped, "stacks": stacks,
            "boxes_left": sum(un.values())}


if __name__ == "__main__":
    runs = sim.load_runs()
    out = {}
    for name in ("C1_R1", "C2_R1", "C3_R1", "C4_R1", "HET"):
        run = sim.real_dimension_run() if name == "HET" else runs[name]
        rows = [decompose(run, s) for s in range(10)]
        out[name] = {k: round(statistics.median(r[k] for r in rows), 4) for k in rows[0]}
        print(name, out[name])
    (Path(__file__).resolve().parent / "results" / "diagnosis_v0.json").write_text(json.dumps(out, indent=1), encoding="utf8")
