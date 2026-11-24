"""Prototype of the improved stage one heuristic (version 1 candidate), 19 November 2026.

NOT part of the package. One engine for the two uses the project needs:

* arrival order (nobody controls the build): the boxes come in an order we do not choose and
  a builder profile decides where each one goes, with ``K`` contours open at the same time;
* plan (if the build could be controlled): the same engine with the boxes in the order we
  choose (``order="size"``), every contour available.

What changes against version 0 (rows across the length, a row as deep as its first box):
the contour is a height map on a 1 cm grid. A box may stand anywhere, in either flat
orientation, as long as its whole base rests on one flat surface (the floor or box tops at
the same height) and it stays inside the stepped contour. No rows: a short box no longer
wastes the strip behind it, and the two orientations can be mixed on the same floor.

Builder profiles (``Profile``):
  careful  1) on top of a stack of its own footprint, lowest first; 2) on the floor, in a row
           that already exists or starting one at the inboard edge; 3) on a flat surface it
           fills edge to edge; 4) elsewhere on the floor; 5) on any flat surface.
  first    first place found from the back of the contour (lowest x, then y), no preference.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from uld_planner.models import BoxType, Placement, ULDLoad

MM = 10  # heights are kept in millimeters (integers)


@dataclass(frozen=True)
class Profile:
    name: str
    careful: bool = True
    ranks: Tuple[int, int, int, int, int, int] = (0, 1, 2, 3, 4, 5)  # flush, floor in row, plateau 2 edges, floor, plateau 1 edge, plateau
    level: bool = True  # among stacks of the same footprint take the lowest (False: the highest)
    score: str = "ranks"  # "ranks" (above) | "loss" (least width or length made useless, then lowest) | "zloss" (lowest, then least loss)


PROFILES = {"careful": Profile("careful"), "first": Profile("first", careful=False),
            "careful_tall": Profile("careful_tall", level=False),
            "loss": Profile("loss", score="loss"), "loss_tall": Profile("loss_tall", score="loss", level=False),
            "zloss": Profile("zloss", score="zloss"), "zloss_tall": Profile("zloss_tall", score="zloss", level=False)}


class HContour:
    def __init__(self, uid: str, u, cap: float, min_dz: int, min_side: int):
        self.id, self.u, self.cap = uid, u, cap
        self.X, self.Y = int(u.length), int(u.width)
        self.H = np.zeros((self.X + 1, self.Y + 1), dtype=np.int32)
        self.H[self.X, :] = -1  # sentinel beyond the edges
        self.H[:, self.Y] = -1
        self.ceil = [0] * (self.Y + 1)  # highest top (mm) of a box whose outer side is at y
        for w in range(self.Y + 1):
            ok = [z_to for z_to, bw in u.bands if w <= bw + 1e-9] if u.bands else [u.height]
            self.ceil[w] = int(round(max(ok) * MM)) if ok else 0
        self.cx: List[int] = [0]
        self.cy: List[int] = [0]
        self.cset = {(0, 0)}
        self.arr = None
        self.tops: Dict[Tuple[int, int], set] = {}
        self.spans = set()
        self.P: List[Placement] = []
        self.kg = 0.0
        self.cm3 = 0.0
        self.nofit = set()
        self.closed = False
        self.min_dz, self.min_side = min_dz, min_side

    def _corners(self):
        if self.arr is None:
            x = np.array(self.cx, dtype=np.int64)
            y = np.array(self.cy, dtype=np.int64)
            z = self.H[x, y]
            # A corner where not even the lowest box fits under the contour is dead for good.
            lim = np.array([self.ceil[min(self.Y, int(v) + self.min_side)] for v in y])
            keep = z + self.min_dz <= lim
            if not keep.all():
                x, y = x[keep], y[keep]
                self.cx, self.cy = x.tolist(), y.tolist()
                self.cset = set(zip(self.cx, self.cy))
            self.arr = (x, y)
        return self.arr

    def _flat(self, x: int, y: int, dx: int, dy: int) -> bool:
        r = self.H[x:x + dx, y:y + dy]
        return bool((r == r[0, 0]).all())

    def best(self, b, prof: Profile):
        """Best place for box ``b`` (ints: L, W, dz in mm): (key, x, y, dx, dy, z) or None."""
        H, X, Y, ceil = self.H, self.X, self.Y, self.ceil
        orients = [(b.L, b.W)] + ([(b.W, b.L)] if b.L != b.W else [])
        best = None
        if prof.careful:
            for dx, dy in orients:
                for (x, y) in list(self.tops.get((dx, dy), ())):
                    z = int(H[x, y])
                    if not self._flat(x, y, dx, dy):
                        self.tops[(dx, dy)].discard((x, y))
                        continue
                    if z + b.dz > ceil[y + dy]:
                        continue
                    key = (prof.ranks[0], z if prof.level else -z, x, y)
                    if best is None or key < best[0]:
                        best = (key, x, y, dx, dy, z)
            if best is not None:
                return best
        cx, cy = self._corners()
        if len(cx) == 0:
            return None
        z0 = H[cx, cy]
        empty = not self.P
        for oi, (dx, dy) in enumerate(orients):
            inb = (cx + dx <= X) & (cy + dy <= Y)
            if not inb.any():
                continue
            x, y, z = cx[inb], cy[inb], z0[inb]
            ok = (H[x + dx - 1, y] == z) & (H[x, y + dy - 1] == z) & (H[x + dx - 1, y + dy - 1] == z)
            ok &= z + b.dz <= np.array([ceil[v] for v in (y + dy).tolist()])
            for xi, yi, zi in zip(x[ok].tolist(), y[ok].tolist(), z[ok].tolist()):
                if not self._flat(xi, yi, dx, dy):
                    continue
                if not prof.careful:
                    key = (xi, yi, zi, oi)
                elif prof.score != "ranks":
                    # Strips narrower than the smallest box side left beside or behind the box are lost.
                    ms = self.min_side
                    gx = 0
                    while gx < ms and H[xi + dx + gx, yi] == zi:
                        gx += 1
                    gy = 0
                    while gy < ms and H[xi, yi + dy + gy] == zi:
                        gy += 1
                    loss = (gx * dy if gx < ms else 0) + (gy * dx if gy < ms else 0)
                    key = (1, loss, zi, xi, yi) if prof.score == "loss" else (1, zi, loss, xi, yi)
                elif zi == 0:
                    waste = 1.0 - (X // dx) * dx / X * ((Y // dy) * dy / Y)
                    inrow = yi == 0 or (xi, dx) in self.spans
                    key = (prof.ranks[1] if inrow else prof.ranks[3], xi, yi, round(waste, 3) if empty or yi == 0 else 0.0)
                else:
                    m = int(H[xi + dx, yi] != zi) + int(H[xi, yi + dy] != zi)
                    key = (prof.ranks[2] if m == 2 else prof.ranks[4] if m == 1 else prof.ranks[5], zi, xi, yi)
                if best is None or key < best[0]:
                    best = (key, xi, yi, dx, dy, zi)
        return best

    def put(self, t: BoxType, b, x: int, y: int, dx: int, dy: int, z: int):
        self.H[x:x + dx, y:y + dy] = z + b.dz
        self.P.append(Placement(t.id, float(x), float(y), z / MM, float(dx), float(dy), b.dz / MM, t.weight, t.product, 0, len(self.P)))
        for p in ((x + dx, y), (x, y + dy)):
            if p[0] < self.X and p[1] < self.Y and p not in self.cset:
                self.cset.add(p); self.cx.append(p[0]); self.cy.append(p[1])
        self.arr = None
        self.tops.setdefault((dx, dy), set()).add((x, y))
        if z == 0:
            self.spans.add((x, dx))
        self.kg += t.weight
        self.cm3 += t.volume
        self.nofit.clear()

    def load(self) -> ULDLoad:
        return ULDLoad(self.id, self.u, list(self.P), False, self.cap)


class _B:
    __slots__ = ("L", "W", "dz")

    def __init__(self, t: BoxType):
        self.L, self.W, self.dz = int(round(t.length)), int(round(t.width)), int(round(t.height * MM))


def size_order(types: Dict[str, BoxType], demand: Dict[str, int], key: str = "LWH") -> List[str]:
    """The order we would choose with control: mandatory boxes first, then by size."""
    def k(t):
        b = types[t]
        if key == "LWH":
            return (b.priority, -b.length, -b.width, -b.height)
        if key == "area":
            return (b.priority, -b.length * b.width, -b.length, -b.height)
        return (b.priority, -b.volume)
    return [t for t in sorted(demand, key=k) for _ in range(demand[t])]


def simulate_hm(run: dict, uld, stream: List[str], prof: Profile, K: Optional[int] = None, B: int = 0,
                n_slots: int = 22, first_contour: bool = False):
    """Place the boxes of ``stream`` in that order. ``K``: contours open at once (a closed
    contour is never reopened). ``B``: boxes that may wait. ``first_contour``: take the first
    open contour that has a place (plan mode) instead of the best place among all of them."""
    types, payload = run["types"], run["payload"]
    bx = {t: _B(b) for t, b in types.items()}
    min_dz = min(b.dz for b in bx.values())
    min_side = min(b.W for b in bx.values())
    contours: List[HContour] = []
    open_: List[HContour] = []
    unplaced: Dict[str, int] = {}
    total_kg = 0.0
    peak = 0

    def find(tid: str):
        t, b = types[tid], bx[tid]
        got = None
        for ci, c in enumerate(open_):
            if tid in c.nofit or c.kg + t.weight > c.cap + 1e-9:
                continue
            r = c.best(b, prof)
            if r is None:
                c.nofit.add(tid)
                continue
            if first_contour:
                return (r[0], ci) + r[1:]
            full = (r[0][0], ci) + tuple(r[0][1:]) if prof.careful else (ci,) + tuple(r[0])
            if got is None or full < got[0]:
                got = (full, ci) + r[1:]
        return got

    def open_new():
        if len(contours) >= n_slots:
            return None
        if K is not None and len(open_) >= K:
            fullest = max(open_, key=lambda c: c.cm3)
            fullest.closed = True
            open_.remove(fullest)
        c = HContour(f"PAG{len(contours) + 1:02d}", uld, uld.payload_kg, min_dz, min_side)
        contours.append(c)
        open_.append(c)
        return c

    def place(tid: str) -> bool:
        nonlocal total_kg, peak
        t = types[tid]
        if total_kg + t.weight > payload + 1e-9:
            return False
        got = find(tid)
        if got is None:
            if open_new() is None:
                return False
            got = find(tid)
            if got is None:
                return False
        _, ci, x, y, dx, dy, z = got
        open_[ci].put(t, bx[tid], x, y, dx, dy, z)
        total_kg += t.weight
        peak = max(peak, sum(1 for c in open_ if c.P))
        return True

    buffer: List[str] = []

    def drain(limit: int):
        while len(buffer) > limit:
            pick = None
            if prof.careful and limit > 0:
                for tid in dict.fromkeys(buffer):
                    got = find(tid)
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
    return contours, unplaced, peak
