"""Stage one, version 2 (prototype): greedy columns plus destroy and rebuild.

Version 0 (``columns.py``) builds the contours once and never looks back. Version 2 keeps
that construction as its first phase and adds an improvement phase, as the advisors
asked on 23 November 2026: destroy, inside the algorithm, the assignment of a contour,
rebuild it with another rule, and keep the result only if the plan gets better.

* **Construction.** The contours are filled one at a time, in the order given, exactly
  as version 0 does. With one batch and the base rule in every contour the plan is the
  plan of version 0, box by box (a test checks it).
* **Rules.** A rule says how one contour is built: the order of the box types and
  whether a smaller box on a larger one leaves the rest of that surface open for more
  stacks (``split``). ``V0`` is the rule of version 0; ``SPLIT`` changes the placement
  and ``AREA`` changes the order as well.
* **Improvement.** Two neighborhoods, tried in this order. ``one``: for a contour and
  another rule, the boxes of this batch in that contour and in the contours after it go
  back to the stock (destroy); the contour is built again with the other rule and the
  contours after it with the rule each one already had (rebuild). ``tail``: the same,
  but the contours after it are rebuilt with the other rule too. A rebuilt plan replaces
  the best one only if it is better; otherwise the best one is kept. ``tail`` is tried
  only when a whole sweep of ``one`` accepts nothing, and the search stops when a sweep
  of both accepts nothing.
* **Better** is decided in this order: more product loaded, class by class in the order
  the classes are loaded; then fewer contours outside the center of gravity tolerance;
  then fewer contours in use; then less cargo in the last contour in use.
* **Batches.** ``Planner.add_batch`` plans one batch on top of what earlier batches
  left. Boxes of earlier batches are the initial state: they never move, and the
  improvement phase only destroys boxes of the batch being planned. New boxes may go on
  top of columns built by earlier batches, in rows with room, or in new rows.
* **Manifest.** The people who build the contours know from the manifest how many boxes
  of each type the flight brings, but not when they arrive. With ``manifest`` a rebuild is
  judged by the plan the flight would end with if everything that has not arrived came
  in one last batch and were built with the base rule. With one batch nothing is left to
  arrive and the plan is judged as it stands.

Nothing in ``columns.py`` is changed; this module reuses its geometry and bookkeeping.
Everything here is deterministic: the same input gives the same plan.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field, replace
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..models import BLUEBERRY, BoxType, PackingRules, Plan, ULDLoad, ULDSlot, ULDType
from . import columns as v0
from .columns import EPS, _Budget, _Column, _Contour, _Row, _Zone


@dataclass(frozen=True)
class Rule:
    """How one contour is built. ``order``: key that sorts the box types after product
    priority. ``split``: a box smaller than the surface it stands on leaves the rest of
    that surface as new columns, so several stacks can share a larger box. ``cap``: no
    stack above this height (cm), for a lower and wider load."""

    name: str
    order: str = "volume"
    split: bool = False
    cap: Optional[float] = None


V0 = Rule("V0")                                  # version 0: largest volume first, one stack per column
SPLIT = Rule("SPLIT", split=True)                # same order, side by side stacks on a larger box
AREA = Rule("AREA", order="area", split=True)    # largest base first, side by side stacks
DEFAULT_RULES: Tuple[Rule, ...] = (V0, SPLIT, AREA)
NEIGHBORHOODS: Tuple[str, ...] = ("one", "tail")

# Orders of the box types inside a product priority. "volume" is version 0 and "area" is the one
# kept. Tried and left out: "height" and "width" changed nothing; "stock" helped in two of eight runs.
ORDERS: Dict[str, Callable[[BoxType, Dict[str, int]], tuple]] = {
    "volume": lambda b, lot: (b.priority, -b.volume, b.id),
    "area": lambda b, lot: (b.priority, -b.length * b.width, -b.height, b.id),
    "height": lambda b, lot: (b.priority, -b.height, -b.volume, b.id),
    "width": lambda b, lot: (b.priority, -min(b.length, b.width), -b.volume, b.id),
    "stock": lambda b, lot: (b.priority, -lot.get(b.id, 0) * b.volume, -b.volume, b.id),
}


@dataclass
class Move:
    """One accepted rebuild."""

    batch: int
    sweep: int
    contour: str
    rule: str
    neighborhood: str
    before: tuple
    after: tuple


@dataclass
class Report:
    """What the improvement phase did, batch by batch."""

    moves: List[Move] = field(default_factory=list)
    evaluations: int = 0
    sweeps: int = 0
    rules: Dict[str, str] = field(default_factory=dict)  # contour -> rule of the last batch that put boxes in it
    score_constructive: List[tuple] = field(default_factory=list)  # one per batch
    score_final: List[tuple] = field(default_factory=list)
    runtime_s: float = 0.0

    def rule_shares(self) -> Dict[str, float]:
        """Share of the contours built with each rule."""
        out: Dict[str, float] = {}
        for r in self.rules.values():
            out[r] = out.get(r, 0.0) + 1.0 / len(self.rules)
        return out

    def accepted(self) -> Dict[Tuple[str, str], int]:
        """Accepted rebuilds by (neighborhood, rule)."""
        out: Dict[Tuple[str, str], int] = {}
        for m in self.moves:
            out[(m.neighborhood, m.rule)] = out.get((m.neighborhood, m.rule), 0) + 1
        return out


@dataclass
class _Solution:
    contours: List[_Contour]
    lots: List[Dict[str, int]]
    loaded: Dict[Tuple[int, int], float]
    warnings: List[str]
    score: tuple = ()


def _clone(c: _Contour) -> _Contour:
    """Copy of a contour being built. The boxes already in it are shared, not copied:
    boxes of earlier batches are never modified."""
    load = ULDLoad(c.load.uld_id, c.load.uld_type, list(c.load.placements), c.load.closed, c.load.weight_cap,
                   c.load.position, c.load.rule)
    zones = [_Zone(z.x0, z.x1, z.y0, z.y1, [_Row(r.x, r.depth, r.y) for r in z.rows]) for z in c.zones]
    return _Contour(load, c.cap, zones, [replace(col) for col in c.columns], c.core, c.kg, c.product, c.next_column, set(c.nofit))


def _put(c: _Contour, col: _Column, b: BoxType, o: v0.Orientation, budget: _Budget, split: bool) -> List[_Column]:
    """Put one box on a column. With ``split``, the part of the surface the box leaves
    free becomes new columns at the same height: a strip beside the box along the whole
    surface and a strip behind it. Boxes placed there rest fully on the box below.
    Columns whose boxes limit the weight on top are not split, because the limit would
    have to be shared between the stacks."""
    new: List[_Column] = []
    if split and col.top is not None and math.isinf(col.allow):
        beside, behind = col.dy - o[1], col.dx - o[0]
        if beside > EPS:
            new.append(_Column(c.next_column, col.x, col.y + o[1], col.dx, beside, col.z, col.allow, col.top))
            c.next_column += 1
        if behind > EPS:
            new.append(_Column(c.next_column, col.x + o[0], col.y, behind, o[1], col.z, col.allow, col.top))
            c.next_column += 1
        c.columns.extend(new)
    v0._put(c, col, b, o, budget)
    return new


def _fill(c: _Contour, lot: Dict[str, int], order: Sequence[BoxType], rule: Rule, rules: PackingRules, budget: _Budget,
          revisit: Sequence[_Column] = ()) -> int:
    """Build one contour with one rule: first the columns of earlier batches that still
    take boxes (``revisit``), then column after column on the floor until nothing fits.
    With ``V0`` and nothing to revisit this is ``columns._fill``, step by step."""
    placed = 0
    by_id = {b.id: b for b in order}
    if rule.cap is not None:
        rules = replace(rules, max_stack_height=min(rule.cap, rules.max_stack_height or math.inf))

    def stack(col: _Column) -> List[_Column]:
        # The box on top while one more of it fits, then the first in the order that fits.
        nonlocal placed
        made: List[_Column] = []
        current = by_id.get(col.top)
        while True:
            for cand in ([current] if current is not None else []) + [k for k in order if k is not current]:
                if lot.get(cand.id, 0) <= 0 or not v0._admits(c, cand, rules, budget):
                    continue
                o = v0._can_put(c, col, cand, rules)
                if o is not None:
                    made += _put(c, col, cand, o, budget, rule.split)
                    lot[cand.id] -= 1
                    placed += 1
                    current = cand
                    break
            else:
                return made

    queue: List[_Column] = list(revisit)
    while True:
        while queue:
            queue.extend(stack(queue.pop(0)))
        col = None
        for b in v0._candidates(c, lot, order, rules, budget):
            col = v0._open_column(c, b, rules)
            if col is not None:
                break
        if col is None:
            return placed
        # One box of the first type that fits on the floor starts the column.
        _put(c, col, b, v0._can_put(c, col, b, rules), budget, False)
        lot[b.id] -= 1
        placed += 1
        queue.append(col)


def _shift(c: _Contour, before: Tuple[float, float]) -> None:
    """Move the rows and columns of a contour by the same amount its load was moved, so
    that a later batch keeps building on the right coordinates."""
    if not c.load.placements:
        return
    sx, sy = c.load.placements[0].x - before[0], c.load.placements[0].y - before[1]
    for z in c.zones:
        for r in z.rows:
            r.x += sx
            r.y += sy
    for col in c.columns:
        col.x += sx
        col.y += sy


def _cg_outside(load: ULDLoad, rules: PackingRules) -> bool:
    """The center of gravity test of the validator (``validate.py``), on its own."""
    u = load.uld_type
    cx, cy, _ = load.center_of_gravity()
    return abs(cx - u.length / 2) > rules.cg_tolerance_x * u.length + 1e-6 or abs(cy - u.width / 2) > rules.cg_tolerance_y * u.width + 1e-6


class Planner:
    """Builds the contours of one flight, batch after batch. One call to ``add_batch``
    with ``final=True`` is the full information case."""

    def __init__(self, types: Dict[str, BoxType], rules: PackingRules, slots: List[ULDSlot],
                 open_types: Sequence[ULDType] = (), max_ulds: Optional[int] = None, payload_kg: Optional[float] = None,
                 volume_cm3: Optional[float] = None, group_limits: Optional[list] = None,
                 rule_set: Sequence[Rule] = DEFAULT_RULES, improve: bool = True,
                 neighborhoods: Sequence[str] = NEIGHBORHOODS, max_sweeps: int = 50,
                 manifest: Optional[Dict[str, int]] = None):
        if not rule_set:
            raise ValueError("rule_set needs at least the rule used for the construction")
        if any(h not in NEIGHBORHOODS for h in neighborhoods):
            raise ValueError("neighborhoods are 'one' and 'tail'")
        self.types = dict(types)
        self.rules = rules
        self.open_types = list(open_types)
        self.max_ulds = max_ulds
        self.limits = (payload_kg, volume_cm3, group_limits)
        self.rule_set = tuple(rule_set)
        self.improve = improve
        self.neighborhoods = tuple(neighborhoods)
        self.max_sweeps = max_sweeps
        self.contours: List[_Contour] = [_Contour.from_slot(s) for s in slots]  # the state between batches
        self.unplaced: Dict[str, int] = {}
        self.warnings: List[str] = []
        self.report = Report()
        self.batches = 0
        # Boxes of the manifest that have not arrived yet (None: no manifest, each batch is judged as it stands).
        self.pending: Optional[Dict[str, int]] = dict(manifest) if manifest is not None else None

    # ----- construction: the contours in order, each with its rule -------------------
    def _construct(self, demand: Dict[str, int], assign: Sequence[Rule], final: bool) -> _Solution:
        """Build the batch on a copy of the state. Called again for every rebuild: the
        copy starts without the boxes of the batch, which is the destroy step, and the
        contours before the one whose rule changed come out the same, because they are
        built in the same order, with the same rules, from the same stock."""
        types, rules = self.types, self.rules
        warnings: List[str] = []
        budget = _Budget(*self.limits)
        contours = budget.contours
        contours.extend(_clone(c) for c in self.contours)
        budget.cm3 = sum(c.load.cargo_volume for c in contours)
        fixed = {id(c): len(c.load.placements) for c in contours}      # boxes of earlier batches
        built = {id(c): list(c.columns) for c in contours}             # columns of earlier batches
        full: Dict[int, bool] = {}
        base = self.rule_set[0]

        def rule_of(i: int) -> Rule:
            return assign[i] if i < len(assign) else base

        def ranked(lot: Dict[str, int], rule: Rule) -> List[BoxType]:
            return sorted((types[t] for t in lot), key=lambda b: ORDERS[rule.order](b, lot))

        def open_contour() -> Optional[_Contour]:
            if not self.open_types or (self.max_ulds is not None and len(contours) >= self.max_ulds):
                return None
            c = _Contour.from_slot(ULDSlot(f"U{len(contours) + 1:02d}", self.open_types[0]))
            contours.append(c)
            fixed[id(c)], built[id(c)] = 0, []
            return c

        lots = v0._lots(types, demand, rules, warnings)
        start = [dict(lot) for lot in lots]
        for lot in lots:
            berry = all(types[t].product == BLUEBERRY for t in lot)
            if rules.berry_core > 0 and berry:
                # Blueberry units only travel as cores, placed as version 0 places them.
                for c in contours:
                    if any(lot.values()):
                        v0._build_core(c, lot, ranked(lot, V0), rules, budget)
                continue
            for i, c in enumerate(list(contours)):
                revisit = [k for k in built[id(c)] if k.top is not None and (types[k.top].product == BLUEBERRY) == berry]
                _fill(c, lot, ranked(lot, rule_of(i)), rule_of(i), rules, budget, revisit)
                full[id(c)] = full.get(id(c), False) or any(lot.values())  # stock left: it takes no more of it
            while any(lot.values()):
                c = open_contour()
                if c is None:
                    break
                rule = rule_of(len(contours) - 1)
                if not _fill(c, lot, ranked(lot, rule), rule, rules, budget):
                    contours.remove(c)  # nothing left fits even in an empty contour
                    break
                full[id(c)] = any(lot.values())
        loaded: Dict[Tuple[int, int], float] = {}
        for i, (lot, first) in enumerate(zip(lots, start)):
            for t, q in first.items():
                k = (i, types[t].priority)
                loaded[k] = loaded.get(k, 0.0) + (q - lot[t]) * types[t].objective_value
        for i, c in enumerate(contours):
            if len(c.load.placements) > fixed[id(c)]:
                c.load.rule = rule_of(i).name
            # Center the load as version 0 does (a contour with boxes of earlier batches
            # stays where it is). Between batches only a contour that takes no more of
            # the stock is centered, so that an open contour keeps its free floor.
            if c.load.placements and not fixed[id(c)] and (final or full.get(id(c), False)):
                p = c.load.placements[0]
                before = (p.x, p.y)
                v0._center(c, 0)
                _shift(c, before)
        sol = _Solution(list(contours), lots, loaded, warnings)
        sol.score = self._score(sol)
        return sol

    def _evaluate(self, demand: Dict[str, int], assign: Sequence[Rule], final: bool) -> _Solution:
        """Build the batch and judge it. Without a manifest, or when nothing is left to
        arrive, the plan is judged as it stands. Otherwise it is judged by the end of the
        flight: what has not arrived is built on top of it as one last batch with the base
        rule, and the score is what this batch loads, then the score of that final plan."""
        sol = self._construct(demand, assign, final)
        rest = {t: n - demand.get(t, 0) for t, n in (self.pending or {}).items() if n > demand.get(t, 0)}
        if rest:
            state, self.contours = self.contours, sol.contours
            try:
                end = self._construct(rest, [self.rule_set[0]] * len(sol.contours), True)
            finally:
                self.contours = state
            sol.score = sol.score[:-3] + end.score
        return sol

    # ----- what "better" means --------------------------------------------------------
    def _score(self, sol: _Solution) -> tuple:
        """Larger is better, compared from left to right: product loaded by class (lot,
        then priority; full box equivalents for flowers, kilograms for blueberries),
        contours outside the center of gravity tolerance, contours in use, cargo in the
        last contour in use."""
        used = [c for c in sol.contours if c.load.placements]
        off = sum(1 for c in used if _cg_outside(c.load, self.rules)) if self.rules.enforce_cg else 0
        last = used[-1].load.cargo_volume if used else 0.0  # the contours are filled in order
        return tuple(round(sol.loaded[k], 6) for k in sorted(sol.loaded)) + (-off, -len(used), -round(last, 3))

    def _worth_trying(self, best: _Solution, i: int) -> bool:
        """False when no box of this batch gets as far as contour ``i``."""
        if best.contours[i].load.closed:
            return False
        if len(best.contours) > len(self.contours) or any(q > 0 for lot in best.lots for q in lot.values()):
            return True
        return any(len(k.load.placements) > len(o.load.placements) for k, o in zip(best.contours[i:], self.contours[i:]))

    # ----- one batch: construction, then destroy and rebuild --------------------------
    def add_batch(self, demand: Dict[str, int], types: Optional[Dict[str, BoxType]] = None, final: bool = False) -> Plan:
        """Plan one batch on top of the current state. ``final``: no batch comes after
        this one, so every contour started in it is centered as version 0 does."""
        t0 = time.perf_counter()
        if types:
            self.types.update(types)
        self.batches += 1
        base = self.rule_set[0]
        assign = [base] * len(self.contours)
        best = self._evaluate(demand, assign, final)            # phase 1: version 0 on the current state
        self.report.score_constructive.append(best.score)
        sweeps = 0
        improved = self.improve and len(self.rule_set) > 1
        while improved and sweeps < self.max_sweeps:           # phase 2: destroy and rebuild
            improved = False
            sweeps += 1
            for hood in self.neighborhoods:
                i = 0
                while i < len(best.contours):
                    assign += [base] * (len(best.contours) - len(assign))
                    if self._worth_trying(best, i):
                        for rule in self.rule_set:
                            trial = assign[:i] + [rule] + (assign[i + 1:] if hood == "one" else [rule] * (len(assign) - i - 1))
                            if trial == assign:
                                continue
                            cand = self._evaluate(demand, trial, final)
                            self.report.evaluations += 1
                            if cand.score > best.score:
                                self.report.moves.append(Move(self.batches, sweeps, best.contours[i].load.uld_id, rule.name, hood,
                                                              best.score, cand.score))
                                assign, best, improved = trial, cand, True
                    i += 1
                if improved:
                    break  # back to the first neighborhood
        self.report.sweeps += sweeps
        self.report.score_final.append(best.score)
        for i, c in enumerate(best.contours):
            if i >= len(self.contours) or len(c.load.placements) > len(self.contours[i].load.placements):
                self.report.rules[c.load.uld_id] = (assign[i] if i < len(assign) else base).name
        self.contours = best.contours                           # the boxes of this batch are fixed from now on
        if self.pending is not None:
            for t, n in demand.items():
                if t in self.pending:
                    self.pending[t] = max(0, self.pending[t] - n)
        for lot in best.lots:
            for t, q in lot.items():
                if q > 0:
                    self.unplaced[t] = self.unplaced.get(t, 0) + q
        self.warnings += [w for w in best.warnings if w not in self.warnings]
        self.report.runtime_s += time.perf_counter() - t0
        return self.plan()

    def plan(self) -> Plan:
        return Plan([c.load for c in self.contours], dict(self.unplaced), dict(self.types), self.rules, list(self.warnings),
                    self.report.runtime_s)


def build_v2(types: Dict[str, BoxType], demand: Dict[str, int], rules: PackingRules, slots: List[ULDSlot],
             open_types: Sequence[ULDType] = (), max_ulds: Optional[int] = None, payload_kg: Optional[float] = None,
             volume_cm3: Optional[float] = None, group_limits: Optional[list] = None,
             rule_set: Sequence[Rule] = DEFAULT_RULES, improve: bool = True,
             neighborhoods: Sequence[str] = NEIGHBORHOODS) -> Tuple[Plan, Report]:
    """Full information: one batch with everything. Same arguments as ``columns.build``."""
    planner = Planner(types, rules, slots, open_types, max_ulds, payload_kg, volume_cm3, group_limits, rule_set, improve,
                      neighborhoods)
    plan = planner.add_batch(demand, final=True)
    return plan, planner.report
