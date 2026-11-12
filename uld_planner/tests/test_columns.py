import pytest

from uld_planner.data.scenarios import SCENARIO_FILE
from uld_planner.models import BLUEBERRY, BoxType, PackingRules, Placement, ULDLoad, ULDSlot
from uld_planner.packing.columns import build
from uld_planner.packing.validate import validate_uld

SHAPE_ONLY = PackingRules(min_support=0, enforce_cg=False)
CG = "center of gravity outside the tolerance"

needs_scenarios = pytest.mark.skipif(not SCENARIO_FILE.exists(), reason="scenario workbook not found")


@pytest.fixture
def pag(ulds):
    return ulds["PAG_MD767_ELITE"]


@pytest.fixture
def full_box():
    # The full box assumed in the team's test set.
    return BoxType("F", 100, 50, 21, 14.35, fbe=1.0)


def _violations(plan, ignore=()):
    out = []
    for u in plan.ulds:
        cap = u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg
        out += [v for v in validate_uld(u, plan.rules, cap) if v not in ignore]
    return out


def test_stepped_contour_volume_and_bands(pag):
    assert pag.usable_volume() == pytest.approx(303 * (210 * 119 + 187 * 38 + 150 * 53 + 107 * 44))
    assert [pag.band_width(z) for z in (119, 120, 157, 158, 210, 211)] == [210, 187, 187, 150, 150, 107]

    def load(*box):
        return ULDLoad("U", pag, [Placement("b", *box, 1.0, "flower", 0, 0)])

    # A box 100 cm wide fits under the top band (107 cm) at the inboard edge only.
    assert validate_uld(load(0, 0, 220, 100, 100, 30), SHAPE_ONLY) == []
    assert validate_uld(load(0, 10, 220, 100, 100, 30), SHAPE_ONLY) == ["box outside the contour"]
    # Reaching one centimeter into the second band already takes its width.
    assert validate_uld(load(0, 100, 0, 100, 110, 119), SHAPE_ONLY) == []
    assert validate_uld(load(0, 100, 0, 100, 110, 120), SHAPE_ONLY) == ["box outside the contour"]


def test_columns_fill_the_stepped_contour_as_counted_by_hand(pag, full_box):
    plan = build({"F": full_box}, {"F": 500}, PackingRules(), [ULDSlot("P1", pag)])
    # Three rows of four columns: 12, 12, 10 and 5 boxes high under the four bands.
    assert plan.loaded_counts() == {"F": 3 * (12 + 12 + 10 + 5)}
    assert plan.unplaced == {"F": 500 - 117}
    assert _violations(plan) == []


def test_smaller_boxes_top_up_the_columns(pag, full_box):
    quarter = BoxType("Q", 100, 25, 10.5, 3.6, fbe=0.25)
    plan = build({"F": full_box, "Q": quarter}, {"F": 500, "Q": 500}, PackingRules(), [ULDSlot("P1", pag)])
    loaded = plan.loaded_counts()
    assert loaded["F"] == 117 and loaded["Q"] > 0
    assert _violations(plan) == []


def test_payload_and_contour_weight_limits_hold(pag, full_box):
    slots = [ULDSlot("P1", pag, weight_cap=500.0), ULDSlot("P2", pag)]
    plan = build({"F": full_box}, {"F": 500}, PackingRules(), slots, payload_kg=1500.0)
    assert plan.ulds[0].cargo_weight <= 500.0
    assert sum(u.gross_weight for u in plan.ulds if u.placements) <= 1500.0
    assert sum(plan.loaded_counts().values()) + sum(plan.unplaced.values()) == 500


def test_segregated_contours_and_pallets_on_the_floor(pag, full_box):
    pallet = BoxType("P", 120, 103, 151.6, 452, product=BLUEBERRY, priority=1, fbe=0, orientation="fixed", max_load_on_top=0.0)
    rules = PackingRules(segregate=True, berry_policy="reserved", berry_reserved_kg=3 * 452)
    plan = build({"F": full_box, "P": pallet}, {"F": 300, "P": 3}, rules, [ULDSlot(f"P{i}", pag) for i in range(4)])
    assert plan.loaded_counts()["P"] == 3
    for u in plan.ulds:
        assert len({p.product for p in u.placements}) <= 1
        assert all(p.z == 0 for p in u.placements if p.product == BLUEBERRY)
    # Two pallets per contour: at 151.6 cm only one fits across the width.
    assert [u.count_by_type().get("P", 0) for u in plan.ulds] == [2, 1, 0, 0]
    assert _violations(plan, ignore=(CG,)) == []


def test_blueberry_core_in_the_middle_with_flowers_around(pag, full_box):
    pallet = BoxType("P", 120, 103, 151.6, 452, product=BLUEBERRY, priority=1, fbe=0, orientation="fixed", max_load_on_top=0.0)
    rules = PackingRules(berry_policy="reserved", berry_reserved_kg=3 * 452, berry_core=2, core_margin=25)
    plan = build({"F": full_box, "P": pallet}, {"F": 400, "P": 3}, rules, [ULDSlot(f"P{i}", pag) for i in range(3)])
    # Two pallets in the first contour, the third alone in the second, none in the third.
    assert [u.count_by_type().get("P", 0) for u in plan.ulds] == [2, 1, 0]
    first = plan.ulds[0]
    core = [p for p in first.placements if p.product == BLUEBERRY]
    flowers = [p for p in first.placements if p.product != BLUEBERRY]
    # The pair is centered on the base, on the floor, at least 25 cm from every edge.
    assert sorted(p.x for p in core) == pytest.approx([31.5, 151.5]) and all(p.y == pytest.approx(53.5) and p.z == 0 for p in core)
    # Flowers stand on both sides of the core and nothing stands over it.
    assert any(p.y + p.dy <= 53.5 for p in flowers) and any(p.y >= 156.5 for p in flowers)
    over = [p for p in flowers if p.x < 271.5 and p.x + p.dx > 31.5 and p.y < 156.5 and p.y + p.dy > 53.5]
    assert over == []
    # Three rows of full boxes in each lane: 12 high inboard, 5 high outboard.
    assert first.count_by_type()["F"] == 3 * (12 + 5)
    assert plan.ulds[2].count_by_type() == {"F": 117}
    assert _violations(plan, ignore=(CG,)) == []


def test_core_drops_a_unit_that_breaks_the_margin(pag, full_box):
    # Three pallets side by side would leave no margin at the ends of a 303 cm base.
    pallet = BoxType("P", 120, 103, 151.6, 452, product=BLUEBERRY, priority=1, fbe=0, orientation="fixed", max_load_on_top=0.0)
    rules = PackingRules(berry_policy="reserved", berry_reserved_kg=3 * 452, berry_core=3, core_margin=25)
    plan = build({"P": pallet}, {"P": 3}, rules, [ULDSlot("P1", pag)])
    assert plan.loaded_counts() == {"P": 2} and plan.unplaced == {"P": 1}


def test_arrival_order_is_reproducible_and_valid(pag, full_box):
    types = {"F": full_box, "H": BoxType("H", 100, 25, 21, 7.2, fbe=0.5), "Q": BoxType("Q", 100, 25, 10.5, 3.6, fbe=0.25)}
    demand = {"F": 150, "H": 200, "Q": 200}
    runs = [build(types, dict(demand), PackingRules(), [ULDSlot("P1", pag), ULDSlot("P2", pag)], order="arrival", seed=7) for _ in range(2)]
    assert runs[0].loaded_counts() == runs[1].loaded_counts()
    assert _violations(runs[0], ignore=(CG,)) == []
    for t, q in demand.items():
        assert runs[0].loaded_counts().get(t, 0) + runs[0].unplaced.get(t, 0) == q


def test_contours_received_built_are_kept(pag, full_box):
    built = [Placement("F", 0, 0, 0, 100, 50, 21, 14.35, "flower", 0, 0)]
    slots = [ULDSlot("C", pag, existing=list(built), closed=True), ULDSlot("O", pag, existing=list(built))]
    plan = build({"F": full_box}, {"F": 400}, PackingRules(), slots)
    closed, opened = plan.ulds
    assert len(closed.placements) == 1
    # The open contour keeps its box where it was and continues in new rows beyond it.
    assert (opened.placements[0].x, opened.placements[0].y) == (0, 0)
    assert len(opened.placements) > 1 and all(p.x >= 100 for p in opened.placements[1:])
    assert _violations(plan, ignore=(CG,)) == []


def test_min_ulds_opens_contours_until_everything_flies(pag, full_box):
    plan = build({"F": full_box}, {"F": 300}, PackingRules(mode="min_ulds"), [], open_types=[pag])
    assert plan.unplaced == {} and len(plan.ulds) == 3


@needs_scenarios
def test_workbook_scenarios_load_and_run():
    from uld_planner.data.scenarios import load_scenarios
    from uld_planner.scenarios import run_scenario

    scenarios = load_scenarios()
    assert scenarios["E00_FLOR"].mode == "FLOR" and set(scenarios["E00_FLOR"].demand) == {"F", "H", "Q", "T", "O"}
    seg = scenarios["E10_SEG"]
    assert seg.types["P125_ALTO"].product == BLUEBERRY and seg.demand["P125_ALTO"] == 14
    plan, m = run_scenario(seg)
    assert m["blueberry_pallets_left"] == 0 and m["mixed_contours"] == 0
    assert m["gross_aircraft_kg"] <= m["payload_kg"]
    assert _violations(plan, ignore=(CG,)) == []
    core_plan, core = run_scenario(scenarios["E10_NUC"])
    assert core["blueberry_pallets_left"] == 0 and core["mixed_contours"] == 8
    # Flowers around the pallets recover chargeable weight that segregation gives up.
    assert core["chw_md_kg"] > m["chw_md_kg"]
    assert _violations(core_plan, ignore=(CG,)) == []
    for mode in ("E10_BASE", "S20_NUC_TOP"):
        with pytest.raises(NotImplementedError):
            scenarios[mode].rules()
