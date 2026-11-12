"""Stage one, version 0: greedy columns.

The simplest constructive rule that respects the essential constraints, meant as the
starting point that later versions are measured against:

1. Sort the box types: product priority first, then the largest volume.
2. Take the contours one at a time, in the order given.
3. The floor of a contour is split into rows across its length. Take the first box type
   in the order that still fits on the floor, in the first row with room for it (a new
   row otherwise), and start a column there.
4. Stack that same box until the contour, a weight limit or the stock stops it; then top
   the column up with the first type in the order that fits on it.
5. Repeat from 3 until no box fits on the floor, then move to the next contour.
6. Slide each finished load, as one block, toward the center of the base as far as the
   contour allows.

With a blueberry core (``PackingRules.berry_core``) the blueberry units go first, side
by side along the length in the middle of each contour, and steps 3 to 5 then fill the
floor left around them: a lane on each side, along the whole length, and a pocket at
each end of the core.

Every box rests fully on the floor or on a box at least as large, so the support rule
holds by construction. The center of gravity of the contour is not steered beyond
step 6; the validator reports it.

``order="arrival"`` is the same engine fed one box at a time in a random arrival order,
with no sorting: each box goes to the first contour and the first column where it fits.
It stands for building the contours as the cargo arrives.
"""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Sequence, Set, Tuple

from ..models import BLUEBERRY, BoxType, PackingRules, Placement, Plan, ULDLoad, ULDSlot, ULDType

EPS = 1e-6
FLOOR_STEP = 1.0  # cm; search step along the width where a beveled floor rejects a box

Orientation = Tuple[float, float, float]


def fits(u: ULDType, x: float, y: float, z: float, dx: float, dy: float, dz: float) -> bool:
    """A box at (x, y, z) with dimensions (dx, dy, dz) lies inside the contour."""
    if x < -EPS or y < -EPS or z < -EPS or x + dx > u.length + EPS or y + dy > u.width + EPS or z + dz > u.height + EPS:
        return False
    for h in u.halfspaces:
        worst = h.ax * (x + dx if h.ax > 0 else x) + h.ay * (y + dy if h.ay > 0 else y) + h.az * (z + dz if h.az > 0 else z)
        if worst > h.b + EPS:
            return False
    return y + dy <= u.band_width(z + dz) + EPS


@dataclass
class _Row:
    """A strip of the floor across the length of the contour, filled along the width."""

    x: float
    depth: float
    y: float  # next free position along the width


@dataclass
class _Zone:
    """A free rectangle of the floor, filled in rows across its length. A contour has
    one (its whole floor) unless a blueberry core splits the floor around it."""

    x0: float
    x1: float
    y0: float
    y1: float
    rows: List[_Row] = field(default_factory=list)

    @property
    def x_end(self) -> float:
        return self.rows[-1].x + self.rows[-1].depth if self.rows else self.x0


@dataclass
class _Column:
    id: int
    x: float
    y: float
    dx: float  # footprint of the box on top: the next box must fit inside it
    dy: float
    z: float = 0.0
    allow: float = math.inf  # weight the boxes below still accept on top
    top: Optional[str] = None


@dataclass
class _Contour:
    """A contour being built: its rows, its columns and what it already weighs."""

    load: ULDLoad
    cap: float
    zones: List[_Zone] = field(default_factory=list)
    columns: List[_Column] = field(default_factory=list)
    core: bool = False
    kg: float = 0.0
    product: Optional[str] = None
    next_column: int = 0
    nofit: Set[str] = field(default_factory=set)  # arrival order: types that found no place

    @classmethod
    def from_slot(cls, s: ULDSlot) -> "_Contour":
        load = ULDLoad(s.uld_id, s.uld_type, list(s.existing), s.closed, s.weight_cap, s.position)
        c = cls(load, s.weight_cap if s.weight_cap is not None else s.uld_type.payload_kg)
        u = s.uld_type
        # Boxes already built are kept; new rows start beyond them.
        c.zones = [_Zone(max((p.x + p.dx for p in s.existing), default=0.0), u.length, 0.0, u.width)]
        if s.existing:
            c.kg = sum(p.weight for p in s.existing)
            c.next_column = max(p.column for p in s.existing) + 1
            products = {p.product for p in s.existing}
            c.product = products.pop() if len(products) == 1 else None
        return c


class _Budget:
    """Limits shared by several contours: aircraft payload (gross, with the tare of the
    contours in use), volumetric capacity and row, zone and cumulative weight groups."""

    def __init__(self, payload_kg: Optional[float], volume_cm3: Optional[float], group_limits: Optional[list]):
        self.payload = payload_kg
        self.volume = volume_cm3
        self.groups = [(set(members), float(max_kg)) for members, max_kg in (group_limits or [])]
        self.contours: List[_Contour] = []
        self.cm3 = 0.0  # cargo volume in all contours

    @staticmethod
    def _gross(c: _Contour) -> float:
        return c.kg + c.load.uld_type.tare_kg if c.load.placements else 0.0

    def allows(self, c: _Contour, b: BoxType) -> bool:
        """One more box ``b`` in contour ``c`` keeps every weight and volume limit."""
        return self.takes(c, b.weight, b.volume)

    def takes(self, c: _Contour, kg: float, cm3: float) -> bool:
        """``kg`` and ``cm3`` more cargo in contour ``c`` keep every limit."""
        if c.kg + kg > c.cap + EPS:
            return False
        add = kg + (0.0 if c.load.placements else c.load.uld_type.tare_kg)
        if self.payload is not None and sum(self._gross(k) for k in self.contours) + add > self.payload + EPS:
            return False
        for members, max_kg in self.groups:
            if c.load.position in members:
                if sum(self._gross(k) for k in self.contours if k.load.position in members) + add > max_kg + EPS:
                    return False
        return self.volume is None or self.cm3 + cm3 <= self.volume + EPS


def _floor_y(u: ULDType, x: float, y: float, y_end: float, o: Orientation, rules: PackingRules) -> Optional[float]:
    """First position along the width, from ``y`` up to ``y_end``, where a box stands on
    the floor."""
    dx, dy, dz = o
    if rules.max_stack_height is not None and dz > rules.max_stack_height + EPS:
        return None
    while y + dy <= y_end + EPS:
        if fits(u, x, y, 0.0, dx, dy, dz):
            return y
        if not u.halfspaces:  # only a beveled floor can reject a box that the width takes
            return None
        y += FLOOR_STEP
    return None


def _open_column(c: _Contour, b: BoxType, rules: PackingRules) -> Optional[_Column]:
    """Start a column of ``b`` on the floor: in the first row with room for it, else in a
    new row, zone after zone. The longer side of the box goes along the length of the
    contour first."""
    u = c.load.uld_type
    orients = sorted(b.orientations(), key=lambda o: -o[0])
    for zone in c.zones:
        for row in zone.rows:
            for o in orients:
                if o[0] <= row.depth + EPS:
                    y = _floor_y(u, row.x, row.y, zone.y1, o, rules)
                    if y is not None:
                        row.y = y + o[1]
                        return _new_column(c, row.x, y, o)
        x = zone.x_end
        for o in orients:
            if x + o[0] <= zone.x1 + EPS:
                y = _floor_y(u, x, zone.y0, zone.y1, o, rules)
                if y is not None:
                    zone.rows.append(_Row(x, o[0], y + o[1]))
                    return _new_column(c, x, y, o)
    return None


def _new_column(c: _Contour, x: float, y: float, o: Orientation) -> _Column:
    col = _Column(c.next_column, x, y, o[0], o[1])
    c.next_column += 1
    c.columns.append(col)
    c.nofit.clear()
    return col


def _can_put(c: _Contour, col: _Column, b: BoxType, rules: PackingRules) -> Optional[Orientation]:
    """Orientation in which one more box ``b`` goes on top of the column, or None. The box
    must stay inside the footprint of the box below, so it is fully supported."""
    if b.weight > col.allow + EPS:
        return None
    u = c.load.uld_type
    for dx, dy, dz in b.orientations():
        if dx > col.dx + EPS or dy > col.dy + EPS:
            continue
        if rules.max_stack_height is not None and col.z + dz > rules.max_stack_height + EPS:
            continue
        if fits(u, col.x, col.y, col.z, dx, dy, dz):
            return dx, dy, dz
    return None


def _put(c: _Contour, col: _Column, b: BoxType, o: Orientation, budget: _Budget) -> None:
    dx, dy, dz = o
    if col.top is not None and col.top != b.id:
        # A different box on top starts its own column in the build instructions.
        col.id = c.next_column
        c.next_column += 1
    c.load.placements.append(
        Placement(b.id, col.x, col.y, col.z, dx, dy, dz, b.weight, b.product, col.id, len(c.load.placements))
    )
    col.z += dz
    col.dx, col.dy, col.top = dx, dy, b.id
    col.allow = min(col.allow - b.weight, math.inf if b.max_load_on_top is None else b.max_load_on_top)
    c.kg += b.weight
    budget.cm3 += b.volume
    c.product = b.product if c.product in (None, b.product) else "mixed"


def _admits(c: _Contour, b: BoxType, rules: PackingRules, budget: _Budget) -> bool:
    if c.load.closed:
        return False
    if rules.segregate and c.product not in (None, b.product):
        return False
    return budget.allows(c, b)


def _candidates(c: _Contour, lot: Dict[str, int], order: Sequence[BoxType], rules: PackingRules,
                budget: _Budget) -> Iterator[BoxType]:
    for b in order:
        if lot.get(b.id, 0) > 0 and _admits(c, b, rules, budget):
            yield b


def _fill(c: _Contour, lot: Dict[str, int], order: Sequence[BoxType], rules: PackingRules, budget: _Budget) -> int:
    """Steps 3 to 5 for one contour: column after column until nothing fits on the floor."""
    placed = 0
    while True:
        col = None
        for b in _candidates(c, lot, order, rules, budget):
            col = _open_column(c, b, rules)
            if col is not None:
                break
        if col is None:
            return placed
        current = b
        while True:
            # The same box while it fits, then the first in the order that fits on top.
            for cand in [current] + [k for k in order if k is not current]:
                if lot.get(cand.id, 0) <= 0 or not _admits(c, cand, rules, budget):
                    continue
                o = _can_put(c, col, cand, rules)
                if o is not None:
                    _put(c, col, cand, o, budget)
                    lot[cand.id] -= 1
                    placed += 1
                    current = cand
                    break
            else:
                break


def _place_one(c: _Contour, b: BoxType, rules: PackingRules, budget: _Budget) -> bool:
    """Arrival order: one box to the first column of the contour where it fits, else to a
    new column on the floor."""
    if b.id in c.nofit or not _admits(c, b, rules, budget):
        return False
    for col in c.columns:
        o = _can_put(c, col, b, rules)
        if o is not None:
            _put(c, col, b, o, budget)
            return True
    col = _open_column(c, b, rules)
    if col is None:
        c.nofit.add(b.id)
        return False
    _put(c, col, b, _can_put(c, col, b, rules), budget)
    return True


def _build_core(c: _Contour, lot: Dict[str, int], order: Sequence[BoxType], rules: PackingRules, budget: _Budget) -> int:
    """Blueberry core of one empty contour: the first units in the order, up to
    ``berry_core``, side by side along the length and centered on the base (moved toward
    the inboard edge where the contour asks for it), at least ``core_margin`` from the
    usable edges. One unit fewer is tried when the block does not fit. The floor around
    the core becomes four zones for the flowers."""
    u = c.load.uld_type
    if c.load.placements or c.load.closed:
        return 0
    units = [b for b in order for _ in range(lot.get(b.id, 0))][: rules.berry_core]
    while units:
        dims = [b.orientations()[0] for b in units]
        length, width = sum(d[0] for d in dims), max(d[1] for d in dims)
        x0, y0 = (u.length - length) / 2, (u.width - width) / 2
        xs = [x0 + sum(d[0] for d in dims[:i]) for i in range(len(dims))]
        ok = budget.takes(c, sum(b.weight for b in units), sum(b.volume for b in units))
        while ok and x0 >= rules.core_margin - EPS and y0 >= rules.core_margin - EPS:
            if all(fits(u, x, y0, 0.0, *d) for x, d in zip(xs, dims)):
                for b, x, d in zip(units, xs, dims):
                    _put(c, _new_column(c, x, y0, d), b, d, budget)
                    lot[b.id] -= 1
                c.core = True
                c.zones = [
                    _Zone(0.0, u.length, 0.0, y0),  # lane on the inboard side
                    _Zone(0.0, u.length, y0 + width, u.width),  # lane on the outboard side
                    _Zone(0.0, x0, y0, y0 + width),  # pocket in front of the core
                    _Zone(x0 + length, u.length, y0, y0 + width),  # pocket behind the core
                ]
                return len(units)
            y0 -= FLOOR_STEP
        units.pop()
    return 0


def _center(c: _Contour, fixed: int) -> None:
    """Step 6: move the whole load so that its center of gravity gets as close to the
    center of the base as the contour allows. Boxes received already built (the first
    ``fixed`` placements) pin the load in place, and so does a blueberry core, which
    keeps its margins."""
    ps = c.load.placements
    if not ps or fixed or c.core or c.load.closed:
        return
    u = c.load.uld_type
    for axis, size in (("x", u.length), ("y", u.width)):
        cg = c.load.center_of_gravity()[0 if axis == "x" else 1]
        want = size / 2 - cg

        def ok(shift: float) -> bool:
            sx, sy = (shift, 0.0) if axis == "x" else (0.0, shift)
            return all(fits(u, p.x + sx, p.y + sy, p.z, p.dx, p.dy, p.dz) for p in ps)

        if abs(want) < EPS:
            continue
        lo, hi = 0.0, 1.0  # share of the wanted shift; the admissible shifts form an interval from 0
        if ok(want):
            lo = 1.0
        else:
            for _ in range(20):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if ok(want * mid) else (lo, mid)
        for p in ps:
            setattr(p, axis, getattr(p, axis) + want * lo)


def _lots(types: Dict[str, BoxType], demand: Dict[str, int], rules: PackingRules, warnings: List[str]) -> List[Dict[str, int]]:
    """Boxes released to the builder in priority order: each lot is loaded before the next
    one is looked at. ``residual``: flowers, then blueberries. ``reserved``: blueberries
    up to the reserved weight, then flowers, then the remaining blueberries."""
    flowers = {t: int(q) for t, q in demand.items() if q > 0 and types[t].product != BLUEBERRY}
    berries = {t: int(q) for t, q in demand.items() if q > 0 and types[t].product == BLUEBERRY}
    if rules.berry_policy == "weighted":
        warnings.append("Blueberry policy 'weighted' is not implemented in version 0 of the heuristic; 'residual' was used.")
    if rules.berry_share_max is not None:
        warnings.append("The blueberry share limit is not implemented in version 0 of the heuristic and was ignored.")
    if rules.berry_policy != "reserved" or rules.berry_reserved_kg <= 0:
        return [lot for lot in (flowers, berries) if lot]
    first: Dict[str, int] = {}
    kg = rules.berry_reserved_kg
    for t in sorted(berries, key=lambda t: _sort_key(types[t])):
        n = min(berries[t], int((kg + EPS) // types[t].weight)) if types[t].weight > 0 else berries[t]
        if n > 0:
            first[t] = n
            berries[t] -= n
            kg -= n * types[t].weight
    return [lot for lot in (first, flowers, {t: q for t, q in berries.items() if q > 0}) if lot]


def _sort_key(b: BoxType):
    return (b.priority, -b.volume, b.id)


def build(
    types: Dict[str, BoxType],
    demand: Dict[str, int],
    rules: PackingRules,
    slots: List[ULDSlot],
    open_types: Sequence[ULDType] = (),
    max_ulds: Optional[int] = None,
    payload_kg: Optional[float] = None,
    volume_cm3: Optional[float] = None,
    group_limits: Optional[list] = None,
    order: str = "size",
    seed: int = 0,
) -> Plan:
    """Build the contours. ``slots`` are filled in the order given; when boxes remain and
    ``open_types`` is given, more contours of its first type are opened, up to
    ``max_ulds``. ``order`` is "size" (sorted, version 0) or "arrival" (random arrival
    order drawn with ``seed``, no sorting)."""
    if order not in ("size", "arrival"):
        raise ValueError("order must be 'size' or 'arrival'")
    t0 = time.perf_counter()
    warnings: List[str] = []
    budget = _Budget(payload_kg, volume_cm3, group_limits)
    contours = budget.contours
    contours.extend(_Contour.from_slot(s) for s in slots)
    received = {id(c): len(c.load.placements) for c in contours}
    budget.cm3 = sum(c.load.cargo_volume for c in contours)
    rule = "columns_v0" if order == "size" else "arrival_first_fit"
    rng = random.Random(seed)

    def open_contour() -> Optional[_Contour]:
        if not open_types or (max_ulds is not None and len(contours) >= max_ulds):
            return None
        c = _Contour.from_slot(ULDSlot(f"U{len(contours) + 1:02d}", open_types[0]))
        contours.append(c)
        return c

    lots = _lots(types, demand, rules, warnings)
    for lot in lots:
        ranked = sorted((types[t] for t in lot), key=_sort_key)
        if rules.berry_core > 0 and all(b.product == BLUEBERRY for b in ranked):
            # Blueberry units only travel as cores: what does not fit in one stays behind.
            for c in contours:
                if any(lot.values()):
                    _build_core(c, lot, ranked, rules, budget)
            continue
        if order == "size":
            for c in contours:
                _fill(c, lot, ranked, rules, budget)
            while any(lot.values()):
                c = open_contour()
                if c is None:
                    break
                if not _fill(c, lot, ranked, rules, budget):
                    contours.remove(c)  # nothing left fits even in an empty contour
                    break
        else:
            arrival = [t for t, q in lot.items() for _ in range(q)]
            rng.shuffle(arrival)
            for t in arrival:
                b = types[t]
                if any(_place_one(c, b, rules, budget) for c in contours):
                    lot[t] -= 1
                    continue
                c = open_contour()
                if c is None:
                    continue
                if _place_one(c, b, rules, budget):
                    lot[t] -= 1
                else:
                    contours.remove(c)
    unplaced: Dict[str, int] = {}
    for lot in lots:
        for t, q in lot.items():
            if q > 0:
                unplaced[t] = unplaced.get(t, 0) + q
    for c in contours:
        if c.load.placements:
            c.load.rule = rule
            _center(c, received.get(id(c), 0))
    return Plan([c.load for c in contours], unplaced, dict(types), rules, warnings, time.perf_counter() - t0)
