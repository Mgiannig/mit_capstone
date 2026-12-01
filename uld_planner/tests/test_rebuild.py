"""Version 2 of the stage one heuristic (prototype): greedy columns plus destroy and rebuild.

The tests state what the design promises:
* with the base rule and one batch, version 2 is version 0, box by box;
* the improvement phase never returns a worse plan, never loses a box and keeps every
  contour valid;
* side by side stacks, a freed contour and the order by base area work on cases small
  enough to count by hand;
* boxes of earlier batches never move, and new boxes build on top of them.
"""

import csv
from dataclasses import replace
from pathlib import Path

import pytest

from uld_planner.models import BLUEBERRY, BoxType, PackingRules, Placement, ULDSlot
from uld_planner.packing import rebuild as rb
from uld_planner.packing.columns import build
from uld_planner.packing.validate import validate_uld

CG = "center of gravity outside the tolerance"
CALIBRATION = Path(__file__).resolve().parents[1] / "calibration" / "demanda_calibracion.csv"
needs_calibration = pytest.mark.skipif(not CALIBRATION.exists(), reason="calibration demand not found")


@pytest.fixture
def pag(ulds):
    return ulds["PAG_MD767_ELITE"]


@pytest.fixture
def boxes():
    # Full, half and quarter boxes of the catalog of Delivery 3 (Table 4.1).
    return {
        "F": BoxType("F", 100, 50, 21, 14.35, fbe=1.0),
        "H": BoxType("H", 100, 25, 21, 7.18, fbe=0.5),
        "Q": BoxType("Q", 100, 25, 10.5, 3.59, fbe=0.25),
    }


def _violations(plan, ignore=()):
    out = []
    for u in plan.ulds:
        cap = u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg
        out += [v for v in validate_uld(u, plan.rules, cap) if v not in ignore]
    return out


def _boxes(plan):
    """Every box of the plan with everything that defines where it is."""
    return [(u.uld_id, p.box_type, round(p.x, 6), round(p.y, 6), round(p.z, 6), p.dx, p.dy, p.dz, p.column, p.seq)
            for u in plan.ulds for p in u.placements]


def _calibration_run(run_id, ulds):
    """One run of the calibration (C1_R1 ... C4_R2), read as scripts/d3_calibration.py does."""
    fbe = {"F": 1.0, "H": 0.5, "Q": 0.25, "T": 0.3333, "O": 0.125}
    types, demand, payload = {}, {}, None
    with CALIBRATION.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["Corrida"] != run_id or int(r["Cantidad"]) <= 0:
                continue
            extra = r["Clase"] != "FLOR_REAL"
            tid = r["Item_ID"] + ("_X" if extra else "")
            types[tid] = BoxType(tid, float(r["Largo (cm)"]), float(r["Ancho (cm)"]), float(r["Alto (cm)"]),
                                 float(r["Peso bruto (kg)"]), priority=1 if extra else 0, fbe=fbe[r["Item_ID"].split("_")[-1]])
            demand[tid] = int(r["Cantidad"])
            payload = float(r["Payload disponible 22 PAG (kg)"])
    uld = replace(ulds["PAG_MD767_ELITE"], tare_kg=0.0)
    return types, demand, [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(22)], payload


# ----- phase 1 is version 0 -----------------------------------------------------------

def _cases(pag, boxes):
    pallet = BoxType("P", 120, 103, 151.6, 452, product=BLUEBERRY, priority=1, fbe=0, orientation="fixed", max_load_on_top=0.0)
    with_pallet = {**boxes, "P": pallet}
    built = [Placement("F", 0, 0, 0, 100, 50, 21, 14.35, "flower", 0, 0)]
    return {
        "one type": (boxes, {"F": 500}, PackingRules(), dict(slots=[ULDSlot("P1", pag)])),
        # The third box (T) has a larger base and a smaller volume than the half box, so the
        # order by volume and the order by base area differ.
        "four types and weight limits": ({**boxes, "T": BoxType("T", 100, 33, 10.5, 4.78, fbe=0.333)},
                                         {"F": 150, "H": 200, "T": 60, "Q": 300}, PackingRules(),
                                         dict(slots=[ULDSlot("P1", pag, weight_cap=900.0), ULDSlot("P2", pag), ULDSlot("P3", pag)],
                                              payload_kg=3500.0)),
        "one product per contour": (with_pallet, {"F": 300, "P": 3},
                                    PackingRules(segregate=True, berry_policy="reserved", berry_reserved_kg=3 * 452),
                                    dict(slots=[ULDSlot(f"P{i}", pag) for i in range(4)])),
        "blueberry core": (with_pallet, {"F": 400, "H": 100, "P": 3},
                           PackingRules(berry_policy="reserved", berry_reserved_kg=3 * 452, berry_core=2, core_margin=25),
                           dict(slots=[ULDSlot(f"P{i}", pag) for i in range(3)])),
        "contours opened until everything flies": (boxes, {"F": 300, "Q": 100}, PackingRules(mode="min_ulds"),
                                                   dict(slots=[], open_types=[pag])),
        "contours received built": (boxes, {"F": 400, "H": 50}, PackingRules(),
                                    dict(slots=[ULDSlot("C", pag, existing=list(built), closed=True),
                                                ULDSlot("O", pag, existing=list(built))])),
    }


@pytest.mark.parametrize("name", ["one type", "four types and weight limits", "one product per contour", "blueberry core",
                                  "contours opened until everything flies", "contours received built"])
def test_base_rule_is_version_0_box_by_box(pag, boxes, name):
    types, demand, rules, kw = _cases(pag, boxes)[name]
    old = build(types, dict(demand), rules, **kw)
    new, report = rb.build_v2(types, dict(demand), rules, improve=False, **kw)
    assert _boxes(new) == _boxes(old)
    assert new.unplaced == old.unplaced
    assert report.moves == [] and report.evaluations == 0


@needs_calibration
@pytest.mark.parametrize("run_id", ["C1_R1", "C1_R2", "C2_R1", "C2_R2", "C3_R1", "C3_R2", "C4_R1", "C4_R2"])
def test_base_rule_is_version_0_on_the_calibration_flights(ulds, run_id):
    types, demand, slots, payload = _calibration_run(run_id, ulds)
    old = build(types, dict(demand), PackingRules(), slots, payload_kg=payload)
    new, _ = rb.build_v2(types, dict(demand), PackingRules(), slots, payload_kg=payload, improve=False)
    assert _boxes(new) == _boxes(old) and new.unplaced == old.unplaced


# ----- the two rules added, on cases counted by hand ----------------------------------

def test_side_by_side_stacks_use_the_surface_of_a_larger_box(pag, boxes):
    # Three full boxes start the first column (63 cm). Version 0 tops it with one stack
    # of half boxes, 25 cm wide on a 50 cm box. Under the 254 cm top that stack takes
    # nine boxes (63 + 9 x 21 = 252), so a second stack beside it takes nine more.
    types, demand = {k: boxes[k] for k in "FH"}, {"F": 3, "H": 400}
    old = build(types, dict(demand), PackingRules(), [ULDSlot("P1", pag)])
    new, report = rb.build_v2(types, dict(demand), PackingRules(), [ULDSlot("P1", pag)], rule_set=(rb.V0, rb.SPLIT))
    assert old.loaded_counts() == {"F": 3, "H": 225}
    assert new.loaded_counts() == {"F": 3, "H": 225 + 9}
    ps = new.ulds[0].placements
    base = min(ps, key=lambda p: (p.x, p.y, p.z))
    over = [p for p in ps if p.box_type == "H" and abs(p.x - base.x) < 1e-6 and p.y + p.dy <= base.y + 50 + 1e-6]
    assert sorted({round(p.y - base.y, 6) for p in over}) == [0.0, 25.0]            # two stacks on the full boxes
    assert len(over) == 18 and min(p.z for p in over) == pytest.approx(63.0)
    assert report.accepted() == {("one", "SPLIT"): 1} and report.rules == {"P1": "SPLIT"}
    # No overlap and every box fully supported: the validator finds nothing.
    assert _violations(new) == [] and _violations(old) == []


def test_rebuild_frees_a_contour(pag, boxes):
    # With nine half boxes more than version 0 fits in one contour, version 0 opens the
    # second contour for them; the side by side stack takes exactly those nine.
    types, demand = {k: boxes[k] for k in "FH"}, {"F": 3, "H": 225 + 9}
    slots = [ULDSlot("P1", pag), ULDSlot("P2", pag)]
    old = build(types, dict(demand), PackingRules(), slots)
    new, report = rb.build_v2(types, dict(demand), PackingRules(), slots, rule_set=(rb.V0, rb.SPLIT))
    assert [len(u.placements) for u in old.ulds] == [228, 9]
    assert [len(u.placements) for u in new.ulds] == [237, 0]
    assert old.unplaced == {} and new.unplaced == {}
    assert report.score_final[0] > report.score_constructive[0]
    assert _violations(new) == []


def test_largest_base_first_lets_small_boxes_ride_on_large_ones(pag):
    # By volume the tall narrow box goes first and the flat wide one cannot stand on it.
    # By base area the wide box goes first and the narrow one rides on top.
    types = {"A": BoxType("A", 100, 50, 10, 5.0, fbe=0.5), "B": BoxType("B", 60, 40, 30, 7.0, fbe=0.7)}
    demand = {"A": 120, "B": 80}
    old = build(types, dict(demand), PackingRules(), [ULDSlot("P1", pag)])
    new, report = rb.build_v2(types, dict(demand), PackingRules(), [ULDSlot("P1", pag)], rule_set=(rb.V0, rb.AREA))
    fbe = lambda plan: sum(types[t].fbe * q for t, q in plan.loaded_counts().items())
    assert old.loaded_counts() == {"B": 80, "A": 82}
    assert new.loaded_counts() == {"A": 120, "B": 67}
    assert fbe(new) > fbe(old)
    assert report.rules == {"P1": "AREA"}
    assert any(p.box_type == "B" and p.z > 0 for p in new.ulds[0].placements)        # narrow boxes on top of wide ones
    assert _violations(new, ignore=(CG,)) == []


def test_cap_rule_keeps_the_stacks_low(pag, boxes):
    low = rb.Rule("LOW", cap=119.0)
    plan, _ = rb.build_v2({"F": boxes["F"]}, {"F": 500}, PackingRules(), [ULDSlot("P1", pag)], rule_set=(low,))
    assert max(p.z + p.dz for p in plan.ulds[0].placements) <= 119.0
    # Five boxes high on every column of three rows of four columns.
    assert plan.loaded_counts() == {"F": 3 * 4 * 5}


# ----- what the improvement phase promises --------------------------------------------

def test_improvement_is_never_worse_loses_no_box_and_stays_valid(pag, boxes):
    demand = {"F": 150, "H": 420, "Q": 700}
    slots = [ULDSlot(f"P{i}", pag) for i in range(3)]
    old = build(boxes, dict(demand), PackingRules(), slots)
    new, report = rb.build_v2(boxes, dict(demand), PackingRules(), slots)
    assert report.score_final[0] >= report.score_constructive[0]
    for t, q in demand.items():
        assert new.loaded_counts().get(t, 0) + new.unplaced.get(t, 0) == q
    fbe = lambda plan: sum(boxes[t].fbe * q for t, q in plan.loaded_counts().items())
    assert fbe(new) >= fbe(old)
    assert _violations(new, ignore=(CG,)) == []
    # Every accepted rebuild improved the plan, and the last one is the plan returned.
    assert all(m.after > m.before for m in report.moves)
    assert not report.moves or report.moves[-1].after == report.score_final[0]
    assert sum(report.rule_shares().values()) == pytest.approx(1.0)
    assert sum(report.accepted().values()) == len(report.moves)


def test_improvement_leaves_the_blueberry_pallets_where_version_0_puts_them(pag, boxes):
    pallet = BoxType("P", 120, 103, 151.6, 452, product=BLUEBERRY, priority=1, fbe=0, orientation="fixed", max_load_on_top=0.0)
    types, demand = {**boxes, "P": pallet}, {"F": 300, "H": 500, "Q": 300, "P": 3}
    pallets = lambda plan: [(u.uld_id, round(p.x, 6), round(p.y, 6), p.z) for u in plan.ulds for p in u.placements if p.product == BLUEBERRY]
    slots = [ULDSlot(f"P{i}", pag) for i in range(4)]
    # Mixed contours: two pallets in the middle of a contour, flowers around them.
    core = PackingRules(berry_policy="reserved", berry_reserved_kg=3 * 452, berry_core=2, core_margin=25)
    old = build(types, dict(demand), core, slots)
    new, _ = rb.build_v2(types, dict(demand), core, slots)
    assert pallets(new) == pallets(old) and len(pallets(new)) == 3
    for u in new.ulds:
        for b in (p for p in u.placements if p.product == BLUEBERRY):
            over = [p for p in u.placements if p is not b and p.x < b.x + b.dx and p.x + p.dx > b.x and p.y < b.y + b.dy and p.y + p.dy > b.y]
            assert over == []                                                         # nothing over a pallet
    assert _violations(new, ignore=(CG,)) == []
    # Exclusive contours: flowers or blueberries, never both.
    apart = PackingRules(segregate=True, berry_policy="reserved", berry_reserved_kg=3 * 452)
    new, _ = rb.build_v2(types, dict(demand), apart, slots)
    assert new.loaded_counts()["P"] == 3 and all(len({p.product for p in u.placements}) <= 1 for u in new.ulds)
    assert all(p.z == 0 for u in new.ulds for p in u.placements if p.product == BLUEBERRY)
    assert _violations(new, ignore=(CG,)) == []


def test_build_sheet_lists_every_box_once(pag, boxes):
    # The column by column instructions for the people who build the contour still add
    # up when a larger box carries several stacks.
    from uld_planner.metrics import build_instructions

    plan, report = rb.build_v2({k: boxes[k] for k in "FH"}, {"F": 3, "H": 400}, PackingRules(), [ULDSlot("P1", pag)],
                               rule_set=(rb.V0, rb.SPLIT))
    steps = build_instructions(plan.ulds[0], plan)
    assert report.rules == {"P1": "SPLIT"}
    assert sum(s["count"] for s in steps) == len(plan.ulds[0].placements)
    assert {s["box_type"] for s in steps} == {"F", "H"}


def test_same_input_gives_the_same_plan(pag, boxes):
    demand = {"F": 150, "H": 420, "Q": 700}
    runs = [rb.build_v2(boxes, dict(demand), PackingRules(), [ULDSlot(f"P{i}", pag) for i in range(3)]) for _ in range(2)]
    assert _boxes(runs[0][0]) == _boxes(runs[1][0])
    assert runs[0][1].moves == runs[1][1].moves


def test_center_of_gravity_test_is_the_one_of_the_validator(pag, boxes):
    plan, _ = rb.build_v2(boxes, {"F": 150, "H": 420, "Q": 80}, PackingRules(), [ULDSlot(f"P{i}", pag) for i in range(3)])
    used = [u for u in plan.ulds if u.placements]
    assert used
    for u in used:
        assert rb._cg_outside(u, plan.rules) == (CG in validate_uld(u, plan.rules, u.uld_type.payload_kg))


def test_rule_set_and_neighborhoods_are_checked(pag, boxes):
    with pytest.raises(ValueError):
        rb.Planner(boxes, PackingRules(), [ULDSlot("P1", pag)], rule_set=())
    with pytest.raises(ValueError):
        rb.Planner(boxes, PackingRules(), [ULDSlot("P1", pag)], neighborhoods=("swap",))


# ----- batches: what was built before is the initial state ----------------------------

def test_batches_keep_the_boxes_of_earlier_batches(pag, boxes):
    batches = [{"Q": 300}, {"F": 150, "H": 60}, {"H": 200, "Q": 150}]
    planner = rb.Planner(boxes, PackingRules(), [ULDSlot(f"P{i}", pag) for i in range(3)])
    for k, batch in enumerate(batches):
        before = [[(p, p.x, p.y, p.z) for p in c.load.placements] for c in planner.contours]
        plan = planner.add_batch(dict(batch), final=k == len(batches) - 1)
        for old, c in zip(before, planner.contours):
            # The same boxes, in the same place, come first in every contour.
            assert len(c.load.placements) >= len(old)
            for (p, x, y, z), now in zip(old, c.load.placements):
                assert now is p and (now.x, now.y, now.z) == (x, y, z)
        assert _violations(plan, ignore=(CG,)) == []
    # The batches add up to the total: every box is loaded or reported as left.
    for t in boxes:
        total = sum(b.get(t, 0) for b in batches)
        assert plan.loaded_counts().get(t, 0) + plan.unplaced.get(t, 0) == total
    assert planner.batches == 3 and len(planner.report.score_final) == 3
    assert all(f >= c for f, c in zip(planner.report.score_final, planner.report.score_constructive))


def test_one_type_in_two_batches_fills_the_contours_like_one_batch(pag, boxes):
    types = {"F": boxes["F"]}
    one, _ = rb.build_v2(types, {"F": 150}, PackingRules(), [ULDSlot("P1", pag), ULDSlot("P2", pag)], improve=False)
    planner = rb.Planner(types, PackingRules(), [ULDSlot("P1", pag), ULDSlot("P2", pag)], improve=False)
    planner.add_batch({"F": 60})
    two = planner.add_batch({"F": 90}, final=True)
    assert [u.count_by_type() for u in two.ulds] == [u.count_by_type() for u in one.ulds] == [{"F": 117}, {"F": 33}]
    assert _violations(two, ignore=(CG,)) == []


def test_new_boxes_go_on_top_of_columns_of_earlier_batches(pag, boxes):
    types = {"F": boxes["F"]}
    planner = rb.Planner(types, PackingRules(), [ULDSlot("P1", pag)], improve=False)
    planner.add_batch({"F": 4})                       # four boxes: the start of the first column
    first = list(planner.contours[0].load.placements)
    plan = planner.add_batch({"F": 20}, final=True)
    later = plan.ulds[0].placements[len(first):]
    top = max(first, key=lambda p: p.z)
    # The fifth box stands on the fourth, in the same column.
    assert (later[0].x, later[0].y) == (top.x, top.y) and later[0].z == pytest.approx(top.z + top.dz)
    assert _violations(plan, ignore=(CG,)) == []


# ----- manifest: a rebuild is judged by the projected end of the flight ----------------

def _run_batches(boxes, pag, batches, manifest=None, improve=True, n=4):
    planner = rb.Planner(boxes, PackingRules(), [ULDSlot(f"P{i + 1}", pag) for i in range(n)], improve=improve, manifest=manifest)
    plan = None
    for i, b in enumerate(batches):
        fixed = [[(q, q.x, q.y, q.z) for q in c.load.placements] for c in planner.contours]
        plan = planner.add_batch(dict(b), final=i == len(batches) - 1)
        for old, c in zip(fixed, planner.contours):
            assert all(now is q and (now.x, now.y, now.z) == (x, y, z) for (q, x, y, z), now in zip(old, c.load.placements))
    return planner, plan


def test_manifest_with_one_batch_changes_nothing(pag, boxes):
    demand = {"F": 60, "H": 150, "Q": 90}
    _, plain = _run_batches(boxes, pag, [demand])
    _, known = _run_batches(boxes, pag, [demand], manifest=demand)
    assert _boxes(plain) == _boxes(known)


def test_projection_is_what_happens_when_the_rest_arrives_in_one_batch(pag, boxes):
    # The score kept for the first batch is what it loads plus the score of the projected
    # end of the flight. Building the rest as one batch with the base rule must give
    # exactly that end.
    first, rest = {"F": 20, "H": 200, "Q": 30}, {"F": 40, "H": 150, "Q": 60}
    manifest = {t: first[t] + rest[t] for t in first}
    planner = rb.Planner(boxes, PackingRules(), [ULDSlot(f"P{i + 1}", pag) for i in range(4)], manifest=manifest)
    planner.add_batch(dict(first))
    assert planner.pending == rest
    projected = planner.report.score_final[0]
    planner.improve = False
    planner.add_batch(dict(rest), final=True)
    assert planner.report.score_final[1] == projected[1:]      # one class of product: one figure for what the first batch loads
    assert all(n == 0 for n in planner.pending.values())


def test_manifest_keeps_earlier_boxes_adds_up_and_is_never_worse(pag, boxes):
    batches = [{"H": 120, "Q": 40}, {"F": 30, "Q": 30}, {"F": 30, "H": 150}, {"Q": 50}]
    manifest = {"F": 60, "H": 270, "Q": 120}
    planner, plan = _run_batches(boxes, pag, batches, manifest=manifest)      # checks that earlier boxes never move
    loaded = plan.loaded_counts()
    assert all(loaded.get(t, 0) + plan.unplaced.get(t, 0) == n for t, n in manifest.items())
    assert _violations(plan, ignore=(CG,)) == []
    assert all(f >= c for f, c in zip(planner.report.score_final, planner.report.score_constructive))
    again, plan2 = _run_batches(boxes, pag, batches, manifest=manifest)
    assert _boxes(plan) == _boxes(plan2) and planner.report.moves == again.report.moves


# ----- the calibration flights of Delivery 3 ------------------------------------------

@needs_calibration
def test_rebuild_saves_the_almost_empty_contour_of_flight_c4(ulds):
    # Version 0 loads flight C4 in 19 contours and the last one holds four boxes
    # (Delivery 3, Table 5.2). The improvement phase fits them in the first 18.
    types, demand, slots, payload = _calibration_run("C4_R1", ulds)
    old = build(types, dict(demand), PackingRules(), slots, payload_kg=payload)
    new, report = rb.build_v2(types, dict(demand), PackingRules(), slots, payload_kg=payload, neighborhoods=("one",))
    assert [len(u.placements) for u in old.ulds if u.placements][-1] == 4
    assert sum(1 for u in old.ulds if u.placements) == 19 and sum(1 for u in new.ulds if u.placements) == 18
    assert new.unplaced == {} and sum(new.loaded_counts().values()) == sum(demand.values())
    assert _violations(new) == []
    assert report.moves and report.score_final[0] > report.score_constructive[0]
