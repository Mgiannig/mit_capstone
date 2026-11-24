"""Exploratory simulator: stage one when the boxes arrive in an order nobody controls.

NOT part of the package. It was written on 19 November 2026 to compare placement rules
before changing ``uld_planner/packing/columns.py``. It reuses the package's contour,
box types, centering step and independent validator, and reads the calibration runs
exactly as ``scripts/d3_calibration.py`` does.

Model. A contour is a set of rows across its length, as in version 0; a row is as deep
as the first box that opened it. Each row is a profile across the width: a list of
segments, each a flat surface at one height that knows how long its support is. A box
always rests on one flat surface over its whole base (inside the footprint below). A rule (``Policy``) says which surfaces a box may take and which
one it prefers:

* ``v0``        the rule of version 0 in arrival order: first stack whose top is at least
                as wide as the box; the width beside a narrower box is lost.
* ``same``      a box only goes on a stack of its own footprint (or on the floor).
* ``split``     as v0, but the width beside a narrower box stays usable as a new stack.
* ``split_bf``  split, choosing a surface of exactly the box's footprint first.
* ``skyline``   split_bf, and neighbours at the same height become one surface again,
                so a wide box may rest on two narrower stacks (still fully supported).
* ``plan``      plan first, then build: the floor of every contour (rows and the base of
                each stack) is taken from an offline run of version 0 on the boxes of the
                manifest; a box that arrives goes to a stack reserved for its footprint,
                and only tops up other stacks once their own boxes are finished
                (``simulate_plan``).

Operating limits: ``K`` contours open at the same time (a contour that is closed is
never reopened) and a buffer of ``B`` boxes waiting on the floor of the warehouse.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

from uld_planner.config import load_ulds
from uld_planner.models import FLOWER, BoxType, PackingRules, Placement, ULDLoad, ULDSlot
from uld_planner.packing import columns as v0
from uld_planner.packing.validate import validate_uld
from uld_planner.service import build_contours

EPS = 1e-6
ROOT = Path(__file__).resolve().parents[3]
WORKBOOK = ROOT / "calibracion_vuelos_reales_v1_1.xlsx"
ULD = "PAG_MD767_ELITE"
POSITIONS = 22
NEW_ROW_PENALTY = 5.0  # cm of row depth a best fit rule gives up before it opens a new row


@dataclass(frozen=True)
class Policy:
    name: str
    narrow: bool = True   # a box may go on a surface wider than itself (above the floor)
    split: bool = False   # the width left beside it stays usable
    merge: bool = False   # neighbours at the same height are one surface
    best: bool = False    # choose by fit, not the first surface found


POLICIES = {
    "v0": Policy("v0"),
    "same": Policy("same", narrow=False),
    "split": Policy("split", split=True),
    "split_bf": Policy("split_bf", split=True, best=True),
    "skyline": Policy("skyline", split=True, merge=True, best=True),
}


class Seg:
    __slots__ = ("y0", "y1", "z", "lx", "dead", "fp")

    def __init__(self, y0, y1, z, lx, dead=False, fp=None):
        self.y0, self.y1, self.z, self.lx, self.dead = y0, y1, z, lx, dead
        self.fp = fp  # footprint this surface is reserved for (plan first rule), else None


class Row:
    __slots__ = ("x", "depth", "segs")

    def __init__(self, x, depth, width):
        self.x, self.depth, self.segs = x, depth, [Seg(0.0, width, 0.0, depth)]


class Contour:
    def __init__(self, uid: str, u, cap: float):
        self.id, self.u, self.cap = uid, u, cap
        self.rows: List[Row] = []
        self.x_end = 0.0
        self.P: List[Placement] = []
        self.kg = 0.0
        self.cm3 = 0.0
        self.nofit = set()
        self.closed = False
        self.lost_behind = 0.0

    def candidates(self, b: BoxType, pol: Policy, min_w: float):
        """Every place box ``b`` may take: (key, row index or None, segment index, (dx, dy))."""
        u = self.u
        dz = b.height
        orients = [(b.length, b.width)] + ([(b.width, b.length)] if abs(b.length - b.width) > EPS else [])
        orients.sort(key=lambda o: -o[0])  # the longer side along the length of the contour first
        out = []
        for oi, (dx, dy) in enumerate(orients):
            for ri, row in enumerate(self.rows):
                if dx > row.depth + EPS:
                    continue
                segs = row.segs
                for si, s in enumerate(segs):
                    if s.dead or dx > s.lx + EPS:
                        continue
                    free = s.y1 - s.y0
                    if free < dy - EPS:
                        continue
                    floor = s.z < EPS
                    xloss = s.lx - dx
                    flush = (not floor) and free - dy < EPS and xloss < EPS
                    if not floor and not flush and not pol.narrow:
                        continue
                    top = s.z + dz
                    if top > u.height + EPS or s.y0 + dy > u.band_width(top) + EPS:
                        continue
                    if pol.best:
                        level = (si > 0 and not segs[si - 1].dead and abs(segs[si - 1].z - top) < EPS) or (
                            free - dy < EPS and si + 1 < len(segs) and not segs[si + 1].dead and abs(segs[si + 1].z - top) < EPS)
                        sliver = (free - dy) > EPS and (free - dy) < min_w - EPS
                        key = (0 if flush else 1, round(xloss, 3), 0 if level else 1, 1 if sliver else 0, s.z, ri, s.y0, oi)
                    else:
                        key = (1 if floor else 0, ri, si, oi)  # v0: the stacks first, then the floor
                    out.append((key, ri, si, (dx, dy)))
            if self.x_end + dx <= u.length + EPS and dy <= u.band_width(dz) + EPS:
                key = (1, NEW_ROW_PENALTY, 1, 0, 0.0, len(self.rows), 0.0, oi) if pol.best else (2, len(self.rows), 0, oi)
                out.append((key, None, 0, (dx, dy)))
        return out

    def put(self, b: BoxType, ri: Optional[int], si: int, o: Tuple[float, float], pol: Policy):
        u = self.u
        dx, dy = o
        dz = b.height
        if ri is None:
            self.rows.append(Row(self.x_end, dx, u.width))
            self.x_end += dx
            ri, si = len(self.rows) - 1, 0
        row = self.rows[ri]
        s = row.segs[si]
        self.P.append(Placement(b.id, row.x, s.y0, s.z, dx, dy, dz, b.weight, b.product, 0, len(self.P)))
        if s.lx - dx > EPS:
            # Diagnosis only: the strip behind a box shorter than its support is lost up to the contour.
            top = max((z_to for z_to, bw in u.bands if s.y0 + dy <= bw + EPS), default=u.height)
            self.lost_behind += (s.lx - dx) * dy * max(0.0, top - s.z)
        new = [Seg(s.y0, s.y0 + dy, s.z + dz, dx, fp=s.fp if s.fp == (dx, dy) else None)]
        if s.y1 - s.y0 - dy > EPS:
            # Beside the box: free floor, a usable stack (split) or lost width (v0).
            new.append(Seg(s.y0 + dy, s.y1, s.z, s.lx, dead=(s.z > EPS and not pol.split)))
        row.segs[si:si + 1] = new
        if pol.merge:
            segs, i = row.segs, 0
            while i + 1 < len(segs):
                a, c = segs[i], segs[i + 1]
                if not a.dead and not c.dead and abs(a.z - c.z) < EPS and abs(a.lx - c.lx) < EPS:
                    a.y1 = c.y1
                    del segs[i + 1]
                else:
                    i += 1
        self.kg += b.weight
        self.cm3 += b.volume
        self.nofit.clear()

    def load(self) -> ULDLoad:
        return ULDLoad(self.id, self.u, list(self.P), False, self.cap)


def arrival_order(types: Dict[str, BoxType], demand: Dict[str, int], model: str, rng: random.Random) -> List[str]:
    boxes = [t for t, q in demand.items() for _ in range(q)]
    if model == "random":
        rng.shuffle(boxes)
    elif model == "small_first":  # ascending volume: the worst case for rules built on stacks
        rng.shuffle(boxes)
        boxes.sort(key=lambda t: types[t].volume)
    elif model == "p70_small":  # advisors, 22 October: small boxes first with probability 0.7
        cut = sorted(types[t].volume for t in boxes)[len(boxes) // 2]
        small = [t for t in boxes if types[t].volume < cut]
        large = [t for t in boxes if types[t].volume >= cut]
        rng.shuffle(small); rng.shuffle(large)
        boxes = []
        while small or large:
            pool = small if (small and (not large or rng.random() < 0.7)) else large
            boxes.append(pool.pop())
    elif model == "trucks":  # synthetic: 30 truckloads, each dominated by one or two box types
        n = 30
        ids = sorted(demand)
        w = [[rng.gammavariate(0.5, 1.0) + 1e-9 for _ in range(n)] for _ in ids]
        loads: List[List[str]] = [[] for _ in range(n)]
        for t, wt in zip(ids, w):
            tot = sum(wt)
            for _ in range(demand[t]):
                r, acc = rng.random() * tot, 0.0
                for k in range(n):
                    acc += wt[k]
                    if r <= acc:
                        loads[k].append(t)
                        break
        rng.shuffle(loads)
        boxes = []
        for l in loads:
            rng.shuffle(l)
            boxes.extend(l)
    else:
        raise ValueError(model)
    return boxes


def simulate(types: Dict[str, BoxType], demand: Dict[str, int], uld, payload: float, pol: Policy,
             model: str = "random", seed: int = 0, K: Optional[int] = None, B: int = 0, n_slots: int = POSITIONS):
    rng = random.Random(seed)
    stream = arrival_order(types, demand, model, rng)
    min_w = min(min(b.width, b.length) for b in types.values())
    contours: List[Contour] = []
    open_: List[Contour] = []
    total_kg = 0.0
    unplaced: Dict[str, int] = {}
    peak_open = 0

    def best_place(tid: str):
        b = types[tid]
        if total_kg + b.weight > payload + EPS:
            return None
        found = None
        for ci, c in enumerate(open_):
            if tid in c.nofit or c.kg + b.weight > c.cap + EPS:
                continue
            cands = c.candidates(b, pol, min_w)
            if not cands:
                c.nofit.add(tid)
                continue
            key, ri, si, o = min(cands, key=lambda c: c[0])
            if not pol.best:
                return (key, ci, ri, si, o)  # first fit: the first contour that takes the box
            # Best fit: an exact fit anywhere beats a loose fit in an earlier contour.
            full = (key[0], key[1], ci) + key[2:]
            if found is None or full < found[0]:
                found = (full, ci, ri, si, o)
        return found

    def open_new() -> Optional[Contour]:
        if len(contours) >= n_slots:
            return None
        if K is not None and len(open_) >= K:
            fullest = max(open_, key=lambda c: c.cm3)
            fullest.closed = True
            open_.remove(fullest)
        c = Contour(f"PAG{len(contours) + 1:02d}", uld, uld.payload_kg)
        contours.append(c)
        open_.append(c)
        return c

    def place(tid: str) -> bool:
        nonlocal total_kg, peak_open
        b = types[tid]
        got = best_place(tid)
        if got is None:
            if total_kg + b.weight > payload + EPS or open_new() is None:
                return False
            got = best_place(tid)
            if got is None:
                return False
        _, ci, ri, si, o = got
        open_[ci].put(b, ri, si, o, pol)
        total_kg += b.weight
        peak_open = max(peak_open, sum(1 for c in open_ if c.P))
        return True

    buffer: List[str] = []

    def drain(limit: int):
        """Place boxes from the buffer until it holds ``limit`` boxes: the box with the best
        fit goes first; if nothing fits, the oldest box that forces a new contour, or is left."""
        while len(buffer) > limit:
            pick = None
            if pol.best:
                for tid in sorted(set(buffer), key=lambda t: -types[t].volume):
                    got = best_place(tid)
                    if got is not None and (pick is None or got[0] < pick[0]):
                        pick = (got[0], tid)
            tid = pick[1] if pick else buffer[0]
            buffer.remove(tid)
            if not place(tid):
                unplaced[tid] = unplaced.get(tid, 0) + 1

    for tid in stream:
        buffer.append(tid)
        drain(B)
    drain(0)
    return contours, unplaced, peak_open


def finish(contours: List[Contour], rules: PackingRules):
    """Centering step of version 0 and the independent validator of the package."""
    loads, bad, bad_cg = [], 0, 0
    for c in contours:
        if not c.P:
            continue
        load = c.load()
        shell = v0._Contour(load, c.cap)
        v0._center(shell, 0)
        errs = validate_uld(load, rules, c.cap)
        if any("center of gravity" not in e for e in errs):
            bad += 1
        if any("center of gravity" in e for e in errs):
            bad_cg += 1
        loads.append(load)
    return loads, bad, bad_cg


def sheet(path: Path, name: str, first_header: str) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name=name, header=None)
    i = raw.index[raw[0] == first_header][0]
    d = raw.iloc[i + 1:].copy()
    d.columns = raw.iloc[i].tolist()
    return d[d[first_header].notna()].reset_index(drop=True)


def load_runs(workbook: Path = WORKBOOK):
    """The calibration runs (C1_R1 ... C4_R2): types, demand, payload, and the volume of the
    22 contours used as the denominator in Delivery 3."""
    fbe = sheet(workbook, "Catalogo", "Tipo").set_index("Tipo")["Factor FE"].to_dict()
    par = sheet(workbook, "Parametros", "Parámetro").set_index("Parámetro")["Valor"]
    vol = float(par["Volumen geométrico 22 PAG"])
    d = sheet(workbook, "Demanda_calibracion", "Corrida")
    d = d[d["Cantidad"] > 0]
    runs = {}
    for rid, rows in d.groupby("Corrida", sort=False):
        types, demand, real = {}, {}, set()
        for r in rows.itertuples(index=False):
            item, cls, qty = str(r[2]), str(r[3]), int(r[5])
            extra = cls != "FLOR_REAL"
            tid = item + ("_X" if extra else "")
            letter = item.split("_")[-1]
            types[tid] = BoxType(id=tid, product=FLOWER, priority=1 if extra else 0, fbe=float(fbe[letter]),
                                 orientation="upright", name=letter, length=float(r[7]), width=float(r[8]),
                                 height=float(r[9]), weight=float(r[10]))
            demand[tid] = qty
            if not extra:
                real.add(tid)
        runs[str(rid)] = dict(types=types, demand=demand, real=real,
                              payload=float(rows["Payload disponible 22 PAG (kg)"].iloc[0]), volume_m3=vol)
    return runs


def the_uld():
    return replace(load_ulds()[ULD], tare_kg=0.0)


def measure(run: dict, contours: List[Contour], unplaced: Dict[str, int], peak_open: int, validate: bool = True) -> dict:
    types, demand, real = run["types"], run["demand"], run["real"]
    cm3 = sum(c.cm3 for c in contours)
    real_dem = sum(q for t, q in demand.items() if t in real)
    real_left = sum(q for t, q in unplaced.items() if t in real)
    used = [c for c in contours if c.P]
    out = {
        "volume_share": cm3 / 1e6 / run["volume_m3"],
        "real_loaded_share": 1 - real_left / real_dem,
        "boxes_left": sum(unplaced.values()),
        "contours_used": len(used),
        "peak_open": peak_open,
        "gross_kg": sum(c.kg for c in contours),
    }
    if validate:
        _, bad, bad_cg = finish(contours, PackingRules())
        out["contours_invalid"] = bad
        out["contours_cg_out"] = bad_cg
    return out


def reference_sorted(run: dict) -> dict:
    """Version 0 with the boxes sorted by size (the Delivery 3 rule), from the package."""
    uld = the_uld()
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]
    plan = build_contours(run["types"], run["demand"], PackingRules(), slots, [], None, run["payload"], None, None, order="size")
    loaded = plan.loaded_counts()
    cm3 = sum(run["types"][t].volume * q for t, q in loaded.items())
    real_dem = sum(q for t, q in run["demand"].items() if t in run["real"])
    real_load = sum(q for t, q in loaded.items() if t in run["real"])
    return {"volume_share": cm3 / 1e6 / run["volume_m3"], "real_loaded_share": real_load / real_dem,
            "contours_used": sum(1 for u in plan.ulds if u.placements)}


def package_arrival(run: dict, seed: int) -> dict:
    """Version 0 in arrival order as the package runs it (the Delivery 3 figure)."""
    uld = the_uld()
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]
    plan = build_contours(run["types"], run["demand"], PackingRules(), slots, [], None, run["payload"], None, None, order="arrival", seed=seed)
    loaded = plan.loaded_counts()
    cm3 = sum(run["types"][t].volume * q for t, q in loaded.items())
    real_dem = sum(q for t, q in run["demand"].items() if t in run["real"])
    real_load = sum(q for t, q in loaded.items() if t in run["real"])
    return {"volume_share": cm3 / 1e6 / run["volume_m3"], "real_loaded_share": real_load / real_dem}


def real_dimension_run(n_fill: float = 1.05, seed: int = 0, families: Optional[int] = None) -> dict:
    """Stress test with the boxes whose real dimensions are known: the 35 aliases of the
    sponsor's records that carry their measures in the name (32.4% of the boxes shipped),
    drawn in proportion to the boxes shipped until the pool holds ``n_fill`` times the
    volume of the 22 contours. Weights do not bind here (no payload limit): the test is
    about geometry only."""
    cat = pd.read_csv(ROOT / "uld_planner" / "outputs" / "box_catalog.csv")
    cat = cat[cat["L"].notna()].copy()
    cat = cat.groupby(["L", "W", "H"], as_index=False)["boxes"].sum().sort_values("boxes", ascending=False).reset_index(drop=True)
    if families is not None:
        # Only the ``families`` bases (length by width) that ship the most volume: a flight
        # that carries fewer kinds of box. The pool keeps the same total volume.
        cat["base"] = list(zip(cat[["L", "W"]].max(axis=1), cat[["L", "W"]].min(axis=1)))
        vol = (cat["L"] * cat["W"] * cat["H"] * cat["boxes"]).groupby(cat["base"]).sum().sort_values(ascending=False)
        cat = cat[cat["base"].isin(list(vol.index[:families]))].drop(columns="base").reset_index(drop=True)
    uld = the_uld()
    target = n_fill * POSITIONS * uld.usable_volume()
    mean_vol = float((cat["L"] * cat["W"] * cat["H"] * cat["boxes"]).sum() / cat["boxes"].sum())
    n = int(round(target / mean_vol))
    rng = random.Random(seed)
    draws = rng.choices(range(len(cat)), weights=cat["boxes"].tolist(), k=n)
    types, demand = {}, {}
    for i in draws:
        r = cat.iloc[i]
        tid = f"B{int(r.L * 10)}x{int(r.W * 10)}x{int(r.H * 10)}"
        if tid not in types:
            vol = float(r.L * r.W * r.H)
            types[tid] = BoxType(id=tid, product=FLOWER, priority=0, fbe=1.0, orientation="upright", name=tid,
                                 length=float(max(r.L, r.W)), width=float(min(r.L, r.W)), height=float(r.H),
                                 weight=vol * 137.4e-6)
        demand[tid] = demand.get(tid, 0) + 1
    return dict(types=types, demand=demand, real=set(types), payload=math.inf,
                volume_m3=POSITIONS * uld.usable_volume() / 1e6)


# ---------------------------------------------------------------------------------------
# Plan first, then build in arrival order
# ---------------------------------------------------------------------------------------

def family(dx: float, dy: float) -> Tuple[float, float]:
    return (max(dx, dy), min(dx, dy))


def blueprint(run: dict):
    """Floor plan of the 22 contours from version 0 with the boxes sorted (the package, the
    rule of Delivery 3) on the boxes of the manifest: for every contour its rows and the
    base of every stack, and the number of boxes of each footprint the plan loads."""
    uld = the_uld()
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]
    payload = None if run["payload"] == math.inf else run["payload"]
    plan = build_contours(run["types"], run["demand"], PackingRules(), slots, [], None, payload, None, None, order="size")
    planned: Dict[Tuple[float, float], int] = {}
    specs = []
    for u in plan.ulds:
        floor = [p for p in u.placements if p.z < EPS]
        for p in u.placements:
            f = family(p.dx, p.dy)
            planned[f] = planned.get(f, 0) + 1
        if not floor:
            continue
        x0, y0 = min(p.x for p in floor), min(p.y for p in floor)  # undo the centering step
        rows: Dict[float, list] = {}
        for p in floor:
            rows.setdefault(round(p.x - x0, 3), []).append((round(p.y - y0, 3), p.dx, p.dy))
        specs.append([(max(b[1] for b in bases), sorted(bases)) for _, bases in sorted(rows.items())])
    return specs, planned


def contour_from_spec(uid: str, u, cap: float, spec) -> Contour:
    c = Contour(uid, u, cap)
    for depth, bases in spec:
        row = Row(c.x_end, depth, u.width)
        segs, y = [], 0.0
        for by, dx, dy in bases:
            if by - y > EPS:
                segs.append(Seg(y, by, 0.0, depth))
            segs.append(Seg(by, by + dy, 0.0, dx, fp=(dx, dy)))
            y = by + dy
        if u.width - y > EPS:
            segs.append(Seg(y, u.width, 0.0, depth))
        row.segs = segs
        c.rows.append(row)
        c.x_end += depth
    return c


def simulate_plan(run: dict, uld, model: str = "random", seed: int = 0, K: Optional[int] = None, B: int = 0,
                  specs=None, planned=None):
    """Arrival order with the floor planned in advance. ``K`` contours open at once; the
    contour opened next is the first one of the plan with a stack for the box that needs it."""
    types, demand, payload = run["types"], run["demand"], run["payload"]
    if specs is None:
        specs, planned = blueprint(run)
    rng = random.Random(seed)
    stream = arrival_order(types, demand, model, rng)
    min_w = min(min(b.width, b.length) for b in types.values())
    min_h: Dict[Tuple[float, float], float] = {}
    for b in types.values():
        f = family(b.length, b.width)
        min_h[f] = min(min_h.get(f, math.inf), b.height)
    left = dict(planned)  # boxes of each footprint the plan still expects
    pol = POLICIES["split_bf"]
    todo = list(range(len(specs)))  # contours of the plan not opened yet
    contours: List[Contour] = []
    open_: List[Contour] = []
    unplaced: Dict[str, int] = {}
    state = {"kg": 0.0, "peak": 0}

    def released(c: Contour, s: Seg) -> bool:
        """A reserved surface takes other boxes once its own footprint is finished."""
        if s.fp is None:
            return True
        f = family(*s.fp)
        if left.get(f, 0) <= 0:
            return True
        top = s.z + min_h[f]
        return top > c.u.height + EPS or s.y0 + s.fp[1] > c.u.band_width(top) + EPS

    def best_place(tid: str):
        b = types[tid]
        if state["kg"] + b.weight > payload + EPS:
            return None
        dz = b.height
        found = None
        orients = [(b.length, b.width)] + ([(b.width, b.length)] if abs(b.length - b.width) > EPS else [])
        for ci, c in enumerate(open_):
            if c.kg + b.weight > c.cap + EPS:
                continue
            u = c.u
            for oi, (dx, dy) in enumerate(orients):
                for ri, row in enumerate(c.rows):
                    if dx > row.depth + EPS:
                        continue
                    segs = row.segs
                    for si, s in enumerate(segs):
                        if s.dead or dx > s.lx + EPS or s.y1 - s.y0 < dy - EPS:
                            continue
                        top = s.z + dz
                        if top > u.height + EPS or s.y0 + dy > u.band_width(top) + EPS:
                            continue
                        if s.fp == (dx, dy):
                            key = (0, ci, 0 if s.z > EPS else 1, ri, s.y0, oi, 0, 0)
                        elif released(c, s):
                            free = s.y1 - s.y0
                            flush = s.z > EPS and free - dy < EPS and s.lx - dx < EPS
                            sliver = (free - dy) > EPS and (free - dy) < min_w - EPS
                            key = (1, 0 if flush else 1, round(s.lx - dx, 3), ci, 1 if sliver else 0, s.z, ri, s.y0)
                        else:
                            continue
                        if found is None or key < found[0]:
                            found = (key, ci, ri, si, (dx, dy))
                if c.x_end + dx <= u.length + EPS and dy <= u.band_width(dz) + EPS:
                    key = (1, 1, NEW_ROW_PENALTY, ci, 0, 0.0, len(c.rows), 0.0)
                    if found is None or key < found[0]:
                        found = (key, ci, None, 0, (dx, dy))
        return found

    def serves(i: int, b: BoxType) -> bool:
        want = {(b.length, b.width), (b.width, b.length)}
        return any(base[1:] in want for _, bases in specs[i] for base in bases)

    def complete(c: Contour) -> bool:
        """Every stack the plan reserved in the contour is finished."""
        return all(released(c, s) for row in c.rows for s in row.segs if s.fp is not None and not s.dead)

    def decide(tid: str):
        """What to do with a box, from best to worst: 0 a stack of its own footprint is open;
        1 the contour of the plan with such a stack can be opened without spoiling another
        (there is room for one more, or a finished contour to close); 2 top up a finished
        surface; 3 close an unfinished contour to open the one it needs; 4 leave the box."""
        b = types[tid]
        got = best_place(tid)
        if got is not None and got[0][0] == 0:
            return 0, got, None
        pick = next((i for i in todo if serves(i, b)), None)
        if pick is not None and state["kg"] + b.weight <= payload + EPS:
            if K is None or len(open_) < K:
                return 1, None, (pick, None)
            done = [c for c in open_ if complete(c)]
            if done:
                return 1, None, (pick, max(done, key=lambda c: c.cm3))
            if got is not None:
                return 2, got, None
            return 3, None, (pick, max(open_, key=lambda c: c.cm3))
        return (2, got, None) if got is not None else (4, None, None)

    def execute(tid: str, tier: int, got, opening) -> bool:
        b = types[tid]
        if opening is not None:
            pick, close = opening
            if close is not None:
                open_.remove(close)
                if tier == 3:
                    state["forced"] += 1
            todo.remove(pick)
            c = contour_from_spec(f"PAG{pick + 1:02d}", uld, uld.payload_kg, specs[pick])
            contours.append(c)
            open_.append(c)
            got = best_place(tid)
        if got is None:
            return False
        key, ci, ri, si, o = got
        open_[ci].put(b, ri, si, o, pol)
        if key[0] == 0:
            f = family(*o)
            left[f] = left.get(f, 0) - 1
        state["kg"] += b.weight
        state["peak"] = max(state["peak"], len(open_))
        return True

    state["forced"] = 0
    buffer: List[str] = []

    def drain(limit: int):
        """Take from the buffer the box with the best decision; a box that would force an
        unfinished contour to close waits while the buffer has room."""
        while len(buffer) > limit:
            best = None
            for tid in sorted(set(buffer), key=lambda t: -types[t].volume):
                d = decide(tid)
                if best is None or d[0] < best[1][0]:
                    best = (tid, d)
                if d[0] == 0:
                    break
            tid, (tier, got, opening) = best
            buffer.remove(tid)
            if tier == 4 or not execute(tid, tier, got, opening):
                unplaced[tid] = unplaced.get(tid, 0) + 1

    for tid in stream:
        buffer.append(tid)
        drain(B)
    drain(0)
    return contours, unplaced, state["peak"]
