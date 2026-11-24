"""Order scenarios with every box available (advisors' meeting of 19 November 2026).

NOT part of the package. Written on 21 November 2026 for the meetings of 23 to 25 November.

Assumption of this study (Gamez-Alban, 19 November): every box of the flight is available
before the build starts, so the order in which the boxes are loaded is ours to choose.
The question is which order to choose, and whether a fixed sorting rule is enough or the
algorithm should search for the order itself.

An *order* is a permutation of the box sizes of the flight (a size is length x width x
height; all the boxes of one size are loaded together). Two engines take the same order:

* ``v0``  the heuristic of Delivery 3 (``uld_planner/packing/columns.py``, greedy columns),
          with its sorting key replaced by the order under test. Nothing else changes.
* ``v1``  the height map prototype of 19 November (``research/heuristic_v1/hm.py``), plan
          mode: careful profile, first contour with a place, all 22 contours available.

``mode`` says how the optional boxes of R2 (the extra flower, priority 1) enter the order:
``prio`` = every mandatory box first, then the optional ones (both blocks in the order
under test); ``mix`` = one single order by size, the mandatory boxes of a size before its
optional ones.
"""
from __future__ import annotations

import time
from typing import Dict, List

import hm
import sim
from uld_planner.models import PackingRules, ULDSlot
from uld_planner.packing import columns as v0
from uld_planner.packing.validate import validate_uld
from uld_planner.service import build_contours

VOLUME_22_M3 = 298.397
RULES = PackingRules()


def size_of(tid: str) -> str:
    return tid[:-2] if tid.endswith("_X") else tid


def sizes(run: dict) -> List[str]:
    return sorted(run["real"])


def fixed_orders(run: dict) -> Dict[str, List[str]]:
    """The sorting rules under test. Ties are broken by the size id, so every order is
    reproducible."""
    T, S = run["types"], sizes(run)
    vol = lambda s: T[s].volume
    area = lambda s: T[s].length * T[s].width
    o: Dict[str, List[str]] = {}
    o["G_VOL"] = sorted(S, key=lambda s: (-vol(s), s))                                    # large first, by volume (Delivery 3)
    o["G_AREA"] = sorted(S, key=lambda s: (-area(s), -T[s].length, -T[s].height, s))      # large first, by base area
    o["G_LWH"] = sorted(S, key=lambda s: (-T[s].length, -T[s].width, -T[s].height, s))    # longest first, then widest, then tallest
    o["G_ALTO"] = sorted(S, key=lambda s: (-T[s].height, -area(s), s))                    # tallest first
    o["G_PESO"] = sorted(S, key=lambda s: (-T[s].weight, -vol(s), s))                     # heaviest first
    o["C_VOL"] = o["G_VOL"][::-1]                                                         # small first, by volume
    o["C_AREA"] = o["G_AREA"][::-1]                                                       # small first, by base area
    by = o["G_VOL"]
    n = len(by)
    a, b = round(n / 3), round(2 * n / 3)
    big, mid, small = by[:a], by[a:b], by[b:]
    o["M_G_C"] = mid + big + small                                                        # medium third first, then large, then small
    o["M_C_G"] = mid + small + big                                                        # medium third first, then small, then large
    c = (n - 1) / 2
    o["M_DIST"] = [by[i] for i in sorted(range(n), key=lambda i: (abs(i - c), i))]        # closest to the median size first, outward
    return o


def stream(run: dict, order: List[str], mode: str) -> List[str]:
    d = run["demand"]
    if mode == "mix":
        return [t for s in order for t in (s, s + "_X") for _ in range(d.get(t, 0))]
    return [s for s in order for _ in range(d.get(s, 0))] + [s + "_X" for s in order for _ in range(d.get(s + "_X", 0))]


def _metrics(run: dict, loaded: Dict[str, int], used: int, bad: int, bad_cg: int) -> dict:
    T, d, real = run["types"], run["demand"], run["real"]
    real_dem = sum(q for t, q in d.items() if t in real)
    real_load = sum(q for t, q in loaded.items() if t in real)
    boxes = sum(loaded.values())
    return {
        "volume_share": sum(T[t].volume * q for t, q in loaded.items()) / 1e6 / VOLUME_22_M3,
        "real_loaded_share": real_load / real_dem,
        "boxes_loaded": boxes,
        "boxes_left": sum(d.values()) - boxes,
        "real_left": real_dem - real_load,
        "fe_loaded": sum(T[t].fbe * q for t, q in loaded.items()),
        "gross_kg": sum(T[t].weight * q for t, q in loaded.items()),
        "contours_used": used,
        "contours_invalid": bad,
        "contours_cg_out": bad_cg,
    }


def evaluate(engine: str, run: dict, order: List[str], mode: str = "prio", keep: bool = False) -> dict:
    """Load the flight with ``order`` and measure it. Every run goes through the
    independent validator of the package (``packing/validate.py``)."""
    t0 = time.time()
    uld = sim.the_uld()
    if engine == "v1":
        cs, un, _ = hm.simulate_hm(run, uld, stream(run, order, mode), hm.PROFILES["careful"], first_contour=True)
        loads, bad, bad_cg = sim.finish(cs, RULES)
        loaded: Dict[str, int] = {}
        for l in loads:
            for t, q in l.count_by_type().items():
                loaded[t] = loaded.get(t, 0) + q
    elif engine == "v0":
        rank = {s: i for i, s in enumerate(order)}
        old = v0._sort_key
        if mode == "mix":
            v0._sort_key = lambda b: (rank[size_of(b.id)], b.priority, b.id)
        else:
            v0._sort_key = lambda b: (b.priority, rank[size_of(b.id)], b.id)
        try:
            slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(sim.POSITIONS)]
            plan = build_contours(run["types"], run["demand"], RULES, slots, [], None, run["payload"], None, None, order="size")
        finally:
            v0._sort_key = old
        loads = [u for u in plan.ulds if u.placements]
        loaded = plan.loaded_counts()
        bad = bad_cg = 0
        for u in loads:
            errs = validate_uld(u, RULES, u.weight_cap)
            bad += any("center of gravity" not in e for e in errs)
            bad_cg += any("center of gravity" in e for e in errs)
    else:
        raise ValueError(engine)
    m = _metrics(run, loaded, len(loads), bad, bad_cg)
    m["secs"] = round(time.time() - t0, 3)
    if keep:
        m["loads"] = loads
    return m


def objective(m: dict):
    """What a better order means, in this order: (1) more of the boxes that really flew are
    loaded, (2) more volume loaded, (3) fewer contours used, (4) fewer contours outside the
    center of gravity tolerance."""
    return (round(m["real_loaded_share"], 6), round(m["volume_share"], 6), -m["contours_used"], -m["contours_cg_out"])
