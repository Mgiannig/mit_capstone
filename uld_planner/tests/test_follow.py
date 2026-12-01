"""Following a plan computed from the manifest while the trucks arrive (``packing/follow.py``).

What the module promises:
* a box only takes a place that is on the floor or whose box underneath is already there;
* when every truck of the manifest has arrived, the contours are exactly the plan,
  whatever the arrival order;
* with a limit on the contours in progress the limit is respected, boxes wait instead,
  and the plan is still completed;
* the same trucks in the same order give the same result.
"""

import itertools

import pytest

from uld_planner.models import BoxType, PackingRules, ULDSlot
from uld_planner.packing import follow as fo
from uld_planner.packing import rebuild as rb


@pytest.fixture
def pag(ulds):
    return ulds["PAG_MD767_ELITE"]


@pytest.fixture
def boxes():
    return {
        "F": BoxType("F", 100, 50, 21, 14.35, fbe=1.0),
        "H": BoxType("H", 100, 25, 21, 7.18, fbe=0.5),
        "Q": BoxType("Q", 100, 25, 10.5, 3.59, fbe=0.25),
    }


def _plan(boxes, pag, demand, n=4, improve=False):
    planner = rb.Planner(boxes, PackingRules(), [ULDSlot(f"P{i + 1}", pag) for i in range(n)], improve=improve)
    return planner.add_batch(dict(demand), final=True)


def _split(demand, k):
    """The demand in ``k`` trucks with the same mix."""
    out = [dict() for _ in range(k)]
    for t, n in demand.items():
        for j in range(k):
            q = n // k + (1 if j < n % k else 0)
            if q:
                out[j][t] = q
    return [b for b in out if b]


def test_supports_are_the_floor_or_one_box_directly_underneath(boxes, pag):
    plan = _plan(boxes, pag, {"F": 60, "H": 150, "Q": 90}, improve=True)
    for u in plan.ulds:
        sup = fo.supports(u)
        assert len(sup) == len(u.placements)
        for p, s in zip(u.placements, sup):
            if s is None:
                assert p.z == pytest.approx(0.0)
            else:
                q = u.placements[s]
                assert q.z + q.dz == pytest.approx(p.z)
                assert q.x <= p.x + 1e-6 and p.x + p.dx <= q.x + q.dx + 1e-6
                assert q.y <= p.y + 1e-6 and p.y + p.dy <= q.y + q.dy + 1e-6


def test_a_box_never_goes_on_a_place_whose_support_is_missing(boxes, pag):
    demand = {"F": 60, "H": 150, "Q": 90}
    plan = _plan(boxes, pag, demand)
    f = fo.Follower(plan)
    sup = [fo.supports(u) for u in f.loads]
    for truck in _split(demand, 7):
        before = [list(d) for d in f.done]
        f.arrive(truck)
        for c, u in enumerate(f.loads):
            for i, s in enumerate(sup[c]):
                if f.done[c][i] and s is not None:
                    assert f.done[c][s], "a box is in place and the box under it is not"
            assert all(now or not was for was, now in zip(before[c], f.done[c])), "a box left its place"
    assert f.complete


def test_every_arrival_order_ends_in_the_plan(boxes, pag):
    demand = {"F": 60, "H": 150, "Q": 90}
    plan = _plan(boxes, pag, demand)
    trucks = [{"Q": 90}, {"H": 150}, {"F": 60}]            # one type per truck: the hardest for the supports
    for order in itertools.permutations(trucks):
        r = fo.follow(plan, order)
        assert r["complete"] and r["waiting_at_end"] == 0
        assert r["contours"] == sum(1 for u in plan.ulds if u.placements)


def test_boxes_wait_when_what_goes_underneath_has_not_arrived(boxes, pag):
    # Three full boxes start a column and nine half boxes go on top of them (version 0).
    # If the half boxes arrive first, the ones that are not on the floor have to wait.
    demand = {"F": 3, "H": 400}
    plan = _plan(boxes, pag, demand, n=2)
    on_full = sum(1 for u in plan.ulds for p, s in zip(u.placements, fo.supports(u))
                  if p.box_type == "H" and s is not None and u.placements[s].box_type == "F")
    assert on_full > 0
    f = fo.Follower(plan)
    step = f.arrive({"H": 400})
    stacked = sum(1 for u in plan.ulds for p in u.placements if p.box_type == "H") - step.placed
    assert step.waiting == stacked > 0                      # the column on the full boxes cannot start
    assert step.waiting >= on_full
    step = f.arrive({"F": 3})
    assert step.waiting == 0 and f.complete


def test_boxes_fill_the_first_contour_of_the_plan_first(boxes, pag):
    plan = _plan(boxes, pag, {"H": 400}, n=2)
    used = [u for u in plan.ulds if u.placements]
    assert len(used) == 2
    f = fo.Follower(plan)
    step = f.arrive({"H": 100})
    assert step.started == [used[0].uld_id] and step.in_progress == 1
    step = f.arrive({"H": 300})
    assert step.finished == [used[0].uld_id, used[1].uld_id] and f.complete


def test_limit_on_contours_in_progress(boxes, pag):
    demand = {"F": 200, "H": 600, "Q": 300}
    plan = _plan(boxes, pag, demand, n=6)
    trucks = _split(demand, 6)
    free = fo.follow(plan, trucks)
    assert free["complete"]
    for limit in (1, 2, 3):
        r = fo.follow(plan, trucks, open_limit=limit)
        assert r["complete"], "the plan is completed in the end"
        assert r["in_progress_max"] <= limit
        assert r["waiting_max"] >= free["waiting_max"]


def test_same_trucks_same_result(boxes, pag):
    demand = {"F": 60, "H": 150, "Q": 90}
    plan = _plan(boxes, pag, demand, improve=True)
    trucks = _split(demand, 5)
    assert fo.follow(plan, trucks, 2) == fo.follow(plan, trucks, 2)


def test_a_type_that_is_not_in_the_plan_is_an_error(boxes, pag):
    plan = _plan(boxes, pag, {"F": 10})
    with pytest.raises(ValueError):
        fo.Follower(plan).arrive({"H": 1})
