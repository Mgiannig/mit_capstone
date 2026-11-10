import pytest

from uld_planner.economics import berry_kg_to_absorb_air, break_even_density, consolidate
from uld_planner.exact.mip_packing import knapsack_bound, solve_packing_mip
from uld_planner.loading.aircraft import ULDItem, assign_greedy, assign_mip
from uld_planner.models import BoxType, PackingRules, ULDLoad, ULDType
from uld_planner.packing.validate import validate_uld


def _items(n, w=2000.0):
    return [ULDItem(f"U{i}", "PAG_MD767", 205.0, w + 50 * i) for i in range(n)]


@pytest.mark.parametrize("fn", [assign_greedy, assign_mip])
def test_assignment_is_one_to_one_and_compatible(aircraft, ulds, fn):
    heights = {c: u.height for c, u in ulds.items()}
    items = _items(20)
    a = fn(aircraft, items, heights)
    assert len(a.positions) == 20
    assert len(set(a.positions.values())) == 20
    pos = {p.id: p for p in aircraft.positions}
    for it in items:
        p = pos[a.positions[it.uld_id]]
        assert "PAG_MD767" in p.uld_types
        assert p.max_height is None or p.max_height >= it.height  # full height contours avoid A1 and A13


def test_mip_balances_at_least_as_well_as_greedy(aircraft, ulds):
    heights = {c: u.height for c, u in ulds.items()}
    items = _items(18)
    g = assign_greedy(aircraft, items, heights)
    m = assign_mip(aircraft, items, heights)
    assert m.feasible
    assert m.deviation_kg_m <= g.deviation_kg_m + 1e-6


@pytest.mark.parametrize("fn", [assign_greedy, assign_mip])
def test_row_and_zone_limits_hold(aircraft, ulds, fn):
    """Two side by side contours of 3,000 kg exceed a 4,853 kg row limit, so heavy
    contours must go to different rows (or to row 7)."""
    heights = {c: u.height for c, u in ulds.items()}
    items = [ULDItem(f"H{i}", "PAG_MD767", 243.8, 3000.0) for i in range(8)]
    a = fn(aircraft, items, heights)
    assert a.feasible, a.messages
    for g in aircraft.groups:
        assert sum(3000.0 for it in items if a.positions.get(it.uld_id) in g.positions) <= g.max_kg + 1e-6


def test_mip_solves_tiny_instance_within_the_knapsack_bound():
    types = {"A": BoxType("A", 70, 50, 20, 9.6), "B": BoxType("B", 62, 26, 20, 4.4), "C": BoxType("C", 70, 50, 13, 6.2)}
    demand = {"A": 2, "B": 2, "C": 2}
    u = ULDType("T", "test", 140, 100, 45, 500)
    r = solve_packing_mip(types, demand, u, time_limit=30)
    assert r.status == "Optimal"
    assert validate_uld(ULDLoad("m", u, r.placements), PackingRules(min_support=0, enforce_cg=False)) == []
    assert r.objective <= knapsack_bound(types, demand, u) + 1e-6


def test_consolidation_saving_formula():
    assert break_even_density(6000) == pytest.approx(166.6667, rel=1e-4)
    g, v, rho = 1000.0, 1200.0, 250.0
    k = 166.6667 / rho
    c = consolidate(g, v, 100.0, rho)
    assert c.saving_kg == pytest.approx(100 * (1 - k), rel=1e-3)
    need = berry_kg_to_absorb_air(g, v, rho)
    assert consolidate(g, v, need, rho).saving_kg == pytest.approx(v - g, rel=1e-6)
    assert consolidate(g, v, 10 * need, rho).saving_kg == pytest.approx(v - g, rel=1e-6)
    assert consolidate(g, v, 100.0, 150.0).saving_kg == pytest.approx(0.0, abs=1e-9)
