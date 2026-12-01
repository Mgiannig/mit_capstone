"""Following a plan computed from the manifest while the trucks arrive.

The people who build the contours have the manifest of the flight: they know how many
boxes of every type are coming, but not when each truck arrives. With the manifest the
contours can be planned before the first truck (it is the full information plan, built by
version 0 or by version 2). The plan gives every box type its places. When a truck
arrives, each of its boxes goes to a free place of its type:

* a place is free when it is on the floor of the contour or the box it rests on in the
  plan is already there (a box never waits in the air);
* among the free places of its type, a box takes the one in the first contour of the
  plan that is open or may be opened, and inside that contour the first one in the order
  in which the plan was built;
* ``open_limit``: at most that many contours may be in progress at the same time. A
  contour is in progress from its first box until its last planned box. When the limit
  is reached a new contour cannot be started;
* a box with no free place waits beside the contours until a later truck brings what it
  needs underneath, or until a contour is finished and another one can be started.

Boxes of one type are interchangeable, so when every truck of the manifest has arrived
the contours are exactly the plan, whatever the arrival order. What the order changes is
how many contours are in progress at the same time and how many boxes have to wait.

Nothing here packs boxes or changes the plan; it only decides which planned place each
arriving box takes.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from ..models import Plan, ULDLoad

EPS = 1e-6


def supports(load: ULDLoad) -> List[Optional[int]]:
    """For every box of a contour, the index of the box it rests on (``None``: the floor).
    In the plans of versions 0 and 2 a box rests fully on one box."""
    ps = load.placements
    out: List[Optional[int]] = []
    for p in ps:
        if p.z < EPS:
            out.append(None)
            continue
        under = [j for j, q in enumerate(ps) if abs(q.z + q.dz - p.z) < 1e-4 and q.x <= p.x + 1e-4 and q.y <= p.y + 1e-4
                 and p.x + p.dx <= q.x + q.dx + 1e-4 and p.y + p.dy <= q.y + q.dy + 1e-4]
        if len(under) != 1:
            raise ValueError(f"{load.uld_id}: a box rests on {len(under)} boxes; the plan cannot be followed box by box")
        out.append(under[0])
    return out


@dataclass
class Step:
    """What happened when one truck arrived."""

    placed: int                       # boxes put in the contours (of this truck or waiting from earlier ones)
    waiting: int                      # boxes waiting beside the contours when the truck is done
    in_progress: int                  # contours started and not finished when the truck is done
    started: List[str] = field(default_factory=list)
    finished: List[str] = field(default_factory=list)


class Follower:
    """Keeps track of which planned places are already filled."""

    def __init__(self, plan: Plan, open_limit: Optional[int] = None):
        self.loads = [u for u in plan.ulds if u.placements]
        self.open_limit = open_limit
        order = sorted({p.box_type for u in self.loads for p in u.placements},
                       key=lambda t: (plan.box_types[t].priority, -plan.box_types[t].volume, t))
        self.types = order
        self.done = [[False] * len(u.placements) for u in self.loads]
        self.left = [len(u.placements) for u in self.loads]            # places still empty, per contour
        self.above: List[List[List[int]]] = []                         # boxes resting on each box
        self.free: Dict[str, List[List[int]]] = {t: [[] for _ in self.loads] for t in order}  # heaps of free places
        for c, u in enumerate(self.loads):
            sup = supports(u)
            up: List[List[int]] = [[] for _ in u.placements]
            for i, s in enumerate(sup):
                if s is None:
                    heapq.heappush(self.free[u.placements[i].box_type][c], i)
                else:
                    up[s].append(i)
            self.above.append(up)
        self.waiting: Dict[str, int] = {}
        self.steps: List[Step] = []

    def in_progress(self) -> List[int]:
        return [c for c, u in enumerate(self.loads) if 0 < self.left[c] < len(u.placements)]

    def _take(self, t: str) -> Optional[Tuple[int, int]]:
        """The free place of type ``t`` in the first contour that is in progress or may be started."""
        room = self.open_limit is None or len(self.in_progress()) < self.open_limit
        for c, heap in enumerate(self.free[t]):
            if heap and (self.left[c] < len(self.loads[c].placements) or room):
                return c, heapq.heappop(heap)
        return None

    def arrive(self, boxes: Dict[str, int]) -> Step:
        """One truck. Its boxes, and the ones that were waiting, take free places."""
        stock = dict(self.waiting)
        for t, n in boxes.items():
            if t not in self.free:
                raise ValueError(f"box type {t} is not in the plan")
            stock[t] = stock.get(t, 0) + n
        step = Step(0, 0, 0)
        progress = True
        while progress:
            progress = False
            for t in self.types:
                while stock.get(t, 0) > 0:
                    got = self._take(t)
                    if got is None:
                        break
                    c, i = got
                    u = self.loads[c]
                    if self.left[c] == len(u.placements):
                        step.started.append(u.uld_id)
                    self.done[c][i] = True
                    self.left[c] -= 1
                    if self.left[c] == 0:
                        step.finished.append(u.uld_id)
                    for j in self.above[c][i]:
                        heapq.heappush(self.free[u.placements[j].box_type][c], j)
                    stock[t] -= 1
                    step.placed += 1
                    progress = True
        self.waiting = {t: n for t, n in stock.items() if n > 0}
        step.waiting = sum(self.waiting.values())
        step.in_progress = len(self.in_progress())
        self.steps.append(step)
        return step

    @property
    def complete(self) -> bool:
        return not self.waiting and all(n == 0 for n in self.left)


def follow(plan: Plan, trucks: Sequence[Dict[str, int]], open_limit: Optional[int] = None) -> dict:
    """Run the trucks in the given order and summarize."""
    f = Follower(plan, open_limit)
    for b in trucks:
        f.arrive(b)
    waits = [s.waiting for s in f.steps]
    return {
        "complete": f.complete,
        "contours": len(f.loads),
        "in_progress_max": max((s.in_progress for s in f.steps), default=0),
        "waiting_max": max(waits, default=0),
        "waiting_at_end": waits[-1] if waits else 0,
        "trucks_with_waiting": sum(1 for w in waits[:-1] if w > 0),
        "waiting_by_truck": waits,
        "in_progress_by_truck": [s.in_progress for s in f.steps],
    }
